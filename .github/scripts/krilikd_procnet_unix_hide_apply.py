#!/usr/bin/env python3
"""KRILIKD /proc/net/unix hide: drop the KriZygisk daemon's socket lines for untrusted apps.

The KriZygisk daemon binds pathname AF_UNIX sockets under its work directory
(/data/system_de/kzd): the companion socket (cp32.sock/cp64.sock) and the monitor control
socket (init_monitor). They are filesystem-bound on purpose - the socket file is relabelled
u:object_r:zygote_socket:s0 so zygote and system_server can connect on an enforcing device
without a custom sepolicy type - so they cannot move to the abstract namespace. But a pathname
socket shows its full path in /proc/net/unix, which ANY process can read (it is not gated by
hidepid or by the daemon-PID /proc hiding). An app reads that file, sees ".../kzd/cp64.sock"
and ".../kzd/init_monitor", and has a reliable KriZygisk fingerprint.

This patches net/unix/af_unix.c unix_seq_show() to skip the line for a socket whose bound path
is under the KriZygisk work directory, but only when the reader is an untrusted app
(uid >= AID_APP_START). Root, system and shell (uid < 10000) and the daemon itself see every
line unchanged, so root tooling is not affected. It is display only: connect(2) resolves the
socket by its filesystem path, not through /proc/net/unix, so zygote/system_server still reach
it and injection is unaffected.

Safety: the check runs inside unix_seq_show, after it has already taken unix_state_lock(s) and
exactly where the existing code reads u->addr->name->sun_path to print it, so no new lock is
taken and u->addr is read under the same lock the show already holds. The helper does no
allocation, no sleep and no write; it returns early (unlocking first) to omit one seq record,
which is the ordinary way a seq .show skips an entry. This is a read/display path, unlike a
signal-delivery path.

The work-directory prefix is KriZygisk's compile-time WORK_DIRECTORY (/data/system_de/kzd); if
that constant changes in KriZygisk, change KRILIKD_KZD_SOCK_PREFIX here to match.

Applied only where the reviewed anchors match exactly in net/unix/af_unix.c; otherwise the file
is left untouched and the result says why. Idempotent. Build/anchor evidence is not a device
test: whether a detector stops seeing the daemon socket is confirmed only on the device.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

MARK = "krilikd_hide_unix_sock"

# The hide helper, inserted just before unix_seq_show(). It uses only symbols af_unix.c already
# pulls in: current_uid()/__kuid_val (cred/uidgid, as current_uid_gid() nearby), memcmp and
# offsetof(struct sockaddr_un, sun_path) (both already used in this file), and struct unix_sock.
HELPER = '''/* KRILIKD /proc/net/unix hide (see .github/scripts/krilikd_procnet_unix_hide_apply.py in
 * KRILIKD-kernel): the KriZygisk daemon binds pathname AF_UNIX sockets under its work directory
 * (/data/system_de/kzd), which /proc/net/unix exposes to any reader - including untrusted apps -
 * regardless of hidepid or the daemon-PID /proc hiding. Skip those sockets' lines for an app-uid
 * reader (uid >= AID_APP_START); root, system and shell see them unchanged. Display only:
 * connect(2) resolves the socket by its filesystem path, not through /proc/net/unix, so
 * zygote/system_server still reach it. Read path, under the hash-table lock the show already
 * holds; no new lock, no sleep, no write; comm/path are read, nothing is changed. */
#define KRILIKD_AID_APP_START 10000
#define KRILIKD_KZD_SOCK_PREFIX "/data/system_de/kzd/"
static noinline bool krilikd_hide_unix_sock(struct unix_sock *u)
{
	int len;

	if (__kuid_val(current_uid()) < KRILIKD_AID_APP_START)
		return false;
	if (!u->addr || !u->addr->name->sun_path[0])
		return false;
	len = (int)(u->addr->len - offsetof(struct sockaddr_un, sun_path));
	if (len < (int)(sizeof(KRILIKD_KZD_SOCK_PREFIX) - 1))
		return false;
	return memcmp(u->addr->name->sun_path, KRILIKD_KZD_SOCK_PREFIX,
		      sizeof(KRILIKD_KZD_SOCK_PREFIX) - 1) == 0;
}

'''

# HELPER goes directly above the unix_seq_show definition.
HEAD_RE = re.compile(
    r"static int unix_seq_show\(struct seq_file \*seq, void \*v\)\n\{\n")

# The call goes right after unix_state_lock(s) in unix_seq_show, before the metadata seq_printf,
# so a matched socket produces no line at all. This three-line block is unique to unix_seq_show.
BLOCK_RE = re.compile(
    r"(\t\tstruct sock \*s = v;\n"
    r"\t\tstruct unix_sock \*u = unix_sk\(s\);\n"
    r"\t\tunix_state_lock\(s\);\n)")
ADD = ("\n\t\tif (krilikd_hide_unix_sock(u)) {\n"
       "\t\t\tunix_state_unlock(s);\n"
       "\t\t\treturn 0;\n"
       "\t\t}\n")


def patch_text(text: str) -> tuple[str, str]:
    if MARK in text:
        return text, "already_patched"
    if len(HEAD_RE.findall(text)) != 1:
        return text, "anchor_missing:unix_seq_show"
    if len(BLOCK_RE.findall(text)) != 1:
        return text, "anchor_missing:unix_seq_show_body"
    text = HEAD_RE.sub(lambda m: HELPER + m.group(0), text, count=1)
    text = BLOCK_RE.sub(lambda m: m.group(1) + ADD, text, count=1)
    return text, "patched"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True, help="kernel source root (…/kernel/common)")
    ap.add_argument("--output", default="", help="provenance JSON path")
    a = ap.parse_args()

    target = Path(a.tree) / "net" / "unix" / "af_unix.c"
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
    # A missing anchor is a hard stop: the reviewed source shape changed and the hide would be
    # silently absent, so fail rather than ship a build that only looks hardened.
    return 0 if status in ("patched", "already_patched") else 2


if __name__ == "__main__":
    sys.exit(main())
