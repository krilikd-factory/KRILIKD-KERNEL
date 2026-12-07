#!/usr/bin/env python3
"""kernel_source=oneplus for more than one phone: catalog, source/branch resolver, target-device
record, install guard models, KMI scope and workflow wiring (OnePlus 13R / Ace 5 on SM8650 6.1)."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".github/scripts"
RESOLVER = SCRIPTS / "resolve_source_and_known_good.sh"
CATALOG = ROOT / ".github/oneplus-devices.json"
SM8650 = "https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8650"
SM8850 = "https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8850"


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(tree: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(tree), *args], check=True, text=True,
                          capture_output=True).stdout.strip()


opdev = load("oneplus_device")
MANIFEST_REPO = "https://github.com/OnePlusOSS/kernel_manifest"


def manifest_xml(branch: str) -> str:
    """A OnePlusOSS kernel_manifest file shaped like oneplus_13r_b.xml (07.12.2026)."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <remote fetch="https://git.codelinaro.org/clo/la" name="clo-la"/>
  <remote fetch="https://github.com/OnePlusOSS" name="origin"/>
  <default remote="clo-la" revision="dummy_revision" sync-c="true" sync-tags="false"/>
  <project remote="origin" name="android_kernel_common_oneplus_sm8650" path="kernel_platform/common" revision="{branch}"/>
  <project remote="origin" name="android_kernel_oneplus_sm8650" path="kernel_platform/msm-kernel" revision="{branch}"/>
  <project remote="origin" name="android_kernel_modules_and_devicetree_oneplus_sm8650" path="./" revision="{branch}"/>
  <project remote="clo-la" name="kernel_platform/prebuilts/build-tools" path="kernel_platform/prebuilts/build-tools" revision="cad7e11de82b3307000e09c9d539b2700bd17aea"/>
