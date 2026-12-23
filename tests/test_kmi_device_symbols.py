#!/usr/bin/env python3
"""N7: the KMI CRC guard also checks the CRCs the phone's own vendor modules import."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / ".github/scripts/kmi_crc_guard.py"

STG = """elf_symbol {
  name: "kmalloc_caches"
  crc: 0xdeadbeef
}
elf_symbol {
  name: "module_layout"
  crc: 0x2f4c9d1a
}
"""


class DeviceSymbolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        (self.d / "abi.stg").write_text(STG)
        (self.d / "System.map").write_text(
            "ffff0001 T kmalloc_caches\nffff0002 T module_layout\nffff0003 T snd_core_helper\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_guard(self, symvers, device, *extra):
        (self.d / "vmlinux.symvers").write_text(
            "".join(f"0x{crc:08x}\t{name}\tvmlinux\tEXPORT_SYMBOL_GPL\t\n" for name, crc in symvers.items()))
        (self.d / "dev.txt").write_text(device)
        return subprocess.run([
            sys.executable, "-I", str(GUARD), "--stg", str(self.d / "abi.stg"),
            "--symvers", str(self.d / "vmlinux.symvers"), "--sysmap", str(self.d / "System.map"),
            "--device-symbols", str(self.d / "dev.txt"), "--family", "android16-6.12", *extra,
        ], text=True, capture_output=True, check=False)

    HEADER = ("# KRILIKD vendor symbols (plan N7), written by ASB asbdiag\n"
              "# kernel=6.12.92-android16-5-gabc-4k\n# firmware=CPH2745_16.0.3.500(EX01)\n")
    GOOD = {"kmalloc_caches": 0xdeadbeef, "module_layout": 0x2f4c9d1a, "snd_core_helper": 0x11111111}

    def test_matching_phone_list_passes_and_counts_module_symbols(self):
        dev = self.HEADER + "0xdeadbeef\tkmalloc_caches\n0x11111111\tsnd_core_helper\n0x00000042\tqcom_vendor_only\n"
        run = self.run_guard(self.GOOD, dev)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("3 imports, 0 CRC mismatches, 0 missing vmlinux exports, 1 provided by modules", run.stdout)

    def test_drift_only_the_phone_sees_fails_the_build(self):
        # abi.stg does not list snd_core_helper, so only the phone's list catches the drift.
        dev = self.HEADER + "0x22222222\tsnd_core_helper\n"
        run = self.run_guard(self.GOOD, dev)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("DEV  snd_core_helper: phone 0x22222222 != built 0x11111111", run.stdout)

    def test_lost_export_fails(self):
        built = dict(self.GOOD)
        del built["snd_core_helper"]
        run = self.run_guard(built, self.HEADER + "0x11111111\tsnd_core_helper\n")
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("DEV-MISS snd_core_helper", run.stdout)

    def test_generic_build_reports_without_failing(self):
        run = self.run_guard(self.GOOD, self.HEADER + "0x22222222\tsnd_core_helper\n", "--device-symbols-advisory")
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("DEV  snd_core_helper", run.stdout)
        self.assertIn("advisory on a generic build", run.stdout)

    def test_list_from_another_family_is_skipped(self):
        dev = self.HEADER.replace("6.12.92-android16", "6.6.89-android15") + "0x22222222\tsnd_core_helper\n"
        run = self.run_guard(self.GOOD, dev)
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("read on android15-6.6, this build is android16-6.12; not checked", run.stdout)

    def test_stg_drift_still_fails_alone(self):
        built = dict(self.GOOD, module_layout=0x1)
        run = self.run_guard(built, self.HEADER + "0xdeadbeef\tkmalloc_caches\n")
        self.assertEqual(run.returncode, 1)
        self.assertIn("CRC  module_layout", run.stdout)

    def test_build_action_passes_the_committed_list(self):
        text = (ROOT / ".github/actions/build-kernel/action.yml").read_text(encoding="utf-8")
        self.assertIn('DEVSYM="${{ github.workspace }}/.github/device-vendor-symbols.txt"', text)
        self.assertIn('--device-symbols "$DEVSYM"} \\\n          --family "${{ inputs.version }}"', text)
        self.assertIn('[ "${KERNEL_SOURCE:-aosp}" != oneplus ] && echo --device-symbols-advisory', text)


if __name__ == "__main__":
    unittest.main()
