#!/usr/bin/env python3
"""KRILIKD exec gate: apply-script behaviour, opt-in wiring and C safety properties."""
from __future__ import annotations

import contextlib
import errno
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".github/scripts"
APPLY = SCRIPTS / "krilikd_exec_gate_apply.py"
SOURCE = ROOT / ".github/kernel-src/krilikd_exec_gate/krilikd_exec_gate.c"
ACTION = ROOT / ".github/actions/krilikd-exec-gate/action.yml"
MAKEFILE_LINE = "obj-$(CONFIG_KRILIKD_EXEC_GATE)\t+= krilikd_exec_gate.o"
FAMILY_VERSION = {"android14-6.1": (6, 1, 157), "android15-6.6": (6, 6, 118),
                  "android16-6.12": (6, 12, 69)}


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def workflow_inputs(name):
    document = yaml.safe_load((ROOT / ".github/workflows" / name).read_text(encoding="utf-8"))
    return document.get("on", document.get(True))["workflow_dispatch"]["inputs"]


def fake_tree(root: Path, version=(6, 12, 69)) -> Path:
    """Smallest tree that carries every anchor the apply script checks."""
    files = {
        "Makefile": "VERSION = %d\nPATCHLEVEL = %d\nSUBLEVEL = %d\nEXTRAVERSION =\n" % version,
        "drivers/Makefile": "obj-y\t\t\t\t+= base/ block/ misc/ mfd/ nfc/\n",
        "drivers/misc/Kconfig": ('# SPDX-License-Identifier: GPL-2.0-only\n'
                                 'menu "Misc devices"\n\nconfig DUMMY_MISC\n\ttristate "dummy"\n\n'
                                 'source "drivers/misc/keba/Kconfig"\nendmenu\n'),
        "drivers/misc/Makefile": "obj-$(CONFIG_DUMMY_MISC)\t+= dummy.o\nobj-y\t\t\t\t+= keba/\n",
        "include/trace/events/sched.h": ("TRACE_EVENT(sched_process_exec,\n\n"
                                         "\tTP_PROTO(struct task_struct *p, pid_t old_pid,\n"
                                         "\t\t struct linux_binprm *bprm),\n"),
        "include/linux/task_work.h": ("enum task_work_notify_mode {\n\tTWA_NONE,\n\tTWA_RESUME,\n};\n"
                                      "int task_work_add(struct task_struct *task, struct callback_head *twork,\n"
                                      "\t\t\tenum task_work_notify_mode mode);\n"),
        "include/linux/miscdevice.h": "extern int misc_register(struct miscdevice *misc);\n",
        "include/linux/binfmts.h": "struct linux_binprm {\n\tconst char *filename;\n};\n",
    }
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def snapshot(tree: Path) -> dict[str, bytes]:
    return {str(p.relative_to(tree)): p.read_bytes() for p in sorted(tree.rglob("*")) if p.is_file()}


class ApplyScriptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.output = self.base / "provenance.json"

    def run_apply(self, tree: Path, family="android16-6.12", source=SOURCE):
        return subprocess.run([sys.executable, "-I", str(APPLY), "--tree", str(tree), "--family", family,
                               "--source", str(source), "--output", str(self.output)],
                              text=True, capture_output=True)

    def test_integrates_every_family_and_is_idempotent(self):
        for family, version in FAMILY_VERSION.items():
            with self.subTest(family=family):
                tree = fake_tree(self.base / family, version)
                first = self.run_apply(tree, family)
                self.assertEqual(first.returncode, 0, first.stderr)
                report = json.loads(self.output.read_text())
                self.assertEqual(report["status"], "applied")
                self.assertEqual(report["kernel"], "%d.%d.%d" % version)
                self.assertEqual(report["exports_added"], 0)
                self.assertEqual((tree / "drivers/misc/krilikd_exec_gate.c").read_bytes(), SOURCE.read_bytes())
                kconfig = (tree / "drivers/misc/Kconfig").read_text()
                self.assertEqual(kconfig.count("config KRILIKD_EXEC_GATE\n"), 1)
                self.assertTrue(kconfig.endswith("\nendmenu\n"))
                self.assertLess(kconfig.index('source "drivers/misc/keba/Kconfig"'),
                                kconfig.index("config KRILIKD_EXEC_GATE"))
                block = kconfig.split("config KRILIKD_EXEC_GATE\n", 1)[1].split("endmenu", 1)[0]
                self.assertIn("\tbool ", block)
                self.assertIn("\tdefault n\n", block)
                self.assertIn("\tdepends on TRACEPOINTS\n", block)
                makefile = (tree / "drivers/misc/Makefile").read_text().splitlines()
                self.assertEqual(makefile.count(MAKEFILE_LINE), 1)
                self.assertEqual(makefile[-1], MAKEFILE_LINE)

                before = snapshot(tree)
                second = self.run_apply(tree, family)
                self.assertEqual(second.returncode, 0, second.stderr)
                self.assertEqual(json.loads(self.output.read_text())["status"], "already_applied")
                self.assertEqual(snapshot(tree), before)

    def assert_refused(self, tree: Path, family="android16-6.12", source=SOURCE, message=""):
        before = snapshot(tree)
        result = self.run_apply(tree, family, source)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("preflight error", result.stderr)
        if message:
            self.assertIn(message, result.stderr)
        self.assertEqual(snapshot(tree), before, "a refused preflight must not change the tree")
        report = json.loads(self.output.read_text())
        self.assertIn(report["status"], ("preflight_failed", "verify_failed"))
        self.assertTrue(report["error"])

    def test_refuses_unreviewed_family_and_version_mismatch(self):
        self.assert_refused(fake_tree(self.base / "a", (5, 10, 240)), "android12-5.10", message="reviewed only")
        self.assert_refused(fake_tree(self.base / "b", (6, 6, 118)), "android16-6.12", message="not android16-6.12")
        self.assert_refused(fake_tree(self.base / "c", (6, 18, 1)), "android17-6.18", message="reviewed only")

    def test_refuses_unexpected_layout(self):
        tree = fake_tree(self.base / "kconfig")
        (tree / "drivers/misc/Kconfig").write_text('menu "Misc devices"\nendmenu\nsource "x/Kconfig"\n')
        self.assert_refused(tree, message="endmenu")

        tree = fake_tree(self.base / "nomisc")
        (tree / "drivers/Makefile").write_text("obj-$(CONFIG_MISC_FOO) += misc/\n")
        self.assert_refused(tree, message="drivers/misc/")

        tree = fake_tree(self.base / "api")
        (tree / "include/linux/task_work.h").write_text("int task_work_add(struct task_struct *task, struct callback_head *twork,\n")
        self.assert_refused(tree, message="TWA_RESUME")

        tree = fake_tree(self.base / "tracepoint")
        (tree / "include/trace/events/sched.h").write_text("TRACE_EVENT(sched_process_exec,\n\tTP_PROTO(struct task_struct *p),\n")
        self.assert_refused(tree, message="API anchor")

    def test_refuses_partial_or_different_integration(self):
        tree = fake_tree(self.base / "partial")
        with (tree / "drivers/misc/Makefile").open("a") as handle:
            handle.write(MAKEFILE_LINE + "\n")
        self.assert_refused(tree, message="partial")

        tree = fake_tree(self.base / "foreign")
        (tree / "drivers/misc/krilikd_exec_gate.c").write_text("/* something else */\n")
        self.assert_refused(tree, message="different content")

        tree = fake_tree(self.base / "kconfig-variant")
        kconfig = tree / "drivers/misc/Kconfig"
        kconfig.write_text(kconfig.read_text().replace("endmenu\n", "config KRILIKD_EXEC_GATE\n\tbool \"x\"\n\nendmenu\n"))
        self.assert_refused(tree, message="different or duplicate")

        tree = fake_tree(self.base / "makefile-variant")
        with (tree / "drivers/misc/Makefile").open("a") as handle:
            handle.write("obj-y += krilikd_exec_gate.o\n")
        self.assert_refused(tree, message="different or duplicate")

    def test_refuses_a_source_that_exports_symbols(self):
        tree = fake_tree(self.base / "exports")
        source = self.base / "krilikd_exec_gate.c"
        source.write_text(SOURCE.read_text() + "\nEXPORT_SYMBOL_GPL(kxg_init);\n")
        self.assert_refused(tree, source=source, message="must not export")


class SourceSafetyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SOURCE.read_text(encoding="utf-8")
        # Strip comments so a property is asserted on code, not on prose.
        cls.code = re.sub(r"/\*.*?\*/|//[^\n]*", "", cls.text, flags=re.S)

    def function(self, name):
        match = re.search(r"\n(?:static )?[^\n]*\b%s\([^)]*\)\n\{\n(.*?)\n\}\n" % re.escape(name), self.code, flags=re.S)
        self.assertIsNotNone(match, name)
        return match.group(1)

    def test_constants(self):
        for define in ("#define KXG_TIMEOUT_MS\t\t3000", "#define KXG_SAFEMODE_WINDOW_MS\t60000",
                       "#define KXG_SAFEMODE_MAX_GATED\t5", "#define KXG_MAX_WATCH\t\t8",
                       "#define KXG_PATH_MAX\t\t128", '#define pr_fmt(fmt) "krilikd_exec_gate: " fmt'):
            self.assertIn(define, self.code)
        self.assertIn('#define KXG_NAME\t\t"krilikd_exec_gate"', self.code)

    def test_single_root_opener_and_release_on_close(self):
        opener = self.function("kxg_open")
        self.assertIn("if (!capable(CAP_SYS_ADMIN))\n\t\treturn -EPERM;", opener)
        self.assertIn("if (atomic_cmpxchg(&kxg_opened, 0, 1) != 0)\n\t\treturn -EBUSY;", opener)
        self.assertLess(opener.index("capable(CAP_SYS_ADMIN)"), opener.index("atomic_cmpxchg"))
        close = self.function("kxg_release")
        for statement in ("kxg_armed = false;", "kxg_nwatch = 0;", "kxg_ev_count = 0;",
                          "kxg_safemode_notify = false;", "kxg_release_all_locked();",
                          "atomic_set_release(&kxg_opened, 0);"):
            self.assertIn(statement, close)
        self.assertIn(".release\t= kxg_release,", self.code)
        self.assertIn(".mode\t= 0600,", self.code)
        release_all = self.function("kxg_release_all_locked")
        self.assertIn("complete_all(&rec->done);", release_all)

    def test_exec_probe_is_atomic_safe_and_bounded(self):
        probe = self.function("kxg_probe")
        self.assertIn("GFP_ATOMIC", probe)
        self.assertIn("task_work_add(p, &rec->work, TWA_RESUME)", probe)
        self.assertIn("if (!READ_ONCE(kxg_armed)", probe)
        for sleeping in ("mutex_lock", "GFP_KERNEL", "wait_for_completion", "msleep", "copy_to_user"):
            self.assertNotIn(sleeping, probe)
        # Safe-mode accounting lives in kxg_charge_locked() and is tested on the host below.
        self.assertIn("counted = kxg_charge_at_exec(ppid == 1);", probe)
        self.assertIn("} else if (counted && kxg_charge_locked(jiffies)) {\n\t\tkxg_trip_locked();", probe)
        self.assertIn("rec->charged = counted;", probe)
        self.assertIn("kxg_tripped();", probe)
        trip = self.function("kxg_trip_locked")
        for statement in ("kxg_safemode = true;", "kxg_armed = false;", "kxg_safemode_notify = true;",
                          "kxg_release_all_locked();"):
            self.assertIn(statement, trip)
        self.assertIn("pr_warn(", self.function("kxg_tripped"))
        charge = self.function("kxg_charge_locked")
        self.assertIn("kxg_window_count == KXG_SAFEMODE_MAX_GATED", charge)
        self.assertIn("msecs_to_jiffies(KXG_SAFEMODE_WINDOW_MS)", charge)
        # The parent is read under RCU and logged for every gated exec.
        self.assertIn("rcu_read_lock();\n\tparent = rcu_dereference(p->real_parent);", probe)
        self.assertIn("ppid = task_tgid_nr(parent);", probe)
        self.assertIn("rcu_read_unlock();", probe)
        self.assertIn('pr_info_ratelimited("gated pid %d (%s), parent %d (%s), path %d, %s\\n",', probe)
        # Every failure path of the exec probe lets the task run.
        self.assertIn("if (!rec)\n\t\treturn;", probe)
        self.assertIn("kfree(rec);\n\t\treturn;", probe)
        self.assertIn("register_trace_sched_process_exec(kxg_probe, NULL)", self.code)
        self.assertIn("late_initcall(kxg_init);", self.code)

    def test_task_work_waits_killable_with_timeout_and_counts_it(self):
        work = self.function("kxg_task_work")
        self.assertIn("wait_for_completion_killable_timeout(&rec->done,\n"
                      "\t\t\t\t\t\t    msecs_to_jiffies(KXG_TIMEOUT_MS));", work)
        self.assertIn("kxg_timeouts++;", work)
        self.assertIn("pr_warn_ratelimited(", work)
        # A gated exec the monitor did not release in time counts, once.
        self.assertIn("if (kxg_charge_at_timeout(rec->charged, timed_out) && !kxg_safemode &&\n"
                      "\t\t    kxg_charge_locked(jiffies)) {\n\t\t\tkxg_trip_locked();", work)
        self.assertLess(work.index("spin_lock(&kxg_lock);"), work.index("kxg_charge_locked"))
        self.assertLess(work.index("kxg_charge_locked"), work.index("spin_unlock(&kxg_lock);"))
        # Two references: the gate's (only if still linked) and the task_work's.
        self.assertEqual(work.count("kxg_put(rec);"), 2)
        self.assertIn("refcount_set(&rec->refs, 2);", self.code)

    def test_version_command_never_changes_state(self):
        self.assertIn("#define KXG_PROTO\t\t1", self.code)
        version = self.function("kxg_cmd_version")
        self.assertIn("kstrtouint(arg, 10, &v)", version)
        self.assertIn("-EPROTONOSUPPORT", version)
        for state in ("kxg_armed", "kxg_nwatch", "kxg_lock", "kxg_safemode"):
            self.assertNotIn(state, version)
        self.assertIn('!strncmp(cmd, "version ", 8)', self.function("kxg_command"))

    def test_protocol_and_no_extra_interfaces(self):
        for token in ('"arm"', '"disarm"', '"clear"', '"status"', '"watch "', '"release "',
                      '"exec %d %u\\n"', '"safemode\\n"',
                      '"status armed=%d safemode=%d gated=%lu timeouts=%lu watched=%u\\n"',
                      "-ESRCH", "return -EAGAIN", "EPOLLIN", "-ENAMETOOLONG", "-ENOSPC"):
            self.assertIn(token, self.code)
        for forbidden in ("EXPORT_SYMBOL", "module_param", "debugfs", "proc_create", "sysfs_create",
                          "CREATE_TRACE_POINTS", "MODULE_LICENSE"):
            self.assertNotIn(forbidden, self.code)
        self.assertIn("#include <trace/events/sched.h>", self.code)


