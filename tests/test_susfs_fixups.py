#!/usr/bin/env python3
"""SUSFS eb82180 left "p" undeclared in scripts/kallsyms.c (build of 05.12 failed); the
susfs-patches fixup declares it once, and does nothing when upstream already did."""
from __future__ import annotations

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTION = (ROOT / ".github/actions/susfs-patches/action.yml").read_text(encoding="utf-8")
BLOCK = re.search(r"\n( +# SUSFS eb82180.*?\n +fi\n)", ACTION, re.S).group(1)
SCRIPT = "\n".join(l[8:] for l in BLOCK.splitlines()) + "\n"

UPSTREAM = """static bool is_ignored_symbol(const char *name, char type)
{

\tstatic const char * const ksu_susfs_prefixes[] = {
\t\t"allow_list",
\t\tNULL
\t};

\tif (ksu_susfs_symbol_hide)
\t\tfor (p = ksu_susfs_prefixes; *p; p++)
\t\t\tif (!strncmp(name, *p, strlen(*p)))
\t\t\t\treturn true;
"""


class KallsymsFixupTest(unittest.TestCase):
    def run_fixup(self, text):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "scripts").mkdir()
            f = Path(d) / "scripts/kallsyms.c"
            f.write_text(text)
            for _ in range(2):
                run = subprocess.run(["bash", "-c", SCRIPT], cwd=d, text=True, capture_output=True, check=False)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            return f.read_text()

    def test_declares_p_once_before_the_list(self):
        out = self.run_fixup(UPSTREAM)
        self.assertEqual(out.count("const char * const *p;"), 1)
        self.assertIn("\tconst char * const *p;\n\tstatic const char * const ksu_susfs_prefixes[] = {", out)

    def test_leaves_a_fixed_upstream_alone(self):
        fixed = UPSTREAM.replace("{\n\n\tstatic", "{\n\tconst char *const *p;\n\n\tstatic")
        self.assertEqual(self.run_fixup(fixed), fixed)

    def test_leaves_older_susfs_alone(self):
        old = "static bool is_ignored_symbol(const char *name, char type)\n{\n\treturn false;\n}\n"
        self.assertEqual(self.run_fixup(old), old)


if __name__ == "__main__":
    unittest.main()
