#!/usr/bin/env python3
"""S4: shared caps/energy samples that ASB and KriZygisk test their readers against.

current.txt must follow the driver: when krilikd_caps.c changes its output, this test fails until
the samples (and so every reader's CI) are updated the same day."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "docs/fixtures/krilikd"
DRIVER = (ROOT / ".github/kernel-src/krilikd_caps/krilikd_caps.c").read_text(encoding="utf-8")
TOKENS = re.findall(r'\{ "([A-Z]+)", IS_ENABLED\(CONFIG_[A-Z_]+\) \}', DRIVER)
ENERGY_INT = ("suspends", "sleep_ms", "awake_ms", "sleep_uah", "awake_uah")


def pairs(path):
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out.setdefault(k, v)
    return out


def read_caps(path):
    """Reference reader, as docs/krilikd-caps.md states the rules."""
    kv = pairs(path)
    if kv.get("contract") != "1" or not re.fullmatch(r"k-[0-9a-f]{12}|unknown", kv.get("stack_id", "")):
        return {"valid": False}
    words = kv.get("tokens", "").split()
    if any(not re.fullmatch(r"[A-Z0-9_]+", w) for w in words):
        return {"valid": False}
    return {"valid": True, "contract": 1, "tokens": [w for w in words if w in TOKENS], "stack_id": kv["stack_id"]}


def read_energy(path):
    kv = pairs(path)
    num = {}
    for k, v in kv.items():
        if re.fullmatch(r"-?\d+", v):
            num[k] = int(v)
    if kv.get("contract") != "1" or kv.get("source") != "battery" or any(k not in num for k in ENERGY_INT):
        return {"ok": False}
    out = {"ok": True, **{k: num[k] for k in ENERGY_INT}}
    out["sleep_valid_ms"] = num.get("sleep_valid_ms", num["sleep_ms"])
    out["awake_valid_ms"] = num.get("awake_valid_ms", num["awake_ms"])
    return out


def emitted_keys(function):
    body = DRIVER.split(f"static ssize_t {function}(", 1)[1].split("\n}\n", 1)[0]
    return re.findall(r"(?:\\n|\")([a-z_]+)=%", body)


class ContractFixturesTest(unittest.TestCase):
    index = json.loads((FIX / "index.json").read_text(encoding="utf-8"))

    def test_every_fixture_is_listed_and_exists(self):
        listed = {e["file"] for kind in ("caps", "energy") for e in self.index[kind]}
        on_disk = {str(p.relative_to(FIX)) for p in FIX.rglob("*.txt")}
        self.assertEqual(listed, on_disk)

    def test_reference_reader_reaches_every_expected_result(self):
        for entry in self.index["caps"]:
            want = {k: v for k, v in entry.items() if k != "file"}
            self.assertEqual(read_caps(FIX / entry["file"]), want, entry["file"])
        for entry in self.index["energy"]:
            want = {k: v for k, v in entry.items() if k != "file"}
            self.assertEqual(read_energy(FIX / entry["file"]), want, entry["file"])

    def test_current_caps_follows_the_driver(self):
        self.assertEqual(emitted_keys("caps_show"), ["contract", "stack_id", "arb", "arb_blocked"])
        lines = (FIX / "caps/current.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual([l.split("=", 1)[0] for l in lines], ["contract", "tokens", "stack_id", "arb", "arb_blocked"])
        self.assertIn("contract=%d\\ntokens=", DRIVER)
        self.assertEqual(lines[1], "tokens=" + " ".join(TOKENS))
        contract = re.search(r"#define KRILIKD_CAPS_CONTRACT\s+(\d+)", DRIVER).group(1)
        self.assertEqual(lines[0], f"contract={contract}")

    def test_current_energy_follows_the_driver(self):
        keys = [l.split("=", 1)[0] for l in (FIX / "energy/current.txt").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(keys, emitted_keys("energy_show"))
        contract = re.search(r"#define KRILIKD_ENERGY_CONTRACT\s+(\d+)", DRIVER).group(1)
        self.assertEqual(pairs(FIX / "energy/current.txt")["contract"], contract)

    def test_older_samples_lack_only_later_additions(self):
        cur = emitted_keys("energy_show")
        first = [l.split("=", 1)[0] for l in (FIX / "energy/first_contract.txt").read_text().splitlines()]
        self.assertEqual(first, cur[:len(first)])
        self.assertNotIn("ENERGY", (FIX / "caps/older.txt").read_text())


if __name__ == "__main__":
    unittest.main()
