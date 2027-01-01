#!/usr/bin/env python3
"""Anti-rollback fuse guard: integration, and the real assembly run with a stand-in for `smc`."""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/krilikd_arb_apply.py"
SOURCE = ROOT / ".github/kernel-src/krilikd_arb/krilikd_arb.c"
spec = importlib.util.spec_from_file_location("krilikd_arb_apply", SCRIPT)
arb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arb)

HEAD = "#include <asm/asm-offsets.h>\n#include <asm/assembler.h>\n\n"
TAIL = """\tcbz\tx4, 1f /* no quirk structure */
\tldr\tx9, [x4, #ARM_SMCCC_QUIRK_ID_OFFS]
\tcmp\tx9, #ARM_SMCCC_QUIRK_QCOM_A6
\tb.ne\t1f
\tstr\tx6, [x4, ARM_SMCCC_QUIRK_STATE_OFFS]
"""
RES = "\tstp\tx0, x1, [x4, #ARM_SMCCC_RES_X0_OFFS]\n\tstp\tx2, x3, [x4, #ARM_SMCCC_RES_X2_OFFS]\n"
# The macro as in android16-6.12, and as in 6.1/6.6 (without the SVE alternative).
NEW = ("\t.macro SMCCC instr\n\t\\instr\t#0\n\tldr\tx4, [sp]\n" + RES + "\tldr\tx4, [sp, #8]\n" + TAIL
       + "1:\tret\n\t.endm\n\n")
OLD = ("\t.macro SMCCC instr\n\tstp     x29, x30, [sp, #-16]!\n\tmov\tx29, sp\n\t\\instr\t#0\n\tldr\tx4, [sp, #16]\n"
       + RES + "\tldr\tx4, [sp, #24]\n" + TAIL + "1:\tldp     x29, x30, [sp], #16\n\tret\n\t.endm\n\n")
FAMILIES = {"6.12": HEAD + NEW + arb.ANCHOR, "6.1/6.6": HEAD + OLD + arb.ANCHOR}

SHIM = """#define ARM_SMCCC_RES_X0_OFFS 0
#define ARM_SMCCC_RES_X2_OFFS 16
#define ARM_SMCCC_QUIRK_ID_OFFS 0
#define ARM_SMCCC_QUIRK_STATE_OFFS 8
#define ARM_SMCCC_QUIRK_QCOM_A6 1
#define SYM_FUNC_START(n) .globl n; .type n, %function; n:
#define SYM_FUNC_END(n) .size n, .-n
#define EXPORT_SYMBOL(n)
.macro adr_l, dst, sym
\tadrp\t\\dst, \\sym
\tadd\t\\dst, \\dst, :lo12:\\sym
.endm
/* Firmware stand-in: remembers x0..x7, answers 0xa0..0xa3 and x6 = 0x66. */
.macro firmware, imm
\tadr_l\tx17, seen
\tstp\tx0, x1, [x17]
\tstp\tx2, x3, [x17, #16]
\tstp\tx4, x5, [x17, #32]
\tstp\tx6, x7, [x17, #48]
\tmov\tx0, #0xa0
\tmov\tx1, #0xa1
\tmov\tx2, #0xa2
\tmov\tx3, #0xa3
\tmov\tx6, #0x66
.endm
.text
"""
HARNESS = r"""
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef unsigned long ul;
struct res { ul a[4]; }; struct quirk { ul id, a6; };
void __arm_smccc_smc(ul, ul, ul, ul, ul, ul, ul, ul, struct res *, struct quirk *);
ul seen[8]; int krilikd_arb_on = 1, krilikd_arb_blocked;
static int reached(ul id) {
	struct res r; struct quirk q = { 1, 0 }; ul want[8] = { id, 1, 2, 3, 4, 5, 6, 7 };
	memset(seen, 0xff, sizeof seen); memset(&r, 0x55, sizeof r);
	__arm_smccc_smc(id, 1, 2, 3, 4, 5, 6, 7, &r, &q);
	if (seen[0] == ~0ul) {
		for (int i = 0; i < 4; i++) if (r.a[i]) { puts("stopped call must answer 0"); exit(1); }
		return 0;
	}
	if (memcmp(seen, want, sizeof want) || r.a[0] != 0xa0 || r.a[3] != 0xa3 || q.a6 != 0x66) {
		puts("a passed call was altered"); exit(1);
	}
	return 1;
}
int main(void) {
	static const ul stop[] = { 0x0200011e, 0x4200011e, 0x8200011e, 0xc200011e };
	static const ul pass[] = { 0x0200011d, 0x4200011f, 0x42000c1e, 0x4200021e, 0x0300011e, 0x3200011e,
				   0x4201011e, 0x84000001, 0xc4000001, 0x80000000, 0 };
	for (int i = 0; i < 4; i++) if (reached(stop[i])) { printf("%lx not stopped\n", stop[i]); return 1; }
	if (krilikd_arb_blocked != 4) { puts("bad count"); return 1; }
	for (unsigned i = 0; i < sizeof pass / sizeof *pass; i++)
		if (!reached(pass[i])) { printf("%lx stopped\n", pass[i]); return 1; }
	krilikd_arb_on = 0;
	if (!reached(stop[1]) || krilikd_arb_blocked != 4) { puts("off must pass the call on"); return 1; }
	puts("ok");
	return 0;
}
"""


