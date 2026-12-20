#!/usr/bin/env python3
"""KRILIKD kill-cloak: hide the KriZygisk daemon PIDs from kill(2) existence probes.

hidepid= hides /proc/<pid> from unprivileged apps, but kill(pid, 0) still tells them EPERM
(the PID exists, you may not signal it) apart from ESRCH (no such process). An app can sweep the
PID space and, by that EPERM/ESRCH difference alone, enumerate the root daemon's otherwise hidden
processes (field: an app at uid 10xxx reads EPERM for kzd64/kzmon64, ESRCH for an unused PID).

This patches kernel/signal.c check_kill_permission(): when an untrusted app (uid >= AID_APP_START)
targets a process whose comm is a KriZygisk daemon it is not allowed to signal anyway, the call
reports the PID as absent (-ESRCH) instead of -EPERM, so it reads like an unused PID. The check is
reached only after kill_ok_by_cred() has already denied the caller, so root, system and shell
(uid < AID_APP_START) and same-thread-group callers are never affected and can still manage the
daemon. Match is by task comm, which only the task itself can set; nothing is written. Signal 0
(the existence probe) and real signals from untrusted apps take the same cloaked path.

Applied only where the reviewed anchors match exactly in kernel/signal.c; otherwise the file is
left untouched and the result says why. Idempotent. Build/anchor evidence is not a device test:
whether a detector stops enumerating the daemon is confirmed only on the device.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

MARK = "krilikd_kill_cloak"

# The kill-cloak helper, inserted just before check_kill_permission(), outside any #ifdef. It uses
# only symbols signal.c already pulls in (current_uid, __kuid_val, ARRAY_SIZE, strcmp, task comm).
HELPER = '''/* KRILIKD kill-cloak (see .github/scripts/krilikd_killcloak_apply.py in KRILIKD-kernel):
 * kill(pid, 0) lets an unprivileged caller tell EPERM (the PID exists but may not be signalled)
 * apart from ESRCH (no such process), which leaks the presence of the root daemon's PIDs even when
 * hidepid hides /proc/<pid>. When an untrusted app (uid >= AID_APP_START) targets a KriZygisk
 * daemon it cannot signal anyway, report the PID as absent so it is indistinguishable from an
 * unused one. Reached only after kill_ok_by_cred() has denied the caller, so root, system and shell
 * and same-thread-group callers are unaffected. Comm is set only by the task itself; read-only. */
#define KRILIKD_AID_APP_START 10000
static noinline bool krilikd_kill_cloak(struct task_struct *t)
{
	static const char * const names[] = { "kzd64", "kzmon64", "kzd", "kzmon" };
	unsigned int i;

	if (__kuid_val(current_uid()) < KRILIKD_AID_APP_START)
		return false;
	for (i = 0; i < ARRAY_SIZE(names); i++)
		if (!strcmp(t->comm, names[i]))
			return true;
	return false;
}

'''

# The function head (the continuation line's indentation is matched loosely). HELPER goes above the
# "Bad permissions" comment so that comment keeps describing check_kill_permission().
HEAD_RE = re.compile(
    r"/\*\n \* Bad permissions for sending the signal\n \* - the caller must hold the RCU read lock\n \*/\n"
    r"static int check_kill_permission\(int sig, struct kernel_siginfo \*info,\n"
    r"[ \t]+struct task_struct \*t\)\n\{\n")

# The permission-denied block: insert the cloak between the opening brace and the switch, so an
# untrusted caller that kill_ok_by_cred() denied gets -ESRCH before the -EPERM path is reached.
BLOCK_RE = re.compile(
    r"(if \(!same_thread_group\(current, t\) &&\n"
    r"[ \t]+!kill_ok_by_cred\(t\)\) \{\n)"
    r"([ \t]+switch \(sig\) \{\n)")
ADD = "\t\tif (krilikd_kill_cloak(t))\n\t\t\treturn -ESRCH;\n"


def patch_text(text: str) -> tuple[str, str]:
    if MARK in text:
        return text, "already_patched"
    if len(HEAD_RE.findall(text)) != 1:
        return text, "anchor_missing:check_kill_permission"
    if len(BLOCK_RE.findall(text)) != 1:
        return text, "anchor_missing:kill_ok_by_cred_block"
    text = HEAD_RE.sub(lambda m: HELPER + m.group(0), text, count=1)
    text = BLOCK_RE.sub(lambda m: m.group(1) + ADD + m.group(2), text, count=1)
    return text, "patched"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True, help="kernel source root (…/kernel/common)")
    ap.add_argument("--output", default="", help="provenance JSON path")
    a = ap.parse_args()

    target = Path(a.tree) / "kernel" / "signal.c"
    if not target.is_file():
        print(f"error: {target} not found", file=sys.stderr)
        return 1
    before = target.read_bytes()
    new, status = patch_text(before.decode("utf-8"))
    after = new.encode("utf-8")
    if status == "patched":
        target.write_bytes(after)
    print(f"{status}: {target}")
    result = {
        "file": str(target),
        "status": status,
        "sha256_before": sha256(before),
        "sha256_after": sha256(after),
    }
    if a.output:
        Path(a.output).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    # A missing anchor is a hard stop: the reviewed source shape changed and the cloak would be
    # silently absent, so fail rather than ship a build that only looks hardened.
    return 0 if status in ("patched", "already_patched") else 2


if __name__ == "__main__":
    sys.exit(main())
