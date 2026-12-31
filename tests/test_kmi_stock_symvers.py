#!/usr/bin/env python3
"""The KMI CRC guard compares the build with the exports of the GKI build the phone ships."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / ".github/scripts/kmi_crc_guard.py"
STOCK_FILE = ROOT / ".github/stock-gki-symvers.txt"
STOCK = {"module_layout": 0x2f4c9d1a, "tcp_poll": 0x11111111, "kernel_read": 0x22222222, "_RNvX_page": 0x33333333}
HEADER = "# kernel=6.12.69-android16-6-gb1d12d482d76-ab16966461-4k\n"


class StockSymversTest(unittest.TestCase):
    def guard(self, changed=(), dropped=(), family="android16-6.12", version="6.12.69", header=HEADER):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "abi.stg").write_text('elf_symbol {\n  name: "module_layout"\n  crc: 0x2f4c9d1a\n}\n')
            built = {n: c for n, c in STOCK.items() if n not in dropped}
            built.update(changed)
            (d / "sv").write_text("".join(f"0x{c:08x}\t{n}\tvmlinux\tEXPORT_SYMBOL\t\n" for n, c in built.items()))
            (d / "stock").write_text(header + "".join(f"0x{c:08x} {n}\n" for n, c in STOCK.items()))
            (d / "known").write_text("android16-6.12 tcp_poll\n")
            return subprocess.run([sys.executable, "-I", str(GUARD), "--stg", str(d / "abi.stg"), "--symvers", str(d / "sv"),
                                   "--family", family, "--kernel-version", version, "--known-drift", str(d / "known"),
                                   "--stock-symvers", str(d / "stock")], text=True, capture_output=True, check=False)

    def test_the_same_exports_pass(self):
        run = self.guard()
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("4 exports, 0 CRC mismatches, 0 missing", run.stdout)

    def test_a_symbol_abi_stg_does_not_record_fails(self):
        run = self.guard({"kernel_read": 1})
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("STOCK  kernel_read: stock 0x22222222 != built 0x00000001", run.stdout)

    def test_a_lost_export_fails(self):
        run = self.guard(dropped=("kernel_read",))
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("kernel_read: stock 0x22222222 != no longer exported", run.stdout)

    def test_known_drift_and_rust_do_not_fail(self):
        run = self.guard({"tcp_poll": 1, "_RNvX_page": 2})
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("2 CRC mismatches, 0 missing, 0 not known to boot, 1 Rust", run.stdout)
        self.assertIn("rust_binder.ko may not load", run.stdout)

    def test_another_kernel_is_not_checked(self):
        for family, version in (("android16-6.12", "6.12.38"), ("android15-6.6", "6.6.118"), ("android16-6.12", "")):
            run = self.guard({"kernel_read": 1}, family=family, version=version)
            self.assertEqual(run.returncode, 0, run.stdout)
            self.assertIn("not checked", run.stdout)

    def test_a_file_without_its_kernel_release_fails(self):
        self.assertEqual(self.guard(header="").returncode, 1)

    def test_the_committed_list_and_the_build_step(self):
        text = STOCK_FILE.read_text()
        self.assertIn("# kernel=6.12.69-android16-6-g", text)
        rows = [line.split() for line in text.splitlines() if not line.startswith("#")]
        self.assertGreater(len(rows), 9000)
        self.assertTrue(all(len(r) == 2 and re.fullmatch(r"0x[0-9a-f]{8}", r[0]) for r in rows))
        action = (ROOT / ".github/actions/build-kernel/action.yml").read_text()
        self.assertIn('.github/stock-gki-symvers.txt" --kernel-version "$KVER"', action)
        awk = re.search(r"awk '([^']+)' common/Makefile", action).group(1)
        makefile = "# SPDX\nVERSION = 6\nPATCHLEVEL = 12\nSUBLEVEL = 69\nEXTRAVERSION =\nNAME = x\n"
        out = subprocess.run(["awk", awk], input=makefile, text=True, capture_output=True, check=True).stdout
        self.assertEqual(out.strip(), "6.12.69")


if __name__ == "__main__":
    unittest.main()
