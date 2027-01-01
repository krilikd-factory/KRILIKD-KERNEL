// SPDX-License-Identifier: GPL-2.0-only
/*
 * krilikd_caps.c - read-only capability and sleep-energy files of a KRILIKD
 * kernel
 *
 * /sys/kernel/krilikd/caps (0444) tells user space (ASB, KriZygisk) which
 * KRILIKD components this image was built with, so a module can switch a
 * joint feature on by detection instead of guessing from version strings:
 *
 *   contract=1
 *   tokens=BORE ADIOS AWL RK EXECGATE SUSFS NOMOUNT ENERGY FAIR ARB
 *   stack_id=k-0123456789ab
 *   arb=on
 *   arb_blocked=0
 *
 * tokens lists only the components present in the final .config, in this
 * fixed order, separated by one space (an empty value when none is). stack_id
 * is the build's component-stack id from build-identity.json, or "unknown".
 *
 * Compatibility: a new line or a new token is added without changing
 * contract; removing one or changing its meaning raises contract, and readers
 * accept the current and the previous contract. Unknown lines and tokens are
 * ignored by readers.
 *
 * /sys/kernel/krilikd/energy (0444, token ENERGY) splits battery drain into
 * sleep and awake segments for ASB. A PM notifier (process context) reads
 * boottime and the battery charge counter (uAh) at PM_SUSPEND_PREPARE and
 * PM_POST_SUSPEND: PREPARE -> POST is one sleep segment, POST -> next PREPARE
 * (the first one from this initcall) one awake segment. A segment whose
 * charge counter rose (charging) adds its time but not its charge and counts
 * in skipped_charging; a segment without both readings adds its time only
 * and counts in no_reading. Readers take the difference of two snapshots;
 * the format is described in docs/krilikd-caps.md. The power supply is only
 * ever read in process context (notifier, sysfs show), never under ke_lock.
 *
 * Built-in, static only: no EXPORT_SYMBOL, no module parameters, no writable
 * attribute, so the GKI KMI and its symbol CRCs are untouched.
 */

#define pr_fmt(fmt) "krilikd_caps: " fmt

#include <linux/atomic.h>
#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/ktime.h>
#include <linux/math64.h>
#include <linux/mutex.h>
#include <linux/notifier.h>
#include <linux/power_supply.h>
#include <linux/suspend.h>
#include <linux/sysfs.h>
#include <linux/timekeeping.h>

#define KRILIKD_CAPS_CONTRACT 1
#define KRILIKD_ENERGY_CONTRACT 1

#ifndef KRILIKD_STACK_ID
#define KRILIKD_STACK_ID "unknown"
#endif

#if IS_ENABLED(CONFIG_KRILIKD_ARB)
/* drivers/misc/krilikd_arb.c */
extern int krilikd_arb_on;
extern atomic_t krilikd_arb_blocked;
#endif

struct kc_token {
	const char *name;
	bool on;
};

static const struct kc_token kc_tokens[] = {
	{ "BORE", IS_ENABLED(CONFIG_SCHED_BORE) },
	{ "ADIOS", IS_ENABLED(CONFIG_MQ_IOSCHED_ADIOS) },
	{ "AWL", IS_ENABLED(CONFIG_ASB_WAKEUP_BLOCKER) },
	{ "RK", IS_ENABLED(CONFIG_REKERNEL) },
	{ "EXECGATE", IS_ENABLED(CONFIG_KRILIKD_EXEC_GATE) },
	{ "SUSFS", IS_ENABLED(CONFIG_KSU_SUSFS) },
	{ "NOMOUNT", IS_ENABLED(CONFIG_NOMOUNT) },
	{ "ENERGY", IS_ENABLED(CONFIG_PM_SLEEP) },
	/* No Kconfig entry: krilikd_caps_apply.py defines it when the tree carries FAIR. */
	{ "FAIR", IS_ENABLED(CONFIG_KRILIKD_FAIR) },
	/* Same for the anti-rollback fuse guard. */
	{ "ARB", IS_ENABLED(CONFIG_KRILIKD_ARB) },
};

