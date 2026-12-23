#!/usr/bin/env python3
"""KRILIKD: give up a suspend before the freezer when an alarm is about to fire.

alarmtimer_suspend() refuses to suspend when the next alarm is less than two seconds away. It is a
device callback, so by then the kernel has synced the filesystems, frozen every process and
suspended a part of the devices, and all of that is undone. The answer depends only on the alarm
queue and is known at the very start.

1. enter_state() asks the alarm queue first. An alarm closer than two seconds ends the attempt with
   the same -EBUSY, the same wakeup event and the same abort reason, without the sync, the freeze
   and the device suspend. alarmtimer_suspend() keeps its own check for alarms armed later.
2. The wakeup event lasts until the alarm is due, at least 1 ms. The minimise_wakeup_time patch
   passes `ktime_to_ms(min) + 1`: for an alarm overdue by 2 ms or more that is negative, and
   msecs_to_jiffies() reads a negative value as "infinite", so the alarmtimer wakeup source would
   stay active and no suspend would succeed until a reboot.

suspend_stats still counts these attempts in `fail` and names alarmtimer in last_failed_dev, but no
failed_* step grows: that difference is how the early path can be counted on a device.

No exported symbol, no structure and no config option changes, so modversions CRCs stay the same.
Applied only where the reviewed anchors match exactly; otherwise all three files are left untouched
and the result says why. Idempotent.
"""
import argparse
import json
import pathlib
import sys

MARK = "krilikd_alarm_imminent"
ALARM_C = "kernel/time/alarmtimer.c"
ALARM_H = "include/linux/alarmtimer.h"
SUSPEND_C = "kernel/power/suspend.c"

H_ANCHOR = ("struct rtc_device *alarmtimer_get_rtcdev(void);\n#else\n"
            "static inline struct rtc_device *alarmtimer_get_rtcdev(void) { return NULL; }\n#endif\n")
H_NEW = ("struct rtc_device *alarmtimer_get_rtcdev(void);\n"
         "/* KRILIKD: true when an alarm is due too soon for a suspend; holds a wakeup event for it */\n"
         "bool krilikd_alarm_imminent(void);\n#else\n"
         "static inline struct rtc_device *alarmtimer_get_rtcdev(void) { return NULL; }\n"
         "static inline bool krilikd_alarm_imminent(void) { return false; }\n#endif\n")

C_INCLUDE = "#include <linux/alarmtimer.h>\n"
C_INCLUDE_NEW = C_INCLUDE + "#include <linux/suspend.h>\n#include <linux/wakeup_reason.h>\n"
C_ANCHOR = "/**\n * alarmtimer_suspend - Suspend time callback\n"
C_HELPERS = '''/* KRILIKD: the alarmtimer device, known after its first refused suspend. */
static struct device *krilikd_alarm_dev;

/* Stay awake until the alarm is due. An overdue alarm gives a negative delta, which
 * msecs_to_jiffies() would take as an infinite timeout. */
static void krilikd_alarm_hold(struct device *dev, ktime_t delta)
{
	pm_wakeup_event(dev, (unsigned int)clamp_t(s64, ktime_to_ms(delta) + 1, 1, 2 * MSEC_PER_SEC));
}

/**
 * krilikd_alarm_imminent - Is an alarm due too soon for a suspend to be worth starting?
 *
 * alarmtimer_suspend() refuses a suspend for the same reason, but only after the filesystems were
 * synced, every process was frozen and a part of the devices was suspended.
 */
bool krilikd_alarm_imminent(void)
{
	struct device *dev = READ_ONCE(krilikd_alarm_dev);
	ktime_t min = KTIME_MAX;
	unsigned long flags;
	int i;

	if (!dev)
		return false;

	for (i = 0; i < ALARM_NUMTYPE; i++) {
		struct alarm_base *base = &alarm_bases[i];
		struct timerqueue_node *next;

		spin_lock_irqsave(&base->lock, flags);
		next = timerqueue_getnext(&base->timerqueue);
		if (next)
			min = min_t(ktime_t, min, ktime_sub(next->expires, base->get_ktime()));
		spin_unlock_irqrestore(&base->lock, flags);
	}
	if (min >= 2 * NSEC_PER_SEC)
		return false;

	krilikd_alarm_hold(dev, min);
	dpm_save_failed_dev(dev_name(dev));
	clear_wakeup_reasons();
	log_suspend_abort_reason("Device %s failed to suspend: error %d", dev_name(dev), -EBUSY);
	return true;
}

'''
# Upstream, and after WildKernels' minimise_wakeup_time.
C_HOLDS = ("\t\tpm_wakeup_event(dev, 2 * MSEC_PER_SEC);\n\t\treturn -EBUSY;\n",
           "\t\tpm_wakeup_event(dev, ktime_to_ms(min) + 1);\n\t\treturn -EBUSY;\n")