</manifest>
"""


def device_tool(*args: str, stdin: str = "", device_json: Path | None = None) -> subprocess.CompletedProcess:
    extra = ["--device-json", str(device_json)] if device_json else []
    return subprocess.run([sys.executable, "-I", str(SCRIPTS / "oneplus_device.py"), *args, *extra],
                          input=stdin, text=True, capture_output=True, check=False)


class CatalogTest(unittest.TestCase):
    def test_catalog_shape_and_sm8650_phones(self):
        data = json.loads(CATALOG.read_text())
        self.assertEqual(data["families"]["android14-6.1"]["repo"], SM8650)
        self.assertEqual(data["families"]["android16-6.12"]["repo"], SM8850)
        self.assertEqual(data["families"]["android16-6.12"]["default_device"], "oneplus_15")
        # Several SM8650 phones share the family: a dispatch must name one.
        self.assertEqual(data["families"]["android14-6.1"]["default_device"], "")
        self.assertTrue(data["devices"]["oneplus_15"]["from_device_json"])
        r13 = data["devices"]["oneplus_13r"]
        self.assertEqual(r13["model"], "CPH2691")          # the 13R user's phone (ASB diagnostics)
        self.assertEqual(sorted(r13["models_also"]), ["CPH2645", "CPH2647"])
        self.assertEqual((r13["stock_sublevel"], r13["stock_patch_level"]), (157, "2025-12"))
        ace = data["devices"]["ace_5"]
        self.assertEqual(ace["model"], "PKG110")
        self.assertIn("oneplus/sm8650_*_oneplus_13r", ace["same_board_branch_match"])
        cat = opdev.load(CATALOG, ROOT / ".github/device.json")
        for key, dev in cat["devices"].items():
            opdev.validate(dev)
            self.assertEqual(dev["repo"], data["families"][dev["family"]]["repo"], key)

    def test_oneplus_15_still_comes_from_device_json(self):
        cat = opdev.load(CATALOG, ROOT / ".github/device.json")
        dev = cat["devices"]["oneplus_15"]
        device = json.loads((ROOT / ".github/device.json").read_text())
        self.assertEqual(dev["branch_match"], [device["oneplus_branch_match"]])
        self.assertEqual(dev["repo"], device["oneplus_kernel_repo"])
        self.assertEqual(dev["stock_sublevel"], device["stock_sublevel"])
        self.assertEqual(dev["model"], device["model"])


class BranchSelectionTest(unittest.TestCase):
    BRANCHES = """
        oneplus/sm8650_b_16.0.0_ace_3_pro oneplus/sm8650_b_16.0.0_ace_5 oneplus/sm8650_b_16.0.0_oneplus12
        oneplus/sm8650_b_16.0.0_oneplus_13r oneplus/sm8650_b_16.0.0_pad2 oneplus/sm8650_u_14.0.0_oneplus12
        oneplus/sm8650_v_15.0.0_oneplus12 oneplus/sm8650_v_15.0.0_oneplus_13r oneplus/sm8650_v_15.0.0_oneplus_ace5
        oneplus/sm8850_b_16.0.0_oneplus_15 oneplus/sm8850_b_16.0_oneplus_15t
    """

    def pick(self, family: str, device: str, branches: str = BRANCHES) -> subprocess.CompletedProcess:
        return device_tool("pick", "--family", family, "--device", device, stdin=branches)

    def test_newest_android_version_wins(self):
        self.assertEqual(self.pick("android14-6.1", "oneplus_13r").stdout.strip(), "oneplus/sm8650_b_16.0.0_oneplus_13r")
        self.assertEqual(self.pick("android14-6.1", "ace_5").stdout.strip(), "oneplus/sm8650_b_16.0.0_ace_5")
        self.assertEqual(self.pick("android14-6.1", "oneplus_12").stdout.strip(), "oneplus/sm8650_b_16.0.0_oneplus12")
        keys = sorted(["oneplus/sm8650_v_15.0.0_x", "oneplus/sm8650_b_16.0.0_x", "oneplus/sm8650_u_14.1.0_x",
                       "oneplus/sm8650_c_17.0.0_x"], key=opdev.branch_key)
        self.assertEqual([k.split("_")[1] for k in keys], ["u", "v", "b", "c"])

    def test_oneplus_15_pattern_is_unchanged(self):
        result = self.pick("android16-6.12", "oneplus_15")
        self.assertEqual(result.stdout.strip(), "oneplus/sm8850_b_16.0.0_oneplus_15")  # 15T is not taken

    def test_nothing_matching_fails_closed(self):
        result = self.pick("android14-6.1", "oneplus_13r", "oneplus/sm8650_b_16.0.0_ace_5\n")
        self.assertEqual(result.returncode, 3)
        self.assertIn("reason=oneplus_branch_unavailable", result.stdout)
        self.assertEqual(self.pick("android16-6.12", "oneplus_13r").returncode, 3)

    def test_selector_forms(self):
        cat = opdev.load(CATALOG, ROOT / ".github/device.json")
        dev, branch = opdev.resolve(cat, "android16-6.12", "")
        self.assertEqual((dev["key"], branch), ("oneplus_15", ""))
        dev, branch = opdev.resolve(cat, "android14-6.1", "ace_5:oneplus/sm8650_b_16.0.0_oneplus_13r")
        self.assertEqual((dev["key"], branch), ("ace_5", "oneplus/sm8650_b_16.0.0_oneplus_13r"))
        dev, branch = opdev.resolve(cat, "android14-6.1", "oneplus/sm8650_v_15.0.0_oneplus_ace5")
        self.assertEqual(dev["key"], "ace_5")
        for family, selector, reason in (
                ("android14-6.1", "", "oneplus_device_required"),
                ("android14-6.1", "pixel_8", "oneplus_device_required"),
                ("android14-6.1", "nope:oneplus/sm8650_b_16.0.0_oneplus_13r", "oneplus_device_unknown"),
                ("android16-6.12", "oneplus_13r", "oneplus_device_family_mismatch"),
                ("android15-6.6", "", "family_without_oneplus_source")):
            with self.assertRaises(opdev.Refusal) as ctx:
                opdev.resolve(cat, family, selector)
            self.assertEqual(str(ctx.exception), reason, selector)

    def test_same_board_branch_only_when_named(self):
        ok = device_tool("check-branch", "--family", "android14-6.1", "--device", "ace_5",
                         "--branch", "oneplus/sm8650_b_16.0.0_oneplus_13r", "--explicit-device")
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.assertEqual(ok.stdout.strip(), "oneplus/sm8650_*_oneplus_13r")
        self.assertEqual(device_tool("check-branch", "--family", "android14-6.1", "--device", "ace_5",
                                     "--branch", "oneplus/sm8650_b_16.0.0_oneplus_13r").returncode, 3)
        # The other direction is not a same-board rule: 13R never takes the Ace 5 tree.
        self.assertEqual(device_tool("check-branch", "--family", "android14-6.1", "--device", "oneplus_13r",
                                     "--branch", "oneplus/sm8650_b_16.0.0_ace_5", "--explicit-device").returncode, 3)

    def test_record_feeds_guard_and_preflight(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "target-device.json"
            result = device_tool("record", "--family", "android14-6.1", "--device", "oneplus_13r",
                                 "--branch", "oneplus/sm8650_b_16.0.0_oneplus_13r", "--output", str(out))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rec = json.loads(out.read_text())
        self.assertEqual(rec["model"], "CPH2691")
        self.assertEqual(rec["models_also"], ["CPH2645", "CPH2647"])
        self.assertEqual(rec["stock_kernel_family"], "android14-6.1")
        self.assertEqual(rec["oneplus_kernel_repo"], SM8650)
        self.assertEqual(rec["oneplus_branch_match"], "oneplus/sm8650_*_oneplus_13r")
        self.assertEqual((rec["stock_sublevel"], rec["stock_patch_level"]), (157, "2025-12"))
        # The artifact name carries the phone; OnePlus 15 names stay untagged.
        self.assertEqual(rec["file_tag"], "OnePlus13R")
        cat = opdev.load(CATALOG, ROOT / ".github/device.json")
        op15 = opdev.record(cat["devices"]["oneplus_15"], "android16-6.12", "6.12",
                            "oneplus/sm8850_b_16.0.0_oneplus_15", "oneplus/sm8850_*_oneplus_15")
        self.assertEqual(op15["file_tag"], "")
        action = (ROOT / ".github/actions/extract-sublevel-file-name/action.yml").read_text()
        self.assertIn('FILE_NAME="${FILE_NAME}-${TAG}"', action)


class ResolverTest(unittest.TestCase):
    """The resolver itself against a local fake of the OnePlusOSS SM8650 repository."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.remote = self.root / "remote"
        self.remote.mkdir()
        git(self.remote, "init", "-q", "--initial-branch=main")
        git(self.remote, "config", "user.email", "test@example.invalid")
        git(self.remote, "config", "user.name", "Test")
        self.branch("oneplus/sm8650_v_15.0.0_oneplus_13r", "118")
        self.branch("oneplus/sm8650_b_16.0.0_oneplus_13r", "157")
        self.branch("oneplus/sm8650_b_16.0.0_ace_5", "141")
        self.branch("oneplus/sm8650_b_16.0.0_bad_kernel_oneplus_13r_x", "157")
        (self.root / ".github/config").mkdir(parents=True)
        (self.root / ".github/device.json").write_text((ROOT / ".github/device.json").read_text())
        (self.root / ".github/known-good.json").write_text("{}\n")
        (self.root / ".github/config/android14-6.1.json").write_text(json.dumps({
            "include": [{"date": "2025-09", "sublevel": "145"}, {"date": "2025-12", "sublevel": "157"}]}))
        # The phone's repo manifest (OnePlusOSS/kernel_manifest) and the projects it names.
        self.vendor = self.root / "vendor-remote"
        self.vendor.mkdir()
        git(self.vendor, "init", "-q", "--initial-branch=main")
        git(self.vendor, "config", "user.email", "test@example.invalid")
        git(self.vendor, "config", "user.name", "Test")
        (self.vendor / "vendor/oplus/kernel/cpu/sched").mkdir(parents=True)
        (self.vendor / "vendor/oplus/kernel/cpu/sched/Kconfig").write_text("config OPLUS_SCHED_TUNE\n\tbool\n")
        git(self.vendor, "add", ".")
        git(self.vendor, "commit", "-qm", "vendor")
        git(self.vendor, "branch", "oneplus/sm8650_b_16.0.0_oneplus_13r")
        self.vendor_tip = git(self.vendor, "rev-parse", "HEAD")
        self.manifest = self.root / "manifest-remote"
        self.manifest.mkdir()
        git(self.manifest, "init", "-q", "--initial-branch=oneplus/sm8650")
        git(self.manifest, "config", "user.email", "test@example.invalid")
        git(self.manifest, "config", "user.name", "Test")
        (self.manifest / "oneplus_13r_b.xml").write_text(manifest_xml("oneplus/sm8650_b_16.0.0_oneplus_13r"))
        git(self.manifest, "add", ".")
        git(self.manifest, "commit", "-qm", "manifest")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        real_git = shutil.which("git")
        (self.bin / "git").write_text(
            "#!/bin/bash\nargs=()\nfor a in \"$@\"; do\n"
            "  [ \"$a\" != \"$FAKE_OEM_URL\" ] || a=\"$REAL_OEM_REMOTE\"\n"
            "  [ \"$a\" != \"$FAKE_MANIFEST_URL\" ] || a=\"$REAL_MANIFEST_REMOTE\"\n"
            "  case \"$a\" in https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_*|"
            "https://github.com/OnePlusOSS/android_kernel_oneplus_*) a=\"$REAL_VENDOR_REMOTE\" ;; esac\n"
            "  args+=(\"$a\")\ndone\nexec \"" + real_git + "\" \"${args[@]}\"\n")
        (self.bin / "git").chmod(0o755)

    def tearDown(self):
        self.temp.cleanup()

    def branch(self, name: str, sublevel: str, patchlevel: str = "1"):
        git(self.remote, "checkout", "-q", "-B", name)
        (self.remote / "Makefile").write_text(f"VERSION = 6\nPATCHLEVEL = {patchlevel}\nSUBLEVEL = {sublevel}\n")
        (self.remote / "BUILD.bazel").write_text("# Kleaf\n")
        (self.remote / "build.config.gki.aarch64").write_text("CLANG_VERSION=clang-test\n")
        (self.remote / "arch/arm64/configs").mkdir(parents=True, exist_ok=True)
        (self.remote / "arch/arm64/configs/gki_defconfig").write_text("CONFIG_SCHED_CLASS_EXT=y\n")
        git(self.remote, "add", ".")
        git(self.remote, "commit", "-qm", f"OnePlus kernel 6.{patchlevel}.{sublevel}")

    def run_resolver(self, requested: str, selector: str, kver: str = "6.1.x-android14", mode: str = "latest"):
        output = self.root / "github-output.txt"
        output.write_text("")
        env = {"PATH": f"{self.bin}:/usr/bin:/bin", "COMMIT_MODE": mode, "GITHUB_OUTPUT": str(output),
               "IN_KERNEL_SOURCE": requested, "IN_OS_PATCH_LEVEL": "2025-12", "IN_KVER": kver,
               "IN_ROOT": "KernelSU-Next", "IN_ONEPLUS_BRANCH": selector, "FAKE_OEM_URL": SM8650,
               "REAL_OEM_REMOTE": str(self.remote), "RUNNER_TEMP": str(self.root),
               "FAKE_MANIFEST_URL": MANIFEST_REPO, "REAL_MANIFEST_REMOTE": str(self.manifest),
               "REAL_VENDOR_REMOTE": str(self.vendor)}
        script = (f'set -euo pipefail; source "{RESOLVER}"; '
                  'echo "RESULT $KERNEL_SOURCE|$OEM_DEVICE|$OEM_BRANCH|$OEM_SUBLEVEL|$EFFECTIVE_OPL|$TARGET_MODEL|$TARGET_SOC"; '
                  'echo "MANIFEST $OEM_MANIFEST_REPO|$OEM_MANIFEST_COMMIT|$OEM_MANIFEST_FILE|$OEM_COMMON_PATH"; '
                  'echo "VENDORPINS $OEM_VENDOR_PINS"; echo "OEMCOMMIT $OEM_COMMIT"; '
                  'echo "EXTRA $(jq -cn --argjson m "$OEM_MANIFEST_PINS" \'$ARGS.named | del(.m) + $m\')"')
        result = subprocess.run(["bash", "-c", script], cwd=self.root, env=env, text=True,
                                capture_output=True, check=False)
        line = next((l for l in result.stdout.splitlines() if l.startswith("RESULT ")), "")
        self.manifest_line = next((l[9:] for l in result.stdout.splitlines() if l.startswith("MANIFEST ")), "")
        self.vendor_pins = next((l[11:] for l in result.stdout.splitlines() if l.startswith("VENDORPINS ")), "")
        self.oem_commit = next((l[10:] for l in result.stdout.splitlines() if l.startswith("OEMCOMMIT ")), "")
        self.extra = next((json.loads(l[6:]) for l in result.stdout.splitlines() if l.startswith("EXTRA ")), {})
        return result, output.read_text(), line[7:].split("|") if line else []

    def test_13r_takes_the_newest_157_branch(self):
        result, output, r = self.run_resolver("oneplus", "oneplus_13r")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(r, ["oneplus", "oneplus_13r", "oneplus/sm8650_b_16.0.0_oneplus_13r", "157",
                             "2025-12", "CPH2691", "sm8650"])
        self.assertIn("kernel_source_actual=oneplus", output)
        self.assertIn("oneplus_device=oneplus_13r", output)
        self.assertIn("effective_os_patch_level=2025-12", output)

    def test_13r_pins_the_manifest_projects_common_links_into(self):
        result, _, r = self.run_resolver("oneplus", "oneplus_13r")
        self.assertEqual(result.returncode, 0, result.stderr)
        repo, commit, name, common_path = self.manifest_line.split("|")
        self.assertEqual((repo, name, common_path), (MANIFEST_REPO, "oneplus_13r_b.xml", "kernel_platform/common"))
        self.assertEqual(commit, git(self.manifest, "rev-parse", "HEAD"))
        pins = {p["name"]: p for p in json.loads(self.vendor_pins)}
        top = pins["android_kernel_modules_and_devicetree_oneplus_sm8650"]
        self.assertEqual((top["path"], top["commit"]), ("", self.vendor_tip))
        self.assertEqual(top["revision"], "oneplus/sm8650_b_16.0.0_oneplus_13r")
        self.assertEqual(pins["android_kernel_oneplus_sm8650"]["path"], "kernel_platform/msm-kernel")
        self.assertNotIn("android_kernel_common_oneplus_sm8650", pins)   # that is OEM_COMMIT
        self.assertEqual(self.oem_commit, git(self.remote, "rev-parse", "oneplus/sm8650_b_16.0.0_oneplus_13r"))
        # What main.yml merges into extra_pins (build.yml reads these keys).
        self.assertEqual(set(self.extra), {"oem_manifest_repo", "oem_manifest_commit", "oem_manifest_file",
                                           "oem_common_path", "oem_vendor_pins"})
        self.assertEqual(json.loads(self.extra["oem_vendor_pins"]), json.loads(self.vendor_pins))
        # Ace 5 on the 13R branch finds the 13R manifest file (the one checking that branch out).
        result, _, _ = self.run_resolver("oneplus", "ace_5:oneplus/sm8650_b_16.0.0_oneplus_13r")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.manifest_line.split("|")[2], "oneplus_13r_b.xml")

    def test_known_good_keeps_the_vendor_commits_of_its_tree(self):
        kg_pins = [{"name": "android_kernel_modules_and_devicetree_oneplus_sm8650", "path": "",
                    "repo": "https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8650",
                    "revision": "oneplus/sm8650_b_16.0.0_oneplus_13r", "commit": "a" * 40}]
        (self.root / ".github/known-good.json").write_text(json.dumps({
            "android14-6.1-2025-12/KernelSU-Next+oneplus": {
                "root_commit": "b" * 40, "kernel_source_commit": "c" * 40, "from_run": "test",
                "oem_vendor_pins": kg_pins, "oem_manifest_commit": "d" * 40,
                "oem_manifest_file": "oneplus_13r_b.xml"}}))
        result, _, _ = self.run_resolver("oneplus", "oneplus_13r", mode="known-good")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.vendor_pins), kg_pins)
        self.assertEqual(self.manifest_line.split("|")[1], "d" * 40)
        self.assertEqual(self.oem_commit, "c" * 40)
        # A known-good set from before the manifest pins: current tips, loudly.
        (self.root / ".github/known-good.json").write_text(json.dumps({
            "android14-6.1-2025-12/KernelSU-Next+oneplus": {
                "root_commit": "b" * 40, "kernel_source_commit": "c" * 40, "from_run": "test"}}))
        result, _, _ = self.run_resolver("oneplus", "oneplus_13r", mode="known-good")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.vendor_pins)[1]["commit"], self.vendor_tip)
        self.assertIn("has no OnePlus manifest project pins", result.stdout)

    def test_branch_without_a_manifest_file_is_refused(self):
        (self.manifest / "oneplus_13r_b.xml").write_text(manifest_xml("oneplus/sm8650_v_15.0.0_oneplus_13r"))
        git(self.manifest, "commit", "-qam", "older release only")
        result, output, _ = self.run_resolver("oneplus", "oneplus_13r")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("oneplus_manifest_missing", result.stdout + result.stderr)
        self.assertNotIn("kernel_source_actual=oneplus", output)

    def test_ace_5_own_tree_is_older_than_stock_and_refused(self):
        result, output, _ = self.run_resolver("oneplus", "ace_5")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("oneplus_source_older_than_stock", result.stderr + result.stdout)
        self.assertNotIn("kernel_source_actual=oneplus", output)

    def test_ace_5_with_the_named_13r_branch(self):
        result, _, r = self.run_resolver("oneplus", "ace_5:oneplus/sm8650_b_16.0.0_oneplus_13r")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(r[:4], ["oneplus", "ace_5", "oneplus/sm8650_b_16.0.0_oneplus_13r", "157"])
        self.assertEqual(r[5:], ["PKG110", "sm8650"])

    def test_explicit_old_branch_is_refused(self):
        result, _, _ = self.run_resolver("oneplus", "oneplus_13r:oneplus/sm8650_v_15.0.0_oneplus_13r")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("oneplus_source_older_than_stock", result.stdout + result.stderr)

    def test_makefile_of_another_family_is_refused(self):
        self.branch("oneplus/sm8650_c_17.0.0_oneplus_13r", "160", patchlevel="12")
        result, _, _ = self.run_resolver("oneplus", "oneplus_13r")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("oneplus_makefile_family_mismatch", result.stdout + result.stderr)

    def test_6_1_needs_a_named_phone(self):
        result, _, _ = self.run_resolver("oneplus", "")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("oneplus_device_required", result.stdout + result.stderr)
        # auto without a phone keeps the previous AOSP behaviour for 6.1 ...
        result, output, r = self.run_resolver("auto", "")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("kernel_source_fallback_reason=family_not_oneplus15_stock", output)
        self.assertEqual(r[0], "aosp")
        self.assertEqual(r[5], json.loads((ROOT / ".github/device.json").read_text())["model"])
        # ... and an ASB group marker is not a phone name.
        result, output, _ = self.run_resolver("auto", "ASB-group-123")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("kernel_source_actual=aosp", output)

    def test_group_marker_carries_the_phone_after_the_at_sign(self):
        # asb_group_build.py: the run is named after the whole value, the phone follows "@".
        result, output, r = self.run_resolver("oneplus", "ASB-group-42-1-6.1.x-android14-KernelSU-Next-OnePlus13R@oneplus_13r")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(r[:4], ["oneplus", "oneplus_13r", "oneplus/sm8650_b_16.0.0_oneplus_13r", "157"])
        self.assertIn("oneplus_device=oneplus_13r", output)
        # A marker without a phone still names no phone: OnePlus source for 6.1 needs one.
        result, _, _ = self.run_resolver("oneplus", "ASB-group-42-1-6.1.x-android14-KernelSU-Next")
        self.assertNotEqual(result.returncode, 0)

    def test_auto_with_a_named_6_1_phone_never_falls_back_to_aosp(self):
        result, output, r = self.run_resolver("auto", "oneplus_13r")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(r[0], "oneplus")
        result, output, _ = self.run_resolver("auto", "ace_5")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("AOSP GKI is not a fallback", result.stderr)
        self.assertNotIn("kernel_source_actual=aosp", output)

    def test_phone_of_another_family_is_refused(self):
        result, _, _ = self.run_resolver("oneplus", "oneplus_13r", kver="6.12.x-android16")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("oneplus_device_family_mismatch", result.stdout + result.stderr)


