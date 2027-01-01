#!/usr/bin/env python3
"""Contract C1: /sys/kernel/krilikd/caps and /sys/kernel/krilikd/energy - apply script, C source
shape, stack_id handover."""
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
ENERGY_KEYS = ("contract", "source", "suspends", "sleep_ms", "awake_ms", "sleep_uah", "awake_uah",
               "sleep_valid", "awake_valid", "skipped_charging", "no_reading", "now_uah", "boot_ms",
               "sleep_valid_ms", "awake_valid_ms", "awake_since_ms", "awake_since_uah")


def function_body(text: str, name: str) -> str:
    start = re.search(rf"^static [^\n]*\b{name}\(", text, flags=re.M).start()
    return text[start:text.index("\n}\n", start)]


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
        "include/linux/suspend.h": "extern int register_pm_notifier(struct notifier_block *nb);\n",
        "include/linux/power_supply.h": ("\tPOWER_SUPPLY_PROP_CHARGE_COUNTER,\n"
                                         "extern struct power_supply *power_supply_get_by_name(const char *name);\n"
                                         "extern int power_supply_get_property(struct power_supply *psy,\n"),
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
            prov = json.loads(out.read_text())
            self.assertEqual(prov["status"], "applied")
            self.assertEqual(prov["interfaces"], ["/sys/kernel/krilikd/caps", "/sys/kernel/krilikd/energy"])
            r = run_apply(tree, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(out.read_text())["status"], "already_applied")
            self.assertEqual((tree / "drivers/misc/Makefile").read_text(), mk)

    def test_fair_token_only_with_the_whole_patch(self):
        for pelt, cost, want in (("16", "0UL", True), ("16", "500000UL", False), ("32", "0UL", False)):
            with self.subTest(pelt=pelt, cost=cost), tempfile.TemporaryDirectory() as tmp:
                tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
                (tree / "kernel/sched").mkdir(parents=True)
                (tree / "kernel/sched/sched-pelt.h").write_text(f"#define LOAD_AVG_PERIOD {pelt}\n")
                (tree / "kernel/sched/fair.c").write_text(
                    f"__read_mostly unsigned int sysctl_sched_migration_cost\t= {cost};\n")
                self.assertEqual(run_apply(tree, out).returncode, 0)
                self.assertEqual("-DCONFIG_KRILIKD_FAIR=1" in (tree / "drivers/misc/Makefile").read_text(), want)
                self.assertEqual(json.loads(out.read_text())["fair"], want)
                self.assertEqual(run_apply(tree, out).returncode, 0)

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

    def test_refuses_tree_without_energy_apis_before_writing(self):
        for header, anchor in (("include/linux/suspend.h", "register_pm_notifier("),
                               ("include/linux/power_supply.h", "POWER_SUPPLY_PROP_CHARGE_COUNTER"),
                               ("include/linux/power_supply.h", "power_supply_get_property(")):
            with self.subTest(anchor=anchor), tempfile.TemporaryDirectory() as tmp:
                tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
                path = tree / header
                path.write_text(path.read_text().replace(anchor, "x_"))
                r = run_apply(tree, out)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(anchor, r.stderr)
                self.assertFalse((tree / "drivers/misc/krilikd_caps.c").exists())
                self.assertNotIn("krilikd_caps", (tree / "drivers/misc/Makefile").read_text())

    def test_rejects_source_without_energy(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree, out = fake_tree(Path(tmp)), Path(tmp) / "prov.json"
            bad = Path(tmp) / "bad.c"
            bad.write_text(SOURCE.read_text().replace("__ATTR_RO(energy)", "__ATTR_RO(other)"))
            self.assertNotEqual(run_apply(tree, out, source=bad).returncode, 0)
            bad.write_text(SOURCE.read_text().replace('\t{ "ENERGY", IS_ENABLED(CONFIG_PM_SLEEP) },\n', ""))
            self.assertNotEqual(run_apply(tree, out, source=bad).returncode, 0)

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


class EnergySourceTest(unittest.TestCase):
    def test_energy_token_is_effectively_unconditional(self):
        text = SOURCE.read_text()
        tokens = re.findall(r'\{ "([A-Z]+)", IS_ENABLED\((CONFIG_[A-Z0-9_]+)\) \}', text)
        self.assertEqual(tokens[-3:], [("ENERGY", "CONFIG_PM_SLEEP"), ("FAIR", "CONFIG_KRILIKD_FAIR"),
                                       ("ARB", "CONFIG_KRILIKD_ARB")])
        self.assertEqual(load("krilikd_caps_apply").TOKENS[-3:], ("ENERGY", "FAIR", "ARB"))
        self.assertRegex(text, r"#define KRILIKD_CAPS_CONTRACT 1\n")
        self.assertRegex(text, r"#define KRILIKD_ENERGY_CONTRACT 1\n")
        # The energy file is created under the same condition as the token.
        self.assertIn("if (!IS_ENABLED(CONFIG_PM_SLEEP))\n\t\treturn;", function_body(text, "ke_init"))

    def test_read_only_attribute_and_pm_notifier(self):
        text = SOURCE.read_text()
        self.assertIn("__ATTR_RO(energy)", text)
        self.assertIn("register_pm_notifier(&ke_pm_nb)", text)
        self.assertIn("unregister_pm_notifier(&ke_pm_nb)", text)
        notify = function_body(text, "ke_pm_notify")
        for event in ("PM_SUSPEND_PREPARE", "PM_POST_SUSPEND"):
            self.assertIn(event, notify)
        self.assertNotIn("HIBERNATION", text)
        self.assertIn("ktime_get_boottime()", notify)
        init = text[text.index("static int __init kc_init"):]
        self.assertLess(init.index("&kc_caps_attr.attr"), init.index("ke_init(dir);"))

    def test_power_supply_read_once_put_always_and_never_under_lock(self):
        text = SOURCE.read_text()
        read = function_body(text, "ke_read_uah")
        self.assertIn('power_supply_get_by_name("battery")', read)
        self.assertIn("POWER_SUPPLY_PROP_CHARGE_COUNTER", read)
        self.assertIn("#if IS_BUILTIN(CONFIG_POWER_SUPPLY)", read)
        get = read.index("power_supply_get_property(")
        self.assertEqual(read.count("power_supply_put(psy);"), 1)
        self.assertLess(get, read.index("power_supply_put(psy);"))
        self.assertLess(read.index("power_supply_put(psy);"), read.index("if (ret)"))
        self.assertEqual(len(re.findall(r"power_supply_\w+\(", text.replace(read, ""))), 0)
        self.assertNotRegex(text, r"\bspin_lock|\bGFP_ATOMIC|in_atomic\(")
        for name in ("ke_pm_notify", "energy_show"):
            body = function_body(text, name)
            self.assertLess(body.index("ke_read_uah("), body.index("mutex_lock(&ke_lock)"), name)
            for locked in re.findall(r"mutex_lock\(&ke_lock\);(.*?)mutex_unlock\(&ke_lock\);", body, flags=re.S):
                self.assertNotIn("ke_read_uah", locked, name)
                self.assertNotIn("power_supply", locked, name)

    def test_segment_rules(self):
        close = function_body(SOURCE.read_text(), "ke_close")
        # Time always counts; charge only with both readings and no rise.
        self.assertLess(close.index("seg->ns += len;"), close.index("ke.no_reading++"))
        self.assertLess(close.index("ke.no_reading++"), close.index("ke.skipped_charging++"))
        self.assertIn("if (uah > ke.open_uah) {", close)
        self.assertLess(close.index("ke.skipped_charging++"), close.index("seg->uah +="))
        self.assertIn("seg->valid_ns += len;", close)

    def test_energy_keys_in_documented_order(self):
        text = SOURCE.read_text()
        keys = tuple(re.findall(r"(?:\\n|\")([a-z_]+)=%", function_body(text, "energy_show")))
        self.assertEqual(keys, ENERGY_KEYS)
        doc = DOC.read_text()
        section = doc[doc.index("## Sleep-energy counter"):doc.index("## How the build fills it")]
        example = section[section.index("```\n") + 4:]
        example = example[:example.index("```")]
        self.assertEqual(tuple(line.split("=", 1)[0] for line in example.splitlines()), ENERGY_KEYS)
        for key in ENERGY_KEYS:
            self.assertIn(f"`{key}`", section, key)
        self.assertIn("/sys/kernel/krilikd/energy", doc)
        self.assertIn("missing file is not an error", section)
        self.assertIn("not a measurement validated on a device", section)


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
