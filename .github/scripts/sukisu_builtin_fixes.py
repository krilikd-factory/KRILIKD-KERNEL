#!/usr/bin/env python3
"""Two corrections to SukiSU's builtin branch: the reported version and the safe mode keys.

Version. The branch computes 30000 + commits of main - 4001, a scale upstream dropped when 3.0.0
became 35000 (main: 30000 + commits + 996). A kernel from the newest builtin commit then reports
30201 and looks far older than its manager. The branch has not moved since that release, so it
reports the release it belongs to. Another formula upstream (a changed offset) is left alone.

Safe mode. The volume key counter also counts autorepeat, so one volume key held for a moment
during boot is three "presses". Only real presses count now. The first answer is final: ksud asks
first, at post-fs-data, and decides about the modules by it, so the manager cannot show a safe mode
that ksud did not apply.

Usage: sukisu_builtin_fixes.py <path-to-SukiSU-checkout>; prints the version code, if it set one.
"""
import pathlib
import sys

VERSION_CODE = 35000  # SukiSU Nova 3.0.0
OLD_OFFSET = "VERSION_OFFSET  := 4001\n"
OLD_VERSION = "KSU_VERSION     := $(if $(LOCAL_COUNT),$(shell expr $(VERSION_BASE) + $(LOCAL_COUNT) - $(VERSION_OFFSET)),13000)\n"
NEW_VERSION = f"KSU_VERSION     := {VERSION_CODE}\n"

OLD_EVENT = """    static int vol_down_cnt = 0;

    if (!value)
        return;
"""
NEW_EVENT = """    static int vol_down_cnt = 0;

    /* KRILIKD: 2 is autorepeat, a held key is one press */
    if (value != 1)
        return;
"""
OLD_CHECK = """    // don't need to check again, userspace may call multiple times
    static bool already_checked = false;
    if (already_checked)
        return true;

    // stop hook first!
    stop_input_hook();

    if (!safe_mode_flag)
        return false;

    pr_info("volume keys pressed max times, safe mode detected!\\n");
    already_checked = true;
    return true;
"""
NEW_CHECK = """    /* KRILIKD: the first answer is final, ksud acts on it at post-fs-data */
    static int answer = -1;
    int known = READ_ONCE(answer);

    if (known >= 0)
        return known;

    // stop hook first!
    stop_input_hook();

    known = READ_ONCE(safe_mode_flag);
    WRITE_ONCE(answer, known);
    if (known)
        pr_info("volume keys pressed max times, safe mode detected!\\n");
    return known;
"""


def patch_version(source):
    if OLD_OFFSET not in source:
        return source, "not_needed"
    if NEW_VERSION in source:
        return source, "already_applied"
    if source.count(OLD_VERSION) != 1:
        raise ValueError("KSU_VERSION formula changed upstream, review sukisu_builtin_fixes.py")
    return source.replace(OLD_VERSION, NEW_VERSION), "applied"


def patch_safe_mode(source):
    if "vol_detector_event" not in source:
        return source, "not_needed"
    if NEW_EVENT in source and NEW_CHECK in source:
        return source, "already_applied"
    if source.count(OLD_EVENT) != 1 or source.count(OLD_CHECK) != 1:
        raise ValueError("volume key detector changed upstream, review sukisu_builtin_fixes.py")
    return source.replace(OLD_EVENT, NEW_EVENT).replace(OLD_CHECK, NEW_CHECK), "applied"


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: sukisu_builtin_fixes.py <path-to-SukiSU-checkout>")
    kernel = pathlib.Path(sys.argv[1]) / "kernel"
    changed, version = [], ""
    for name, patch in (("Makefile", patch_version), ("runtime/ksud.c", patch_safe_mode)):
        path = kernel / name
        if not path.is_file():
            continue
        with path.open(encoding="utf-8", newline="") as file:
            text = file.read()
        try:
            new, result = patch(text)
        except ValueError as error:
            sys.exit(f"ERROR: {path}: {error}")
        if patch is patch_version and result != "not_needed":
            version = str(VERSION_CODE)
        if result == "applied":
            changed.append((path, new))
        print(f"{name}: {result}", file=sys.stderr)
    for path, new in changed:  # nothing is written unless both fit
        with path.open("w", encoding="utf-8", newline="") as file:
            file.write(new)
    print(version)


if __name__ == "__main__":
    main()
