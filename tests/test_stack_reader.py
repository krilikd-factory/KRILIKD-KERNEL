#!/usr/bin/env python3
"""docs/stack/krilikd_stack.sh: the reader every module of the stack ships (docs/stack/STACK.md)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "docs/stack/krilikd_stack.sh"
CAPS = ROOT / "docs/fixtures/krilikd"
SHELLS = [s for s in (["sh"], ["bash"], ["mksh"], ["busybox", "sh"]) if shutil.which(s[0])]
KZ = "updateJson=https://raw.githubusercontent.com/krilikd-factory/KriZygisk/main/update.json"


class StackReaderTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.t = Path(self.dir.name)
        (self.t / "adb/modules").mkdir(parents=True)

    def module(self, mid, *flags, extra="", version="V1", code="10", base="modules", booted=True):
        d = self.t / "adb" / base / mid
        d.mkdir(parents=True, exist_ok=True)
        (d / "module.prop").write_text(f"id={mid}\nversion={version}\nversionCode={code}\n{extra}\n", encoding="utf-8")
        if booted:
            (d / "post-fs-data.sh").touch()
        for flag in flags:
            (d / flag).touch()

    def caps(self, name):
        d = self.t / "sys/kernel/krilikd"
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy(CAPS / name, d / "caps")

    def read(self):
        env = dict(os.environ, KS_ADB=str(self.t / "adb"), KS_SYS=str(self.t / "sys"))
        seen = []
        for shell in SHELLS:
            r = subprocess.run([*shell, str(READER)], env=env, capture_output=True, text=True)
            self.assertEqual((r.returncode, r.stderr), (0, ""), shell)
            seen.append(r.stdout)
        self.assertEqual(len(set(seen)), 1, "shells disagree")
        lines = seen[0].splitlines()
        kv = dict(line.split("=", 1) for line in lines)
        self.assertEqual(len(kv), len(lines), "a key is printed twice")
        return kv

    def test_nothing_installed(self):
        kv = self.read()
        self.assertEqual(kv, {
            "contract": "1", "kernel.state": "absent", "susfs": "unknown", "krisusfs.state": "absent",
            "krizygisk.state": "absent", "krintegrity.state": "absent", "asb.state": "absent",
            "zygisk": "none", "owner.props": "none", "owner.unmount": "none",
            "owner.phantom_limit": "none", "reboot": "0", "notes": ""})

    def test_whole_stack(self):
        self.caps("caps/current.txt")
        self.module("krisusfs", version="V4", code="123")
        self.module("krizygisk", version="V5 (1025)", extra="managedFeatures=kernel_umount")
        self.module("krintegrity")
        self.module("AutoSystemBoost", version="V68-test3")
        kv = self.read()
        self.assertEqual((kv["kernel.state"], kv["susfs"], kv["zygisk"]), ("enabled", "kernel", "krizygisk"))
        self.assertEqual((kv["krisusfs.version"], kv["krisusfs.code"]), ("V4", "123"))
        self.assertEqual((kv["krizygisk.version"], kv["asb.version"]), ("V5 (1025)", "V68-test3"))
        self.assertEqual((kv["owner.props"], kv["owner.unmount"], kv["owner.phantom_limit"]),
                         ("krintegrity", "krizygisk", "asb"))
        self.assertEqual((kv["reboot"], kv["notes"]), ("0", ""))

    def test_each_module_alone(self):
        for mid, key in (("krisusfs", "krisusfs"), ("krizygisk", "krizygisk"),
                         ("krintegrity", "krintegrity"), ("AutoSystemBoost", "asb")):
            shutil.rmtree(self.t / "adb/modules")
            self.module(mid)
            kv = self.read()
            on = [k for k, v in kv.items() if k.endswith(".state") and v == "enabled"]
            self.assertEqual(on, [key + ".state"])
            self.assertEqual(kv["notes"], "no_zygisk" if key == "krintegrity" else "")

    def test_caps_follow_the_shared_samples(self):
        for case in json.loads((CAPS / "index.json").read_text(encoding="utf-8"))["caps"]:
            self.caps(case["file"])
            kv = self.read()
            self.assertEqual(kv["kernel.state"], "enabled" if case["valid"] else "untrusted", case["file"])
            if case["valid"]:
                self.assertEqual(kv["kernel.stack_id"], case["stack_id"])
                self.assertLessEqual(set(case["tokens"]), set(kv["kernel.tokens"].split()))
                self.assertEqual(kv["susfs"], "kernel" if "SUSFS" in case["tokens"] else "none")
            else:
                self.assertEqual(kv["susfs"], "unknown")

    def test_states(self):
        self.module("krisusfs", "disable")
        self.module("krizygisk", "remove")
        self.module("krintegrity", "update", booted=False)
        self.module("AutoSystemBoost", "update")
        kv = self.read()
        self.assertEqual([kv[p + ".state"] for p in ("krisusfs", "krizygisk", "krintegrity", "asb")],
                         ["disabled", "removing", "pending", "enabled"])
        self.assertEqual((kv["reboot"], kv["zygisk"], kv["owner.phantom_limit"]), ("1", "none", "asb"))

    def test_staged_only(self):
        self.module("krisusfs", base="modules_update")
        kv = self.read()
        self.assertEqual((kv["krisusfs.state"], kv["krisusfs.version"], kv["reboot"]), ("pending", "V1", "1"))

    def test_shared_zygisk_id(self):
        self.module("zygisksu", extra=KZ)
        kv = self.read()
        self.assertEqual((kv["krizygisk.id"], kv["zygisk"]), ("zygisksu", "krizygisk"))
        self.module("zygisksu", extra="updateJson=https://example.org/other.json")
        kv = self.read()
        self.assertEqual((kv["krizygisk.state"], kv["zygisk"], kv["notes"]), ("absent", "zygisksu", ""))

    def test_conflicts(self):
        self.caps("caps/unknown_keys.txt")
        for mid in ("krisusfs", "krisufs", "krizygisk", "rezygisk"):
            self.module(mid)
        self.assertEqual(self.read()["notes"], "krisusfs_twice two_zygisk no_susfs")

    def test_magisk_zygisk_is_not_guessed(self):
        (self.t / "adb/magisk").mkdir()
        self.module("krintegrity")
        kv = self.read()
        self.assertEqual((kv["zygisk"], kv["notes"]), ("unknown", ""))

    def test_owners_without_the_preferred_one(self):
        self.module("krisusfs")
        self.module("krintegrity", "disable")
        self.module("krizygisk", extra="managedFeatures=kernel_umount_extra,kernel_umount2,2kernel_umount")
        self.module("AutoSystemBoost", "disable")
        kv = self.read()
        self.assertEqual({kv["owner.props"], kv["owner.unmount"], kv["owner.phantom_limit"]}, {"krisusfs"})

    def test_a_module_being_removed_owns_nothing(self):
        self.module("krisusfs")
        self.module("specter")
        self.module("krintegrity", "remove")
        self.assertEqual(self.read()["owner.props"], "specter")
        self.module("specter", "remove")
        self.assertEqual(self.read()["owner.props"], "krisusfs")

    def test_hostile_values_are_dropped(self):
        self.module("krisusfs", version='1"; reboot; <b>', code="$(id)")
        kv = self.read()
        self.assertEqual((kv["krisusfs.state"], kv["krisusfs.version"], kv["krisusfs.code"]), ("enabled", "", ""))


if __name__ == "__main__":
    unittest.main()
