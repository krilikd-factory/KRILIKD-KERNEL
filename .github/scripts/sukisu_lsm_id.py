#!/usr/bin/env python3
"""Make SukiSU's builtin LSM registration work on kernels with struct lsm_id (6.8+).

The builtin branch calls security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), "ksu"). Since 6.8 the
last argument is a const struct lsm_id *, so 6.12 does not compile:
    lsm_hook.c:192: incompatible pointer types passing 'char[4]' to parameter of type
    'const struct lsm_id *'

An lsm_id of its own would compile and then stop the boot. security_add_hooks() panics with "Too
many LSMs registered." once lsm_active_cnt reaches MAX_LSM_COUNT, which counts only the LSMs of the
kernel config (3 on android16-6.12-2025-09, 5 on 2026-03), and those plus Baseband Guard already
fill the list. The hooks are therefore registered under the id that was registered last: the
kernel's own check then adds no list entry and no name to /sys/kernel/security/lsm. The id is only
used by the lsm_*_self_attr calls, which these hooks do not implement.

Kernels before 6.8 keep the upstream call. Nothing is done when the tree does not call
security_add_hooks() at all (the main branch), nor in the 3.0.1 builtin tree, which patches the
hooks in place on 6.8+ (hook/lsm/static.c); any other shape fails the build.
Usage: sukisu_lsm_id.py <path-to-SukiSU-checkout>
"""
import pathlib
import sys

MARK = "lsm_idlist[lsm_active_cnt - 1]"
OLD = '''#if LINUX_VERSION_CODE >= KERNEL_VERSION(4, 11, 0)
    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), "ksu");
'''
NEW = '''#if LINUX_VERSION_CODE >= KERNEL_VERSION(6, 8, 0)
    /* KRILIKD: no lsm_id of our own, the list is sized for the configured LSMs and is full
     * (security_add_hooks() would panic). See .github/scripts/sukisu_lsm_id.py. */
    if (WARN_ON(!lsm_active_cnt))
        return;
    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), lsm_idlist[lsm_active_cnt - 1]);
#elif LINUX_VERSION_CODE >= KERNEL_VERSION(4, 11, 0)
    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), "ksu");
'''


def patch(source):
    """Return (new source, result)."""
    if MARK in source:
        return source, "already_applied"
    if "security_add_hooks(ksu_hooks" not in source:
        return source, "not_needed"
    if source.count(OLD) != 1:
        raise ValueError("security_add_hooks() call changed upstream, review sukisu_lsm_id.py")
    return "#include <linux/security.h>\n" + source.replace(OLD, NEW), "applied"


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: sukisu_lsm_id.py <path-to-SukiSU-checkout>")
    hook = pathlib.Path(sys.argv[1]) / "kernel/hook"
    path = hook / "lsm_hook.c"
    if (hook / "lsm/static.c").is_file() and not path.exists():
        print("SukiSU lsm_id: not_needed")
        return
    if not path.is_file():
        sys.exit(f"ERROR: {path} not found")
    try:
        text, result = patch(path.read_text(encoding="utf-8"))
    except ValueError as error:
        sys.exit(f"ERROR: {path}: {error}")
    if result == "applied":
        path.write_text(text, encoding="utf-8")
    print(f"SukiSU lsm_id: {result}")


if __name__ == "__main__":
    main()
