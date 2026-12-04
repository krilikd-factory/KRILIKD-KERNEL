#!/usr/bin/env python3
"""Contract C1: /sys/kernel/krilikd/caps - apply script, C source shape, stack_id handover."""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".github/scripts"
APPLY = SCRIPTS / "krilikd_caps_apply.py"
SOURCE = ROOT / ".github/kernel-src/krilikd_caps/krilikd_caps.c"
WORKFLOW = ROOT / ".github/workflows/build.yml"
DOC = ROOT / "docs/krilikd-caps.md"
SID = "k-0123456789ab"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fake_tree(root: Path, build_sh=False) -> Path:
    tree = root / "kernel/common"
    files = {
        "drivers/Makefile": "obj-y\t\t\t\t+= base/ block/ misc/ mfd/\n",
        "drivers/misc/Makefile": "obj-$(CONFIG_DUMMY_MISC)\t+= dummy.o\n",
        "include/linux/sysfs.h": "int sysfs_emit_at(char *buf, int at, const char *fmt, ...);\n",
        "include/linux/kobject.h": ("extern struct kobject *kernel_kobj;\n"
                                    "struct kobject * __must_check kobject_create_and_add(const char *name,\n"
                                    "\t\t\t\t\t\tstruct kobject *parent);\n"),
    }
    for relative, text in files.items():
        path = tree / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if build_sh:
        (root / "kernel/build").mkdir(parents=True)
        (root / "kernel/build/build.sh").write_text("#!/bin/sh\n", encoding="utf-8")
    return tree


def run_apply(tree: Path, out: Path, stack=SID, source=SOURCE):
    return subprocess.run([sys.executable, "-I", str(APPLY), "--tree", str(tree), "--source", str(source),
                           "--stack-id", stack, "--output", str(out)], capture_output=True, text=True)