static ssize_t caps_show(struct kobject *kobj, struct kobj_attribute *attr,
			 char *buf)
{
	ssize_t len;
	bool first = true;
	size_t i;

	len = sysfs_emit(buf, "contract=%d\ntokens=", KRILIKD_CAPS_CONTRACT);
	for (i = 0; i < ARRAY_SIZE(kc_tokens); i++) {
		if (!kc_tokens[i].on)
			continue;
		len += sysfs_emit_at(buf, len, "%s%s", first ? "" : " ",
				     kc_tokens[i].name);
		first = false;
	}
	len += sysfs_emit_at(buf, len, "\nstack_id=%s\n", KRILIKD_STACK_ID);
#if IS_ENABLED(CONFIG_KRILIKD_ARB)
	len += sysfs_emit_at(buf, len, "arb=%s\narb_blocked=%d\n",
			     krilikd_arb_on ? "on" : "off",
			     atomic_read(&krilikd_arb_blocked));
#endif
	return len;
}

static struct kobj_attribute kc_caps_attr = __ATTR_RO(caps);

/* Completed segments of one kind (sleep or awake). */
struct ke_seg {
	u64 count;	/* completed segments */
	u64 ns;		/* their total length */
	u64 uah;	/* discharge of the segments counted in valid */
	u64 valid;	/* segments with both readings and no charge gain */
	u64 valid_ns;	/* length of those segments */
};

struct ke_state {
	struct ke_seg sleep;
	struct ke_seg awake;
	u64 skipped_charging;
	u64 no_reading;
	bool asleep;		/* between PM_SUSPEND_PREPARE and PM_POST_SUSPEND */
	s64 open_ns;		/* boottime at the start of the open segment */
	int open_uah;		/* charge counter there, valid if open_ok */
	bool open_ok;
};

static struct ke_state ke;
static DEFINE_MUTEX(ke_lock);

/* Process context only: the battery driver may sleep (fuel gauge, IPC). */
static int ke_read_uah(int *uah)
{
#if IS_BUILTIN(CONFIG_POWER_SUPPLY)
	union power_supply_propval val = { 0 };
	struct power_supply *psy;
	int ret;

	psy = power_supply_get_by_name("battery");
	if (!psy)
		return -ENODEV;
	ret = power_supply_get_property(psy, POWER_SUPPLY_PROP_CHARGE_COUNTER,
					&val);
	power_supply_put(psy);
	if (ret)
		return ret;
	if (val.intval < 0)
		return -ERANGE;
	*uah = val.intval;
	return 0;
#else
	return -ENODEV;
#endif
}

/* Caller holds ke_lock. Closes the open segment at now_ns into seg. */
static void ke_close(struct ke_seg *seg, s64 now_ns, bool ok, int uah)
{
	u64 len = now_ns > ke.open_ns ? (u64)(now_ns - ke.open_ns) : 0;

	seg->count++;
	seg->ns += len;
	if (!ke.open_ok || !ok) {
		ke.no_reading++;
		return;
	}
	if (uah > ke.open_uah) {
		ke.skipped_charging++;
		return;
	}
	seg->uah += (u64)(ke.open_uah - uah);
	seg->valid++;
	seg->valid_ns += len;
}

static int ke_pm_notify(struct notifier_block *nb, unsigned long event,
			void *unused)
{
	bool ok;
	int uah = -1;
	s64 now;

	if (event != PM_SUSPEND_PREPARE && event != PM_POST_SUSPEND)
		return NOTIFY_DONE;
	ok = !ke_read_uah(&uah);
	now = ktime_to_ns(ktime_get_boottime());

	mutex_lock(&ke_lock);
	if (event == PM_SUSPEND_PREPARE && !ke.asleep) {
		ke_close(&ke.awake, now, ok, uah);
		ke.asleep = true;
	} else if (event == PM_POST_SUSPEND && ke.asleep) {
		ke_close(&ke.sleep, now, ok, uah);
		ke.asleep = false;
	} else {
		/* Out of order: keep the open segment as it is. */
		mutex_unlock(&ke_lock);
		return NOTIFY_DONE;
	}
	ke.open_ns = now;
	ke.open_uah = ok ? uah : -1;
	ke.open_ok = ok;
	mutex_unlock(&ke_lock);
	return NOTIFY_DONE;
}