def tree(root: Path, asm: str) -> Path:
    for name, text in ((arb.ASM, asm), (arb.MAKEFILE, "obj-$(CONFIG_X)\t+= x.o\n")):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    return root


def run(root: Path):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), "--tree", str(root), "--source", str(SOURCE)],
                          capture_output=True, text=True)


class ArbGuardTest(unittest.TestCase):
    def test_applies_once(self):
        for name, asm in FAMILIES.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = tree(Path(tmp), asm)
                self.assertIn("applied", run(root).stdout)
                first = (root / arb.ASM).read_text()
                self.assertEqual(first.replace(arb.GUARD, ""), asm)
                self.assertIn("already_applied", run(root).stdout)
                self.assertEqual((root / arb.ASM).read_text(), first)
                self.assertEqual((root / arb.MAKEFILE).read_text().count("krilikd_arb.o"), 1)

    def test_refuses_unknown_or_partial_source(self):
        good = FAMILIES["6.12"]
        for bad in (good.replace("\tSMCCC\tsmc", "\tnop\n\tSMCCC\tsmc"), good.replace("x4, [sp]\n", "x4, [sp, #32]\n"),
                    good + "// krilikd_arb\n"):
            with tempfile.TemporaryDirectory() as tmp:
                root = tree(Path(tmp), bad)
                self.assertNotEqual(run(root).returncode, 0)
                self.assertEqual((root / arb.ASM).read_text(), bad)
                self.assertFalse((root / arb.TARGET).exists())

    def test_no_exports_and_same_names_in_c_and_asm(self):
        text = SOURCE.read_text()
        self.assertNotIn("EXPORT_SYMBOL(", text)
        for name in ("krilikd_arb_on", "krilikd_arb_blocked"):
            self.assertIn(name, text)
            self.assertIn(name, arb.GUARD)

    def test_hypervisor_copy_has_no_guard(self):
        # 6.12 builds the file into KVM's hypervisor as well, which cannot see the kernel's variables.
        cc = shutil.which("aarch64-linux-gnu-gcc")
        if not cc:
            self.skipTest("no aarch64 compiler")
        asm = (SHIM + FAMILIES["6.12"].replace(HEAD, "").replace(arb.ENTRY, arb.ENTRY + arb.GUARD)
               .replace("\tSMCCC\tsmc", "\tSMCCC\tfirmware"))
        for flags, wanted in (([], True), (["-D__KVM_NVHE_HYPERVISOR__"], False)):
            with tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "a.S").write_text(asm)
                subprocess.run([cc, *flags, "-c", f"{tmp}/a.S", "-o", f"{tmp}/a.o"], check=True)
                self.assertEqual(b"krilikd_arb_on" in (Path(tmp) / "a.o").read_bytes(), wanted)

    def test_workflow_runs_it_before_the_capability_file(self):
        build = (ROOT / ".github/workflows/build.yml").read_text()
        self.assertLess(build.index("uses: ./.github/actions/krilikd-arb"), build.index("krilikd_caps_apply.py"))

    def test_only_the_fuse_call_is_stopped(self):
        gcc, qemu = shutil.which("aarch64-linux-gnu-gcc"), shutil.which("qemu-aarch64-static") or shutil.which("qemu-aarch64")
        if not gcc or not qemu:
            self.skipTest("no aarch64 compiler or qemu-user")
        for name, asm in FAMILIES.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = tree(Path(tmp), asm)
                self.assertEqual(run(root).returncode, 0)
                code = (root / arb.ASM).read_text().replace(HEAD, "").replace("\tSMCCC\tsmc", "\tSMCCC\tfirmware")
                (root / "t.S").write_text(SHIM + code + '.section .note.GNU-stack,"",%progbits\n')
                (root / "h.c").write_text(HARNESS)
                subprocess.run([gcc, "-O2", "-static", "-o", str(root / "t"), str(root / "t.S"), str(root / "h.c")], check=True)
                r = subprocess.run([qemu, str(root / "t")], capture_output=True, text=True, timeout=60)
                self.assertEqual((r.returncode, r.stdout), (0, "ok\n"), r.stderr)


if __name__ == "__main__":
    unittest.main()