C_HOLD_NEW = ("\t\tif (!krilikd_alarm_dev)\n\t\t\tWRITE_ONCE(krilikd_alarm_dev, get_device(dev));\n"
              "\t\tkrilikd_alarm_hold(dev, min);\n\t\treturn -EBUSY;\n")

S_INCLUDE = "#include <linux/suspend.h>\n"
S_INCLUDE_NEW = "#include <linux/alarmtimer.h>\n" + S_INCLUDE
S_ANCHOR = "\t\ts2idle_begin();\n\n\tif (sync_on_suspend_enabled) {\n"
S_NEW = ("\t\ts2idle_begin();\n\n"
         "\t/* KRILIKD: alarmtimer_suspend() would refuse this after the sync and the freeze. */\n"
         "\tif (krilikd_alarm_imminent()) {\n\t\terror = -EBUSY;\n\t\tgoto Unlock;\n\t}\n\n"
         "\tif (sync_on_suspend_enabled) {\n")


def _swap(text, old, new, name):
    if text.count(old) != 1:
        raise ValueError(f"anchor_missing:{name}")
    return text.replace(old, new, 1)


def patch_texts(alarm_c, alarm_h, suspend_c):
    """-> (alarm_c, alarm_h, suspend_c, status); the inputs come back unchanged unless 'patched'."""
    before = (alarm_c, alarm_h, suspend_c)
    marked = [MARK in t for t in before]
    if all(marked):
        return (*before, "already_patched")
    if any(marked):
        return (*before, "partially_patched")
    try:
        h = _swap(alarm_h, H_ANCHOR, H_NEW, "alarmtimer.h")
        c = _swap(alarm_c, C_INCLUDE, C_INCLUDE_NEW, "alarmtimer.c:include")
        c = _swap(c, C_ANCHOR, C_HELPERS + C_ANCHOR, "alarmtimer.c:alarmtimer_suspend")
        holds = [x for x in C_HOLDS if c.count(x) == 1]
        if len(holds) != 1:
            raise ValueError("anchor_missing:alarmtimer.c:pm_wakeup_event")
        c = c.replace(holds[0], C_HOLD_NEW, 1)
        s = _swap(suspend_c, S_INCLUDE, S_INCLUDE_NEW, "suspend.c:include")
        s = _swap(s, S_ANCHOR, S_NEW, "suspend.c:enter_state")
    except ValueError as e:
        return (*before, str(e))
    return c, h, s, "patched"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True, help="kernel/common")
    ap.add_argument("--output", default="")
    a = ap.parse_args()
    paths = [pathlib.Path(a.tree) / p for p in (ALARM_C, ALARM_H, SUSPEND_C)]
    if all(p.is_file() for p in paths):
        texts = [p.read_text() for p in paths]
        *new, status = patch_texts(*texts)
        if status == "patched":
            for p, t in zip(paths, new):
                p.write_text(t)
    else:
        status = "file_missing"
    result = {"schema": 1, "patch": "alarm_early_abort", "status": status,
              "applied": status in ("patched", "already_patched")}
    print(json.dumps(result))
    if a.output:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2) + "\n")
    return 0 if result["applied"] else 3


if __name__ == "__main__":
    sys.exit(main())