static struct notifier_block ke_pm_nb = {
	.notifier_call = ke_pm_notify,
};

static unsigned long long ke_ms(u64 ns)
{
	return div_u64(ns, NSEC_PER_MSEC);
}

static ssize_t energy_show(struct kobject *kobj, struct kobj_attribute *attr,
			   char *buf)
{
	struct ke_state s;
	u64 awake_ns;
	int now_uah = -1;
	bool now_ok;
	s64 now;
	ssize_t len;

	now_ok = !ke_read_uah(&now_uah);
	now = ktime_to_ns(ktime_get_boottime());
	mutex_lock(&ke_lock);
	s = ke;
	mutex_unlock(&ke_lock);

	awake_ns = s.awake.ns;
	if (!s.asleep && now > s.open_ns)
		awake_ns += (u64)(now - s.open_ns);

	len = sysfs_emit(buf, "contract=%d\nsource=%s\nsuspends=%llu\n",
			 KRILIKD_ENERGY_CONTRACT, now_ok ? "battery" : "none",
			 (unsigned long long)s.sleep.count);
	len += sysfs_emit_at(buf, len, "sleep_ms=%llu\nawake_ms=%llu\n",
			     ke_ms(s.sleep.ns), ke_ms(awake_ns));
	len += sysfs_emit_at(buf, len, "sleep_uah=%llu\nawake_uah=%llu\n",
			     (unsigned long long)s.sleep.uah,
			     (unsigned long long)s.awake.uah);
	len += sysfs_emit_at(buf, len, "sleep_valid=%llu\nawake_valid=%llu\n",
			     (unsigned long long)s.sleep.valid,
			     (unsigned long long)s.awake.valid);
	len += sysfs_emit_at(buf, len,
			     "skipped_charging=%llu\nno_reading=%llu\n",
			     (unsigned long long)s.skipped_charging,
			     (unsigned long long)s.no_reading);
	len += sysfs_emit_at(buf, len, "now_uah=%d\nboot_ms=%llu\n",
			     now_ok ? now_uah : -1, ke_ms(now > 0 ? now : 0));
	len += sysfs_emit_at(buf, len,
			     "sleep_valid_ms=%llu\nawake_valid_ms=%llu\n",
			     ke_ms(s.sleep.valid_ns), ke_ms(s.awake.valid_ns));
	len += sysfs_emit_at(buf, len,
			     "awake_since_ms=%lld\nawake_since_uah=%d\n",
			     s.asleep ? -1LL : (long long)ke_ms(s.open_ns),
			     s.asleep || !s.open_ok ? -1 : s.open_uah);
	return len;
}

static struct kobj_attribute kc_energy_attr = __ATTR_RO(energy);

static void __init ke_init(struct kobject *dir)
{
	int uah = -1;
	int ret;

	if (!IS_ENABLED(CONFIG_PM_SLEEP))
		return;
	ke.open_ok = !ke_read_uah(&uah);
	ke.open_uah = ke.open_ok ? uah : -1;
	ke.open_ns = ktime_to_ns(ktime_get_boottime());
	ret = register_pm_notifier(&ke_pm_nb);
	if (ret) {
		pr_warn("cannot register the PM notifier (%d)\n", ret);
		return;
	}
	ret = sysfs_create_file(dir, &kc_energy_attr.attr);
	if (ret) {
		pr_warn("cannot create energy (%d)\n", ret);
		unregister_pm_notifier(&ke_pm_nb);
	}
}

static int __init kc_init(void)
{
	struct kobject *dir;
	int ret;

	dir = kobject_create_and_add("krilikd", kernel_kobj);
	if (!dir) {
		pr_warn("cannot create /sys/kernel/krilikd\n");
		return 0;
	}
	ret = sysfs_create_file(dir, &kc_caps_attr.attr);
	if (ret) {
		pr_warn("cannot create caps (%d)\n", ret);
		kobject_put(dir);
		return 0;
	}
	ke_init(dir);
	return 0;
}
late_initcall(kc_init);
