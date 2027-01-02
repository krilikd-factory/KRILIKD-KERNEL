"""Kernel file names say SukiSU Nova and carry a build stamp; every reader of them takes the new and
the old form."""
import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".github/scripts"
spec = importlib.util.spec_from_file_location("kernel_names", SCRIPTS / "kernel_names.py")
names = importlib.util.module_from_spec(spec)
spec.loader.exec_module(names)

BASE = "6.1.157-android14-2025-12"


def file_name(variant, tag="", stamp="20270102-0354", page="4k", sublevel="157"):
    """Runs the action's own script."""
    action = yaml.safe_load((ROOT / ".github/actions/extract-sublevel-file-name/action.yml").read_text())
    values = {"inputs.sublevel": sublevel, "inputs.kernel_version": "6.1", "inputs.android_version": "android14",
              "inputs.os_patch_level": "2025-12", "inputs.variant": variant, "inputs.page_size": page,
              "github.workspace": "/nowhere"}
    script = re.sub(r"\$\{\{ *([^}]+?) *\}\}", lambda m: values[m[1]], action["runs"]["steps"][0]["run"])
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out"
        env = dict(os.environ, GITHUB_ENV=str(Path(tmp) / "env"), GITHUB_OUTPUT=str(out),
                   INPUT_OS_PATCH_LEVEL="2025-12", KRILIKD_FILE_TAG=tag, KRILIKD_BUILD_STAMP=stamp)
        result = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True)
        if result.returncode:
            raise ValueError(result.stderr)
        return re.search(r"^file_name=(.*)$", out.read_text(), re.M)[1]


class FileName(unittest.TestCase):
    def test_nova_and_the_stamp_are_in_the_name(self):
        self.assertEqual(file_name("SukiSU-Ultra", "Ace5"), BASE + "-SukiSU-Nova-Ace5-20270102-0354")
        self.assertEqual(file_name("SukiSU-Ultra", page="16k"), BASE + "-SukiSU-Nova-16k-20270102-0354")
        self.assertEqual(file_name("KernelSU-Next"), BASE + "-KernelSU-Next-20270102-0354")
        self.assertEqual(file_name("NoRoot", stamp=""), BASE + "-NoRoot")
        with self.assertRaises(ValueError):
            file_name("NoRoot", stamp="today")

    def test_plain_removes_only_the_stamp(self):
        for end in ("-KRILIKD-AnyKernel3", "-KRILIKD-AnyKernel3.zip", "-BuildInfo", "-Pins", ""):
            self.assertEqual(names.plain(file_name("SukiSU-Ultra", "Ace5") + end), BASE + "-SukiSU-Nova-Ace5" + end)
            self.assertEqual(names.plain(BASE + "-SukiSU-Ultra" + end), BASE + "-SukiSU-Nova" + end)

    def test_the_group_build_takes_what_the_build_names(self):
        sys.path.insert(0, str(SCRIPTS))
        import asb_group_build as group
        for root, variant in (("SukiSU-Ultra", "SukiSU-Ultra"), ("KernelSU-Next", "KernelSU-Next"), ("No Root", "NoRoot")):
            for target in group.TARGET_ORDER:
                tag = group.ONEPLUS_SOURCE.get(target, ("", ""))[1]
                kernel = file_name(variant, tag) + "-KRILIKD-AnyKernel3"
                self.assertTrue(names.plain(kernel).endswith(group.kernel_artifact_suffix(target, root)), kernel)

    def test_the_stamp_is_set_before_the_name_is_made(self):
        steps = yaml.safe_load((ROOT / ".github/workflows/build.yml").read_text())["jobs"]
        steps = next(j["steps"] for j in steps.values() if any("extract-sublevel" in s.get("uses", "") for s in j["steps"]))
        order = [i for i, s in enumerate(steps) if "kernel_names.py stamp" in s.get("run", "") or "extract-sublevel" in s.get("uses", "")]
        self.assertEqual(len(order), 2)
        self.assertIn("kernel_names.py stamp", steps[order[0]]["run"])


class Stamp(unittest.TestCase):
    def test_a_run_has_its_start_in_moscow_time(self):
        run = {"created_at": "2027-01-01T23:54:13Z", "run_started_at": "2027-01-02T09:00:00Z", "display_title": "Build Kernels"}
        self.assertEqual(names.stamp("o/r", "5", api=lambda path: run), "20270102-0254")

    def test_kernels_of_one_group_build_share_its_stamp(self):
        def api(path):
            if path.endswith("/actions/runs/42/attempts/2"):
                return {"run_started_at": "2027-01-02T10:00:00Z"}
            return {"created_at": "2027-01-02T10:0%s:00Z" % path[-1], "display_title": "ASB-group-42-2-6.1.x-android14-KernelSU-Next"}
        self.assertEqual({names.stamp("o/r", n, api=api) for n in "567"}, {"20270102-1300"})

    def test_no_api_still_gives_a_stamp(self):
        def api(path):
            raise subprocess.CalledProcessError(1, "gh")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(names.stamp("o/r", "5", api=api, now=datetime(2027, 1, 2, tzinfo=timezone.utc)), "20270102-0300")


class Digest(unittest.TestCase):
    def test_build_info_of_a_stamped_nova_kernel_becomes_a_linked_card(self):
        for folder, in ((BASE + "-SukiSU-Nova-20270102-0354",), (BASE + "-SukiSU-Ultra",)):
            with self.subTest(folder), tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                info = tmp / "info" / (folder + "-BuildInfo")
                info.mkdir(parents=True)
                meta = {"kmi": "android14-6.1", "root": {"commit": "a" * 40},
                        "artifact_url": "https://api.github.com/repos/o/r/actions/artifacts/7/zip"}
                (info / "s.md").write_text("```json\n" + json.dumps(meta) + "\n```\n")
                subprocess.run([sys.executable, SCRIPTS / "assemble_digest_input.py", "--buildinfo-dir", tmp / "info",
                                "--jobs-out", tmp / "jobs", "--artifacts-out", tmp / "arts"], check=True, capture_output=True)
                self.assertEqual(json.loads((tmp / "jobs").read_text())[0]["name"],
                                 f"build-android14-6-1 (sukisu-ultra, SukiSU-Nova, {'a' * 40}) / {BASE} (SukiSU-Nova)")
                self.assertEqual(json.loads((tmp / "arts").read_text()), [{"name": folder + "-KRILIKD-AnyKernel3", "id": "7"}])


if __name__ == "__main__":
    unittest.main()
