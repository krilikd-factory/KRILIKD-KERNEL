"""The version number and safe mode corrections for SukiSU's builtin branch."""
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/sukisu_builtin_fixes.py"
spec = importlib.util.spec_from_file_location("sukisu_builtin_fixes", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

MAKEFILE = "VERSION_BASE    := 30000\n" + mod.OLD_OFFSET + mod.OLD_VERSION
KSUD = ("static bool safe_mode_flag = false;\nbool ksu_is_safe_mode(void)\n{\n" + mod.OLD_CHECK + "}\n"
        "static void vol_detector_event(int code, int value)\n{\n    static int vol_up_cnt = 0;\n"
        + mod.OLD_EVENT + "    if (code == 114) vol_down_cnt++;\n    if (code == 115) vol_up_cnt++;\n"
        "    if (vol_up_cnt >= 3 || vol_down_cnt >= 3)\n        safe_mode_flag = true;\n}\n")
HARNESS = """#include <stdbool.h>
#define READ_ONCE(x) (*(volatile __typeof__(x) *)&(x))
#define WRITE_ONCE(x, v) (*(volatile __typeof__(x) *)&(x) = (v))
#define pr_info(...) do {} while (0)
static void stop_input_hook(void) {}
"""


class SukisuBuiltinFixesTest(unittest.TestCase):
    def run_c(self, body):
        with tempfile.TemporaryDirectory() as tmp:
            source, binary = pathlib.Path(tmp, "t.c"), pathlib.Path(tmp, "t")
            source.write_text(HARNESS + mod.patch_safe_mode(KSUD)[0] + "int main(void) {" + body + "}\n")
            subprocess.run(["cc", "-Wall", "-Werror", "-Wno-unused-function", "-o", binary, source], check=True)
            return subprocess.run([binary]).returncode

    def test_held_key_is_not_safe_mode(self):
        hold = "vol_detector_event(114, 1); for (int i = 0; i < 50; i++) vol_detector_event(114, 2);"
        self.assertEqual(self.run_c(hold + "vol_detector_event(114, 0); return ksu_is_safe_mode();"), 0)

    def test_three_presses_still_are(self):
        self.assertEqual(self.run_c("for (int i = 0; i < 3; i++) { vol_detector_event(114, 1);"
                                    " vol_detector_event(114, 0); } return !(ksu_is_safe_mode() && ksu_is_safe_mode());"), 0)

    def test_first_answer_is_final(self):
        self.assertEqual(self.run_c("if (ksu_is_safe_mode()) return 1; safe_mode_flag = true;"
                                    " return ksu_is_safe_mode();"), 0)

    def test_version(self):
        text, result = mod.patch_version(MAKEFILE)
        self.assertEqual((result, "KSU_VERSION     := 35000\n" in text), ("applied", True))
        self.assertEqual(mod.patch_version(text), (text, "already_applied"))
        newer = MAKEFILE.replace(":= 4001", ":= 996")
        self.assertEqual(mod.patch_version(newer), (newer, "not_needed"))

    def test_interface_7_reports_the_driver_it_carries(self):
        text, _ = mod.patch_version(MAKEFILE + mod.OLD_TAG, 7)
        self.assertIn("KSU_VERSION     := 35198\n", text)
        self.assertIn("VERSION_TAG     := 3.0.1\n", text)

    def test_interface_7_patch_is_complete(self):
        self.assertEqual(json.loads(mod.CONFIG.read_text())["interface"], 7)
        patch = mod.DRIVER_7.read_text()
        self.assertIn("+DECLARE(__u32, KERNEL_SU_UAPI_VERSION, 7);", patch)
        for name in ("GET_UID_POLICY_SNAPSHOT", "GET_UID_POLICY_EVENT_FD"):
            self.assertIn(f"+        .cmd = KSU_IOCTL_{name},", patch)

    def test_drift_fails_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            kernel = pathlib.Path(tmp, "kernel")
            (kernel / "runtime").mkdir(parents=True)
            (kernel / "Makefile").write_text(MAKEFILE)
            (kernel / "runtime/ksud.c").write_text(KSUD.replace("if (!value)", "if (value == 0)"))
            run = subprocess.run([sys.executable, SCRIPT, tmp], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("changed upstream", run.stderr)
            self.assertEqual((kernel / "Makefile").read_text(), MAKEFILE)

    def test_new_tree_needs_interface_7_and_an_exact_fit(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            core = pathlib.Path(tmp, "kernel/core")
            core.mkdir(parents=True)
            (core / "unity.h").write_text("changed\n")
            run = subprocess.run([sys.executable, SCRIPT, tmp], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("driver_6ab9d653.patch does not fit", run.stderr)
            # A tree that has the upstream commits goes straight to our own patch.
            (pathlib.Path(tmp, "kernel/selinux")).mkdir()
            pathlib.Path(tmp, "kernel/selinux/sepolicy.h").write_text("int ksu_update_sepolicy_len(void);\n")
            run = subprocess.run([sys.executable, SCRIPT, tmp], capture_output=True, text=True)
            self.assertIn("builtin_3.0.1.patch does not fit", run.stderr)
            self.assertEqual((core / "unity.h").read_text(), "changed\n")
            with self.assertRaises(SystemExit):
                mod.fix_unity(pathlib.Path(tmp), 6)

    def test_upstream_commits_end_at_the_one_the_watch_knows(self):
        config, patch = json.loads(mod.CONFIG.read_text()), mod.UPSTREAM.read_text()
        self.assertIn(config["seen"]["driver"], patch.split("diff --git", 1)[0])
        self.assertTrue(config["seen"]["driver"].startswith(mod.UPSTREAM.stem.removeprefix("driver_")))
        self.assertIn("+int ksu_update_sepolicy_len(", patch)
        # The manager talks to the driver through uapi: a change there needs another manager.
        self.assertNotIn("uapi/", patch)

    def test_new_tree_patch_carries_all_three_changes(self):
        patch = mod.UNITY.read_text()
        self.assertIn(f"+KSU_VERSION      := {mod.UNITY_VERSION}\n", patch)
        self.assertNotIn("+KSU_RELEASE_VER", patch)
        self.assertIn("+	if (value != 1)\n", patch)
        self.assertIn("+	WRITE_ONCE(answer, known);\n", patch)
        self.assertEqual(patch.count("\n-		disable_seccomp();"), 4)
        self.assertEqual(patch.count("\n+		ksu_seccomp_keep_filter();"), 4)
        # The second setresuid hook of 6.8+ switched the filter off after the first one had kept it.
        static = patch[patch.index("a/kernel/hook/lsm/static.c"):patch.index("a/kernel/hook/setuid_hook.c")]
        self.assertIn('+#ifndef CONFIG_KSU_SUSFS\n 	target_callsite = kallsyms_lookup_retry("__sys_setresuid");', static)
        self.assertIn("security_task_fix_setuid: ret %d \\n\", ret);\n+#endif // CONFIG_KSU_SUSFS\n", static)
        # -g0 leaves gendwarfksyms without debug info and stops the 6.12 build.
        self.assertIn("\n-CFLAGS_core/init.o += -g0 ", patch)
        self.assertNotIn("\n+CFLAGS_core/init.o += -g0", patch)

    def test_build_runs_it_for_sukisu(self):
        text = (ROOT / ".github/workflows/build.yml").read_text()
        step = text[text.index("- name: SukiSU version number and safe mode keys"):]
        step = step[:step.index("\n      - name:", 1)]
        self.assertIn("if: inputs.root_flavor == 'sukisu-ultra'", step)
        self.assertIn('ROOT_VERSION_CODE=$version" >> "$GITHUB_ENV"', step)


if __name__ == "__main__":
    unittest.main()
