// SPDX-License-Identifier: GPL-2.0-only
/*
 * krilikd_caps.c - read-only capability file of a KRILIKD kernel
 *
 * /sys/kernel/krilikd/caps (0444) tells user space (ASB, KriZygisk) which
 * KRILIKD components this image was built with, so a module can switch a
 * joint feature on by detection instead of guessing from version strings:
 *
 *   contract=1
 *   tokens=BORE ADIOS AWL RK EXECGATE SUSFS NOMOUNT
 *   stack_id=k-0123456789ab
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
 * Built-in, static only: no EXPORT_SYMBOL, no module parameters, no writable
 * attribute, so the GKI KMI and its symbol CRCs are untouched.
 */

#define pr_fmt(fmt) "krilikd_caps: " fmt

#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/sysfs.h>

#define KRILIKD_CAPS_CONTRACT 1

#ifndef KRILIKD_STACK_ID
#define KRILIKD_STACK_ID "unknown"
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
	return len;
}

static struct kobj_attribute kc_caps_attr = __ATTR_RO(caps);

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
	}
	return 0;
}
late_initcall(kc_init);
