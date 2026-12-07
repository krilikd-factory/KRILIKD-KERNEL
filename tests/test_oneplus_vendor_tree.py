#!/usr/bin/env python3
"""OnePlus SM8650 kernel/common links out of the tree (kernel/oplus_cpu -> vendor/oplus/kernel/cpu):
manifest selection, link -> project mapping, the materialize step and its workflow wiring.
First 13R build (run 47772859221) failed with init/Kconfig: can't open kernel/oplus_cpu/sched/Kconfig."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/oneplus_vendor_tree.py"
COMMON_REPO = "https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8650"
TOP_REPO = "https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8650"
MSM_REPO = "https://github.com/OnePlusOSS/android_kernel_oneplus_sm8650"
R13 = "oneplus/sm8650_b_16.0.0_oneplus_13r"
SUBJECT = ("Synchronize code for OnePlus CPH2645_16.0.10.600(EX01) CPH2647_16.0.10.600(EX01) "
           "CPH2691_16.0.10.600(EX01) Based on QCOM release TAG:{tag}")

spec = importlib.util.spec_from_file_location("oneplus_vendor_tree", SCRIPT)
vt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vt)


def git(tree: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(tree), *args], check=True, text=True,
                          capture_output=True).stdout.strip()


def manifest(branch: str, top_path: str = "./") -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <remote fetch="https://git.codelinaro.org/clo/la" name="clo-la"/>
  <remote fetch="https://github.com/OnePlusOSS" name="origin"/>
  <default remote="clo-la" revision="dummy_revision" sync-c="true" sync-tags="false"/>
  <project remote="origin" name="android_kernel_common_oneplus_sm8650" path="kernel_platform/common" revision="{branch}">
    <linkfile dest="kernel_platform/.source_date_epoch_dir" src="."/>
  </project>
  <project remote="origin" name="android_kernel_oneplus_sm8650" path="kernel_platform/msm-kernel" revision="{branch}"/>
  <project remote="origin" name="android_kernel_modules_and_devicetree_oneplus_sm8650" path="{top_path}" revision="{branch}"/>
  <project name="kernel_platform/prebuilts/build-tools" path="kernel_platform/prebuilts/build-tools" revision="cad7e11de82b3307000e09c9d539b2700bd17aea"/>
</manifest>
"""


def common_tree(ws: Path) -> Path:
    """kernel/common of the SM8650 OnePlus tree: the links of 7a7ae28e849b (07.12.2026)."""
    common = ws / "kernel/common"
    (common / "kernel/locking").mkdir(parents=True)
    (common / "drivers/soc/oplus").mkdir(parents=True)
    (common / "include").mkdir(parents=True)
    (common / "Makefile").write_text("VERSION = 6\nPATCHLEVEL = 1\nSUBLEVEL = 157\n")
    (common / "include/real.h").write_text("/* in-tree */\n")
    links = {
        "kernel/oplus_cpu": "../../../vendor/oplus/kernel/cpu",
        "kernel/locking/sa_common_struct.h": "../../../../vendor/oplus/kernel/cpu/sched/sched_assist/sa_common_struct.h",
        "kernel/locking/oplus_locking.c": "../../../../vendor/oplus/kernel/synchronize/oplus_locking.c",
        "drivers/soc/oplus/storage": "../../../../../vendor/oplus/kernel/storage",
        "include/inside.h": "real.h",       # a link that stays in the tree is the kernel's own
    }
    for link, target in links.items():
        os.symlink(target, common / link)
    git(common, "init", "-q")
    git(common, "config", "user.email", "test@example.invalid")
    git(common, "config", "user.name", "Test")
    git(common, "add", ".")
    git(common, "commit", "-qm", SUBJECT.format(tag="android14-6.1-2025-12_r24"))
    return common