HARNESS = r"""
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

#define HZ 250
#define time_before(a, b) ((long)((a) - (b)) < 0)
static unsigned long msecs_to_jiffies(unsigned int ms) { return (unsigned long)ms * HZ / 1000; }

@DEFINES@
static unsigned long kxg_window[KXG_SAFEMODE_MAX_GATED];
static unsigned int kxg_window_pos;
static unsigned int kxg_window_count;

@FUNCTIONS@

/* The probe and the task_work, reduced to their accounting (see SourceSafetyTest). */
static bool safemode;
static unsigned long base = 0;

static void reset(unsigned long start)
{
	memset(kxg_window, 0, sizeof(kxg_window));
	kxg_window_pos = kxg_window_count = 0;
	safemode = false;
	base = start;
}

/* One gated exec at @ms; @answered: the monitor released it in time. */
static void gated(unsigned long ms, bool parent_is_init, bool answered)
{
	unsigned long now = base + msecs_to_jiffies(ms);
	bool counted = kxg_charge_at_exec(parent_is_init);

	if (safemode)
		return;
	if (counted && kxg_charge_locked(now)) {
		safemode = true;
		return;
	}
	if (!answered && kxg_charge_at_timeout(counted, true) &&
	    kxg_charge_locked(now + msecs_to_jiffies(KXG_TIMEOUT_MS)))
		safemode = true;
}

static void report(const char *name)
{
	printf("%s %s\n", name, safemode ? "safemode" : "armed");
}

int main(void)
{
	unsigned long starts[] = { 0, (unsigned long)-1 - 5000 };	/* jiffies wrap too */
	unsigned int s, i;

	for (s = 0; s < 2; s++) {
		printf("base %u\n", s);
		reset(starts[s]);
		for (i = 0; i < 6; i++)
			gated(i * 5000, true, true);
		report("init_six_in_a_minute");

		reset(starts[s]);
		for (i = 0; i < 5; i++)
			gated(i * 5000, true, true);
		report("init_five_in_a_minute");

		reset(starts[s]);
		for (i = 0; i < 6; i++)
			gated(i * 13000, true, true);
		report("init_six_spread_over_65s");

		reset(starts[s]);
		for (i = 0; i < 50; i++)
			gated(i * 100, false, true);
		report("other_parent_answered_50");

		reset(starts[s]);
		for (i = 0; i < 2; i++)
			gated(i * 100, true, true);
		for (i = 0; i < 30; i++)
			gated(1000 + i * 100, false, true);
		report("boot_two_zygotes_and_30_others");

		reset(starts[s]);
		for (i = 0; i < 6; i++)
			gated(i * 4000, false, false);
		report("other_parent_six_timeouts");

		reset(starts[s]);
		for (i = 0; i < 5; i++)
			gated(i * 4000, false, false);
		report("other_parent_five_timeouts");

		reset(starts[s]);
		for (i = 0; i < 6; i++)
			gated(i * 4000, true, false);	/* counted once each, not twice */
		report("init_six_timeouts");

		reset(starts[s]);
		for (i = 0; i < 3; i++)
			gated(i * 4000, true, false);
		report("init_three_timeouts_once_each");

		reset(starts[s]);
		for (i = 0; i < 3; i++)
			gated(i * 1000, true, true);
		for (i = 0; i < 3; i++)
			gated(4000 + i * 4000, false, false);
		report("three_init_three_timeouts");
	}
	return 0;
}
"""


