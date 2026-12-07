"""Reviewed BBG pins for families without a boot-attested set of their own."""
import json
import os
import re
import subprocess
import tempfile
import unittest
import unittest.mock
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


CANDIDATES = ROOT / ".github/bbg-candidate-pins.json"


def candidate_fragment():
    text = RESOLVER.read_text()
    start = text.index("# The update-check candidate (dispatched by github-actions[bot]")
    end = text.index('echo "pin_bbg_commit=${KG_BBG}"', start)
    return text[start:end]


def resolve(kver, channel="stable", mode="latest", kg_bbg="", release="", actor="", frag=None, branch=""):
    with tempfile.TemporaryDirectory() as tmp:
        script = 'KG_BBG="$KG_IN"\n' + (frag or fragment)() + '\nprintf "\\nRESULT=%s" "$KG_BBG"'
        env = dict(os.environ, COMMIT_MODE=mode, IN_PATCH_CHANNEL=channel, IN_KVER=kver,
                   KG_IN=kg_bbg, IN_RELEASE_TYPE=release, IN_BUILD_ACTOR=actor, IN_ONEPLUS_BRANCH=branch,
                   GITHUB_OUTPUT=str(Path(tmp) / "out"))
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
        self.assertEqual(resolve("6.12.x-android16"), "028ff7fd509e2104596da7cc1ef8e6ce2a0c9082")  # 6.12.38 / 2025-09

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


class BbgCandidatePinsTest(unittest.TestCase):
    """The update-check candidate carries a reviewed newer BBG; nothing else does."""
    ATTESTED = "028ff7fd509e2104596da7cc1ef8e6ce2a0c9082"

    def cand(self, **kw):
        kw.setdefault("kg_bbg", self.ATTESTED)
        return resolve("6.12.x-android16", frag=candidate_fragment, **kw)

    def test_entries_are_reviewed_full_shas_newer_than_attested(self):
        pins = json.loads(CANDIDATES.read_text())
        kg = json.loads(KNOWN_GOOD.read_text())
        for family, pin in {k: v for k, v in pins.items() if not k.startswith("_")}.items():
            self.assertRegex(family, r"^android\d+-\d+\.\d+$")
            self.assertRegex(pin["bbg_commit"], r"^[0-9a-f]{40}$")
            self.assertRegex(pin["reviewed"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertTrue(pin["review"])
            self.assertNotEqual(pin["bbg_commit"], pin["replaces"])

    def test_update_check_candidate_takes_it(self):
        want = json.loads(CANDIDATES.read_text())["android16-6.12"]["bbg_commit"]
        self.assertEqual(self.cand(release="CI", actor="github-actions[bot]"), want)

    def test_everything_else_keeps_the_attested_bbg(self):
        a = self.ATTESTED
        self.assertEqual(self.cand(release="CI", actor="owner"), a)            # the owner's own builds
        self.assertEqual(self.cand(release="Release", actor="github-actions[bot]"), a)
        self.assertEqual(self.cand(release="Pre-Release", actor="github-actions[bot]"), a)
        self.assertEqual(self.cand(release="CI", actor="github-actions[bot]", mode="known-good"), a)
        self.assertEqual(self.cand(release="CI", actor="github-actions[bot]", mode="verified"), a)
        self.assertEqual(self.cand(release="CI", actor="github-actions[bot]", channel="candidate"), a)
        # ASB group builds: bot-dispatched CI/latest/stable, told apart by their request branch.
        self.assertEqual(self.cand(release="CI", actor="github-actions[bot]",
                                   branch="ASB-group-47427315272-1-6.12.x-android16-KernelSU-Next"), a)
        self.assertEqual(resolve("6.6.x-android15", kg_bbg=a, release="CI", actor="github-actions[bot]",
                                 frag=candidate_fragment), a)                 # no entry for the family
        # A OnePlus-source group leg ("ASB-group-...@oneplus_13r"): the resolver has already
        # moved the phone into IN_ONEPLUS_BRANCH and keeps the marker in IN_GROUP_REQUEST.
        with unittest.mock.patch.dict(os.environ, {"IN_GROUP_REQUEST": "ASB-group-1-1-6.12.x-android16-KernelSU-Next"}):
            self.assertEqual(self.cand(release="CI", actor="github-actions[bot]", branch="oneplus_15"), a)

    def test_main_passes_actor_and_release_type(self):
        main = (ROOT / ".github/workflows/main.yml").read_text()
        self.assertIn("IN_RELEASE_TYPE: ${{ inputs.release_type }}", main)
        self.assertIn("IN_BUILD_ACTOR: ${{ github.triggering_actor }}", main)
        self.assertIn("IN_ONEPLUS_BRANCH: ${{ inputs.oneplus_branch }}", main)
        group = (ROOT / ".github/scripts/asb_group_build.py").read_text()
        self.assertIn('request = "ASB-group-"', group)
        self.assertIn('"oneplus_branch": request', group)
        text = RESOLVER.read_text()
        self.assertLess(text.index("bbg-reviewed-pins.json"), text.index("bbg-candidate-pins.json"))


if __name__ == "__main__":
    unittest.main()
