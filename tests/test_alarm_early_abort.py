import importlib.util, json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/alarm_early_abort.py"
spec = importlib.util.spec_from_file_location("alarm", SCRIPT)
alarm = importlib.util.module_from_spec(spec); spec.loader.exec_module(alarm)

# The reviewed shapes, identical on android12-5.10 .. android17-6.18.
TIMER = ("#include <linux/sched/debug.h>\n#include <linux/alarmtimer.h>\n#include <linux/mutex.h>\n"
         "#ifdef CONFIG_RTC_CLASS\n" + alarm.C_ANCHOR + " */\n"
         "static int alarmtimer_suspend(struct device *dev)\n{\n"
         "\tif (min == 0)\n\t\treturn 0;\n\n\tif (ktime_to_ns(min) < 2 * NSEC_PER_SEC) {\n"
         + alarm.C_HOLDS[0] + "\t}\n\n\ttrace_alarmtimer_suspend(expires, type);\n}\n#endif\n")
SUSPEND = ("#include <linux/suspend.h>\n#include <linux/wakeup_reason.h>\n" + alarm.S_DOC + " */\n"
           "static int enter_state(suspend_state_t state)\n{\n\tint error;\n\n"
           "\tif (state == PM_SUSPEND_TO_IDLE)\n" + alarm.S_ANCHOR +
           "\t\terror = pm_sleep_fs_sync();\n\t}\n Unlock:\n\tmutex_unlock(&system_transition_mutex);\n"
           "\treturn error;\n}\n")


class AlarmEarlyAbort(unittest.TestCase):
    def test_check_comes_before_the_sync(self):
        c, s, st = alarm.patch_texts(TIMER, SUSPEND)
        self.assertEqual(st, "patched")
        self.assertLess(s.index("alarm_dev = krilikd_alarm_imminent();"), s.index("if (sync_on_suspend_enabled)"))
        self.assertGreater(s.index("alarm_dev = krilikd_alarm_imminent();"), s.index("s2idle_begin();"))
        refusal = s[s.index("if (alarm_dev) {"):s.index("if (sync_on_suspend_enabled)")]
        self.assertIn("error = -EBUSY;", refusal)
        self.assertIn("goto Unlock;", refusal)
        self.assertEqual(alarm.patch_texts(c, s), (c, s, "already_patched"))

    def test_the_late_check_stays(self):
        c, *_ = alarm.patch_texts(TIMER, SUSPEND)
        late = c[c.index("static int alarmtimer_suspend"):]
        self.assertIn("if (ktime_to_ns(min) < 2 * NSEC_PER_SEC) {", late)
        self.assertIn("krilikd_alarm_hold(dev, min);\n\t\treturn -EBUSY;", late)

    def test_an_overdue_alarm_never_holds_the_phone_awake_for_ever(self):
        # minimise_wakeup_time: ktime_to_ms(min) + 1 is negative for an alarm overdue by >= 2 ms.
        for hold in alarm.C_HOLDS:
            c, *_, st = alarm.patch_texts(TIMER.replace(alarm.C_HOLDS[0], hold), SUSPEND)
            self.assertEqual(st, "patched")
            self.assertEqual(c.count("pm_wakeup_event("), 1)
            self.assertIn("clamp_t(s64, ktime_to_ms(delta) + 1, 1, 2 * MSEC_PER_SEC)", c)

    def test_no_symbol_and_no_include_is_added(self):
        # An added #include changed the CRC of alarmtimer_get_rtcdev: build 101 hung on the logo.
        c, s, _ = alarm.patch_texts(TIMER, SUSPEND)
        includes = lambda t: [x for x in t.splitlines() if x.startswith("#include")]
        self.assertEqual(includes(c) + includes(s), includes(TIMER) + includes(SUSPEND))
        self.assertFalse([x for x in (c + s).splitlines() if x.startswith("EXPORT_SYMBOL")])

    def test_a_changed_anchor_leaves_every_file_alone(self):
        for i, broken in ((0, (TIMER.replace("2 * MSEC_PER_SEC", "3 * MSEC_PER_SEC"), SUSPEND)),
                          (1, (TIMER, SUSPEND.replace("wakeup_reason.h", "other.h"))),
                          (2, (TIMER, SUSPEND.replace("if (sync_on_suspend_enabled)", "if (sync)")))):
            with self.subTest(i):
                *out, st = alarm.patch_texts(*broken)
                self.assertEqual(tuple(out), broken)
                self.assertTrue(st.startswith("anchor_missing:"), st)
        c, *_ = alarm.patch_texts(TIMER, SUSPEND)
        self.assertEqual(alarm.patch_texts(c, SUSPEND)[2], "partially_patched")

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as d:
            tree = pathlib.Path(d)
            run = lambda: subprocess.run([sys.executable, "-I", str(SCRIPT), "--tree", d, "--output", d + "/r.json"],
                                         capture_output=True, text=True)
            self.assertEqual(run().returncode, 3)
            for rel, text in ((alarm.ALARM_C, TIMER), (alarm.SUSPEND_C, SUSPEND)):
                (tree / rel).parent.mkdir(parents=True, exist_ok=True)
                (tree / rel).write_text(text)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(json.loads((tree / "r.json").read_text())["status"], "patched")
            self.assertEqual(run().returncode, 0)
            self.assertEqual(json.loads((tree / "r.json").read_text())["status"], "already_patched")

    def test_the_performance_step_runs_it_after_minimise_wakeup_time(self):
        act = (ROOT / ".github/actions/performance/action.yml").read_text()
        self.assertLess(act.index("apply_reviewed_patch minimise_wakeup_time"), act.index("scripts/alarm_early_abort.py"))
        self.assertIn('name: "alarm_early_abort", state: "krilikd"', act)
        self.assertLess(act.index('--format json --output "$INVENTORY"'), act.index('name: "alarm_early_abort"'))

    def test_the_phone_kernel_is_not_built_without_it(self):
        act = (ROOT / ".github/actions/performance/action.yml").read_text()
        step = act[act.index("scripts/alarm_early_abort.py"):act.index("SKIPPED+=(alarm_early_abort)")]
        self.assertIn('elif [ "${{ inputs.kernel_family }}" = "android16-6.12" ]; then', step)
        self.assertIn("exit 1", step)


if __name__ == "__main__":
    unittest.main()
