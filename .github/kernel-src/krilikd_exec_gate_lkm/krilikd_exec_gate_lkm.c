// SPDX-License-Identifier: GPL-2.0-only
/*
 * krilikd_exec_gate_lkm.c - the KRILIKD exec gate as a loadable module for
 * stock GKI kernels (android13-5.15, android14-6.1, android15-6.6,
 * android16-6.12).  See docs/EXEC_GATE_LKM.md in the KRILIKD build project.
 *
 * The gate itself is not copied: ../krilikd_exec_gate/krilikd_exec_gate.c,
 * the source the KRILIKD kernel builds in, is compiled here unchanged, so
 * /dev/krilikd_exec_gate, its commands, its "version" handshake, its hold
 * limit and its safe mode are the same bytes of C.  Only what a module cannot
 * reach on a stock GKI kernel is supplied here:
 *
 *   - sched_process_exec: its __tracepoint symbol is not exported, so the
 *     tracepoint is found by name with for_each_kernel_tracepoint() and the
 *     probe attached with tracepoint_probe_register() (both in the KMI of all
 *     four generations);
 *   - task_work_add(): exported (and in the KMI) only from android16-6.12 on.
 *     Before that its address is looked up once at load through a kprobe
 *     (register_kprobe() is in the KMI) and it is called through a pointer
 *     with the same prototype, which is identical in 5.15, 6.1 and 6.6.
 *
 * It refuses to load (-EEXIST) when the kernel has the gate built in: the
 * built-in probe is already attached to sched_process_exec.  It has no exit
 * function: once loaded it stays until the next boot (a pending task_work
 * points into this module), exactly like the built-in driver.  Load failure
 * of any kind leaves the system as it was; the KriZygisk monitor then finds
 * no /dev/krilikd_exec_gate and traces init as on any other kernel.
 */

#define pr_fmt(fmt) "krilikd_exec_gate: " fmt

/*
 * Every header the gate source includes, first, so that the renames below
 * reach only the gate's own calls and never a declaration in a header.
 */
#include <linux/atomic.h>
#include <linux/binfmts.h>
#include <linux/capability.h>
#include <linux/completion.h>
#include <linux/errno.h>
#include <linux/fs.h>
#include <linux/init.h>
#include <linux/jiffies.h>
#include <linux/kallsyms.h>
#include <linux/kernel.h>
#include <linux/kprobes.h>
#include <linux/kstrtox.h>
#include <linux/list.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/poll.h>
#include <linux/preempt.h>
#include <linux/printk.h>
#include <linux/rcupdate.h>
#include <linux/refcount.h>
#include <linux/sched.h>
#include <linux/slab.h>
#include <linux/spinlock.h>
#include <linux/string.h>
#include <linux/task_work.h>
#include <linux/tracepoint.h>
#include <linux/types.h>
#include <linux/uaccess.h>
#include <linux/version.h>
#include <linux/wait.h>
#include <trace/events/sched.h>

#define KXGM_TRACEPOINT		"sched_process_exec"
#define KXGM_BUILTIN_PROBE	"kxg_probe"

typedef void (*kxgm_probe_t)(void *data, struct task_struct *p, pid_t old_pid,
			     struct linux_binprm *bprm);

static int kxgm_task_work_add(struct task_struct *task,
			      struct callback_head *work,
			      enum task_work_notify_mode notify);
static int kxgm_register_exec(kxgm_probe_t probe, void *data);
static int __init kxgm_prepare(void);

#define task_work_add(task, work, notify) kxgm_task_work_add(task, work, notify)
#define register_trace_sched_process_exec(probe, data) kxgm_register_exec(probe, data)
#undef late_initcall
#define late_initcall(fn)					\
	static int __init kxgm_init(void)			\
	{							\
		int ret = kxgm_prepare();			\
								\
		return ret ? ret : fn();			\
	}							\
	module_init(kxgm_init)

#include "../krilikd_exec_gate/krilikd_exec_gate.c"

#undef task_work_add
#undef register_trace_sched_process_exec

