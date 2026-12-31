#!/usr/bin/env python3
"""Apply the vendored security and data-loss fixes of one kernel family.

Usage: security_fixes_apply.py <kernel/common> <patches directory> [--report FILE]

A patch is applied with no fuzz, after a dry run. One that is already in the tree is left alone:
either it reverses cleanly, or the markers file of its set names the text that proves the fix. A
patch that neither applies nor is there stops the build on the sublevels we release; on any other
sublevel it is a warning, because the sets were not checked against that source.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

FAMILIES = ("6.1", "6.6", "6.12")
RELEASED = {"6.1": {157}, "6.6": {118}, "6.12": {38, 69}}
SETS = ("cve", "fixes")
NAME = re.compile(r"^(\d{4}-[A-Za-z0-9-]+?)(?:\.v\d+)?\.patch$")


def die(message: str) -> None:
    print(f"::error::security-fixes: {message}", file=sys.stderr)
    raise SystemExit(1)


def version(tree: Path) -> tuple[str, int]:
    try:
        text = (tree / "Makefile").read_text(errors="replace")
    except OSError:
        die(f"{tree} is not a kernel tree")
    v = dict(re.findall(r"^(VERSION|PATCHLEVEL|SUBLEVEL) *= *(\d+)$", text, re.M))
    if len(v) != 3:
        die("no kernel version in the Makefile")
    return f"{v['VERSION']}.{v['PATCHLEVEL']}", int(v["SUBLEVEL"])


def verify_checksums(patches: Path) -> None:
    listed = {}
    for line in (patches / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(None, 1)
        listed[name.removeprefix("./")] = digest
    found = {str(f.relative_to(patches)): hashlib.sha256(f.read_bytes()).hexdigest()
             for f in patches.rglob("*") if f.is_file() and f.name != "SHA256SUMS"}
    if found != listed:
        bad = sorted(k for k in set(found) | set(listed) if found.get(k) != listed.get(k))
        die("patches differ from SHA256SUMS: " + ", ".join(bad))


def patch(tree: Path, file: str, *extra: str) -> bool:
    return subprocess.run(
        ["patch", "-p1", "-s", "-f", "-F0", "--no-backup-if-mismatch", "-d", str(tree),
         "-i", os.path.abspath(file), *extra],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL).returncode == 0


def markers(directory: Path) -> list[list[str]]:
    path = directory / "markers"
    if not path.is_file():
        return []
    return [line.split("|", 3) for line in path.read_text().splitlines()
            if line and not line.startswith("#")]


def has(tree: Path, pattern: str, regex: str) -> bool:
    return any(re.search(regex, Path(f).read_text(errors="replace"), re.M)
               for f in glob.glob(str(tree / pattern)))


def one(tree: Path, directory: Path, name: str, rules: list[list[str]], sublevel: int) -> str:
    result = ""
    for file in [str(directory / f"{name}.patch"), *sorted(glob.glob(str(directory / f"{name}.v*.patch")))]:
        if not os.path.isfile(file):
            continue
        if patch(tree, file, "-R", "--dry-run"):
            result = "present"
            break
        if patch(tree, file, "--dry-run"):
            if not patch(tree, file):
                die(f"{name}: the patch failed after a clean dry run")
            result = "applied"
            break
    mine = [r[1:] for r in rules if r[0] == name]
    if not result:
        for file, kind, value in mine:
            if (kind == "minsub" and sublevel < int(value)) or \
                    (kind == "requires" and not has(tree, file, value)):
                result = "not applicable"
            elif kind == "fixed" and has(tree, file, value):
                result = "present"
            if result:
                break
    if result in ("applied", "present"):
        # A variant can reverse cleanly and still lack a part of the fix.
        for file, kind, value in mine:
            if kind == "must" and not has(tree, file, value):
                die(f"{name}: {result}, but its check is not in {file}")
    return result or "missing"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("tree", type=Path)
    parser.add_argument("patches", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    family, sublevel = version(args.tree)
    if family not in FAMILIES:
        die(f"wired for Linux 6.1, 6.6 and 6.12 only (got {family})")
    verify_checksums(args.patches)
    results: dict[str, str] = {}
    for kind in SETS:
        directory = args.patches / family / kind
        rules = markers(directory)
        names = set()
        for file in directory.iterdir():
            if file.name == "markers":
                continue
            match = NAME.match(file.name)
            if not match:
                die(f"unexpected file {file.name}")
            names.add(match[1])
        for name in sorted(names):
            results[name] = one(args.tree, directory, name, rules, sublevel)
            print(f"{name}: {results[name]}")
    if not results:
        die(f"no patches for {family}")
    missing = [n for n, r in results.items() if r == "missing"]
    if missing:
        text = f"{family}.{sublevel}: neither applied nor present: {', '.join(missing)}"
        if sublevel in RELEASED[family]:
            die(text)
        print(f"::warning::security-fixes: {text}")
    count = {r: list(results.values()).count(r) for r in ("applied", "present", "not applicable", "missing")}
    print(f"::notice::security-fixes {family}.{sublevel}: " + ", ".join(f"{v} {k}" for k, v in count.items()))
    if args.report:
        args.report.write_text(json.dumps(
            {"kernel": f"{family}.{sublevel}", "counts": count, "patches": results}, indent=2) + "\n")


if __name__ == "__main__":
    main()