class CountingRuleHostTest(unittest.TestCase):
    """Compile the gate's own accounting functions on the host and drive them."""

    FUNCTIONS = ("kxg_charge_locked", "kxg_charge_at_exec", "kxg_charge_at_timeout")
    DEFINES = ("KXG_TIMEOUT_MS", "KXG_SAFEMODE_WINDOW_MS", "KXG_SAFEMODE_MAX_GATED")

    @classmethod
    def setUpClass(cls):
        compiler = next((c for c in (os.environ.get("CC"), "cc", "gcc", "clang") if c and shutil.which(c)), None)
        if compiler is None:
            raise unittest.SkipTest("no C compiler on this host")
        text = SOURCE.read_text(encoding="utf-8")
        defines = []
        for name in cls.DEFINES:
            match = re.search(r"^#define %s\t+(\d+)" % name, text, flags=re.M)
            assert match, name
            defines.append(f"#define {name} {match.group(1)}")
        functions = []
        for name in cls.FUNCTIONS:
            match = re.search(r"\nstatic bool %s\([^)]*\)\n\{\n.*?\n\}\n" % name, text, flags=re.S)
            assert match, name
            functions.append(match.group(0))
        program = HARNESS.replace("@DEFINES@", "\n".join(defines)).replace("@FUNCTIONS@", "".join(functions))
        cls.tmp = tempfile.TemporaryDirectory()
        source = Path(cls.tmp.name) / "harness.c"
        binary = Path(cls.tmp.name) / "harness"
        source.write_text(program, encoding="utf-8")
        build = subprocess.run([compiler, "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-O2", "-o", str(binary),
                                str(source)], text=True, capture_output=True)
        assert build.returncode == 0, build.stderr
        run = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
        cls.results = []
        current = None
        for line in run.stdout.splitlines():
            key, value = line.split()
            if key == "base":
                current = {}
                cls.results.append(current)
            else:
                current[key] = value

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def expect(self, name, state):
        self.assertEqual(len(self.results), 2)
        for index, result in enumerate(self.results):
            with self.subTest(case=name, base=index):
                self.assertEqual(result[name], state)

    def test_zygote_restart_loop_from_init_still_trips(self):
        self.expect("init_six_in_a_minute", "safemode")
        self.expect("init_five_in_a_minute", "armed")
        self.expect("init_six_spread_over_65s", "armed")

    def test_other_parents_released_in_time_never_count(self):
        self.expect("other_parent_answered_50", "armed")
        self.expect("boot_two_zygotes_and_30_others", "armed")

    def test_timeouts_count_and_only_once(self):
        self.expect("other_parent_six_timeouts", "safemode")
        self.expect("other_parent_five_timeouts", "armed")
        self.expect("init_six_timeouts", "safemode")
        self.expect("init_three_timeouts_once_each", "armed")
        self.expect("three_init_three_timeouts", "safemode")


PROTOCOL_HARNESS = r"""
#define _GNU_SOURCE
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>

#define __user
#define loff_t long long
#define ERESTARTSYS 512
@DEFINES@
struct file;
static int kxg_lock, kxg_mutex, kxg_read_wq;
#define spin_lock(l) ((void)(l))
#define spin_unlock(l) ((void)(l))
#define wake_up_interruptible(q) ((void)(q))
#define mutex_lock_interruptible(m) ((void)(m), 0)
#define mutex_unlock(m) ((void)(m))
#define copy_from_user(d, s, n) (memcpy((d), (s), (n)), 0)

static bool kxg_armed, kxg_safemode, kxg_status_pending;
static unsigned int kxg_nwatch, released;
static char kxg_watch[KXG_MAX_WATCH][KXG_PATH_MAX];

/* The watch list and the held tasks are not what is tested here: count the calls. */
static int kxg_cmd_watch(const char *path) { (void)path; kxg_nwatch++; return 0; }
static int kxg_cmd_release(const char *arg) { (void)arg; released++; return 0; }

/* kstrtouint(): decimal, optional '+', one trailing newline, nothing else. */
static int kstrtouint(const char *s, unsigned int base, unsigned int *res)
{
	char *end;
	unsigned long v;

	if (*s == '+')
		s++;
	if (*s < '0' || *s > '9')
		return -EINVAL;
	errno = 0;
	v = strtoul(s, &end, base);
	if (*end == '\n')
		end++;
	if (*end || errno || v > 0xffffffffUL)
		return -EINVAL;
	*res = (unsigned int)v;
	return 0;
}

@FUNCTIONS@

static void w(const char *cmd)
{
	ssize_t r = kxg_write(NULL, cmd, strlen(cmd), NULL);
	char shown[64];
	size_t i, n = 0;

	for (i = 0; cmd[i] && n + 2 < sizeof(shown); i++) {
		if (cmd[i] == '\n') {
			shown[n++] = '\\';
			shown[n++] = 'n';
		} else {
			shown[n++] = cmd[i];
		}
	}
	shown[n] = '\0';
	printf("%s|%zd|armed=%d watched=%u released=%u\n", shown, r, kxg_armed, kxg_nwatch, released);
}

int main(void)
{
	/* KriZygisk before the handshake: no "version", straight to watch/arm. */
	w("watch /system/bin/app_process64");
	w("arm");
	w("release 1234");
	w("disarm");
	w("status");
	kxg_armed = false;
	kxg_nwatch = released = 0;
	/* KriZygisk with the handshake: "version 1" first. */
	w("version 1");
	w("version 1\n");
	w("version 2");
	w("version 0");
	w("version x");
	w("version");
	w("watch /system/bin/app_process64");
	w("arm");
	return 0;
}
"""


