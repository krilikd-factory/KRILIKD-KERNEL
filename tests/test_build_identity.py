"""build-identity.json: stack_id, LTO and AutoFDO for each kernel build (stack plan N4)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github/scripts"))
import build_identity as bi  # noqa: E402

BASE = {"root_commit": "a" * 40, "susfs_commit": "b" * 40, "bbg_commit": "c" * 40,
        "feature_set": "SUSFS+BBG+BORE", "lto": "NONE", "autofdo": "gki-profile",
        "patch_channel": "stable", "kernel_source": "aosp"}


class BuildIdentityTest(unittest.TestCase):
    def test_same_stack_same_id(self):
        self.assertEqual(bi.build(BASE)["stack_id"], bi.build(dict(BASE, from_run="x"))["stack_id"])

    def test_every_stack_input_changes_the_id(self):
        base = bi.build(BASE)["stack_id"]
        self.assertRegex(base, r"^k-[0-9a-f]{12}$")
        for k, v in (("bbg_commit", "d" * 40), ("feature_set", "SUSFS+BBG"), ("lto", "CLANG_THIN"),
                     ("autofdo", "none"), ("root_commit", "e" * 40), ("patch_channel", "candidate")):
            self.assertNotEqual(bi.build(dict(BASE, **{k: v}))["stack_id"], base, k)

    def test_values_are_normalised(self):
        out = bi.build(dict(BASE, lto="thin", autofdo="maybe", susfs_commit="abc"))
        self.assertEqual((out["lto"], out["autofdo"], out["susfs_commit"]), ("unknown", "unknown", ""))
        self.assertEqual(bi.build(dict(BASE, lto="clang_full"))["lto"], "CLANG_FULL")

    def test_autofdo_state(self):
        self.assertEqual(bi.autofdo_state("AutoFDO: kernel_aarch64 already uses a profile", True), "gki-profile")
        self.assertEqual(bi.autofdo_state("AutoFDO: kernel_aarch64 now built with x", True), "gki-profile")
        self.assertEqual(bi.autofdo_state("AutoFDO: ... not in this tree, skipped", True), "none")
        self.assertEqual(bi.autofdo_state("", False), "off")

    def test_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "id.json"
            args = [sys.executable, "-I", str(ROOT / ".github/scripts/build_identity.py"), "--output", str(out)]
            for k, v in BASE.items():
                args += ["--set", f"{k}={v}"]
            subprocess.run(args, check=True, capture_output=True)
            d = json.loads(out.read_text())
            self.assertEqual(d["schema"], 1)
            self.assertEqual(d["stack_id"], bi.build(BASE)["stack_id"])

    def test_workflow_wiring(self):
        build = (ROOT / ".github/workflows/build.yml").read_text()
        perf = (ROOT / ".github/actions/performance/action.yml").read_text()
        self.assertIn("build_identity.py --output", build)
        self.assertIn("${{ github.workspace }}/build-identity.json", build)
        self.assertIn("stack_id: $stack_id", build)
        self.assertIn("autofdo: $autofdo", build)
        self.assertIn("KERNEL_AUTOFDO=gki-profile", perf)
        self.assertLess(build.index("- name: Write build identity"), build.index("- name: Upload Build Summary + Metadata"))
        self.assertLess(build.index("- name: Write build identity"), build.index("- name: Record component pins"))


if __name__ == "__main__":
    unittest.main()
