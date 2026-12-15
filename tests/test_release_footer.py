"""Plan C5 / G6: the "Works with" release footer and the community files in .github/."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github/scripts"))
import release_footer as rf  # noqa: E402

NOTES = "## 🇬🇧 English\n\nText.\n\n---\n\n## 🇷🇺 Русский\n\nТекст.\n\n---\n\n<sub>Built on the work of …</sub>\n"


class FooterTest(unittest.TestCase):
    def test_template_names_both_projects_and_the_kernel_topic(self):
        t = rf.footer_template()
        self.assertIn("https://github.com/krilikd-factory/KriZygisk/releases/latest", t)
        self.assertIn("https://github.com/krilikd-factory/AutoSystemBoost/releases/latest", t)
        self.assertIn("https://t.me/KRILIKD/3042", t)
        self.assertIn("KRILIKD-KERNEL/issues/new/choose", t)
        self.assertTrue(t.startswith("---\n"))

    def test_goes_before_the_credits_line(self):
        out = rf.add_footer(NOTES, "v5.2", "v3.4")
        self.assertLess(out.index(rf.MARK), out.index("<sub>Built on"))
        self.assertLess(out.index("Текст."), out.index(rf.MARK))
        self.assertIn("| `v5.2` |", out)
        self.assertIn("| `v3.4` |", out)
        self.assertTrue(out.endswith("</sub>\n"))
        self.assertNotIn("{asb}", out)
        self.assertNotIn("{krizygisk}", out)

    def test_without_credits_it_ends_the_notes(self):
        out = rf.add_footer("Notes.\n", "", "")
        self.assertTrue(out.startswith("Notes.\n\n---\n"))
        self.assertEqual(out.count(rf.UNTESTED), 2)
        self.assertTrue(out.endswith(").\n"))

    def test_existing_footer_is_kept(self):
        once = rf.add_footer(NOTES, "v5.2", "v3.4")
        self.assertEqual(rf.add_footer(once, "v9", "v9"), once)

    def test_only_plain_versions(self):
        for bad in ("v1 | x", "[x](http://a)", "`v1`", "v1\nv2", "-v1", "x" * 41):
            with self.assertRaises(ValueError, msg=bad):
                rf.add_footer(NOTES, bad, "")

    def test_cli_rewrites_in_place(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "notes.md"
            p.write_text(NOTES, encoding="utf-8")
            run = subprocess.run([sys.executable, "-I", str(ROOT / ".github/scripts/release_footer.py"),
                                  "--notes", str(p), "--krizygisk", "v3.4"], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            text = p.read_text(encoding="utf-8")
            self.assertIn("| `v3.4` |", text)
            self.assertEqual(text.count(rf.MARK), 1)
            bad = subprocess.run([sys.executable, "-I", str(ROOT / ".github/scripts/release_footer.py"),
                                  "--notes", str(p), "--asb", "a|b"], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 0, "an existing footer is not rebuilt, so the input is not read")

    def test_workflow_adds_it_before_the_release(self):
        text = (ROOT / ".github/workflows/release-group.yml").read_text(encoding="utf-8")
        for name in ("tested_asb:", "tested_krizygisk:"):
            self.assertIn(name, text)
        step = text.index("name: Works with (KriZygisk, ASB)")
        self.assertLess(text.index("name: What changed since the previous release"), step)
        self.assertLess(step, text.index("name: Create the release"))
        self.assertIn('release_footer.py --notes "$NOTES_FINAL"', text)
        # Inputs reach the script through env, never pasted into the shell.
        run = text[text.index("run:", step):text.index("- name:", step)]
        self.assertNotIn("${{", run)
        self.assertIn('"KRILIKD Kernel"*) TITLE="⚛️ $TITLE"', text)


class CommunityFilesTest(unittest.TestCase):
    FILES = ("SECURITY.md", "SUPPORT.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "pull_request_template.md")

    def test_present_in_dot_github(self):
        for name in self.FILES:
            self.assertTrue((ROOT / ".github" / name).is_file(), name)

    def test_point_at_this_repository_and_its_tests(self):
        sec = (ROOT / ".github/SECURITY.md").read_text(encoding="utf-8")
        self.assertEqual(sec.count("https://github.com/krilikd-factory/KRILIKD-KERNEL/security/advisories/new"), 2)
        for name in ("SECURITY.md", "SUPPORT.md"):
            self.assertIn("https://t.me/KRILIKD/3042", (ROOT / ".github" / name).read_text(encoding="utf-8"), name)
        for name in ("CONTRIBUTING.md", "pull_request_template.md"):
            self.assertIn("python3 tests/run.py", (ROOT / ".github" / name).read_text(encoding="utf-8"), name)
        for name in self.FILES:
            text = (ROOT / ".github" / name).read_text(encoding="utf-8")
            self.assertNotIn("asb_source_regression", text, name)
            self.assertNotIn("AutoSystemBoost/security/advisories", text, name)
            self.assertNotIn("t.me/KRILIKD/4)", text, name)

    def test_relative_links_resolve(self):
        for name in self.FILES:
            path = ROOT / ".github" / name
            for target in re.findall(r"\]\((?!https?://)([^)#]+)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / target).exists(), f"{name}: {target}")

    def test_readme_support_links_the_policy(self):
        self.assertIn("[SECURITY.md](.github/SECURITY.md)", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("[SECURITY.md](../.github/SECURITY.md#-русский)",
                      (ROOT / "docs/README.ru.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
