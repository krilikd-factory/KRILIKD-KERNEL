"""The stock root manager reaches the build and the release (24.12.2026: KernelSU-Next's manager run
grew to 42 artifacts, the API returns 30 by default, and only the spoofed manager was left)."""
import os
import pathlib
import re
import subprocess
import tempfile
import unittest

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]

GH = r"""#!/bin/bash
# gh for the "Collect files" step: one run with only a spoofed manager, and the upstream run.
a="$*"
case "$a" in
  *"actions/runs/11/artifacts?"*) printf '%s\n' k-AnyKernel3 KernelSU_Next_v3.4.2-413-g32cfed95-spoofed_33768-release.apk ;;
  *"KernelSU-Next/actions/workflows/build-manager-ci.yml/runs?"*) case "$a" in *'startswith("32cfed95")'*) echo 77 ;; esac ;;
  *"KernelSU-Next/actions/runs/77/artifacts?per_page=100"*) echo 88 ;;
  *"KernelSU-Next/actions/artifacts/88/zip"*) cat "$FIX/up.zip" ;;
  *"actions/runs/11"*) echo '{"path":".github/workflows/main.yml","conclusion":"success"}' ;;
  "run download"*) case "$a" in *"spoofed_33768-release.apk"*) NAME=manager.apk ;; esac; while [ "$1" != --dir ]; do shift; done; mkdir -p "$2"; echo x > "$2/${NAME:-file}" ;;
  *) echo "unexpected gh $a" >&2; exit 9 ;;
esac
"""


def collect_step():
    data = yaml.safe_load((ROOT / ".github/workflows/release-group.yml").read_text(encoding="utf-8"))
    return next(s["run"] for s in data["jobs"]["release"]["steps"] if s.get("name") == "Collect files from the runs")


class ManagerArtifacts(unittest.TestCase):
    def test_every_run_artifact_list_asks_for_more_than_thirty(self):
        bad = []
        for path in (ROOT / ".github").rglob("*"):
            if path.suffix not in (".yml", ".py", ".sh"):
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if re.search(r"/runs/[^\s\"']*\}?/artifacts(?![/\w])(?!\?(per_page=100|name=))", line):
                    bad.append(f"{path.relative_to(ROOT)}:{n}")
        self.assertEqual(bad, [])

    def collect(self, upstream_name):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            (tmp / "bin").mkdir()
            (tmp / "bin/gh").write_text(GH, encoding="utf-8")
            (tmp / "bin/gh").chmod(0o755)
            (tmp / upstream_name).write_text("apk", encoding="utf-8")
            subprocess.run(["zip", "-q", "up.zip", upstream_name], cwd=tmp, check=True)
            work = tmp / "ws"
            work.mkdir()
            (work / "notes.md").write_text("n", encoding="utf-8")
            env = dict(os.environ, PATH=f"{tmp}/bin:{os.environ['PATH']}", FIX=str(tmp), RUN_IDS="11",
                       NOTES="notes.md", GITHUB_REPOSITORY="o/r", GITHUB_WORKSPACE=str(work))
            p = subprocess.run(["bash", "-c", collect_step()], cwd=work, env=env, capture_output=True, text=True)
            out = work / "out"
            return p, sorted(f.name for f in out.glob("*")) if out.is_dir() else []

    def test_stock_manager_of_the_same_commit_replaces_a_lone_spoofed_one(self):
        p, files = self.collect("KernelSU_Next_v3.4.2-413-g32cfed95_33768-release.apk")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(files, ["KernelSU_Next_v3.4.2-413-g32cfed95-spoofed_33768-release.apk",
                                 "KernelSU_Next_v3.4.2-413-g32cfed95_33768-release.apk", "SHA256SUMS.txt", "k-AnyKernel3.zip"])

    def test_another_version_is_refused(self):
        p, _ = self.collect("KernelSU_Next_v3.4.2-414-g32cfed95_33769-release.apk")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("upstream manager is not", p.stdout)


if __name__ == "__main__":
    unittest.main()