static struct tracepoint *kxgm_tp;

/*
 * The name sprint_symbol_no_offset() prints for the built-in gate's probe:
 * a vmlinux symbol has no " [module]" suffix; LTO or CFI may append ".<x>".
 */
static bool kxgm_is_builtin_probe(const char *name)
{
	size_t n = sizeof(KXGM_BUILTIN_PROBE) - 1;

	return !strncmp(name, KXGM_BUILTIN_PROBE, n) &&
	       (name[n] == '\0' || name[n] == '.') && !strchr(name, ' ');
}

static void __init kxgm_find_tp(struct tracepoint *tp, void *priv)
{
	if (!strcmp(tp->name, KXGM_TRACEPOINT))
		*(struct tracepoint **)priv = tp;
}

/* Probes run with preemption off; reading the array the same way is safe. */
static bool __init kxgm_builtin_gate(struct tracepoint *tp)
{
	char name[KSYM_SYMBOL_LEN];
	struct tracepoint_func *f;
	bool found = false;

	preempt_disable();
	for (f = rcu_dereference_sched(tp->funcs); f && f->func; f++) {
		sprint_symbol_no_offset(name, (unsigned long)f->func);
		if (kxgm_is_builtin_probe(name)) {
			found = true;
			break;
		}
	}
	preempt_enable();
	return found;
}

static int kxgm_register_exec(kxgm_probe_t probe, void *data)
{
	if (!kxgm_tp)
		return -ENOENT;
	return tracepoint_probe_register(kxgm_tp, (void *)probe, data);
}

#if LINUX_VERSION_CODE >= KERNEL_VERSION(6, 12, 0)

/* android16-6.12: task_work_add is exported and in the KMI. */
static int __init kxgm_resolve(void)
{
	return 0;
}

static int kxgm_task_work_add(struct task_struct *task,
			      struct callback_head *work,
			      enum task_work_notify_mode notify)
{
	return task_work_add(task, work, notify);
}

#else

typedef int (*kxgm_twa_t)(struct task_struct *task, struct callback_head *work,
			  enum task_work_notify_mode notify);
static kxgm_twa_t kxgm_twa __ro_after_init;

/*
 * The kprobe only reports the address; it is removed again before anything
 * runs through it.  Nothing is patched for longer than this function.
 */
static int __init kxgm_resolve(void)
{
	struct kprobe kp = { .symbol_name = "task_work_add" };
	int ret;

	ret = register_kprobe(&kp);
	if (ret < 0)
		return ret;
	kxgm_twa = (kxgm_twa_t)kp.addr;
	unregister_kprobe(&kp);
	return kxgm_twa ? 0 : -ENOENT;
}

/*
 * A plain indirect call to a kernel function that is not address-taken in
 * vmlinux: CFI (5.15 jump tables, kCFI from 6.1) has no entry or hash to
 * check it against, so only this one call is exempt.  Same prototype in
 * 5.15, 6.1 and 6.6 (checked against each android1x branch).
 */
static int __nocfi kxgm_task_work_add(struct task_struct *task,
				      struct callback_head *work,
				      enum task_work_notify_mode notify)
{
	return kxgm_twa(task, work, notify);
}

#endif

/* Everything that can refuse runs before the gate registers its device. */
static int __init kxgm_prepare(void)
{
	int ret;

	for_each_kernel_tracepoint(kxgm_find_tp, &kxgm_tp);
	if (!kxgm_tp) {
		pr_err("module: no %s tracepoint; not loaded\n", KXGM_TRACEPOINT);
		return -ENOENT;
	}
	if (kxgm_builtin_gate(kxgm_tp)) {
		pr_err("module: this kernel has the gate built in; not loaded\n");
		return -EEXIST;
	}
	ret = kxgm_resolve();
	if (ret) {
		pr_err("module: task_work_add not found (%d); not loaded\n", ret);
		return ret;
	}
	return 0;
}

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("KRILIKD exec gate for the KriZygisk monitor (loadable, stock GKI)");
