#!/usr/bin/env python3
"""Boot fixes for OnePlus SM8650 sources (android14-6.1, kernel_source=oneplus: 13R, Ace 5).

1. test_task_ux: the sm8650_b_16.0.0 branches export it from block/blk-mq.c, but the vendor
   module oplus_bsp_sched_assist.ko (first-stage vendor_boot) exports it too, so that module
   fails to load and first-stage init bootloops. The export is dropped; the function stays
   (f2fs calls it built-in).
   https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8650/issues/42
   Same fix in WildKernels (rule dont-export-test-task-ux, android14-6.1 >= 141, used by
   their OP13r / OP-ACE-5 builds):
   https://github.com/WildKernels/OnePlus_KernelSU_SUSFS/commit/b107df3d2c107b9a6743bd2598d306e09a4d488a
2. task_struct KABI slots: the public tree puts dmabuf_info in slot 4 when CONFIG_SLIM_SCHED is
   set; the stock kernel the vendor modules were built against keeps it in slot 2. Moved back
   to slot 2 (sched_prop 3, scx 4) on 6.1.157 and newer, exactly as WildKernels does for every
   6.1.157+ tree with this layout, which includes the oneplus_13r branch their OP13r builds use:
   https://github.com/WildKernels/OnePlus_KernelSU_SUSFS/commit/ae58d5e2289022156a4801be5cc1487d2c208335

Prints one summary line per fix. Exits 1 if a tree is in an unexpected state.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

EXPORT = "EXPORT_SYMBOL_GPL(test_task_ux);"
SLOTS_OLD = (
    "\tANDROID_KABI_USE(1, unsigned int saved_state);\n"
    "#ifdef CONFIG_SLIM_SCHED\n"
    "\tANDROID_KABI_USE(2, unsigned long sched_prop);\n"
    "\tANDROID_KABI_USE(3, struct sched_ext_entity *scx);\n"
    "\tANDROID_KABI_USE(4, struct task_dma_buf_info *dmabuf_info);\n"
    "#else\n"
    "\tANDROID_KABI_USE(2, struct task_dma_buf_info *dmabuf_info);\n"
    "\tANDROID_KABI_RESERVE(3);\n"
    "\tANDROID_KABI_RESERVE(4);\n"
    "#endif\n"
)
SLOTS_NEW = (
    "\tANDROID_KABI_USE(1, unsigned int saved_state);\n"
    "\tANDROID_KABI_USE(2, struct task_dma_buf_info *dmabuf_info);\n"
    "#ifdef CONFIG_SLIM_SCHED\n"
    "\tANDROID_KABI_USE(3, unsigned long sched_prop);\n"
    "\tANDROID_KABI_USE(4, struct sched_ext_entity *scx);\n"
    "#else\n"
    "\tANDROID_KABI_RESERVE(3);\n"
    "\tANDROID_KABI_RESERVE(4);\n"
    "#endif\n"
)


def fix_export(root: Path) -> str:
    path = root / "block/blk-mq.c"
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    hits = [i for i, line in enumerate(lines) if line.strip() == EXPORT]
    if len(hits) > 1:
        raise ValueError(f"{path}: {len(hits)} test_task_ux exports, expected at most one")
    if not hits:
        return "test_task_ux: not exported by this tree, nothing to drop"
    del lines[hits[0]]
    path.write_text("".join(lines), encoding="utf-8")
    if EXPORT in path.read_text(encoding="utf-8"):
        raise ValueError(f"{path}: test_task_ux export still present")
    return "test_task_ux: duplicate export dropped from block/blk-mq.c (vendor oplus_bsp_sched_assist.ko exports it)"


def fix_slots(root: Path, sublevel: int) -> str:
    path = root / "include/linux/sched.h"
    text = path.read_text(encoding="utf-8")
    if sublevel < 157:
        return f"task_struct KABI slots: left as is on 6.1.{sublevel} (fix is for 6.1.157 and newer)"
    count = text.count(SLOTS_OLD)
    if count > 1:
        raise ValueError(f"{path}: SLIM_SCHED KABI block found {count} times")
    if not count:
        state = "already slot 2" if SLOTS_NEW in text else "layout not recognised"
        return f"task_struct KABI slots: left as is ({state})"
    path.write_text(text.replace(SLOTS_OLD, SLOTS_NEW), encoding="utf-8")
    if SLOTS_NEW not in path.read_text(encoding="utf-8"):
        raise ValueError(f"{path}: KABI slot alignment did not apply")
    return "task_struct KABI slots: dmabuf_info moved to slot 2 (sched_prop 3, scx 4), stock layout"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True, help="kernel/common")
    ap.add_argument("--sublevel", type=int, required=True)
    a = ap.parse_args()
    try:
        for line in (fix_export(a.root), fix_slots(a.root, a.sublevel)):
            print(line)
    except (OSError, ValueError) as err:
        print(f"oneplus_sm8650_boot_fixes: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