class ProtocolHostTest(unittest.TestCase):
    """The gate's own write path, compiled on the host, against both KriZygisk clients.

    New gate (this source) and old gate (53e076f4, the first shipped protocol 1, kept verbatim
    in tests/fixtures) each get the command sequence of an old client (no "version") and of a
    new one ("version 1" first). The new client's rule (KriZygisk loader/src/ptracer/
    gate_proto.hpp) is: use the gate when "version 1" is accepted or answered with EINVAL,
    trace init otherwise.
    """

    DEFINES = ("KXG_MAX_WATCH", "KXG_PATH_MAX", "KXG_CMD_MAX")
    FIXTURE = ROOT / "tests/fixtures/krilikd_exec_gate_53e076f4_commands.c"

    @staticmethod
    def extract(text, kind, name):
        match = re.search(r"\nstatic %s %s\([^)]*\)\n\{\n.*?\n\}\n" % (kind, name), "\n" + text, flags=re.S)
        assert match, name
        return match.group(0)

    @classmethod
    def build(cls, functions, defines):
        program = PROTOCOL_HARNESS.replace("@DEFINES@", defines).replace("@FUNCTIONS@", "".join(functions))
        source = Path(cls.tmp.name) / ("gate%d.c" % len(cls.runs))
        binary = source.with_suffix("")
        source.write_text(program, encoding="utf-8")
        build = subprocess.run([cls.compiler, "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function",
                                "-Wno-unused-parameter", "-O1", "-o", str(binary), str(source)],
                               text=True, capture_output=True)
        assert build.returncode == 0, build.stderr
        run = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
        rows = {}
        for line in run.stdout.splitlines():
            cmd, result, state = line.split("|")
            rows.setdefault(cmd, []).append((int(result), state))
        cls.runs.append(rows)
        return rows

    @classmethod
    def setUpClass(cls):
        cls.compiler = next((c for c in (os.environ.get("CC"), "cc", "gcc", "clang") if c and shutil.which(c)), None)
        if cls.compiler is None:
            raise unittest.SkipTest("no C compiler on this host")
        text = SOURCE.read_text(encoding="utf-8")
        defines = []
        for name in cls.DEFINES + ("KXG_PROTO",):
            match = re.search(r"^#define %s\t+(\d+)" % name, text, flags=re.M)
            assert match, name
            defines.append(f"#define {name} {match.group(1)}")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.runs = []
        cls.new = cls.build([cls.extract(text, "int", "kxg_cmd_version"), cls.extract(text, "int", "kxg_command"),
                             cls.extract(text, "ssize_t", "kxg_write")], "\n".join(defines))
        old = cls.FIXTURE.read_text(encoding="utf-8")
        cls.old = cls.build([cls.extract(old, "int", "kxg_command"), cls.extract(old, "ssize_t", "kxg_write")],
                            "\n".join(defines[:-1]))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @staticmethod
    def client_uses_gate(result):
        """KriZygisk gate_proto::accepts() for write(fd, "version 1", 9)."""
        return result == 9 or result == -errno.EINVAL

    def test_old_client_works_unchanged_on_both_gates(self):
        for rows in (self.new, self.old):
            self.assertEqual(rows["watch /system/bin/app_process64"][0], (31, "armed=0 watched=1 released=0"))
            self.assertEqual(rows["arm"][0], (3, "armed=1 watched=1 released=0"))
            self.assertEqual(rows["release 1234"][0][0], 12)
            self.assertEqual(rows["disarm"][0], (6, "armed=0 watched=1 released=1"))
            self.assertEqual(rows["status"][0][0], 6)

    def test_new_gate_answers_version(self):
        rows = self.new
        self.assertEqual(rows["version 1"][0], (9, "armed=0 watched=0 released=0"))
        self.assertEqual(rows["version 1\\n"][0][0], 10)
        for other in ("version 2", "version 0"):
            self.assertEqual(rows[other][0][0], -errno.EPROTONOSUPPORT, other)
        for bad in ("version x", "version"):
            self.assertEqual(rows[bad][0][0], -errno.EINVAL, bad)
        # "version" never changes state; the client then watches and arms as before.
        self.assertEqual(rows["watch /system/bin/app_process64"][1], (31, "armed=0 watched=1 released=0"))
        self.assertEqual(rows["arm"][1], (3, "armed=1 watched=1 released=0"))
        self.assertTrue(self.client_uses_gate(rows["version 1"][0][0]))

    def test_new_client_on_old_gate_keeps_protocol_1(self):
        rows = self.old
        self.assertEqual(rows["version 1"][0], (-errno.EINVAL, "armed=0 watched=0 released=0"))
        self.assertTrue(self.client_uses_gate(rows["version 1"][0][0]))
        self.assertEqual(rows["arm"][1], (3, "armed=1 watched=1 released=0"))

    def test_new_client_leaves_a_gate_with_another_protocol(self):
        self.assertFalse(self.client_uses_gate(self.new["version 2"][0][0]))
        self.assertFalse(self.client_uses_gate(-errno.EIO))


