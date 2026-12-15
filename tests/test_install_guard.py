#!/usr/bin/env python3
"""N3 install guard and N4 release attestation.

The guard is rendered by the AnyKernel3 rebrand and executed here under a POSIX sh with the
recovery helpers stubbed, so every stop/warn/force path runs as it would in the installer."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import textwrap
import types
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTION = ".github/actions/setup-build-environment/action.yml"


def load_rebrand():
    text = (ROOT / ACTION).read_text(encoding="utf-8")
    source = textwrap.dedent(
        text.split("# KRILIKD_REBRAND_BEGIN", 1)[1].split("# KRILIKD_REBRAND_END", 1)[0]).strip() + "\n"
    module = types.ModuleType("rebrand_guard")
    exec(compile(source, str(ROOT / ACTION), "exec"), module.__dict__)
    return module


rebrand = load_rebrand()

STUBS = r'''
ui_print() { for krk_line in "$@"; do echo "$krk_line"; done; }
abort() { echo "ABORT $1"; exit 1; }
getprop() { case "$1" in ro.product.model) echo "$T_MODEL" ;; esac; }
'''


class InstallGuardTest(unittest.TestCase):
    def run_guard(self, *, release="android16-6.12.69", source="oneplus", models=("CPH2745",),
                  kernel="6.12.69-android16-5-g1", vermagic=None, model="CPH2745",
                  zipname="KRILIKD.zip", force_file=False, blocked=(), reason=""):
        guard = rebrand.install_guard(release, source, list(models), list(blocked), reason)
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            dlkm = base / "vendor_dlkm/lib/modules"
            vendor = base / "vendor/lib/modules"
            dlkm.mkdir(parents=True)
            vendor.mkdir(parents=True)
            if vermagic:
                (dlkm / "a.ko").write_bytes(
                    b"\x7fELF\0\0license=GPL\0vermagic=" + vermagic.encode() + b" SMP preempt mod_unload aarch64\0")
            if force_file:
                (base / "krilikd-force").write_text("")
            body = (guard.replace("/vendor_dlkm/lib/modules", str(dlkm))
                    .replace("/vendor/lib/modules", str(vendor))
                    .replace("/sdcard/krilikd-force", str(base / "krilikd-force")))
            self.assertNotIn("/vendor_dlkm", body.replace(str(dlkm), ""))
            script = STUBS + f'kernel_version="{kernel}"\nZIPFILE="/sdcard/Download/{zipname}"\n' + body + "\necho FLASHED\n"
            run = subprocess.run(["sh", "-c", script], text=True, capture_output=True,
                                 env={"PATH": os.environ["PATH"], "T_MODEL": model}, check=False)
        self.assertEqual(run.stderr, "")
        return run

    def assertStopped(self, run, needle):
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("[STOP]", run.stdout)
        self.assertIn(needle, run.stdout)
        self.assertIn("ABORT   -> Nothing was flashed", run.stdout)
        self.assertNotIn("FLASHED", run.stdout)

    def test_matching_phone_installs_silently(self):
        run = self.run_guard(vermagic="6.12.69-android16-5")
        self.assertEqual(run.returncode, 0)
        self.assertEqual(run.stdout.strip(), "FLASHED")

    def test_other_family_always_stops(self):
        self.assertStopped(self.run_guard(kernel="6.6.89-android15-8"), "This build is Linux 6.12")
        self.assertStopped(self.run_guard(kernel="6.6.89-android15-8", source="aosp", models=()),
                           "the phone runs 6.6.89")

    def test_newer_firmware_stops_device_builds_and_warns_generic(self):
        strict = self.run_guard(vermagic="6.12.92-android16-5")
        self.assertStopped(strict, "The firmware is built for 6.12.92, this kernel is 6.12.69.")
        generic = self.run_guard(vermagic="6.12.92-android16-5", source="aosp", models=())
        self.assertEqual(generic.returncode, 0)
        self.assertIn("[WARN] The firmware is built for 6.12.92", generic.stdout)
        self.assertIn("FLASHED", generic.stdout)

    def test_older_or_unknown_firmware_passes(self):
        for vm in ("6.12.58-android16-5", None, "6.6.92-android15-8"):
            run = self.run_guard(vermagic=vm)
            self.assertEqual(run.returncode, 0, (vm, run.stdout))
            self.assertNotIn("[STOP]", run.stdout)

    def test_model_check(self):
        self.assertStopped(self.run_guard(model="PJZ110"), "This build is for CPH2745, the phone is PJZ110")
        self.assertEqual(self.run_guard(model="").returncode, 0)  # empty getprop: no evidence, no stop
        two = self.run_guard(models=("CPH2745", "CPH2747"), model="CPH2747")
        self.assertEqual(two.returncode, 0)
        self.assertEqual(self.run_guard(models=(), model="PJZ110").returncode, 0)

    def test_force_turns_every_stop_into_install(self):
        for kwargs in ({"zipname": "KRILIKD-force.zip"}, {"zipname": "KRILIKD_FORCE.zip"}, {"force_file": True}):
            run = self.run_guard(kernel="6.6.89", vermagic="6.6.92-x", model="PJZ110", **kwargs)
            self.assertEqual(run.returncode, 0, (kwargs, run.stdout))
            self.assertEqual(run.stdout.count("[STOP]"), 2)  # family, model
            self.assertIn("forced: installing anyway", run.stdout)
            self.assertIn("FLASHED", run.stdout)
            run = self.run_guard(vermagic="6.12.92-x", model="PJZ110", **kwargs)
            self.assertEqual(run.returncode, 0, (kwargs, run.stdout))
            self.assertEqual(run.stdout.count("[STOP]"), 2)  # firmware, model
            self.assertIn("FLASHED", run.stdout)

    def test_faked_running_version_is_judged_by_the_firmware(self):
        # /proc/version claims another family, the vendor modules are this build's family:
        # the firmware decides, so a faked version string cannot block the install.
        run = self.run_guard(kernel="6.6.89-android15-8", vermagic="6.12.69-android16-5")
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertNotIn("[STOP]", run.stdout)
        self.assertIn("[WARN] The phone reports 6.6.89-android15-8, its firmware is built for 6.12.69.", run.stdout)
        self.assertIn("may be faked", run.stdout)
        self.assertIn("FLASHED", run.stdout)
        # /proc/version claims this family, the vendor modules are another family: said aloud.
        run = self.run_guard(vermagic="6.6.92-android15-8")
        self.assertIn("[WARN] The phone reports 6.12.69-android16-5-g1, its firmware modules are built for 6.6.92.",
                      run.stdout)
        self.assertIn("will not boot", run.stdout)
        # No vendor modules readable: the running version alone still stops another family.
        self.assertStopped(self.run_guard(kernel="6.6.89-android15-8"), "This build is Linux 6.12")

    BAD = ("PKG110", "CPH2645", "CPH2647", "CPH2691")
    WHY = "OnePlus Ace 5 / 13R: bootloop at the ColorOS logo, report 07.12.2026"

    def test_every_13r_and_ace5_model_is_blocked_for_the_aosp_61_gki(self):
        root = Path(__file__).resolve().parents[1]
        blocked = set(json.loads((root / ".github/config/android14-6.1.json").read_text())["gki_boot_blocked"]["models"])
        devices = json.loads((root / ".github/oneplus-devices.json").read_text())["devices"]
        for key in ("oneplus_13r", "ace_5"):
            models = {devices[key]["model"], *devices[key].get("models_also", [])}
            self.assertLessEqual(models, blocked, key)

    def gki61(self, **kwargs):
        args = {"release": "android14-6.1.157", "source": "aosp", "models": (), "kernel": "6.1.157-android14-11",
                "vermagic": "6.1.157-android14-11", "blocked": self.BAD, "reason": self.WHY}
        args.update(kwargs)
        return self.run_guard(**args)

    def test_gki_build_stops_on_a_model_known_not_to_boot(self):
        for model in self.BAD:
            run = self.gki61(model=model)
            self.assertStopped(run, f"This GKI build is known not to boot on {model} ({self.WHY}).")
            self.assertIn("KernelSU-Next LKM", run.stdout)

    def test_force_overrides_the_known_not_to_boot_stop(self):
        for kwargs in ({"zipname": "KRILIKD-force.zip"}, {"force_file": True}):
            run = self.gki61(model="PKG110", **kwargs)
            self.assertEqual(run.returncode, 0, run.stdout)
            self.assertEqual(run.stdout.count("[STOP]"), 1)
            self.assertIn("forced: installing anyway", run.stdout)
            self.assertIn("FLASHED", run.stdout)

    def test_unlisted_model_passes_the_known_not_to_boot_list(self):
        for model in ("CPH2581", "", "PKG1100"):
            run = self.gki61(model=model)
            self.assertEqual(run.returncode, 0, (model, run.stdout))
            self.assertEqual(run.stdout.strip(), "FLASHED")

    def test_known_not_to_boot_list_is_for_gki_builds_only(self):
        guard = rebrand.install_guard("android16-6.12.69", "oneplus", ["CPH2745"], ["CPH2745"], "x")
        self.assertNotIn("krk_bad", guard)
        self.assertNotIn("krk_bad", rebrand.install_guard("android14-6.1.157", "aosp", [], [], "x"))
        guard = rebrand.install_guard("android14-6.1.157", "aosp", [], ['PKG"110', "$(reboot)"], 'a"$b`c')
        self.assertIn('krk_bad="PKG110 reboot"', guard)
        self.assertIn("(abc)", guard)

    def test_the_61_target_config_lists_ace5_and_13r(self):
        import json
        cfg = ROOT / ".github/config/android14-6.1.json"
        models, reason = rebrand.load_blocked(str(cfg), "aosp")
        self.assertEqual(sorted(models), sorted(self.BAD))
        self.assertIn("13R", reason)
        self.assertEqual(rebrand.load_blocked(str(cfg), "oneplus"), ([], ""))
        self.assertEqual(rebrand.load_blocked(str(ROOT / ".github/config/android16-6.12.json"), "aosp"), ([], ""))
        self.assertEqual(rebrand.load_blocked("", "aosp"), ([], ""))
        self.assertIn("include", json.loads(cfg.read_text(encoding="utf-8")))

    def test_action_passes_the_target_config(self):
        text = (ROOT / ACTION).read_text(encoding="utf-8")
        self.assertIn('--config-json "${{ github.workspace }}/.github/config/${{ inputs.version }}.json"', text)

    def test_release_without_version_is_refused_at_build_time(self):
        with self.assertRaisesRegex(ValueError, "no x.y kernel version"):
            rebrand.install_guard("android16", "aosp", [])

    def test_release_without_sublevel_keeps_family_check_only(self):
        run = self.run_guard(release="android16-6.12.X", vermagic="6.12.92-android16-5")
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertNotIn("[STOP]", run.stdout)
        self.assertStopped(self.run_guard(release="android16-6.12.X", kernel="6.6.89"),
                           "This build is Linux 6.12")

    def test_models_are_sanitised_into_the_script(self):
        guard = rebrand.install_guard("android16-6.12.69", "oneplus", ['CPH"2745', "$(reboot)", ""])
        self.assertIn('krk_models="CPH2745 reboot"', guard)

    @unittest.skipUnless(shutil.which("busybox"), "busybox not installed")
    def test_guard_parses_under_busybox_ash(self):
        guard = rebrand.install_guard("android16-6.12.69", "oneplus", ["CPH2745"])
        run = subprocess.run(["busybox", "ash", "-n", "-c", STUBS + guard], text=True,
                             capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)


class ReleaseAttestationTest(unittest.TestCase):
    def test_every_release_path_attests_its_files(self):
        for name, subject in (("release-group.yml", "out/*"),
                              ("release-from-run.yml", "release-assets/**/*.zip")):
            text = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
            self.assertIn("  id-token: write\n", text, name)
            self.assertIn("  attestations: write\n", text, name)
            self.assertRegex(text, r"uses: actions/attest-build-provenance@v[2-9]\b", name)  # any major from v2 (Dependabot bumps it)
            self.assertIn(subject, text, name)
            self.assertIn("gh attestation verify", text, name)

    def test_group_release_attests_before_publishing(self):
        text = (ROOT / ".github/workflows/release-group.yml").read_text(encoding="utf-8")
        self.assertLess(text.index("attest-build-provenance"), text.index("name: Create the release"))


class ActionExpressionTest(unittest.TestCase):
    """05.12: an f-string wrote ${{krk_vm%.*}} into action.yml and GitHub refused the whole
    action as an invalid expression. Only real contexts may follow ${{ in the action sources."""

    def test_no_shell_text_looks_like_an_expression(self):
        allowed = re.compile(r"\$\{\{\s*(github|inputs|env|steps|matrix|secrets|runner|needs|vars|job|strategy|"
                             r"hashFiles|fromJ[Ss][Oo][Nn]|toJ[Ss][Oo][Nn]|format|contains|startsWith|endsWith|always|"
                             r"failure|success|cancelled|!|\(|\.\.\.)")
        for path in sorted((ROOT / ".github").rglob("*.yml")):
            for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for m in re.finditer(r"\$\{\{", line):
                    self.assertTrue(allowed.match(line, m.start()), f"{path.relative_to(ROOT)}:{no}: {line.strip()}")


if __name__ == "__main__":
    unittest.main()
