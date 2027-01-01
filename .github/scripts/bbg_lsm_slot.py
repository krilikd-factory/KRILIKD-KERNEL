#!/usr/bin/env python3
"""Count Baseband Guard among the built-in security modules (kernel 6.12+).

Since 6.12 security/security.c has a fixed number of slots, MAX_LSM_COUNT, summed
at compile time in include/linux/lsm_count.h from a list of known modules.
Baseband Guard is not in that list but takes a slot, so the last module of
CONFIG_LSM ("bpf") found none and the kernel warned at boot:
"builtin: out of LSM static calls!?". Older kernels have no such list: no-op.

Usage: bbg_lsm_slot.py <kernel common dir>
"""
import re
import sys
from pathlib import Path

HEADER = "include/linux/lsm_count.h"
DEFINE = """#if IS_ENABLED(CONFIG_BBG)
#define BBG_ENABLED 1,
#else
#define BBG_ENABLED
#endif

"""
ANCHOR = "/*\n *  There is a trailing comma"
LAST = re.compile(r"^(\t+)(\w+_ENABLED)\)$", re.M)


def patch(text):
    """The header with Baseband Guard counted; the same text when it already is."""
    if "CONFIG_BBG" in text:
        if text.count(DEFINE) != 1 or len(re.findall(r"^\t+BBG_ENABLED\)$", text, re.M)) != 1:
            raise ValueError("CONFIG_BBG is present but not counted as expected")
        return text
    if text.count(ANCHOR) != 1 or len(LAST.findall(text)) != 1:
        raise ValueError("the list of security modules has an unknown layout")
    text = text.replace(ANCHOR, DEFINE + ANCHOR)
    return LAST.sub(r"\1\2\t\t\\\n\1BBG_ENABLED)", text)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: bbg_lsm_slot.py <kernel common dir>")
    root = Path(sys.argv[1])
    if not (root / "security/security.c").is_file():
        sys.exit(f"ERROR: {root} is not a kernel tree")
    header = root / HEADER
    if not header.is_file():
        if "MAX_LSM_COUNT" in (root / "security/security.c").read_text(encoding="utf-8"):
            sys.exit(f"ERROR: MAX_LSM_COUNT is used but {HEADER} is missing")
        print("[+] BBG slot: this kernel has no fixed number of security modules, nothing to do")
        return
    old = header.read_text(encoding="utf-8")
    try:
        new = patch(old)
    except ValueError as exc:
        sys.exit(f"ERROR: {HEADER}: {exc}")
    if new != old:
        header.write_text(new, encoding="utf-8")
    print("[+] BBG slot: counted in MAX_LSM_COUNT" + ("" if new != old else " already"))


if __name__ == "__main__":
    main()