def top_project(path: Path, subject: str) -> str:
    path.mkdir()
    git(path, "init", "-q", "--initial-branch=main")
    git(path, "config", "user.email", "test@example.invalid")
    git(path, "config", "user.name", "Test")
    files = {
        "vendor/oplus/kernel/cpu/Kconfig": "source \"kernel/oplus_cpu/sched/Kconfig\"\n",
        "vendor/oplus/kernel/cpu/sched/Kconfig": "config OPLUS_SCHED_TUNE\n\tbool \"tune\"\n",
        "vendor/oplus/kernel/cpu/sched/sched_assist/sa_common_struct.h": "/* sa */\n",
        "vendor/oplus/kernel/synchronize/oplus_locking.c": "/* locking */\n",
        "vendor/oplus/kernel/storage/Kconfig": "config OPLUS_FEATURE_STORAGE_IO_METRICS\n\tbool\n",
        "vendor/oplus/kernel/audio/big.c": "/* not linked from common: must not be fetched */\n",
        "vendor/qcom/opensource/huge/x.c": "/* not linked */\n",
    }
    for rel, text in files.items():
        (path / rel).parent.mkdir(parents=True, exist_ok=True)
        (path / rel).write_text(text)
    git(path, "add", ".")
    git(path, "commit", "-qm", subject)
    return git(path, "rev-parse", "HEAD")


class SelectTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dir = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_picks_the_file_that_checks_out_the_common_branch(self):
        (self.dir / "oneplus_13r_b.xml").write_text(manifest(R13))
        (self.dir / "oneplus_13r.xml").write_text(manifest("oneplus/sm8650_v_15.0.0_oneplus_13r"))
        (self.dir / "README.md").write_text("not a manifest")
        sel = vt.select(self.dir, COMMON_REPO + ".git", R13)
        self.assertEqual((sel["file"], sel["common_path"]), ("oneplus_13r_b.xml", "kernel_platform/common"))
        by_name = {p["name"]: p for p in sel["projects"]}
        # Only OnePlusOSS projects other than common; the clo-la prebuilts come from the AOSP manifest.
        self.assertEqual(set(by_name), {"android_kernel_oneplus_sm8650",
                                        "android_kernel_modules_and_devicetree_oneplus_sm8650"})
        top = by_name["android_kernel_modules_and_devicetree_oneplus_sm8650"]
        self.assertEqual((top["path"], top["repo"], top["revision"]), ("", TOP_REPO, R13))

    def test_missing_and_ambiguous_fail_closed(self):
        (self.dir / "a.xml").write_text(manifest("oneplus/sm8650_v_15.0.0_oneplus_13r"))
        with self.assertRaisesRegex(vt.Refusal, "oneplus_manifest_missing"):
            vt.select(self.dir, COMMON_REPO, R13)
        (self.dir / "b.xml").write_text(manifest(R13))
        (self.dir / "c.xml").write_text(manifest(R13, top_path="other"))
        with self.assertRaisesRegex(vt.Refusal, "oneplus_manifest_ambiguous"):
            vt.select(self.dir, COMMON_REPO, R13)
        (self.dir / "c.xml").write_text(manifest(R13))   # same projects twice is fine
        self.assertEqual(vt.select(self.dir, COMMON_REPO, R13)["file"], "b.xml")

    def test_cli_prints_reason(self):
        res = subprocess.run([sys.executable, "-I", str(SCRIPT), "select", "--manifest-dir", str(self.dir),
                              "--common-repo", COMMON_REPO, "--common-branch", R13],
                             text=True, capture_output=True, check=False)
        self.assertEqual(res.returncode, 3)
        self.assertIn("reason=oneplus_manifest_missing", res.stdout)


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.ws = Path(self.temp.name) / "ws"
        self.common = common_tree(self.ws)
        self.pins = [
            {"name": "android_kernel_oneplus_sm8650", "path": "kernel_platform/msm-kernel", "repo": MSM_REPO,
             "revision": R13, "commit": "1" * 40},
            {"name": "android_kernel_modules_and_devicetree_oneplus_sm8650", "path": "", "repo": TOP_REPO,
             "revision": R13, "commit": "2" * 40},
        ]

    def tearDown(self):
        self.temp.cleanup()

    def test_links_leaving_common_map_to_the_top_project(self):
        links = vt.escaping_links(self.common)
        self.assertEqual([l["link"] for l in links], [
            "drivers/soc/oplus/storage", "kernel/locking/oplus_locking.c",
            "kernel/locking/sa_common_struct.h", "kernel/oplus_cpu"])
        plan = vt.plan(self.common, "kernel_platform/common", self.pins)
        self.assertEqual(Path(plan["root"]), self.ws.resolve())
        targets = {l["link"]: (l["target"], l["project"]) for l in plan["links"]}
        self.assertEqual(targets["kernel/oplus_cpu"],
                         ("vendor/oplus/kernel/cpu", "android_kernel_modules_and_devicetree_oneplus_sm8650"))

    def test_longest_project_path_wins(self):
        self.assertEqual(vt.owner("kernel_platform/msm-kernel/x", self.pins)["name"], "android_kernel_oneplus_sm8650")
        self.assertEqual(vt.owner("vendor/oplus/kernel/cpu", self.pins)["name"],
                         "android_kernel_modules_and_devicetree_oneplus_sm8650")
        self.assertIsNone(vt.owner("vendor/x", self.pins[:1]))

    def test_a_link_inside_another_link_target_is_covered(self):
        got = vt.covering([("vendor/oplus/kernel/cpu/sched/sched_assist/sa_common_struct.h", "a"),
                           ("vendor/oplus/kernel/cpu", "b"), ("vendor/oplus/kernel/storage", "c")])
        self.assertEqual(got, [("vendor/oplus/kernel/cpu", "b"), ("vendor/oplus/kernel/storage", "c")])

    def test_link_above_the_manifest_root_is_refused(self):
        os.symlink("../../../../outside", self.common / "kernel/escape")
        with self.assertRaisesRegex(vt.Refusal, "oneplus_link_outside_manifest_root"):
            vt.plan(self.common, "kernel_platform/common", self.pins)

    def test_pins_must_be_oneplusoss_commits(self):
        with self.assertRaisesRegex(vt.Refusal, "oneplus_vendor_pins_invalid"):
            vt.load_pins(json.dumps([dict(self.pins[0], repo="https://example.invalid/x")]))
        with self.assertRaisesRegex(vt.Refusal, "oneplus_vendor_pins_invalid"):
            vt.load_pins(json.dumps([dict(self.pins[0], commit=R13)]))
        self.assertEqual(vt.load_pins(""), [])
        self.assertEqual(vt.load_pins(json.dumps(self.pins))[1]["path"], "")

    def test_release_tag(self):
        self.assertEqual(vt.release_tag(SUBJECT.format(tag="x")),
                         "Synchronize code for OnePlus CPH2645_16.0.10.600(EX01) CPH2647_16.0.10.600(EX01) "
                         "CPH2691_16.0.10.600(EX01)")
        self.assertEqual(vt.release_tag("Merge branch"), "")