class GuardAndScopeTest(unittest.TestCase):
    def load_rebrand(self):
        text = (ROOT / ".github/actions/setup-build-environment/action.yml").read_text(encoding="utf-8")
        source = textwrap.dedent(
            text.split("# KRILIKD_REBRAND_BEGIN", 1)[1].split("# KRILIKD_REBRAND_END", 1)[0]).strip() + "\n"
        module = types.ModuleType("rebrand_guard_oneplus")
        exec(compile(source, "rebrand", "exec"), module.__dict__)
        return module

    def run_guard(self, models, model, vermagic):
        guard = self.load_rebrand().install_guard("android14-6.1.157", "oneplus", models)
        with tempfile.TemporaryDirectory() as d:
            dlkm = Path(d) / "vendor_dlkm"
            dlkm.mkdir()
            (dlkm / "a.ko").write_bytes(b"\0vermagic=" + vermagic.encode() + b" SMP preempt mod_unload aarch64\0")
            body = (guard.replace("/vendor_dlkm/lib/modules", str(dlkm)).replace("/vendor/lib/modules", str(dlkm))
                    .replace("/sdcard/krilikd-force", str(Path(d) / "force")))
            script = ('ui_print() { for l in "$@"; do echo "$l"; done; }\nabort() { echo "ABORT $1"; exit 1; }\n'
                      'getprop() { case "$1" in ro.product.model) echo "$T_MODEL" ;; esac; }\n'
                      'kernel_version="6.1.157-android14-11-o-gaf313efe1149"\nZIPFILE=/sdcard/KRILIKD.zip\n'
                      + body + "\necho FLASHED\n")
            return subprocess.run(["sh", "-c", script], text=True, capture_output=True, check=False,
                                  env={"PATH": os.environ["PATH"], "T_MODEL": model})

    def test_13r_record_models_reach_the_guard(self):
        cat = opdev.load(CATALOG, ROOT / ".github/device.json")
        rec = opdev.record(cat["devices"]["oneplus_13r"], "android14-6.1", "6.1",
                           "oneplus/sm8650_b_16.0.0_oneplus_13r", "oneplus/sm8650_*_oneplus_13r")
        models = [rec["model"]] + rec["models_also"]   # what the rebrand main() reads
        self.assertIn("FLASHED", self.run_guard(models, "CPH2691", "6.1.157-android14-11").stdout)
        stop = self.run_guard(models, "CPH2745", "6.1.157-android14-11")
        self.assertIn("[STOP]", stop.stdout)
        # Firmware built for a newer 6.1 than the OnePlus tree: a stop on a device build.
        newer = self.run_guard(models, "CPH2691", "6.1.160-android14-11")
        self.assertIn("The firmware is built for 6.1.160", newer.stdout)
        self.assertNotIn("FLASHED", newer.stdout)

    def test_kmi_scope_for_a_catalog_phone(self):
        kmi = load("kmi_compatibility")
        policy = kmi.load_policy(ROOT / ".github/device-kmi-policy.json")
        cat = opdev.load(CATALOG, ROOT / ".github/device.json")
        rec = opdev.record(cat["devices"]["oneplus_13r"], "android14-6.1", "6.1",
                           "oneplus/sm8650_b_16.0.0_oneplus_13r", "oneplus/sm8650_*_oneplus_13r")
        report = kmi.evaluate(kmi.device_policy(policy, rec, "oneplus"), "android14-6.1", "oneplus")
        self.assertEqual(report["classification"], "stock_kmi_family")
        self.assertEqual(report["model"], "CPH2691")
        self.assertFalse(report["allow_cross_family_flash"])
        with self.assertRaises(ValueError):   # still fail-closed to the phone's own family
            kmi.evaluate(kmi.device_policy(policy, rec, "oneplus"), "android16-6.12", "oneplus")
        # OnePlus 15 and AOSP builds keep the committed policy.
        self.assertIs(kmi.device_policy(policy, rec, "aosp"), policy)
        op15 = opdev.record(cat["devices"]["oneplus_15"], "android16-6.12", "6.12",
                            "oneplus/sm8850_b_16.0.0_oneplus_15", "oneplus/sm8850_*_oneplus_15")
        self.assertIs(kmi.device_policy(policy, op15, "oneplus"), policy)


