#!/usr/bin/env python3
"""Adds the "Works with" footer (docs/RELEASE_FOOTER.md, plan C5) to release notes.

    release_footer.py --notes FILE [--asb VERSION] [--krizygisk VERSION] [--footer DOC]

FILE is rewritten in place. The footer is the ```markdown block of DOC with {asb} and
{krizygisk} replaced by the versions tested together with this release (`vX.Y`), or by "not
tested together" when a version is empty. Notes that already have a "Works with" block are left
as they are. The block goes in front of the closing credits line (`---` and `<sub>…</sub>`) when
the notes end with one, otherwise at the end.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/RELEASE_FOOTER.md"
MARK = "### 🧩 Works with"
UNTESTED = "not tested together · вместе не проверялось"
# A version is shown as code; only plain version text is accepted (inputs come from a form).
VERSION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]{0,39}$")
CREDITS = re.compile(r"\n---\n+<sub>.*</sub>\s*$", re.S)


def footer_template(doc: Path = DOC) -> str:
    m = re.search(r"```markdown\n(.*?)\n```", doc.read_text(encoding="utf-8"), re.S)
    if not m or MARK not in m.group(1) or "{asb}" not in m.group(1) or "{krizygisk}" not in m.group(1):
        raise ValueError(f"{doc}: no footer block with {MARK}, {{asb}} and {{krizygisk}}")
    return m.group(1).strip("\n")


def cell(version: str) -> str:
    version = version.strip()
    if not version:
        return UNTESTED
    if not VERSION.match(version):
        raise ValueError(f"not a version: {version!r}")
    return f"`{version}`"


def add_footer(notes: str, asb: str = "", krizygisk: str = "", template: str | None = None) -> str:
    if MARK in notes:
        return notes
    block = (template or footer_template()).replace("{asb}", cell(asb)).replace("{krizygisk}", cell(krizygisk))
    m = CREDITS.search(notes)
    if m:
        return notes[:m.start()].rstrip("\n") + "\n\n" + block + "\n" + notes[m.start():]
    return notes.rstrip("\n") + "\n\n" + block + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--notes", required=True, type=Path)
    ap.add_argument("--asb", default="")
    ap.add_argument("--krizygisk", default="")
    ap.add_argument("--footer", type=Path, default=DOC)
    a = ap.parse_args(argv)
    try:
        out = add_footer(a.notes.read_text(encoding="utf-8"), a.asb, a.krizygisk, footer_template(a.footer))
    except ValueError as e:
        print(f"release_footer: {e}", file=sys.stderr)
        return 1
    a.notes.write_text(out, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
