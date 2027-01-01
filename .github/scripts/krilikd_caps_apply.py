#!/usr/bin/env python3
"""Integrate the KRILIKD capability file (/sys/kernel/krilikd/caps, contract C1)
and the sleep-energy counter (/sys/kernel/krilikd/energy, token ENERGY).

The C source lives in this repository (.github/kernel-src/krilikd_caps/) and is
copied byte for byte into drivers/misc/. Two lines are appended to
drivers/misc/Makefile: the always-built object and its per-object CFLAGS,
which carry the build's stack_id. No Kconfig entry: the file reports the final
.config through IS_ENABLED(), so it is built into every KRILIKD image. FAIR has
no config option of its own, so the same CFLAGS line defines CONFIG_KRILIKD_FAIR
when the scheduler sources carry it, and CONFIG_KRILIKD_ARB when the anti-rollback
guard (krilikd_arb_apply.py) is in the tree.

stack_id is the id build_identity.py computes from the same inputs, with the
LTO the build command produces (Kleaf --config=fast: NONE; build.sh LTO=thin:
CLANG_THIN). The post-build identity step compares it with the final id.

Every precondition is checked before any file is written. Re-running on a tree
that already carries exactly this integration is a no-op; a partial or
different integration is refused. The provenance JSON holds source identity
and the stack_id only, never device identifiers or credentials.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SOURCE_NAME = "krilikd_caps.c"
TARGET = "drivers/misc/" + SOURCE_NAME
MAKEFILE = "drivers/misc/Makefile"
OBJECT_LINE = "obj-y\t+= krilikd_caps.o"
STACK_ID_RE = re.compile(r"k-[0-9a-f]{12}")
TOKENS = ("BORE", "ADIOS", "AWL", "RK", "EXECGATE", "SUSFS", "NOMOUNT", "ENERGY", "FAIR", "ARB")
INTERFACES = ("/sys/kernel/krilikd/caps", "/sys/kernel/krilikd/energy")
API_ANCHORS = (
    ("include/linux/sysfs.h", "sysfs_emit_at("),
    ("include/linux/kobject.h", "extern struct kobject *kernel_kobj;"),
    ("include/linux/kobject.h", "kobject_create_and_add("),
    ("include/linux/suspend.h", "register_pm_notifier("),
    ("include/linux/power_supply.h", "power_supply_get_by_name("),
    ("include/linux/power_supply.h", "power_supply_get_property("),
    ("include/linux/power_supply.h", "POWER_SUPPLY_PROP_CHARGE_COUNTER"),
)


def has_fair(tree: Path) -> bool:
    """The FAIR patch (fair_sultan_apply.sh) is in the tree: both of its marks, not one of them."""
    texts = [(tree / f"kernel/sched/{name}") for name in ("sched-pelt.h", "fair.c")]
    pelt, fair = (p.read_text(encoding="utf-8", errors="replace") if p.is_file() else "" for p in texts)
    return "#define LOAD_AVG_PERIOD 16\n" in pelt and \
        bool(re.search(r"sysctl_sched_migration_cost\s+=\s+0UL", fair))


def has_arb(tree: Path) -> bool:
    """krilikd_arb_apply.py has run: the check in __arm_smccc_smc and the state it reads."""
    asm = tree / "arch/arm64/kernel/smccc-call.S"
    return (tree / "drivers/misc/krilikd_arb.c").is_file() and asm.is_file() and \
        "krilikd_arb_blocked" in asm.read_text(encoding="utf-8", errors="replace")


def cflags_line(stack: str, fair: bool = False, arb: bool = False) -> str:
    return (f"CFLAGS_krilikd_caps.o\t:= -DKRILIKD_STACK_ID='\"{stack}\"'"
            + (" -DCONFIG_KRILIKD_FAIR=1" if fair else "")
            + (" -DCONFIG_KRILIKD_ARB=1" if arb else ""))


def predicted_lto(tree: Path) -> str:
    """LTO of the build command in build-kernel: build.sh passes LTO=thin, Kleaf --config=fast."""
    return "CLANG_THIN" if (tree.parent / "build/build.sh").is_file() else "NONE"


def makefile_state(text: str, stack: str, fair: bool = False, arb: bool = False) -> str:
    mentions = [line for line in text.splitlines() if "krilikd_caps" in line]
    if not mentions:
        return "absent"
    if mentions == [OBJECT_LINE, cflags_line(stack, fair, arb)]:
        return "present"
    raise ValueError(f"{MAKEFILE}: a different or duplicate krilikd_caps entry exists; refusing")


def check_source(payload: bytes) -> None:
    text = payload.decode("utf-8")
    if re.search(r"\bEXPORT_SYMBOL\w*\s*\(", text) or "module_param" in text:
        raise ValueError("caps source must not export symbols or take parameters (KMI)")
    if "late_initcall(kc_init);" not in text or "__ATTR_RO(caps)" not in text:
        raise ValueError("caps source lacks its read-only attribute or initcall")
    if "__ATTR_RO(energy)" not in text or "register_pm_notifier(&ke_pm_nb)" not in text:
        raise ValueError("caps source lacks the read-only energy attribute or its PM notifier")
    found = tuple(re.findall(r'\{ "([A-Z]+)", IS_ENABLED\(CONFIG_[A-Z0-9_]+\) \}', text))
    if found != TOKENS:
        raise ValueError(f"caps tokens {found} differ from the contract {TOKENS}")


def apply(args: argparse.Namespace) -> dict:
    tree = Path(args.tree).resolve()
    source = Path(args.source).resolve()
    output = Path(args.output).resolve()
    stack = args.stack_id if STACK_ID_RE.fullmatch(args.stack_id or "") else "unknown"
    report: dict = {
        "schema": 1,
        "feature": "krilikd_caps",
        "contract": 1,
        "stack_id": stack,
        "status": "preflight_failed",
        "scope": "source integration and static checks only; not boot or runtime validation",
    }
    try:
        payload = source.read_bytes()
        report["source_sha256"] = hashlib.sha256(payload).hexdigest()
        check_source(payload)
        for relative, anchor in API_ANCHORS:
            path = tree / relative
            if not path.is_file() or anchor not in path.read_text(encoding="utf-8", errors="replace"):
                raise ValueError(f"API anchor missing in {relative}: {anchor!r}")
        drivers_makefile = (tree / "drivers/Makefile").read_text(encoding="utf-8")
        if not re.search(r"^obj-y\s*\+=.*\bmisc/", drivers_makefile, flags=re.M):
            raise ValueError("drivers/Makefile does not build drivers/misc/ unconditionally")

        fair = report["fair"] = has_fair(tree)
        arb = report["arb"] = has_arb(tree)
        makefile_path, target = tree / MAKEFILE, tree / TARGET
        makefile_text = makefile_path.read_text(encoding="utf-8")
        states = {
            "makefile": makefile_state(makefile_text, stack, fair, arb),
            "source": "absent" if not target.exists() else (
                "present" if target.is_file() and target.read_bytes() == payload else "different"),
        }
        if states["source"] == "different":
            raise ValueError(f"{TARGET} exists with different content; refusing")
        if set(states.values()) == {"present"}:
            report["status"] = "already_applied"
        elif set(states.values()) == {"absent"}:
            target.write_bytes(payload)
            if makefile_text and not makefile_text.endswith("\n"):
                makefile_text += "\n"
            makefile_path.write_text(makefile_text + OBJECT_LINE + "\n" + cflags_line(stack, fair, arb) + "\n",
                                     encoding="utf-8")
            report["status"] = "applied"
        else:
            raise ValueError("partial caps integration found " + json.dumps(states, sort_keys=True)
                             + "; refusing")
        if makefile_state(makefile_path.read_text(encoding="utf-8"), stack, fair, arb) != "present":
            raise ValueError("Makefile verification failed after integration")
        if target.read_bytes() != payload:
            raise ValueError("integrated source differs from the repository copy")
        report["files"] = [TARGET, MAKEFILE]
        report["interfaces"] = list(INTERFACES)
        report["exports_added"] = 0
        return report
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        if report["status"] in ("applied", "already_applied"):
            report["status"] = "verify_failed"
        report["error"] = str(exc)
        raise ValueError(str(exc)) from exc
    finally:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tree", required=True)
    parser.add_argument("--source")
    parser.add_argument("--output")
    parser.add_argument("--stack-id", default="")
    parser.add_argument("--print-lto", action="store_true",
                        help="print the LTO the build command of this tree produces and exit")
    args = parser.parse_args(argv)
    if args.print_lto:
        print(predicted_lto(Path(args.tree).resolve()))
        return 0
    if not args.source or not args.output:
        parser.error("--source and --output are required")
    try:
        report = apply(args)
    except ValueError as exc:
        print(f"KRILIKD caps preflight error: {exc}", file=sys.stderr)
        return 1
    print(f"KRILIKD caps+energy: {report['status']}, contract 1, stack_id {report['stack_id']}, "
          f"{SOURCE_NAME} SHA-256 {report['source_sha256']}, no exported symbols")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