class WorkflowWiringTest(unittest.TestCase):
    def test_build_job_writes_and_uses_the_target_device(self):
        build = (ROOT / ".github/workflows/build.yml").read_text()
        step = build.split("- name: Select target device", 1)[1].split("- name:", 1)[0]
        self.assertIn("oneplus_device.py record", step)
        self.assertIn("KRILIKD_DEVICE_JSON=$TARGET", step)
        self.assertIn('[ "$OEM_SUBLEVEL" != "${{ inputs.sublevel }}" ]', step)
        self.assertLess(build.index("- name: Select target device"), build.index("- name: Setup Build Environment"))
        self.assertEqual(build.count('--device-file "${KRILIKD_DEVICE_JSON:-.github/device.json}"'), 2)
        self.assertIn("${{ github.workspace }}/target-device.json", build)
        self.assertIn("oem_device: $oem_device, source_sublevel: $oem_sublevel", build)
        action = (ROOT / ".github/actions/setup-build-environment/action.yml").read_text()
        self.assertIn('--device-json "${KRILIKD_DEVICE_JSON:-${{ github.workspace }}/.github/device.json}"', action)

    def test_main_passes_the_phone_and_drops_susfs_without_kernelsu(self):
        main = (ROOT / ".github/workflows/main.yml").read_text()
        self.assertIn('--arg oem_device "$OEM_DEVICE"', main)
        self.assertIn('--arg oem_sublevel "$OEM_SUBLEVEL"', main)
        self.assertIn('--arg device "$TARGET_MODEL"', main)
        compose = main.split("- name: Compose requested feature set", 1)[1].split("- name:", 1)[0]
        drop = compose.index('[ "${{ inputs.root_flavor }}" = "No Root" ]')
        self.assertLess(drop, compose.index('[ "$F_SUSFS" = "true" ] && FEATURES='))
        self.assertIn("oneplus_13r | ace_5 | oneplus_12", main)


if __name__ == "__main__":
    unittest.main()
