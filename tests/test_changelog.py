"""C4: the root CHANGELOG.md is an index over docs/releases/, newest first."""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("changelog", ROOT / ".github/scripts/changelog.py")
cl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cl)


class ChangelogTest(unittest.TestCase):
    def test_one_entry_per_release_note_newest_first(self):
        text = cl.build()
        tags = sorted(p.stem for p in (ROOT / "docs/releases").glob("*.md"))
        found = re.findall(r"^## .* · (\S+)$", text, re.M)
        self.assertEqual(found, sorted(tags, reverse=True))
        for tag in tags:
            self.assertIn(f"[Full notes](docs/releases/{tag}.md)", text)
            self.assertIn(f"/releases/tag/{tag})", text)

    def test_entry_names_the_ksun_code_and_the_new_paragraph(self):
        note = ('<img src="x" alt="KernelSU-Next 33759">\n## 🇬🇧 English\n\n### ⚡ KRILIKD — fresh build\n\n'
                "**New:** rebuilt.\n\n### 📱 Builds\n\n| Device | Kernel | Status |\n|---|---|---|\n"
                "| **OnePlus 15** | `6.12.69-android16` (2026-03) | ok |\n\n## 🇷🇺 Русский\n\n### ⚡ KRILIKD — сборка\n")
        entry = cl.entry("krilikd-2026.12.06", note)
        self.assertTrue(entry.startswith("## ⚛️ KRILIKD Kernel KSUN 33759 · krilikd-2026.12.06\n"))
        self.assertIn("**Fresh build.**", entry)
        self.assertIn("**New:** rebuilt.", entry)
        self.assertIn("- **OnePlus 15**: `6.12.69-android16` (2026-03)", entry)
        self.assertNotIn("сборка", entry)


if __name__ == "__main__":
    unittest.main()
