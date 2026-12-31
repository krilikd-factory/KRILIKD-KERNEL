#!/usr/bin/env python3
"""The vendored security fixes: pinned files, the step order and the applier's decisions."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/security_fixes_apply.py"
PATCHES = ROOT / ".github/actions/security-fixes/patches"
FIX = "--- a/net/x.c\n+++ b/net/x.c\n@@ -1,3 +1,3 @@\n a\n-bad\n+good\n c\n"


class SecurityFixes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.tree, self.patches = self.tmp / "common", self.tmp / "patches"
        (self.tree / "net").mkdir(parents=True)

    def run_on(self, body="a\nbad\nc\n", sublevel=69, level=12, files=None, seal=True):
        (self.tree / "Makefile").write_text(f"VERSION = 6\nPATCHLEVEL = {level}\nSUBLEVEL = {sublevel}\n")
        (self.tree / "net/x.c").write_text(body)
        for kind in ("cve", "fixes"):
            (self.patches / "6.12" / kind).mkdir(parents=True, exist_ok=True)
        for name, text in (files or {"cve/0001-CVE-2026-1.patch": FIX}).items():
            (self.patches / "6.12" / name).write_text(text)
        if seal:
            (self.patches / "SHA256SUMS").write_text("".join(
                f"{hashlib.sha256(f.read_bytes()).hexdigest()}  ./{f.relative_to(self.patches)}\n"
                for f in sorted(self.patches.rglob("*")) if f.is_file() and f.name != "SHA256SUMS"))
        report = self.tmp / "report.json"
        report.unlink(missing_ok=True)
        proc = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.tree), str(self.patches),
                               "--report", str(report)], text=True, capture_output=True)
        return proc, json.loads(report.read_text())["patches"] if report.exists() else None

    def test_applies_once_and_then_reports_present(self):
        proc, result = self.run_on()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(result, {"0001-CVE-2026-1": "applied"})
        self.assertEqual((self.tree / "net/x.c").read_text(), "a\ngood\nc\n")
        self.assertEqual(self.run_on("a\ngood\nc\n")[1], {"0001-CVE-2026-1": "present"})

    def test_missing_fix_stops_a_released_sublevel_and_warns_elsewhere(self):
        proc, _ = self.run_on("other\n")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("0001-CVE-2026-1", proc.stderr)
        proc, result = self.run_on("other\n", sublevel=99)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("::warning::", proc.stdout)
        self.assertEqual(result, {"0001-CVE-2026-1": "missing"})

    def test_variants_and_markers(self):
        variant = {"cve/0001-CVE-2026-1.patch": FIX, "cve/0001-CVE-2026-1.v2.patch": FIX.replace(" c\n", " d\n")}
        self.assertEqual(self.run_on("a\nbad\nd\n", files=variant)[1], {"0001-CVE-2026-1": "applied"})
        for rule, body, want in (("fixed|^safe\\(", "safe(1)\n", "present"),
                                 ("requires|^feature$", "nothing\n", "not applicable")):
            kind, value = rule.split("|", 1)
            files = dict(variant, **{"cve/markers": f"# comment\n0001-CVE-2026-1|net/x.c|{kind}|{value}\n"})
            self.assertEqual(self.run_on(body, files=files)[1], {"0001-CVE-2026-1": want})
        files = dict(variant, **{"cve/markers": "0001-CVE-2026-1|net/x.c|must|^both$\n"})
        proc, _ = self.run_on(files=files)
        self.assertNotEqual(proc.returncode, 0)

    def test_changed_patch_and_other_family_are_refused(self):
        self.run_on()
        proc, _ = self.run_on(files={"cve/0001-CVE-2026-1.patch": FIX + "\n"}, seal=False)
        self.assertIn("SHA256SUMS", proc.stderr)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual((self.tree / "net/x.c").read_text(), "a\nbad\nc\n")
        self.assertNotEqual(self.run_on(level=18)[0].returncode, 0)

    def test_vendored_files_are_pinned(self):
        listed = dict(reversed(line.split("  ./")) for line in (PATCHES / "SHA256SUMS").read_text().splitlines())
        found = {str(f.relative_to(PATCHES)): hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in PATCHES.rglob("*") if f.is_file() and f.name != "SHA256SUMS"}
        self.assertEqual(found, listed)
        self.assertEqual({p.name for p in PATCHES.iterdir() if p.is_dir()}, {"6.1", "6.6", "6.12"})
        for path in found:
            self.assertNotIn("android-folder-names", path)

    def test_step_runs_before_susfs_and_the_features(self):
        build = (ROOT / ".github/workflows/build.yml").read_text()
        at = build.index("uses: ./.github/actions/security-fixes")
        self.assertLess(build.index("uses: ./.github/actions/oneplus-sm8650-boot-fixes"), at)
        for later in ("root-setup", "susfs\n", "networking", "nomount", "bore", "performance"):
            self.assertLess(at, build.index("uses: ./.github/actions/" + later))
        for family in ("android14-6.1", "android15-6.6", "android16-6.12"):
            self.assertIn(f"inputs.version == '{family}'", build[at - 250:at])
        self.assertIn("/security-fixes.json", build)


if __name__ == "__main__":
    unittest.main()
