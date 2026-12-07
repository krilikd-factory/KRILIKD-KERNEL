#!/usr/bin/env python3
"""Record OnePlus 15 build/flash scope without claiming runtime compatibility."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def load_policy(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or data.get("allow_cross_family_flash") is not False:
        raise ValueError("schema=1 and allow_cross_family_flash=false are required")
    for key in ("device", "model", "stock_family", "stock_kernel"):
        if not isinstance(data.get(key), str) or not data[key]:
            raise ValueError(f"policy field {key} must be a non-empty string")
    for key in ("allowed_candidate_families", "experimental_families", "field_test_order"):
        if not isinstance(data.get(key), list) or not data[key] or not all(isinstance(x, str) and x for x in data[key]):
            raise ValueError(f"policy field {key} must be a non-empty string array")
    if data["stock_family"] not in data["allowed_candidate_families"]:
        raise ValueError("stock family must be present in allowed candidate families")
    overlap = set(data["allowed_candidate_families"]) & set(data["experimental_families"])
    if overlap:
        raise ValueError(f"candidate and experimental families overlap: {sorted(overlap)}")
    return data


def device_policy(policy: dict, device: dict | None, source: str) -> dict:
    """The policy for this build's phone.

    .github/device-kmi-policy.json describes OnePlus 15. A OnePlus source build for another
    phone (target record from .github/oneplus-devices.json) gets the same fail-closed shape
    for that phone: its own stock family only, no cross-family flash, no runtime claim.
    """
    if source != "oneplus" or not isinstance(device, dict) or not device.get("oneplus_device"):
        return policy
    if device.get("model") == policy.get("model"):
        return policy
    stock_family = str(device.get("stock_kernel_family", ""))
    if not re.fullmatch(r"android[0-9]+-[0-9]+\.[0-9]+", stock_family):
        raise ValueError("target device record has no stock family")
    android, kernel = stock_family.split("-", 1)
    sub = device.get("stock_sublevel")
    return {
        **{k: v for k, v in policy.items() if k != "field_results"},
        "device": str(device.get("name") or device.get("oneplus_device")),
        "model": str(device.get("model", "")),
        "stock_family": stock_family,
        "stock_kernel": f"{kernel}.{sub}-{android}-{device.get('stock_patch_level')}",
        "allowed_candidate_families": [stock_family],
        "experimental_families": [],
        "allow_cross_family_flash": False,
        "field_test_order": [f"{kernel}.{sub} first boot from the OnePlus source"],
        "field_results": {},
    }


def evaluate(policy: dict, family: str, source: str) -> dict:
    if source not in ("aosp", "oneplus"):
        raise ValueError("actual source must be aosp or oneplus")
    if not re.fullmatch(r"android[0-9]+-[0-9]+\.[0-9]+", family):
        raise ValueError("malformed GKI family")
    if source == "oneplus" and family != policy["stock_family"]:
        raise ValueError("OnePlus phone source is fail-closed to the stock family")
    if family == policy["stock_family"]:
        classification = "stock_kmi_family"
    elif family in policy["allowed_candidate_families"]:
        classification = "allowed_same_family_candidate"
    elif family in policy["experimental_families"]:
        classification = "experimental_cross_family"
    else:
        classification = "unlisted_family"
    experimental = classification == "experimental_cross_family"
    listed = classification != "unlisted_family"
    return {
        "schema": 1,
        "device": policy["device"],
        "model": policy["model"],
        "family": family,
        "actual_source": source,
        "stock_family": policy["stock_family"],
        "stock_kernel": policy["stock_kernel"],
        "classification": classification,
        "build_scope": "lab_only" if experimental else ("same_kmi_candidate" if listed else "generic_source_build"),
        "oneplus15_daily_driver_status": "not_attested",
        "oneplus15_flash_compatibility": "lab_only_not_attested" if experimental else "not_attested_requires_field_validation",
        "allow_cross_family_flash": False,
        "runtime_evidence": "unknown",
        "field_test_order": policy["field_test_order"],
        "scope": "device policy for build selection; not physical boot, vendor-module or runtime proof",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", required=True, type=Path)
    ap.add_argument("--family", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--device-file", type=Path, default=None,
                    help="target-device record of this build (written by the build job)")
    args = ap.parse_args()
    device = None
    if args.device_file and args.device_file.is_file():
        device = json.loads(args.device_file.read_text(encoding="utf-8"))
    policy = device_policy(load_policy(args.policy), device, args.source)
    report = evaluate(policy, args.family, args.source)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{report['device']} KMI scope: {report['classification']}; {report['build_scope']}; runtime evidence unknown")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"KMI compatibility policy error: {exc}", file=sys.stderr)
        sys.exit(1)
