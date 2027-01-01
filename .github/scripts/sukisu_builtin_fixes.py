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

New tree. From c776d8ab the driver is one unit (core/unity.h) and speaks interface 7 itself. There
patches/sukisu/builtin_3.0.1.patch carries the version, the safe mode keys and the seccomp filter:
the manager and the apps with root keep it, as on upstream's main branch.

Interface. .github/sukisu.json picks the interface. 7 also applies the driver changes ported from
main (patches/sukisu/driver_uapi7.patch) and reports the version of the main commit they come from.

Usage: sukisu_builtin_fixes.py <path-to-SukiSU-checkout>; prints the version code, if it set one.
"""
import json
import pathlib
import shutil
import subprocess
import sys

GITHUB = pathlib.Path(__file__).resolve().parents[1]
CONFIG = GITHUB / "sukisu.json"
DRIVER_7 = GITHUB / "patches/sukisu/driver_uapi7.patch"
UNITY = GITHUB / "patches/sukisu/builtin_3.0.1.patch"
UPSTREAM = GITHUB / "patches/sukisu/driver_6ab9d653.patch"  # commits after the pinned one
UNITY_VERSION = 35207  # the 3.0.1 manager; upstream counts main for every branch, this is its number
VERSION_CODES = {6: 35000, 7: 35198}  # the 3.0.0 release; main 4d2be92, where the port comes from
OLD_TAG = "VERSION_TAG     := $(or $(KSU_GITHUB_VER),$(git_latest_tag),3.0.0)\n"
OLD_OFFSET = "VERSION_OFFSET  := 4001\n"
OLD_VERSION = "KSU_VERSION     := $(if $(LOCAL_COUNT),$(shell expr $(VERSION_BASE) + $(LOCAL_COUNT) - $(VERSION_OFFSET)),13000)\n"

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


def patch_version(source, interface=6):
    new_version = f"KSU_VERSION     := {VERSION_CODES[interface]}\n"
    if OLD_OFFSET not in source:
        return source, "not_needed"
    if new_version in source:
        return source, "already_applied"
    if source.count(OLD_VERSION) != 1:
        raise ValueError("KSU_VERSION formula changed upstream, review sukisu_builtin_fixes.py")
    source = source.replace(OLD_VERSION, new_version)
    if interface == 7:
        if source.count(OLD_TAG) != 1:
            raise ValueError("VERSION_TAG changed upstream, review sukisu_builtin_fixes.py")
        source = source.replace(OLD_TAG, "VERSION_TAG     := 3.0.1\n")
    return source, "applied"


def git_apply(patch, checkout):
    """An upstream change that no longer fits stops the build."""
    for check in (["--check"], []):
        run = subprocess.run(["git", "apply", *check, str(patch)], cwd=checkout, capture_output=True, text=True)
        if run.returncode:
            sys.exit(f"ERROR: {patch.name} does not fit: {run.stderr.strip()}")


def fix_unity(checkout, interface):
    if interface != 7:
        sys.exit(f"ERROR: this SukiSU driver speaks interface 7, {CONFIG.name} says {interface}")
    if (checkout / "kernel/infra/seccomp_keep.c").exists():
        return "already_applied"
    header = checkout / "kernel/selinux/sepolicy.h"
    if not header.is_file() or "ksu_update_sepolicy_len" not in header.read_text(encoding="utf-8"):
        git_apply(UPSTREAM, checkout)
    git_apply(UNITY, checkout)
    # The header folder is a link to ../../uapi, out of the driver's own folder: a real copy, so
    # that the build sees it wherever drivers/kernelsu is taken from.
    uapi = checkout / "kernel/include/uapi"
    if uapi.is_symlink():
        uapi.unlink()
        shutil.copytree(checkout / "uapi", uapi)
    return "applied"


def apply_driver(checkout):
    """Applies the interface 7 port to the old tree."""
    header = checkout / "kernel/include/uapi/supercall.h"
    if not header.is_file() or "KERNEL_SU_UAPI_VERSION, 6)" not in header.read_text(encoding="utf-8"):
        return "not_needed"  # applied before, or another branch
    git_apply(DRIVER_7, checkout)
    return "applied"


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
    kernel = pathlib.Path(sys.argv[1]).resolve() / "kernel"
    interface = json.loads(CONFIG.read_text(encoding="utf-8"))["interface"]
    if interface not in VERSION_CODES:
        sys.exit(f"ERROR: {CONFIG.name}: interface {interface!r} is not 6 or 7")
    if (kernel / "core/unity.h").is_file():
        print(f"SukiSU 3.0.1 tree: {fix_unity(kernel.parent, interface)}", file=sys.stderr)
        print(UNITY_VERSION)
        return
    changed, version = [], ""
    for name, patch in (("Makefile", patch_version), ("runtime/ksud.c", patch_safe_mode)):
        path = kernel / name
        if not path.is_file():
            continue
        with path.open(encoding="utf-8", newline="") as file:
            text = file.read()
        try:
            new, result = patch(text, interface) if patch is patch_version else patch(text)
        except ValueError as error:
            sys.exit(f"ERROR: {path}: {error}")
        if patch is patch_version and result != "not_needed":
            version = str(VERSION_CODES[interface])
        if result == "applied":
            changed.append((path, new))
        print(f"{name}: {result}", file=sys.stderr)
    for path, new in changed:  # nothing is written unless both fit
        with path.open("w", encoding="utf-8", newline="") as file:
            file.write(new)
    if interface == 7:
        print(f"driver interface 7: {apply_driver(kernel.parent)}", file=sys.stderr)
    print(version)


if __name__ == "__main__":
    main()
