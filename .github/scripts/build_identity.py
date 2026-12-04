#!/usr/bin/env python3
"""Write build-identity.json: one id for the exact component stack of a kernel build.

Field logs are compared per ASB x kernel x KriZygisk combination. A kernel was named by its
version string, which is identical across rebuilds (the build timestamp is fixed), so two
kernels with different root, SUSFS, BBG or scheduler patches read as the same one. stack_id
is a short hash over every input that changes the built image; LTO and AutoFDO are recorded
next to it because both change code generation without changing any commit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys

# Order is part of the id: appending a field changes every id, so add only at the end.
STACK_FIELDS = (
    "root_commit", "susfs_commit", "kernel_source_commit", "nomount_commit", "bbg_commit",
    "droidspaces_commit", "kernel_patches_commit", "vpnhide_commit", "usb_arsenal_commit",
    "rekernel_commit", "feature_set", "kernel_source", "patch_channel",
    "patch_inventory_sha256", "lto", "autofdo",
)
LTO_VALUES = {"NONE", "CLANG_THIN", "CLANG_FULL"}


def autofdo_state(message: str, perf_on: bool) -> str:
    """gki-profile | none | off (Performance disabled) from gki_enable_autofdo.py's output."""
    if not perf_on:
        return "off"
    if "now built with" in message or "already uses a profile" in message:
        return "gki-profile"
    return "none"


def stack_id(values: dict) -> str:
    canon = "\n".join(f"{k}={values.get(k, '') or ''}" for k in STACK_FIELDS)
    return "k-" + hashlib.sha256(canon.encode()).hexdigest()[:12]


def build(values: dict) -> dict:
    lto = (values.get("lto") or "").upper()
    values = dict(values, lto=lto if lto in LTO_VALUES else "unknown")
    if values.get("autofdo") not in ("gki-profile", "none", "off"):
        values["autofdo"] = "unknown"
    for k, v in values.items():
        if k.endswith("_commit") and v and not re.fullmatch(r"[0-9a-f]{40}", v):
            values[k] = ""
    out = {"schema": 1, "stack_id": stack_id(values)}
    out.update({k: values.get(k, "") or "" for k in STACK_FIELDS})
    out["from_run"] = values.get("from_run", "")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True)
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    args = ap.parse_args(argv)
    values = {}
    for item in args.set:
        k, sep, v = item.partition("=")
        if not sep:
            ap.error(f"--set needs KEY=VALUE: {item}")
        values[k] = v.strip()
    ident = build(values)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(ident, f, indent=2, sort_keys=False)
        f.write("\n")
    print(f"stack_id={ident['stack_id']} lto={ident['lto']} autofdo={ident['autofdo']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
