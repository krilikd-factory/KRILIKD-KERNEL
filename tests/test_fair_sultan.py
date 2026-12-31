#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / ".github/actions/fair-sultan/patches"
PATCHES = {
    12: "05576e1b304836be3f50ab908394787e7e2c6bc3cf8925deeadef738feed7880",
    "12.38": "26e32645c94cb9d2ec1e7a7020f9a765c1f8e3ebc1ddbe49492a22eb93c24546",
    6: "4e0876bd5bf7a815faad03c1ce8ed3794a7ceaf10ba6bb0f3d9d41daa1d22508",
    1: "af68a70f3e881c486b14f99e31966b6513f69bab54809f2d0b4971f84c119acb",
}


def patch_for(level):
    return DIR / f"0001-linux6.{level}-fair-sultan.patch"


class FairSultan(unittest.TestCase):
    def test_reviewed_patch_touches_only_fair_and_pelt(self):
        for level, digest in PATCHES.items():
            with self.subTest(level=level):
                raw = patch_for(level).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
                text = raw.decode()
                self.assertIn("#define LOAD_AVG_PERIOD 16", text)
                self.assertIn("#define LOAD_AVG_MAX 24130", text)
                self.assertIn("-\tstruct sched_domain *sd = env->sd;", text)
                self.assertNotIn("/lib/modules", text)
                paths = {line[6:] for line in text.splitlines() if line.startswith("--- a/")}
                self.assertEqual(paths, {"kernel/sched/fair.c", "kernel/sched/sched-pelt.h"})

    def test_fail_closed_apply_and_wiring(self):
        script = (ROOT / ".github/scripts/fair_sultan_apply.sh").read_text()
        self.assertIn('git apply --check "$PATCH"', script)
        self.assertIn('git apply "$PATCH"', script)
        self.assertNotIn("|| true", script)
        self.assertNotIn("patch -p", script)
        action = (ROOT / ".github/actions/fair-sultan/action.yml").read_text()
        self.assertIn("sha256sum", action)
        self.assertIn("fair_sultan_apply.sh", action)
        build = (ROOT / ".github/workflows/build.yml").read_text()
        self.assertIn("uses: ./.github/actions/fair-sultan", build)
        self.assertIn("contains(inputs.feature_set, 'FAIR')", build)
        step = build[build.index("- name: Apply Sultan sched/fair"):]
        step = step[:step.index("- name: ", 10)]
        for version in ("android16-6.12", "android15-6.6", "android14-6.1"):
            self.assertIn(f"inputs.version == '{version}'", step)

    def test_apply_rejects_another_kernel_before_touching_tree(self):
        for level, patch, message in ((18, 12, "wired for Linux 6.12, 6.6 and 6.1 only"), (6, 1, "is not the patch for 6.6"),
                                      (1, 12, "is not the patch for 6.1"), (12, 6, "is not the patch for 6.12"),
                                      ("12\nSUBLEVEL = 38", 12, "is not the patch for 6.12.38"), ("12\nSUBLEVEL = 69", "12.38", "is not the patch for 6.12")):
            with self.subTest(level=level, patch=patch), tempfile.TemporaryDirectory() as td:
                tree = Path(td)
                (tree / "kernel" / "sched").mkdir(parents=True)
                (tree / "kernel" / "sched" / "fair.c").write_text("unchanged\n")
                (tree / "kernel" / "sched" / "sched-pelt.h").write_text("#define LOAD_AVG_PERIOD 32\n")
                (tree / "Makefile").write_text(f"VERSION = 6\nPATCHLEVEL = {level}\n")
                proc = subprocess.run(
                    ["bash", str(ROOT / ".github/scripts/fair_sultan_apply.sh"), str(tree), str(patch_for(patch))],
                    text=True, capture_output=True, env=dict(os.environ),
                )
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn(message, proc.stderr)
                self.assertEqual((tree / "kernel" / "sched" / "fair.c").read_text(), "unchanged\n")


if __name__ == "__main__":
    unittest.main()
