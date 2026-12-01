"""Reviewed BBG pins for families without a boot-attested set of their own."""
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / ".github/bbg-reviewed-pins.json"
RESOLVER = ROOT / ".github/scripts/resolve_source_and_known_good.sh"
KNOWN_GOOD = ROOT / ".github/known-good.json"


def fragment():
    text = RESOLVER.read_text()
    start = text.index("# A family without a boot-attested set")
    end = text.index('echo "pin_bbg_commit=${KG_BBG}"', start)
    return text[start:end]


def resolve(kver, channel="stable", mode="latest", kg_bbg=""):
    with tempfile.TemporaryDirectory() as tmp:
        script = 'KG_BBG="$KG_IN"\n' + fragment() + '\nprintf "\\nRESULT=%s" "$KG_BBG"'
        env = dict(os.environ, COMMIT_MODE=mode, IN_PATCH_CHANNEL=channel, IN_KVER=kver,
                   KG_IN=kg_bbg, GITHUB_OUTPUT=str(Path(tmp) / "out"))
        return subprocess.run(["bash", "-c", script], cwd=ROOT, env=env, check=True,
                              capture_output=True, text=True).stdout.rsplit("RESULT=", 1)[1]


class BbgReviewedPinsTest(unittest.TestCase):
    def test_pins_come_from_a_boot_attested_set(self):
        pins = json.loads(PINS.read_text())
        kg = json.loads(KNOWN_GOOD.read_text())
        entries = {k: v for k, v in pins.items() if not k.startswith("_")}
        self.assertTrue(entries)
        for family, pin in entries.items():
            self.assertRegex(family, r"^android\d+-\d+\.\d+$")
            self.assertRegex(pin["bbg_commit"], r"^[0-9a-f]{40}$")
            src = kg[pin["from"]]
            self.assertIn(src["device_validation"]["status"], ("boot_attested_only", "validated"))
            self.assertEqual(src["bbg_commit"], pin["bbg_commit"])
            self.assertEqual(pin["on_this_family"], "compile_checked_only")

    def test_stable_latest_uses_the_pin(self):
        self.assertEqual(resolve("6.6.x-android15"), "028ff7fd509e2104596da7cc1ef8e6ce2a0c9082")
        self.assertEqual(resolve("6.1.x-android14"), "028ff7fd509e2104596da7cc1ef8e6ce2a0c9082")

    def test_still_fails_closed_elsewhere(self):
        self.assertEqual(resolve("5.15.x-android14"), "")          # no pin: the BBG action refuses
        self.assertEqual(resolve("6.6.x-android15", channel="candidate"), "")
        self.assertEqual(resolve("6.6.x-android15", mode="known-good"), "")

    def test_known_good_set_wins(self):
        self.assertEqual(resolve("6.6.x-android15", kg_bbg="a" * 40), "a" * 40)

    def test_fallback_runs_after_the_known_good_rule(self):
        text = RESOLVER.read_text()
        self.assertLess(text.index("BBG_REVIEWED="), text.index("bbg-reviewed-pins.json"))
        self.assertLess(text.index("bbg-reviewed-pins.json"), text.index('echo "pin_bbg_commit=${KG_BBG}"'))


if __name__ == "__main__":
    unittest.main()
