#!/usr/bin/env python3
"""One policy sequence number for apps when SELinux hiding is on.

With hiding on, SUSFS gives apps a copy of /sys/fs/selinux/status taken before root loaded its
rules (policyload 1), but answers /sys/fs/selinux/access with the sequence number of the live
policy (6 after five loads). A detector compares the two (field report of 30.12.2026: "avd.seqno(6)
!= status.policyload(1)"). The answer to an app now carries the number of the copy the app reads.
Root and system processes use another function and are not touched.

Usage: susfs_access_seqno.py <kernel/common>. Idempotent. An unknown shape is left alone with a
warning: the kernel works without this change.
"""
import pathlib
import re
import sys

MARK = "KRILIKD: the number in the status page"
CALL = re.compile(r"^\tsusfs_security_compute_av_user\((?:state, )?ssid, tsid, tclass, &avd\);\n", re.M)
FIX = f"""
	/* {MARK} this app reads */
	if (READ_ONCE(fake_status))
		avd.seqno = ((struct selinux_kernel_status *)
				page_address(READ_ONCE(fake_status)))->policyload;
"""


def patch(source):
    if MARK in source:
        return source, "already_applied"
    if "susfs_sel_write_access" not in source:
        return source, "not_needed"
    if len(CALL.findall(source)) != 1 or "extern struct page *fake_status;" not in source:
        return source, "changed_upstream"
    return CALL.sub(lambda match: match[0] + FIX, source), "applied"


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: susfs_access_seqno.py <kernel/common>")
    path = pathlib.Path(sys.argv[1]) / "security/selinux/selinuxfs.c"
    text = path.read_text(encoding="utf-8")
    new, result = patch(text)
    if result == "applied":
        path.write_text(new, encoding="utf-8")
    if result == "changed_upstream":
        print("::warning::SUSFS changed susfs_sel_write_access, review susfs_access_seqno.py")
    print(f"selinuxfs.c access seqno: {result}")


if __name__ == "__main__":
    main()