class WiringTest(unittest.TestCase):
    def test_action_enables_config_and_records_provenance(self):
        action = yaml.safe_load(ACTION.read_text())
        steps = action["runs"]["steps"]
        self.assertIn("krilikd_exec_gate_apply.py", steps[0]["run"])
        self.assertIn("krilikd-exec-gate-provenance.json", steps[0]["run"])
        self.assertIn("KRILIKD_EXEC_GATE_SOURCE_SHA256", steps[0]["run"])
        self.assertIn("android14-6.1|android15-6.6|android16-6.12", steps[0]["run"])
        self.assertEqual(steps[1]["uses"], "./.github/actions/set-kernel-config")
        self.assertEqual(steps[1]["with"]["config_list"].split(), ["CONFIG_KRILIKD_EXEC_GATE=y"])
        self.assertIn("GITHUB_STEP_SUMMARY", steps[2]["run"])

    def test_build_step_is_opt_in_and_required_in_final_config(self):
        build = (ROOT / ".github/workflows/build.yml").read_text()
        document = yaml.safe_load(build)
        steps = document["jobs"]["build-gki"]["steps"]
        names = [step.get("name", "") for step in steps]
        gate = steps[names.index("Integrate KRILIKD exec gate (opt-in)")]
        self.assertEqual(gate["uses"], "./.github/actions/krilikd-exec-gate")
        self.assertIn("contains(inputs.feature_set, 'EXECGATE')", gate["if"])
        self.assertNotIn("All", gate["if"])  # never implied by the legacy "All" feature set
        # After every context patch touching drivers/misc, before the build.
        for earlier in ("Integrate OPLUS SDP 900 mA", "Apply NTSync Patches", "Integrate USB Arsenal"):
            self.assertLess(names.index(earlier), names.index(gate["name"]))
        self.assertLess(names.index(gate["name"]), names.index("Build Normal Kernel"))
        self.assertIn('[[ "+${{ inputs.feature_set }}+" == *"+EXECGATE+"* ]]', build)
        self.assertIn("--require app.krilikd_exec_gate", build)
        self.assertIn("${{ github.workspace }}/krilikd-exec-gate-provenance.json", build)

    def test_main_dispatch_defaults_off_and_composes_token(self):
        inputs = workflow_inputs("main.yml")
        self.assertEqual(len(inputs), 25)
        self.assertNotIn("krilikd_exec_gate", inputs)  # no free dispatch slot; carried by the choice below
        compat = inputs["compatibility_patches"]
        self.assertEqual(compat["default"], "both+exec-gate")
        self.assertEqual([o for o in compat["options"] if "exec-gate" in o],
                         ["both+exec-gate", "ptrace+exec-gate", "unicode+exec-gate", "none+exec-gate"])
        main = (ROOT / ".github/workflows/main.yml").read_text()
        self.assertIn("# The exec gate is opt-in only: never part of a scheduled build.\n            F_EXECGATE=false", main)
        for line in ("both)    F_PTRACE=true;  F_UNICODE=true;  F_EXECGATE=false ;;",
                     "both+exec-gate)    F_PTRACE=true;  F_UNICODE=true;  F_EXECGATE=true ;;",
                     "none+exec-gate)    F_PTRACE=false; F_UNICODE=false; F_EXECGATE=true ;;",
                     '[ "$F_EXECGATE" = "true" ] && FEATURES="${FEATURES}EXECGATE+"'):
            self.assertIn(line, main)
        self.assertIn("startsWith(inputs.compatibility_patches, 'ptrace')", main)
        self.assertNotIn("inputs.compatibility_patches == 'both'", main)

    def test_group_build_flag_defaults_off(self):
        inputs = workflow_inputs("asb-kernel-topic.yml")
        self.assertEqual(inputs["krilikd_exec_gate"]["type"], "boolean")
        self.assertIs(inputs["krilikd_exec_gate"]["default"], False)
        topic = (ROOT / ".github/workflows/asb-kernel-topic.yml").read_text()
        self.assertEqual(topic.count("ASB_EXEC_GATE: ${{ inputs.krilikd_exec_gate }}"), 2)

        group = load("asb_group_build")
        families = ("6.1.x-android14", "6.6.x-android15", "6.12.x-android16")
        with patch.dict(os.environ, {"ASB_DISABLED_FEATURES": "", "ASB_PERF_MODE": "bore_adios",
                                     "ASB_POWER_FEATURES": "all"}, clear=False):
            os.environ.pop("ASB_EXEC_GATE", None)
            for family in families:
                self.assertEqual(group.feature_settings("KernelSU-Next", family)["compatibility_patches"], "both")
            with patch.dict(os.environ, {"ASB_EXEC_GATE": "false"}):
                self.assertEqual(group.feature_settings("KernelSU-Next", families[0])["compatibility_patches"], "both")
            with patch.dict(os.environ, {"ASB_EXEC_GATE": "true", "ASB_DISABLED_FEATURES": "ptrace"}):
                for family in families:
                    self.assertEqual(group.feature_settings("KernelSU-Next", family)["compatibility_patches"],
                                     "unicode+exec-gate")
            with patch.dict(os.environ, {"ASB_EXEC_GATE": "yes"}):
                with self.assertRaises(ValueError):
                    group.feature_settings("KernelSU-Next", families[0])
                with self.assertRaises(ValueError), contextlib.redirect_stdout(io.StringIO()):
                    group.matrix()
        options = workflow_inputs("main.yml")["compatibility_patches"]["options"]
        for value in ("both+exec-gate", "unicode+exec-gate", "none+exec-gate", "ptrace+exec-gate"):
            self.assertIn(value, options)

    def test_update_check_round_trips_the_token(self):
        update = load("update_check")
        base = "SUSFS+NoMount+BBG+NET+DS+NTSync+Ptrace+Unicode+BPF+Perf+VPN+USB+RK+AWL+SDP900"
        canonical, inputs = update.dispatch_inputs_for_feature_set(base + "+EXECGATE")
        self.assertEqual(canonical, base + "+EXECGATE")
        self.assertEqual(inputs["compatibility_patches"], "both+exec-gate")
        _, inputs = update.dispatch_inputs_for_feature_set(base.replace("+Ptrace+Unicode", ""))
        self.assertEqual(inputs["compatibility_patches"], "none")
        _, inputs = update.dispatch_inputs_for_feature_set("EXECGATE+Unicode")
        self.assertEqual(inputs["compatibility_patches"], "unicode+exec-gate")
        self.assertIn(inputs["compatibility_patches"], workflow_inputs("main.yml")["compatibility_patches"]["options"])

    def test_metadata_lists_the_feature_but_all_does_not_imply_it(self):
        summary = load("build_summary")
        self.assertIn("EXECGATE", summary.FEATURES)
        self.assertIn("EXECGATE", summary.FEATURE_GUIDE)
        self.assertNotIn("EXECGATE", summary.enabled_features("All"))
        self.assertIn("EXECGATE", summary.enabled_features("SUSFS+EXECGATE"))
        notes = (SCRIPTS / "render_kernel_notes.py").read_text()
        self.assertIn('if "EXECGATE" in _fs:', notes)

    def test_capability_report_requires_final_config(self):
        script = str(SCRIPTS / "kernel_capability_report.py")
        with tempfile.TemporaryDirectory() as d:
            config, out = Path(d) / "config", Path(d) / "out.json"
            config.write_text("CONFIG_KRILIKD_EXEC_GATE=y\n")
            ok = subprocess.run([sys.executable, "-I", script, "--config", str(config), "--feature-set", "EXECGATE",
                                 "--output", str(out), "--require", "app.krilikd_exec_gate"],
                                text=True, capture_output=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            capability = json.loads(out.read_text())["capabilities"]["app.krilikd_exec_gate"]
            self.assertEqual(capability["runtime_paths"], ["/dev/krilikd_exec_gate"])
            config.write_text("# CONFIG_KRILIKD_EXEC_GATE is not set\n")
            bad = subprocess.run([sys.executable, "-I", script, "--config", str(config), "--feature-set", "EXECGATE",
                                  "--output", str(out), "--require", "app.krilikd_exec_gate"],
                                 text=True, capture_output=True)
            self.assertEqual(bad.returncode, 1)


if __name__ == "__main__":
    unittest.main()
