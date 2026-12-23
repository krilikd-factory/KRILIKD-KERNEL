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

No #include is added anywhere, on purpose. A modversions CRC covers every type visible where a
symbol is exported: the first version of this patch included linux/suspend.h in alarmtimer.c, that
completed a type behind struct rtc_device, the CRC of alarmtimer_get_rtcdev changed, and the phone
stopped at the boot logo (build 101; the symbol was in no list the CRC guard compared). So the calls
that need other headers are made in suspend.c, which already has them, and the one new function is
declared by hand in both files.

Applied only where the reviewed anchors match exactly; otherwise both files are left untouched and
the result says why. Idempotent.
"""
import argparse
import json
import pathlib
import sys

MARK = "krilikd_alarm_imminent"
ALARM_C = "kernel/time/alarmtimer.c"
SUSPEND_C = "kernel/power/suspend.c"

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
 *
 * Return: the alarmtimer device, with a wakeup event held until the alarm is due, or NULL.
 * Declared here and in kernel/power/suspend.c instead of a header: an #include added to a file with
 * EXPORT_SYMBOL can change the CRCs of its symbols.
 */
struct device *krilikd_alarm_imminent(void);
struct device *krilikd_alarm_imminent(void)
{
	struct device *dev = READ_ONCE(krilikd_alarm_dev);
	ktime_t min = KTIME_MAX;
	unsigned long flags;
	int i;

	if (!dev)
		return NULL;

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
		return NULL;

	krilikd_alarm_hold(dev, min);
	return dev;
}

'''
# Upstream, and after WildKernels' minimise_wakeup_time.
C_HOLDS = ("\t\tpm_wakeup_event(dev, 2 * MSEC_PER_SEC);\n\t\treturn -EBUSY;\n",
           "\t\tpm_wakeup_event(dev, ktime_to_ms(min) + 1);\n\t\treturn -EBUSY;\n")
C_HOLD_NEW = ("\t\tif (!krilikd_alarm_dev)\n\t\t\tWRITE_ONCE(krilikd_alarm_dev, get_device(dev));\n"
              "\t\tkrilikd_alarm_hold(dev, min);\n\t\treturn -EBUSY;\n")

S_HEAD = "static int enter_state(suspend_state_t state)\n{\n\tint error;\n"
S_DOC = "/**\n * enter_state - Do common work needed to enter system sleep state.\n"
S_DECL = """/* KRILIKD: kernel/time/alarmtimer.c; the stub is for a kernel without an RTC. */
#ifdef CONFIG_RTC_CLASS
struct device *krilikd_alarm_imminent(void);
#else
static inline struct device *krilikd_alarm_imminent(void) { return NULL; }
#endif

"""
S_ANCHOR = "\t\ts2idle_begin();\n\n\tif (sync_on_suspend_enabled) {\n"
S_NEW = ("\t\ts2idle_begin();\n\n"
         "\t/* KRILIKD: alarmtimer_suspend() would refuse this after the sync and the freeze. */\n"
         "\talarm_dev = krilikd_alarm_imminent();\n"
         "\tif (alarm_dev) {\n"
         "\t\terror = -EBUSY;\n"
         "\t\tdpm_save_failed_dev(dev_name(alarm_dev));\n"
         "\t\tclear_wakeup_reasons();\n"
         "\t\tlog_suspend_abort_reason(\"Device %s failed to suspend: error %d\",\n"
         "\t\t\t\t\t dev_name(alarm_dev), error);\n"
         "\t\tgoto Unlock;\n\t}\n\n"
         "\tif (sync_on_suspend_enabled) {\n")


def _swap(text, old, new, name):
    if text.count(old) != 1:
        raise ValueError(f"anchor_missing:{name}")
    return text.replace(old, new, 1)


def patch_texts(alarm_c, suspend_c):
    """-> (alarm_c, suspend_c, status); the inputs come back unchanged unless 'patched'."""
    before = (alarm_c, suspend_c)
    marked = [MARK in t for t in before]
    if all(marked):
        return (*before, "already_patched")
    if any(marked):
        return (*before, "partially_patched")
    try:
        c = _swap(alarm_c, C_ANCHOR, C_HELPERS + C_ANCHOR, "alarmtimer.c:alarmtimer_suspend")
        holds = [x for x in C_HOLDS if c.count(x) == 1]
        if len(holds) != 1:
            raise ValueError("anchor_missing:alarmtimer.c:pm_wakeup_event")
        c = c.replace(holds[0], C_HOLD_NEW, 1)
        if "#include <linux/wakeup_reason.h>\n" not in suspend_c:
            raise ValueError("anchor_missing:suspend.c:wakeup_reason.h")
        s = _swap(suspend_c, S_DOC, S_DECL + S_DOC, "suspend.c:enter_state_doc")
        s = _swap(s, S_HEAD, S_HEAD.replace("\tint error;\n", "\tstruct device *alarm_dev;\n\tint error;\n"),
                  "suspend.c:enter_state")
        s = _swap(s, S_ANCHOR, S_NEW, "suspend.c:sync_on_suspend")
    except ValueError as e:
        return (*before, str(e))
    return c, s, "patched"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True, help="kernel/common")
    ap.add_argument("--output", default="")
    a = ap.parse_args()
    paths = [pathlib.Path(a.tree) / p for p in (ALARM_C, SUSPEND_C)]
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