class MaterializeTest(unittest.TestCase):
    """The build step against a local fake of the OnePlusOSS top project."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.ws = self.base / "ws"
        self.common = common_tree(self.ws)
        self.remote = self.base / "top-remote"
        self.commit = top_project(self.remote, SUBJECT.format(tag="kernel/build:AU_LINUX_KERNEL"))
        self.bin = self.base / "bin"
        self.bin.mkdir()
        real_git = shutil.which("git")
        (self.bin / "git").write_text(
            "#!/bin/bash\nargs=()\nfor a in \"$@\"; do\n"
            f"  case \"$a\" in {TOP_REPO}|{MSM_REPO}) a=\"$REAL_TOP\" ;; esac\n"
            "  args+=(\"$a\")\ndone\nexec \"" + real_git + "\" \"${args[@]}\"\n")
        (self.bin / "git").chmod(0o755)

    def tearDown(self):
        self.temp.cleanup()

    def pins(self, commit=None):
        return json.dumps([
            {"name": "android_kernel_oneplus_sm8650", "path": "kernel_platform/msm-kernel", "repo": MSM_REPO,
             "revision": R13, "commit": commit or self.commit},
            {"name": "android_kernel_modules_and_devicetree_oneplus_sm8650", "path": "", "repo": TOP_REPO,
             "revision": R13, "commit": commit or self.commit}])

    def run_tool(self, pins: str, common_path: str = "kernel_platform/common"):
        out = self.base / "oneplus-vendor-tree.json"
        res = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "materialize", "--common", "common", "--common-path", common_path,
             "--pins", pins, "--manifest-repo", "https://github.com/OnePlusOSS/kernel_manifest",
             "--manifest-commit", "3" * 40, "--manifest-file", "oneplus_13r_b.xml",
             "--work-dir", str(self.base / "work"), "--output", str(out)],
            cwd=self.ws / "kernel", text=True, capture_output=True, check=False,
            env={"PATH": f"{self.bin}:/usr/bin:/bin", "REAL_TOP": str(self.remote), "HOME": str(self.base)})
        return res, (json.loads(out.read_text()) if out.exists() else None)

    def test_places_exactly_the_linked_paths_and_records_them(self):
        res, prov = self.run_tool(self.pins())
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        # Kconfig can now open what init/Kconfig sources, through the link, as OnePlus lays it out.
        self.assertTrue((self.common / "kernel/oplus_cpu/sched/Kconfig").is_file())
        self.assertTrue((self.common / "kernel/oplus_cpu/Kconfig").is_file())   # not only the sa header
        self.assertTrue((self.common / "kernel/locking/sa_common_struct.h").is_file())
        self.assertTrue((self.common / "kernel/locking/oplus_locking.c").is_file())
        self.assertTrue((self.common / "drivers/soc/oplus/storage/Kconfig").is_file())
        self.assertTrue((self.ws / "vendor/oplus/kernel/cpu/sched/Kconfig").is_file())
        self.assertFalse((self.ws / "vendor/oplus/kernel/audio").exists())
        self.assertFalse((self.ws / "vendor/qcom").exists())
        # kernel/common itself is untouched (no stubs, no copies inside it).
        self.assertEqual(git(self.common, "status", "--porcelain"), "")
        self.assertEqual(prov["manifest"], {"repo": "https://github.com/OnePlusOSS/kernel_manifest",
                                            "commit": "3" * 40, "file": "oneplus_13r_b.xml"})
        used = {p["name"]: p for p in prov["projects"]}
        top = used["android_kernel_modules_and_devicetree_oneplus_sm8650"]
        self.assertTrue(top["used"])
        self.assertEqual(top["commit"], self.commit)
        self.assertFalse(used["android_kernel_oneplus_sm8650"]["used"])
        self.assertIs(prov["release_match"], True)
        self.assertEqual(len(prov["links"]), 4)

    def test_another_release_is_flagged(self):
        git(self.remote, "commit", "--allow-empty", "-qm",
            "Synchronize code for OnePlus CPH2691_16.0.11.700(EX01) Based on QCOM release TAG: x")
        res, prov = self.run_tool(self.pins(git(self.remote, "rev-parse", "HEAD")))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIs(prov["release_match"], False)
        self.assertIn("::warning title=OnePlus source::", res.stdout)

    def test_missing_path_in_the_pinned_commit_fails(self):
        git(self.remote, "rm", "-rq", "vendor/oplus/kernel/storage")
        git(self.remote, "commit", "-qm", "drop storage")
        res, _ = self.run_tool(self.pins(git(self.remote, "rev-parse", "HEAD")))
        self.assertEqual(res.returncode, 3)
        self.assertIn("reason=oneplus_vendor_path_missing", res.stdout)

    def test_links_without_pins_fail_closed(self):
        res, prov = self.run_tool("")
        self.assertEqual(res.returncode, 3)
        self.assertIn("reason=oneplus_vendor_pins_missing", res.stdout)
        self.assertIsNone(prov)

    def test_tree_without_links_needs_no_pins(self):
        # OnePlus 15 (SM8850): kernel/common has no links out of the tree and no manifest pins.
        for item in vt.escaping_links(self.common):
            os.unlink(self.common / item["link"])
        res, prov = self.run_tool("", common_path="")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual((prov["links"], prov["projects"]), ([], []))
        self.assertIn("no links outside the tree", res.stdout)

    def test_existing_workspace_path_is_not_overwritten(self):
        (self.ws / "vendor/oplus/kernel/cpu").mkdir(parents=True)
        res, _ = self.run_tool(self.pins())
        self.assertEqual(res.returncode, 3)
        self.assertIn("reason=oneplus_vendor_path_exists", res.stdout)


class WiringTest(unittest.TestCase):
    def test_catalog_has_the_manifest_for_sm8650_only(self):
        data = json.loads((ROOT / ".github/oneplus-devices.json").read_text())
        self.assertEqual(data["families"]["android14-6.1"]["manifest"],
                         {"repo": "https://github.com/OnePlusOSS/kernel_manifest", "branch": "oneplus/sm8650"})
        self.assertNotIn("manifest", data["families"]["android16-6.12"])   # OnePlus 15 unchanged

    def test_workspace_has_no_vendor_directory(self):
        # The manifest top is the workspace: vendor/ must stay free for OnePlus' files.
        self.assertFalse((ROOT / "vendor").exists())

    def test_download_places_the_files_after_the_swap(self):
        action = (ROOT / ".github/actions/download-kernel/action.yml").read_text()
        swap = action.index("- name: Swap kernel/common for the OnePlus source tree")
        place = action.index("- name: Place the OnePlus files kernel/common links to")
        self.assertLess(swap, place)
        self.assertLess(place, action.index("- name: Pin kernel/common to the known-good commit"))
        step = action[place:action.index("- name: Pin kernel/common to the known-good commit")]
        self.assertIn("if: env.KERNEL_SOURCE == 'oneplus'", step)
        self.assertIn("oneplus_vendor_tree.py\" materialize", step)
        self.assertIn('--pins "${OEM_VENDOR_PINS:-}"', step)
        self.assertIn('--common-path "${OEM_COMMON_PATH:-}"', step)
        self.assertIn("working-directory: ${{ github.workspace }}/kernel", step)

    def test_pins_travel_and_are_recorded(self):
        main = (ROOT / ".github/workflows/main.yml").read_text()
        self.assertIn("""--argjson oem_manifest "$OEM_MANIFEST_PINS" '$ARGS.named | del(.oem_manifest) + $oem_manifest'""",
                      main)
        resolver_text = (ROOT / ".github/scripts/resolve_source_and_known_good.sh").read_text()
        for arg in ("oem_manifest_repo", "oem_manifest_commit", "oem_manifest_file", "oem_common_path",
                    "oem_vendor_pins"):
            self.assertIn(f'--arg {arg} "$', resolver_text[resolver_text.index('OEM_MANIFEST_PINS="$(jq -cn'):])
        self.assertIn('OEM_VENDOR_PINS="$KG_OEM_VENDOR_PINS"', (ROOT / ".github/scripts/resolve_source_and_known_good.sh").read_text())
        build = (ROOT / ".github/workflows/build.yml").read_text()
        self.assertIn("OEM_VENDOR_PINS: ${{ fromJSON(inputs.extra_pins || '{}').oem_vendor_pins }}", build)
        self.assertIn("OEM_COMMON_PATH: ${{ fromJSON(inputs.extra_pins || '{}').oem_common_path }}", build)
        info = build[build.index("-BuildInfo"):build.index("- name: Record component pins")]
        self.assertIn("oneplus-vendor-tree.json", info)
        pins = build[build.index("- name: Record component pins"):build.index("- name: Upload component pins")]
        self.assertIn("oem_vendor_pins: $oem_vendor_pins", pins)
        self.assertIn("oem_manifest_commit: $oem_manifest_commit", pins)
        resolver = (ROOT / ".github/scripts/resolve_source_and_known_good.sh").read_text()
        self.assertIn("resolve_oneplus_manifest || return 1", resolver)
        self.assertIn("KG_OEM_VENDOR_PINS=", resolver)

    def test_failed_build_does_not_report_a_caps_mismatch(self):
        build = (ROOT / ".github/workflows/build.yml").read_text()
        step = build[build.index("- name: Write build identity"):build.index("- name: Upload Build Summary + Metadata")]
        reset = step.index('KRILIKD_CAPS_STACK_ID=""')
        self.assertLess(step.index('if [ -z "${KERNEL_LTO:-}" ]; then'), reset)
        self.assertLess(reset, step.index("build_identity.py"))


if __name__ == "__main__":
    unittest.main()
