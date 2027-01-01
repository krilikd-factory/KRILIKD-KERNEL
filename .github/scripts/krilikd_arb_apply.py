#!/usr/bin/env python3
"""Integrate the KRILIKD anti-rollback fuse guard.

Two edits: a check at the entry of __arm_smccc_smc() in arch/arm64/kernel/smccc-call.S, and the
state file .github/kernel-src/krilikd_arb/krilikd_arb.c built into drivers/misc/. The anchor is the
same in 6.1, 6.6 and 6.12. Every precondition is checked before any file is written; a repeated run
is a no-op, a partial or different integration is refused.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ASM = "arch/arm64/kernel/smccc-call.S"
TARGET = "drivers/misc/krilikd_arb.c"
MAKEFILE = "drivers/misc/Makefile"
OBJECT_LINE = "obj-y\t+= krilikd_arb.o"
ENTRY = "SYM_FUNC_START(__arm_smccc_smc)\n"
ANCHOR = ENTRY + "\tSMCCC\tsmc\nSYM_FUNC_END(__arm_smccc_smc)\nEXPORT_SYMBOL(__arm_smccc_smc)\n"
# SIP owner (2 << 24), service 0x01, command 0x1E. The call type (bit 31) and the 32/64-bit
# convention (bit 30) are masked off: qcom_scm picks them at run time.
FUNCTION_ID = 0x0200011E
GUARD = f"""\
#ifndef __KVM_NVHE_HYPERVISOR__
	/*
	 * KRILIKD: qcom_scm_update_rollback_version() burns the anti-rollback
	 * fuses. Answer that one call with success, see drivers/misc/krilikd_arb.c.
	 * 6.12 builds this file into the KVM hypervisor too, where that state does not exist.
	 * Only the scratch registers x9, x16 and x17 are used before the real call.
	 */
	and	w16, w0, #0x3fffffff
	mov	w17, #{FUNCTION_ID & 0xFFFF:#06x}
	movk	w17, #{FUNCTION_ID >> 16:#06x}, lsl #16
	cmp	w16, w17
	b.ne	.Lkrilikd_arb_pass
	adr_l	x16, krilikd_arb_on
	ldr	w17, [x16]
	cbz	w17, .Lkrilikd_arb_pass
	adr_l	x16, krilikd_arb_blocked
.Lkrilikd_arb_count:
	ldxr	w17, [x16]
	add	w17, w17, #1
	stxr	w9, w17, [x16]
	cbnz	w9, .Lkrilikd_arb_count
	ldr	x16, [sp]
	stp	xzr, xzr, [x16, #ARM_SMCCC_RES_X0_OFFS]
	stp	xzr, xzr, [x16, #ARM_SMCCC_RES_X2_OFFS]
	ret
.Lkrilikd_arb_pass:
#endif
"""
PATCHED = ANCHOR.replace(ENTRY, ENTRY + GUARD, 1)
INCLUDES = ("#include <asm/assembler.h>", "#include <asm/asm-offsets.h>")
# The result pointer is the ninth argument, at [sp] on entry: 6.12 reads it there, 6.1 and 6.6
# after pushing a 16-byte frame. Anything else means the calling convention was changed.
RESULT_LOADS = tuple(f"\tldr\tx4, {where}\n\tstp\tx0, x1, [x4, #ARM_SMCCC_RES_X0_OFFS]\n"
                     for where in ("[sp]", "[sp, #16]"))


def is_applied(tree: Path) -> bool:
    asm, mk = tree / ASM, tree / MAKEFILE
    return (asm.is_file() and PATCHED in asm.read_text(encoding="utf-8")
            and (tree / TARGET).is_file() and OBJECT_LINE in mk.read_text(encoding="utf-8").splitlines())


def apply(tree: Path, source: Path) -> str:
    payload = source.read_bytes()
    asm_path, mk_path, target = tree / ASM, tree / MAKEFILE, tree / TARGET
    asm, mk = asm_path.read_text(encoding="utf-8"), mk_path.read_text(encoding="utf-8")
    if is_applied(tree):
        if target.read_bytes() != payload:
            raise ValueError(f"{TARGET} exists with different content; refusing")
        return "already_applied"
    if "krilikd_arb" in asm or "krilikd_arb" in mk or target.exists():
        raise ValueError("partial or different anti-rollback integration found; refusing")
    for anchor in INCLUDES:
        if anchor not in asm:
            raise ValueError(f"{ASM}: anchor missing: {anchor!r}")
    if not any(load in asm for load in RESULT_LOADS):
        raise ValueError(f"{ASM}: the result pointer is not where the guard expects it")
    if asm.count(ANCHOR) != 1:
        raise ValueError(f"{ASM}: __arm_smccc_smc differs from the reviewed code")
    asm_path.write_text(asm.replace(ANCHOR, PATCHED, 1), encoding="utf-8")
    target.write_bytes(payload)
    mk_path.write_text(mk + ("" if mk.endswith("\n") or not mk else "\n") + OBJECT_LINE + "\n", encoding="utf-8")
    if not is_applied(tree):
        raise ValueError("verification failed after integration")
    return "applied"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tree", required=True)
    parser.add_argument("--source", required=True)
    args = parser.parse_args(argv)
    source = Path(args.source)
    try:
        status = apply(Path(args.tree), source)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"KRILIKD anti-rollback guard error: {exc}", file=sys.stderr)
        return 1
    print(f"KRILIKD anti-rollback guard: {status}, function ID {FUNCTION_ID:#010x}, "
          f"source SHA-256 {hashlib.sha256(source.read_bytes()).hexdigest()}, no exported symbols")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
