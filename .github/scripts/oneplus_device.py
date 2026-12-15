#!/usr/bin/env python3
"""Pick the OnePlusOSS source and the target phone for kernel_source=oneplus.

The dispatch form is at GitHub's 25-input limit, so the phone travels in the existing
oneplus_branch input. Its value (the "selector") is one of:
  ""                     the family's default phone (android16-6.12: oneplus_15; android14-6.1: none)
  <device>               e.g. oneplus_13r, ace_5: newest branch of that phone
  <device>:<branch>      that phone with an explicit branch (own, or a same-board phone's)
  <branch>               explicit branch, phone inferred from the branch name (legacy form)

Commands (all fail closed; a refusal prints "reason=<code>" and exits 3):
  select        print shell assignments for resolve_source_and_known_good.sh
  pick          read branch names on stdin, print the newest own branch of the phone
  check-branch  print the catalog pattern a branch matches for the phone
  record        write the target-device record (device.json shape) the build job reads
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / ".github/oneplus-devices.json"
DEVICE_JSON = ROOT / ".github/device.json"
# Android release letters in OnePlusOSS branch names: u=14, v=15, b=16 (Baklava), c=17.
LETTER_RANK = {"u": 14, "v": 15, "b": 16, "c": 17}
BRANCH_RE = re.compile(r"^oneplus/[a-z0-9]+_([a-z])_([0-9]+(?:\.[0-9]+)*)_")
KEY_RE = re.compile(r"^[a-z0-9_]+$")


class Refusal(Exception):
    """A fail-closed refusal with a stable, non-secret reason code."""


def load(catalog: Path, device_json: Path) -> dict:
    data = json.loads(catalog.read_text(encoding="utf-8"))
    for key in ("families", "devices"):
        if not isinstance(data.get(key), dict) or not data[key]:
            raise Refusal("oneplus_device_catalog_invalid")
    dev_json = json.loads(device_json.read_text(encoding="utf-8")) if device_json.is_file() else {}
    devices = {}
    for key, raw in data["devices"].items():
        if not KEY_RE.fullmatch(key) or not isinstance(raw, dict):
            raise Refusal("oneplus_device_catalog_invalid")
        dev = dict(raw)
        if dev.get("from_device_json"):
            # One record per phone: OnePlus 15 keeps living in .github/device.json.
            dev = {
                "family": raw.get("family") or dev_json.get("stock_kernel_family", ""),
                "name": dev_json.get("name", ""),
                "codename": dev_json.get("codename", ""),
                "soc": dev_json.get("soc", ""),
                "model": dev_json.get("model", ""),
                "models_also": list(dev_json.get("models_also", [])),
                "branch_match": [dev_json.get("oneplus_branch_match", "")],
                "repo": dev_json.get("oneplus_kernel_repo", ""),
                "stock_sublevel": dev_json.get("stock_sublevel"),
                "stock_patch_level": dev_json.get("stock_patch_level", ""),
                "firmware": dev_json.get("firmware", ""),
                "from_device_json": True,
            }
        fam = data["families"].get(dev.get("family", ""))
        if not isinstance(fam, dict):
            raise Refusal("oneplus_device_catalog_invalid")
        if not dev.get("from_device_json"):
            dev["repo"] = dev.get("repo") or fam.get("repo", "")
        dev["key"] = key
        devices[key] = dev
    return {"families": data["families"], "devices": devices}


def validate(dev: dict) -> None:
    if not str(dev.get("repo", "")).startswith("https://github.com/OnePlusOSS/"):
        raise Refusal("oneplus_repository_invalid")
    patterns = dev.get("branch_match") or []
    if not patterns or not all(isinstance(p, str) and p.startswith("oneplus/") for p in patterns):
        raise Refusal("oneplus_branch_pattern_missing")
    if not str(dev.get("stock_sublevel", "")).isdigit():
        raise Refusal("device_stock_sublevel_invalid")
    if not re.fullmatch(r"\d{4}-\d{2}", str(dev.get("stock_patch_level", ""))):
        raise Refusal("device_stock_patch_level_invalid")
    models = [dev.get("model", "")] + list(dev.get("models_also", []))
    # Catalog phones must name their models (the install guard checks them). OnePlus 15 keeps
    # its pre-catalog rules: .github/device.json was never required to carry a model.
    if not dev.get("from_device_json") and not any(re.fullmatch(r"[A-Za-z0-9_-]+", str(m)) for m in models):
        raise Refusal("device_model_missing")


def branch_key(branch: str) -> tuple:
    """Newest Android first: version in the name (16.0.0 > 15.0.0 > 14.1.0), then letter, then name."""
    m = BRANCH_RE.match(branch)
    if not m:
        return ((), 0, branch)
    version = tuple(int(x) for x in m.group(2).split("."))
    return (version, LETTER_RANK.get(m.group(1), 0), branch)


def matches(branch: str, patterns: list[str]) -> str:
    for pattern in patterns:
        if fnmatch.fnmatchcase(branch, pattern):
            return pattern
    return ""


def resolve(cat: dict, family: str, selector: str) -> tuple[dict, str]:
    """Return (device, explicit_branch) for a selector, or raise Refusal."""
    fam = cat["families"].get(family)
    if not isinstance(fam, dict):
        raise Refusal("family_without_oneplus_source")
    selector = selector.strip()
    devices = cat["devices"]
    key, branch = "", ""
    if not selector:
        key = fam.get("default_device", "")
        if not key:
            raise Refusal("oneplus_device_required")
    elif ":" in selector:
        key, branch = selector.split(":", 1)
        if key not in devices:
            raise Refusal("oneplus_device_unknown")
        if not branch:
            raise Refusal("oneplus_branch_unavailable")
    elif selector in devices:
        key = selector
    else:
        branch = selector
        own = [k for k, d in devices.items() if d.get("family") == family and matches(branch, d.get("branch_match", []))]
        if len(own) == 1:
            key = own[0]
        elif len(own) > 1:
            raise Refusal("oneplus_branch_ambiguous")
        else:
            # Legacy: an unknown branch is checked against the family's default phone and
            # refused there (oneplus_branch_unavailable), exactly as before the catalog.
            key = fam.get("default_device", "")
            if not key:
                raise Refusal("oneplus_device_required")
    dev = devices[key]
    if dev.get("family") != family:
        raise Refusal("oneplus_device_family_mismatch")
    validate(dev)
    return dev, branch


def check_branch(dev: dict, branch: str, explicit_device: bool) -> str:
    pattern = matches(branch, dev.get("branch_match", []))
    if not pattern and explicit_device:
        pattern = matches(branch, dev.get("same_board_branch_match", []))
    if not pattern:
        raise Refusal("oneplus_branch_unavailable")
    return pattern


def record(dev: dict, family: str, kernel: str, branch: str, pattern: str) -> dict:
    models = [m for m in [dev.get("model", "")] + list(dev.get("models_also", [])) if m]
    return {
        "name": dev.get("name", ""),
        "model": models[0] if models else "",
        "models_also": models[1:],
        "codename": dev.get("codename", ""),
        "soc": dev.get("soc", ""),
        "oneplus_device": dev["key"],
        "file_tag": re.sub(r"[^A-Za-z0-9]", "", str(dev.get("file_tag", ""))),
        "stock_kernel_family": family,
        "stock_kernel": kernel,
        "stock_sublevel": int(dev["stock_sublevel"]),
        "stock_patch_level": dev["stock_patch_level"],
        "oneplus_kernel_repo": dev["repo"],
        "oneplus_branch_match": pattern,
        "oneplus_branch": branch,
        "note": "Target-device record written by .github/scripts/oneplus_device.py for this build.",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("select", "pick", "check-branch", "record"))
    ap.add_argument("--family", required=True)
    ap.add_argument("--selector", default="")
    ap.add_argument("--device", default="")
    ap.add_argument("--branch", default="")
    ap.add_argument("--explicit-device", action="store_true",
                    help="the dispatch named the phone (allows its same-board branches)")
    ap.add_argument("--output", default="")
    ap.add_argument("--catalog", type=Path, default=CATALOG)
    ap.add_argument("--device-json", type=Path, default=DEVICE_JSON)
    a = ap.parse_args()
    try:
        cat = load(a.catalog, a.device_json)
        if a.command == "select":
            dev, branch = resolve(cat, a.family, a.selector)
            explicit = bool(a.selector.strip()) and (a.selector.strip() in cat["devices"] or ":" in a.selector)
            fam = cat["families"][a.family]
            out = {
                "OEM_DEVICE": dev["key"],
                "OEM_DEVICE_EXPLICIT": "1" if explicit else "0",
                "OEM_REPO": dev["repo"],
                "OEM_EXPLICIT_BRANCH": branch,
                "OEM_KERNEL": fam.get("kernel", ""),
                "STOCK_SUB": str(dev["stock_sublevel"]),
                "STOCK_OPL": dev["stock_patch_level"],
                "OEM_MODEL": dev.get("model", ""),
                "OEM_SOC": dev.get("soc", ""),
            }
            for k, v in out.items():
                print(f"{k}={shlex.quote(str(v))}")
            return 0
        dev = cat["devices"].get(a.device)
        if dev is None:
            raise Refusal("oneplus_device_unknown")
        if dev.get("family") != a.family:
            raise Refusal("oneplus_device_family_mismatch")
        validate(dev)
        if a.command == "pick":
            own = [b.strip() for b in sys.stdin.read().split() if b.strip()]
            own = [b for b in own if matches(b, dev["branch_match"])]
            if not own:
                raise Refusal("oneplus_branch_unavailable")
            print(max(own, key=branch_key))
            return 0
        pattern = check_branch(dev, a.branch, a.explicit_device)
        if a.command == "check-branch":
            print(pattern)
            return 0
        if not a.output:
            raise Refusal("output_missing")
        kernel = cat["families"][a.family].get("kernel", "")
        Path(a.output).write_text(json.dumps(record(dev, a.family, kernel, a.branch, pattern),
                                             indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"target device: {dev.get('name') or dev['key']} ({dev.get('model', '')}), {a.branch}")
        return 0
    except Refusal as refusal:
        print(f"reason={refusal}")
        return 3
    except (OSError, ValueError, KeyError) as err:
        print("reason=oneplus_device_catalog_invalid")
        print(f"oneplus_device: {err}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
