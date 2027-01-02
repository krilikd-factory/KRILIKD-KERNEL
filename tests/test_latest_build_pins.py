import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / ".github" / "scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("latest_build_pins", SCRIPTS / "latest_build_pins.py")
latest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(latest)


class LatestPinsTest(unittest.TestCase):
    def test_selects_the_newest_successful_build_of_the_owners_manager(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            os.chdir(directory)
            try:
                Path(".github").mkdir()
                Path(".github/known-good.json").write_text(json.dumps({"a-1/KernelSU-Next": {"bbg_commit": "a" * 40, "root_commit": "b" * 40}}))
                Path(".github/device.json").write_text(json.dumps({"auto_root": "SukiSU-Nova"}))
                runs = [
                    {"databaseId": 3, "status": "completed", "conclusion": "failure"},
                    {"databaseId": 2, "status": "completed", "conclusion": "success"},
                    {"databaseId": 1, "status": "completed", "conclusion": "success"},
                ]

                def fake_gh(*args):
                    return runs if args[:2] == ("run", "list") else {
                        "artifacts": [{"name": "kernel-Pins", "expired": False}]}

                def download(args, **kwargs):
                    run_id = args[3]
                    folder = Path(args[args.index("--dir") + 1])
                    feature_set = "SUSFS"
                    (folder / "known-good-candidate.json").write_text(
                        json.dumps({"a-1/SukiSU-Ultra" if run_id == "1" else "a-1/KernelSU-Next": {
                            "feature_set": feature_set, "bbg_commit": "a" * 40, "root_commit": "c" * 40}}))
                    return type("Result", (), {"returncode": 0})()

                with patch.dict(os.environ, {"GITHUB_REPOSITORY": "owner/repo"}), \
                     patch.object(latest.update_check, "select_automatic_candidate_composition",
                                  return_value=("a-1/SukiSU-Nova", "SUSFS", {})), \
                     patch.object(latest, "gh", side_effect=fake_gh), \
                     patch.object(latest.subprocess, "run", side_effect=download):
                    self.assertEqual(latest.main(), 0)
                pins = json.loads(Path("latest-built-pins.json").read_text())
                self.assertEqual(pins["a-1/SukiSU-Nova"]["feature_set"], "SUSFS")
                self.assertEqual(pins["a-1/SukiSU-Nova"]["bbg_commit"], "a" * 40)
                self.assertEqual(pins["a-1/SukiSU-Nova"]["root_commit"], "c" * 40)
            finally:
                os.chdir(previous)


if __name__ == "__main__":
    unittest.main()