class CapsApplyTest(unittest.TestCase):
    def test_applies_once_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
            r = run_apply(tree, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual((tree / "drivers/misc/krilikd_caps.c").read_bytes(), SOURCE.read_bytes())
            mk = (tree / "drivers/misc/Makefile").read_text()
            self.assertIn("obj-y\t+= krilikd_caps.o\n", mk)
            self.assertIn(f"CFLAGS_krilikd_caps.o\t:= -DKRILIKD_STACK_ID='\"{SID}\"'\n", mk)
            self.assertEqual(json.loads(out.read_text())["status"], "applied")
            r = run_apply(tree, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(out.read_text())["status"], "already_applied")
            self.assertEqual((tree / "drivers/misc/Makefile").read_text(), mk)

    def test_bad_stack_id_becomes_unknown_never_reaches_cflags(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
            self.assertEqual(run_apply(tree, out, stack="k-1'; rm -rf /").returncode, 0)
            mk = (tree / "drivers/misc/Makefile").read_text()
            self.assertIn("-DKRILIKD_STACK_ID='\"unknown\"'", mk)
            self.assertNotIn("rm -rf", mk)

    def test_refuses_partial_or_different_integration(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
            self.assertEqual(run_apply(tree, out).returncode, 0)
            r = run_apply(tree, out, stack="k-ffffffffffff")
            self.assertNotEqual(r.returncode, 0)
            self.assertEqual(json.loads(out.read_text())["status"], "preflight_failed")
        with tempfile.TemporaryDirectory() as tmp:
            tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
            (tree / "drivers/misc/krilikd_caps.c").write_text("other\n")
            self.assertNotEqual(run_apply(tree, out).returncode, 0)
            self.assertNotIn("krilikd_caps", (tree / "drivers/misc/Makefile").read_text())

    def test_refuses_missing_api_anchor_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
            (tree / "include/linux/sysfs.h").write_text("int sysfs_emit(char *buf, const char *fmt, ...);\n")
            self.assertNotEqual(run_apply(tree, out).returncode, 0)
            self.assertFalse((tree / "drivers/misc/krilikd_caps.c").exists())

    def test_rejects_source_with_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
            bad = Path(tmp) / "bad.c"
            bad.write_text(SOURCE.read_text() + "EXPORT_SYMBOL(kc_tokens);\n")
            self.assertNotEqual(run_apply(tree, out, source=bad).returncode, 0)

    def test_predicted_lto_follows_the_build_command(self):
        mod = load("krilikd_caps_apply")
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(mod.predicted_lto(fake_tree(Path(tmp))), "NONE")
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(mod.predicted_lto(fake_tree(Path(tmp), build_sh=True)), "CLANG_THIN")
        build_kernel = (ROOT / ".github/actions/build-kernel/action.yml").read_text()
        self.assertIn("LTO=thin", build_kernel)
        self.assertIn("--config=fast", build_kernel)


class CapsSourceTest(unittest.TestCase):
    def test_tokens_match_the_contract_doc_in_order(self):
        text = SOURCE.read_text()
        tokens = re.findall(r'\{ "([A-Z]+)", IS_ENABLED\(CONFIG_[A-Z0-9_]+\) \}', text)
        self.assertEqual(tuple(tokens), load("krilikd_caps_apply").TOKENS)
        self.assertIn("tokens=" + " ".join(tokens), DOC.read_text())

    def test_read_only_and_kmi_neutral(self):
        text = SOURCE.read_text()
        self.assertIn("__ATTR_RO(caps)", text)
        self.assertNotRegex(text, r"\bEXPORT_SYMBOL\w*\s*\(")
        self.assertNotIn("module_param", text)
        self.assertNotRegex(text, r"_store\b|__ATTR_RW|__ATTR_WO")
        self.assertRegex(text, r'#define KRILIKD_STACK_ID "unknown"')
        for decl in re.findall(r"^(?!static)(?:int|ssize_t|void|bool|const)\b.*$", text, flags=re.M):
            self.fail(f"non-static definition: {decl}")


class StackIdHandoverTest(unittest.TestCase):
    def test_predicted_and_final_ids_agree_and_mismatch_is_reported(self):
        bi = load("build_identity")
        with tempfile.TemporaryDirectory() as tmp:
            ids = Path(tmp) / "inputs.txt"
            ids.write_text("root_commit=" + "a" * 40 + "\nfeature_set=SUSFS+BBG\nautofdo=off\n")
            pred = Path(tmp) / "pred.json"
            subprocess.run([sys.executable, "-I", str(SCRIPTS / "build_identity.py"), "--output", str(pred),
                            "--set-file", str(ids), "--set", "lto=NONE"], check=True, capture_output=True)
            sid = json.loads(pred.read_text())["stack_id"]
            self.assertEqual(sid, bi.build({"root_commit": "a" * 40, "feature_set": "SUSFS+BBG",
                                            "autofdo": "off", "lto": "NONE"})["stack_id"])
            final = Path(tmp) / "final.json"
            ok = subprocess.run([sys.executable, "-I", str(SCRIPTS / "build_identity.py"), "--output", str(final),
                                 "--set-file", str(ids), "--set", "lto=NONE", "--expect", sid,
                                 "--set", "from_run=x"], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout)
            d = json.loads(final.read_text())
            self.assertEqual((d["stack_id"], d["device_stack_id"]), (sid, sid))
            bad = subprocess.run([sys.executable, "-I", str(SCRIPTS / "build_identity.py"), "--output", str(final),
                                  "--set-file", str(ids), "--set", "lto=CLANG_THIN", "--expect", sid],
                                 capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            self.assertIn("::error title=caps stack_id::", bad.stdout)
            self.assertEqual(json.loads(final.read_text())["device_stack_id"], sid)

    def test_workflow_wires_caps_before_the_clean_commit(self):
        wf = WORKFLOW.read_text()
        caps = wf.index("- name: Integrate KRILIKD capability file")
        self.assertLess(wf.index("- name: Apply Kernel Branding"), caps)
        self.assertLess(caps, wf.index("- name: Clean Kernel Flags"))
        self.assertLess(caps, wf.index("- name: Build Normal Kernel"))
        step = wf[caps:wf.index("- name: Clean Kernel Flags")]
        for field in load("build_identity").STACK_FIELDS:
            if field != "lto":
                self.assertIn(f'"{field}=', step, field)
        self.assertIn('--expect "${KRILIKD_CAPS_STACK_ID:-}"', wf)
        self.assertIn("krilikd-caps-provenance.json", wf[wf.index("-BuildInfo"):])


if __name__ == "__main__":
    unittest.main()
