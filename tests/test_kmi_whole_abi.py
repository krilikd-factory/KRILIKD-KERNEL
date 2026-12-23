#!/usr/bin/env python3
"""The KMI CRC guard compares every abi.stg symbol, not only those in the vendor lists."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / ".github/scripts/kmi_crc_guard.py"
STOCK = {"module_layout": 0x2f4c9d1a, "alarmtimer_get_rtcdev": 0xa81ea880, "tcp_poll": 0x11111111,
         "nfc_register": 0x33333333}


class WholeAbiTest(unittest.TestCase):
    def guard(self, changed=(), dropped=(), family="android16-6.12", known="android16-6.12 tcp_poll\n"):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "abi.stg").write_text("".join(
                f'elf_symbol {{\n  name: "{n}"\n  crc: 0x{c:08x}\n}}\n' for n, c in STOCK.items()))
            built = {n: c for n, c in STOCK.items() if n != "nfc_register" and n not in dropped}
            built.update(changed)
            (d / "sv").write_text("".join(f"0x{c:08x}\t{n}\tvmlinux\tEXPORT_SYMBOL_GPL\t\n" for n, c in built.items()))
            (d / "map").write_text("".join(f"ffff0001 T {n}\n" for n in STOCK if n != "nfc_register"))
            (d / "qcom").write_text("[abi_symbol_list]\n  module_layout\n")
            (d / "known").write_text("# comment\n" + known)
            return subprocess.run([sys.executable, "-I", str(GUARD), "--stg", str(d / "abi.stg"),
                                   "--symvers", str(d / "sv"), "--sysmap", str(d / "map"), "--lists", str(d / "qcom"),
                                   "--family", family, "--known-drift", str(d / "known")],
                                  text=True, capture_output=True, check=False)

    def test_the_drift_of_build_101_fails(self):
        run = self.guard({"alarmtimer_get_rtcdev": 0xa76a13bc})
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("1 symbols checked, 0 CRC mismatches", run.stdout)
        self.assertIn("NEW  alarmtimer_get_rtcdev: stock 0xa81ea880 != built 0xa76a13bc", run.stdout)

    def test_drift_that_is_known_to_boot_passes(self):
        run = self.guard({"tcp_poll": 0x22222222})
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("1 CRC mismatches, 0 missing vmlinux exports, 0 not known to boot", run.stdout)

    def test_a_lost_export_fails(self):
        run = self.guard(dropped=("alarmtimer_get_rtcdev",))
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("alarmtimer_get_rtcdev: stock 0xa81ea880 != no longer exported", run.stdout)

    def test_a_family_without_a_booting_build_is_only_reported(self):
        run = self.guard({"alarmtimer_get_rtcdev": 1}, family="android15-6.6")
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("advisory: no booting build of android15-6.6", run.stdout)

    def test_the_build_uses_it(self):
        action = (ROOT / ".github/actions/build-kernel/action.yml").read_text()
        self.assertIn('--family "${{ inputs.version }}" --known-drift', action)
        self.assertIn("android16-6.12 tcp_poll\n", (ROOT / ".github/kmi-known-drift.txt").read_text())


if __name__ == "__main__":
    unittest.main()
