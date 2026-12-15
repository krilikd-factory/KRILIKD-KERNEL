#!/usr/bin/env python3
"""Create and validate privacy-bounded device-validation attestations.

Schema 1 is the manual checklist. Schema 2 is the same ten checks filled in on the phone by
ASB's asbdiag (KRILIKD plan N1), bound to the build by stack_id instead of the run id.

A passed checklist is an explicit user attestation, not automated proof. A
URL-only promotion instead records the dispatcher's narrower manual boot
confirmation and labels it boot_attested_only. Both modes require a successful
*stable* build. Candidate builds remain ineligible until their reviewed patches
are enabled and rebuilt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

CHECKS = (
    "boot", "vendor_modules", "display_touch", "wifi", "cellular",
    "camera", "audio", "storage", "thermal", "asb",
)
FORBIDDEN_KEYS = re.compile(r"(^|_)(serial|imei|imsi|account|email|ip_address|mac_address)($|_)", re.I)


def pins_entry(path: Path) -> tuple[str, dict]:
    outer = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(outer, dict) or len(outer) != 1:
        raise ValueError(f"{path}: expected exactly one known-good candidate entry")
    key, value = next(iter(outer.items()))
    if not isinstance(value, dict) or not value.get("file"):
        raise ValueError(f"{path}: candidate has no build file identity")
    return key, value


def target_device(pins: dict) -> str:
    """The phone the build is for, as its pins record it (target_model, from the build's
    device record: CPH2691 for the 13R, PKG110 for the Ace 5). Pins written before
    target_model existed are OnePlus 15 builds.
    shortcut: only the primary model code is accepted (13R CPH2645/CPH2647 owners attest as
    CPH2691); carry models_also in the pins if those need their own reports."""
    return str(pins.get("target_model") or "CPH2745")


def template(pins_path: Path) -> dict:
    _, pins = pins_entry(pins_path)
    run = pins.get("from_run", "").rstrip("/").rsplit("/", 1)[-1]
    return {
        "schema": 1,
        "run_id": run,
        "build": pins["file"],
        "device": target_device(pins),
        "kernel_release": "fill-from-uname-r",
        "checks": {name: "not_run" for name in CHECKS},
        "tested_at": "YYYY-MM-DDTHH:MM:SSZ",
        "evidence_ref": "optional issue/log URL; do not include serial, IMEI, account or network identifiers",
        "attestation": "manual_device_checks_not_independent_proof",
    }


def _walk_keys(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from _walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_keys(child)


def validate_one(report: dict, pins_path: Path) -> dict:
    _, pins = pins_entry(pins_path)
    if not isinstance(report, dict) or report.get("schema") != 1:
        raise ValueError("validation report must be an object with schema=1")
    if any(FORBIDDEN_KEYS.search(str(key)) for key in _walk_keys(report)):
        raise ValueError("validation report contains a forbidden identifier field")
    expected_run = pins.get("from_run", "").rstrip("/").rsplit("/", 1)[-1]
    if str(report.get("run_id")) != expected_run or report.get("build") != pins.get("file"):
        raise ValueError(f"validation report does not match {pins['file']} and run {expected_run}")
    if report.get("device") != target_device(pins):
        raise ValueError("validation report targets a different device")
    release = report.get("kernel_release", "")
    if not isinstance(release, str) or not release.strip() or release == "fill-from-uname-r":
        raise ValueError("kernel_release must contain the tested uname -r value")
    checks = report.get("checks")
    if not isinstance(checks, dict):
        raise ValueError("checks must be an object")
    incomplete = [name for name in CHECKS if checks.get(name) != "passed"]
    if incomplete:
        raise ValueError("device checks not passed: " + ", ".join(incomplete))
    if set(checks) - set(CHECKS):
        raise ValueError("unknown device check keys")
    tested_at = report.get("tested_at", "")
    if not isinstance(tested_at, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", tested_at):
        raise ValueError("tested_at must be an explicit UTC timestamp")
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    return {
        "status": "attested_passed",
        "sha256": hashlib.sha256(canonical).hexdigest(),
        "tested_at": tested_at,
        "kernel_release": release,
        "scope": "manual device attestation; not independent automated proof",
    }


STACK_ID = re.compile(r"k-[0-9a-f]{12}")
DETAIL = re.compile(r"[A-Za-z0-9 ._,:/()-]{0,120}")


def validate_auto(report: dict, pins_path: Path) -> dict:
    """N1: the ten checks filled in on the phone by ASB (asbdiag, schema 2).

    The phone does not know the Actions run, so the report is bound to the build by the
    stack_id its kernel publishes in /sys/kernel/krilikd/caps, which the build recorded in its
    pins. Same privacy and completeness rules as the manual checklist."""
    _, pins = pins_entry(pins_path)
    if not isinstance(report, dict) or report.get("schema") != 2 or report.get("source") != "asb_auto":
        raise ValueError("automatic report must be an object with schema=2 and source=asb_auto")
    if any(FORBIDDEN_KEYS.search(str(key)) for key in _walk_keys(report)):
        raise ValueError("validation report contains a forbidden identifier field")
    stack = pins.get("stack_id", "")
    if not isinstance(stack, str) or not STACK_ID.fullmatch(stack):
        raise ValueError(f"{pins['file']} has no stack_id in its pins; it cannot be matched to an automatic report")
    if report.get("stack_id") != stack:
        raise ValueError(f"automatic report is for stack {report.get('stack_id')!r}, {pins['file']} is {stack}")
    if report.get("device") != target_device(pins):
        raise ValueError("validation report targets a different device")
    release = report.get("kernel_release", "")
    if not isinstance(release, str) or not re.fullmatch(r"[A-Za-z0-9._+-]{1,80}", release):
        raise ValueError("kernel_release must contain the tested uname -r value")
    checks = report.get("checks")
    if not isinstance(checks, dict):
        raise ValueError("checks must be an object")
    if set(checks) - set(CHECKS):
        raise ValueError("unknown device check keys")
    incomplete = [name for name in CHECKS if checks.get(name) != "passed"]
    if incomplete:
        raise ValueError("device checks not passed: " + ", ".join(incomplete))
    details = report.get("details", {})
    if not isinstance(details, dict) or set(details) - set(CHECKS) or not all(
            isinstance(v, str) and DETAIL.fullmatch(v) for v in details.values()):
        raise ValueError("details must map check names to short plain text")
    tested_at = report.get("tested_at", "")
    if not isinstance(tested_at, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", tested_at):
        raise ValueError("tested_at must be an explicit UTC timestamp")
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    return {
        "status": "auto_passed",
        "sha256": hashlib.sha256(canonical).hexdigest(),
        "tested_at": tested_at,
        "kernel_release": release,
        "stack_id": stack,
        "scope": "ten device checks run on the phone by ASB (asbdiag), matched to this build by stack_id; "
                 "automated evidence, not an independent audit of every feature",
    }


def report_matches(report, entry: dict) -> bool:
    if not isinstance(report, dict):
        return False
    if report.get("schema") == 2:
        return bool(entry.get("stack_id")) and report.get("stack_id") == entry.get("stack_id")
    return report.get("build") == entry["file"]


def boot_attestation(pins_path: Path, confirmed_at: str) -> dict:
    """Record only the manual boot confirmation implied by a URL-only dispatch."""
    _, pins = pins_entry(pins_path)
    if not isinstance(confirmed_at, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", confirmed_at):
        raise ValueError("confirmed_at must be an explicit UTC timestamp")
    run_id = pins.get("from_run", "").rstrip("/").rsplit("/", 1)[-1]
    if not re.fullmatch(r"[0-9]+", run_id):
        raise ValueError("candidate is not bound to a numeric Actions run")
    payload = {
        "status": "boot_attested_only",
        "run_id": run_id,
        "build": pins["file"],
        "tested_at": confirmed_at,
        "attestation": "manual_boot_confirmation_by_workflow_dispatcher",
        "scope": "boot only; vendor modules, display, network, camera, audio, storage, thermal and ASB not attested",
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["sha256"] = hashlib.sha256(canonical).hexdigest()
    return payload


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    tpl = sub.add_parser("template")
    tpl.add_argument("--pins", required=True)
    tpl.add_argument("--output", required=True)
    val = sub.add_parser("validate")
    val.add_argument("--pins", action="append", required=True)
    val.add_argument("--data", default="", help="optional JSON object/array of completed full reports")
    val.add_argument("--boot-confirmed", action="store_true",
                     help="record only the dispatcher's manual boot confirmation; requires --confirmed-at")
    val.add_argument("--confirmed-at", default="", help="UTC timestamp for --boot-confirmed")
    val.add_argument("--output", required=True)
    a = ap.parse_args()
    if a.command == "template":
        result = template(Path(a.pins))
    else:
        has_data = bool(a.data.strip())
        if has_data == a.boot_confirmed:
            raise ValueError("use exactly one of --data or --boot-confirmed")
        if a.confirmed_at and not a.boot_confirmed:
            raise ValueError("--confirmed-at is valid only with --boot-confirmed")
        if a.boot_confirmed and not a.confirmed_at:
            raise ValueError("--boot-confirmed requires --confirmed-at")
        result = {}
        if a.boot_confirmed:
            for pin in a.pins:
                _, entry = pins_entry(Path(pin))
                result[entry["file"]] = boot_attestation(Path(pin), a.confirmed_at)
        else:
            if len(a.data) > 262144:
                raise ValueError("validation JSON is too large")
            data = a.data.strip()
            if data.startswith("evidence_json:"):  # the asbdiag line pasted whole
                data = data[len("evidence_json:"):].strip()
            decoded = json.loads(data)
            reports = decoded if isinstance(decoded, list) else [decoded]
            for pin in a.pins:
                _, entry = pins_entry(Path(pin))
                matches = [r for r in reports if report_matches(r, entry)]
                if len(matches) != 1:
                    raise ValueError(f"need exactly one validation report for {entry['file']}"
                                     + (f" (stack_id {entry.get('stack_id') or 'not recorded'})"))
                check = validate_auto if matches[0].get("schema") == 2 else validate_one
                result[entry["file"]] = check(matches[0], Path(pin))
    Path(a.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"device evidence error: {exc}", file=sys.stderr)
        sys.exit(1)
