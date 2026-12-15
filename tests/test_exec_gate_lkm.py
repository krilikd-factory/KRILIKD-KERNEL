"""The exec gate as a loadable module for stock GKI (docs/EXEC_GATE_LKM.md): source, checks
and the manual build workflow. The module itself is built in CI (exec-gate-lkm.yml); here
everything that can be decided without a kernel tree is."""

import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github/scripts"))
import exec_gate_lkm as lkm  # noqa: E402

GATE = ROOT / ".github/kernel-src/krilikd_exec_gate/krilikd_exec_gate.c"
LKM_DIR = ROOT / ".github/kernel-src/krilikd_exec_gate_lkm"
WRAPPER = LKM_DIR / "krilikd_exec_gate_lkm.c"
ALLOW = LKM_DIR / "kmi-imports.json"
WORKFLOW = ROOT / ".github/workflows/exec-gate-lkm.yml"
DOC = ROOT / "docs/EXEC_GATE_LKM.md"
PROPOSAL = ROOT / "docs/EXEC_GATE_UPSTREAM_PROPOSAL.md"
KMIS = ("android13-5.15", "android14-6.1", "android15-6.6", "android16-6.12")
CORE = ("for_each_kernel_tracepoint", "tracepoint_probe_register", "register_kprobe", "unregister_kprobe",
        "sprint_symbol_no_offset", "misc_register", "misc_deregister", "wait_for_completion_killable_timeout",
        "complete_all", "capable", "stream_open")


def code(text):
    """C without comments, so a word in a comment never satisfies a check."""
    return re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)


class SourceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = WRAPPER.read_text(encoding="utf-8")
        cls.src = code(cls.raw)
        cls.gate = code(GATE.read_text(encoding="utf-8"))

    def test_compiles_the_built_in_gate_unchanged(self):
        includes = re.findall(r'#include\s+"([^"]+)"', self.src)
        self.assertEqual(includes, ["../krilikd_exec_gate/krilikd_exec_gate.c"])
        self.assertTrue((LKM_DIR / includes[0]).resolve() == GATE.resolve())
        makefile = (LKM_DIR / "Makefile").read_text(encoding="utf-8")
        self.assertIn("obj-m := krilikd_exec_gate.o", makefile)
        self.assertIn("krilikd_exec_gate-y := krilikd_exec_gate_lkm.o", makefile)

    def test_every_gate_header_comes_first(self):
        before = self.src.split('#include "../krilikd_exec_gate/krilikd_exec_gate.c"')[0]
        for header in re.findall(r"#include\s+<([^>]+)>", self.gate):
            self.assertIn("#include <%s>" % header, before, header)
        # The renames are set after the headers and dropped right after the gate source.
        self.assertLess(before.rindex("#include <"), before.index("#define task_work_add("))
        after = self.src.split('#include "../krilikd_exec_gate/krilikd_exec_gate.c"')[1]
        self.assertIn("#undef task_work_add", after)
        self.assertIn("#undef register_trace_sched_process_exec", after)
        # The gate source uses exactly the calls that are renamed.
        self.assertIn("task_work_add(p, &rec->work, TWA_RESUME)", self.gate)
        self.assertIn("register_trace_sched_process_exec(kxg_probe, NULL)", self.gate)
        self.assertIn("late_initcall(kxg_init);", self.gate)

    def test_permanent_gpl_module_without_exports(self):
        self.assertIn('MODULE_LICENSE("GPL");', self.src)
        for word in ("module_exit", "cleanup_module", "EXPORT_SYMBOL", "module_param", "debugfs", "proc_create"):
            self.assertNotIn(word, self.src + self.gate, word)

    def test_refusals_run_before_the_device_exists(self):
        prepare = re.search(r"static int __init kxgm_prepare\(void\)\n\{(.*?)\n\}", self.src, re.S).group(1)
        for needle in ("for_each_kernel_tracepoint(kxgm_find_tp", "kxgm_builtin_gate(kxgm_tp)", "-EEXIST",
                       "kxgm_resolve()"):
            self.assertIn(needle, prepare)
        # module_init runs kxgm_prepare() and only then the gate's own kxg_init().
        self.assertRegex(self.raw, r"int ret = kxgm_prepare\(\);[\s\\]*return ret \? ret : fn\(\);")

    def test_task_work_add_direct_only_where_exported(self):
        m = re.search(r"#if LINUX_VERSION_CODE >= KERNEL_VERSION\(6, 12, 0\)(.*?)#else(.*?)#endif", self.src, re.S)
        new, old = m.group(1), m.group(2)
        self.assertIn("return task_work_add(task, work, notify);", new)
        self.assertNotIn("task_work_add(task", old.replace("kxgm_twa(task", ""))
        self.assertIn('.symbol_name = "task_work_add"', old)
        self.assertRegex(old, r"(?s)ret = register_kprobe\(&kp\);.*?kxgm_twa = \(kxgm_twa_t\)kp\.addr;\s*"
                              r"unregister_kprobe\(&kp\);")
        self.assertIn("static int __nocfi kxgm_task_work_add(", old)
        self.assertIn("__ro_after_init", old)

    def test_builtin_probe_read_like_the_tracepoint_does(self):
        body = re.search(r"static bool __init kxgm_builtin_gate\(.*?\n\}", self.src, re.S).group(0)
        self.assertLess(body.index("preempt_disable();"), body.index("rcu_dereference_sched(tp->funcs)"))
        self.assertLess(body.index("rcu_dereference_sched(tp->funcs)"), body.index("preempt_enable();"))
        self.assertIn("sprint_symbol_no_offset(name, (unsigned long)f->func)", body)


BUILTIN_HARNESS = r"""
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#define KXGM_BUILTIN_PROBE "kxg_probe"
@FUNC@
int main(void)
{
	const char *names[] = { "kxg_probe", "kxg_probe.cfi_jt", "kxg_probe.llvm.4711",
		"kxg_probe [krilikd_exec_gate]", "kxg_probe.cfi_jt [krilikd_exec_gate]", "kxg_probe2",
		"kxg_prob", "", "perf_trace_sched_process_exec", "kxg_probe [other]" };
	unsigned int i;

	for (i = 0; i < sizeof(names) / sizeof(names[0]); i++)
		printf("%s|%d\n", names[i], kxgm_is_builtin_probe(names[i]));
	return 0;
}
"""


class BuiltinProbeNameHostTest(unittest.TestCase):
    def test_only_a_vmlinux_kxg_probe_counts(self):
        compiler = next((c for c in (os.environ.get("CC"), "cc", "gcc", "clang") if c and shutil.which(c)), None)
        if compiler is None:
            self.skipTest("no C compiler on this host")
        src = WRAPPER.read_text(encoding="utf-8")
        func = re.search(r"static bool kxgm_is_builtin_probe\(const char \*name\)\n\{.*?\n\}\n", src, re.S).group(0)
        with tempfile.TemporaryDirectory() as tmp:
            c = Path(tmp) / "t.c"
            c.write_text(BUILTIN_HARNESS.replace("@FUNC@", func), encoding="utf-8")
            build = subprocess.run([compiler, "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-o", str(Path(tmp) / "t"),
                                    str(c)], capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            out = subprocess.run([str(Path(tmp) / "t")], capture_output=True, text=True, check=True).stdout
        got = dict(line.rsplit("|", 1) for line in out.splitlines())
        self.assertEqual({k for k, v in got.items() if v == "1"},
                         {"kxg_probe", "kxg_probe.cfi_jt", "kxg_probe.llvm.4711"})


def make_module(modinfo, versions, undefined, machine=183, etype=1):
    """A minimal ELF64 relocatable with .modinfo, __versions and undefined globals."""
    names = ["", ".modinfo", "__versions", ".strtab", ".symtab", ".shstrtab"]
    shstr = b"\0".join(n.encode() for n in names) + b"\0"
    shoff_names = []
    pos = 0
    for n in names:
        shoff_names.append(pos)
        pos += len(n) + 1
    modinfo_b = b"".join(("%s=%s" % kv).encode() + b"\0" for kv in modinfo.items())
    if versions is None:
        versions_b = None
    else:
        versions_b = b"".join(struct.pack("<Q", crc) + name.encode().ljust(56, b"\0") for name, crc in versions.items())
    strtab = b"\0"
    syms = struct.pack("<IBBHQQ", 0, 0, 0, 0, 0, 0)
    for name in undefined:
        syms += struct.pack("<IBBHQQ", len(strtab), (1 << 4), 0, 0, 0, 0)
        strtab += name.encode() + b"\0"
    bodies = [b"", modinfo_b, versions_b or b"", strtab, syms, shstr]
    data = bytearray(64)
    offsets = []
    for b in bodies:
        offsets.append(len(data))
        data += b
        while len(data) % 8:
            data += b"\0"
    shoff = len(data)
    types = [0, 1, 1, 3, 2, 3]
    for i, b in enumerate(bodies):
        if i == 2 and versions_b is None:
            # no __versions at all: rename the section so it is absent
            name_off = shoff_names[1]
        else:
            name_off = shoff_names[i]
        link = 3 if i == 4 else 0
        entsize = 24 if i == 4 else 0
        data += struct.pack("<IIQQQQIIQQ", name_off if i else 0, types[i], 0, 0, offsets[i], len(b), link, 0, 8, entsize)
    hdr = b"\x7fELF" + bytes([2, 1, 1, 0]) + bytes(8)
    hdr += struct.pack("<HHIQQQIHHHHHH", etype, machine, 1, 0, 0, shoff, 0, 64, 0, 0, 64, len(bodies), 5)
    data[:64] = hdr
    return bytes(data)


GOOD_INFO = {"license": "GPL", "name": "krilikd_exec_gate",
             "vermagic": "6.1.166-dirty SMP preempt mod_unload modversions aarch64"}


class ScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.allow = json.loads(ALLOW.read_text(encoding="utf-8"))["imports"]

    def verify(self, kmi="android14-6.1", info=None, versions="all", undefined=("misc_register", "_printk"), **kw):
        if versions == "all":
            versions = {s: 0x1234 for s in list(undefined) + ["module_layout"]}
        return lkm.verify(make_module(info or GOOD_INFO, versions, list(undefined), **kw), kmi, self.allow)

    def test_restore_modpost_only_the_two_ddk_lines(self):
        upstream = "static void f(void)\n{\n\t\ts->module = exp->module;\n}\nint main(void)\n{\n\tcheck_exports(mod);\n}\n"
        ddk = upstream.replace("\t\ts->module", "//\t\ts->module").replace("\tcheck_exports", "//\tcheck_exports")
        out, restored, problems = lkm.restore_modpost(ddk)
        self.assertEqual((out, problems), (upstream, []))
        self.assertEqual(len(restored), 2)
        self.assertEqual(lkm.restore_modpost(upstream)[2], [])
        self.assertTrue(lkm.restore_modpost(ddk + "//\tsomething_else();\n")[2])
        self.assertTrue(lkm.restore_modpost(upstream.replace("\tcheck_exports(mod);\n", ""))[2])

    def test_a_good_module_passes(self):
        r = self.verify()
        self.assertEqual((r["result"], r["problems"]), ("ok", []))
        self.assertEqual(r["loads_on_device"], "not_tested_on_device")

    def test_ddk_style_module_without_crcs_fails(self):
        self.assertIn("no CRC for module_layout", " ".join(self.verify(versions={})["problems"]))
        self.assertIn("no __versions section", " ".join(self.verify(versions=None)["problems"]))
        r = self.verify(versions={"module_layout": 1, "_printk": 2})
        self.assertIn("no CRC for 1 imports", " ".join(r["problems"]))

    def test_wrong_kmi_name_license_arch_fail(self):
        self.assertIn("not a 6.6 kernel", " ".join(self.verify(kmi="android15-6.6")["problems"]))
        self.assertIn("unknown KMI", " ".join(self.verify(kmi="android12-5.10")["problems"]))
        bad = dict(GOOD_INFO, name="other")
        self.assertIn("module name", " ".join(self.verify(info=bad)["problems"]))
        bad = dict(GOOD_INFO, license="Proprietary")
        self.assertIn("license", " ".join(self.verify(info=bad)["problems"]))
        bad = dict(GOOD_INFO, vermagic="6.1.1 SMP preempt mod_unload aarch64")
        self.assertIn("without modversions", " ".join(self.verify(info=bad)["problems"]))
        self.assertIn("AArch64", " ".join(self.verify(machine=62)["problems"]))
        self.assertEqual(lkm.verify(b"not elf", "android14-6.1", self.allow)["result"], "failed")

    def test_imports_outside_the_kmi_fail(self):
        r = self.verify(undefined=("misc_register", "filp_open"))
        self.assertIn("filp_open", " ".join(r["problems"]))
        r = self.verify(undefined=("misc_register", "task_work_add"))
        self.assertIn("does not export", " ".join(r["problems"]))
        info = dict(GOOD_INFO, vermagic="6.12.76-4k SMP preempt mod_unload modversions aarch64")
        self.assertEqual(self.verify(kmi="android16-6.12", info=info, undefined=("task_work_add",))["result"], "ok")

    def test_manifest_lists_only_named_modules(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("krilikd_exec_gate-android14-6.1.ko", "krilikd_exec_gate-android16-6.12.ko", "other.ko"):
                (Path(tmp) / name).write_bytes(b"x")
            out = Path(tmp) / "m.json"
            self.assertEqual(lkm.main(["manifest", "--dir", tmp, "--out", str(out)]), 0)
            m = json.loads(out.read_text())
            self.assertEqual([f["kmi"] for f in m["files"]], ["android14-6.1", "android16-6.12"])
            self.assertEqual(m["install_dir"], "/data/adb/krizygisk/exec_gate")
            self.assertEqual(m["status"], "not_tested_on_device")
            empty = Path(tmp) / "empty"
            empty.mkdir()
            self.assertEqual(lkm.main(["manifest", "--dir", str(empty), "--out", str(out)]), 1)


class AllowlistTest(unittest.TestCase):
    def test_every_generation_has_the_gate_core(self):
        allow = json.loads(ALLOW.read_text(encoding="utf-8"))["imports"]
        self.assertEqual(sorted(allow), sorted(KMIS))
        for kmi in KMIS:
            for sym in CORE:
                self.assertIn(sym, allow[kmi], (kmi, sym))
            self.assertEqual(allow[kmi], sorted(set(allow[kmi])))
            for forbidden in ("kallsyms_lookup_name", "filp_open", "__tracepoint_sched_process_exec"):
                self.assertNotIn(forbidden, allow[kmi])
        self.assertEqual([k for k in KMIS if "task_work_add" in allow[k]], ["android16-6.12"])
        self.assertEqual(lkm.TASK_WORK_ADD_EXPORTED, {"android16-6.12"})
        self.assertEqual(sorted(lkm.KMIS), sorted(KMIS))


class WorkflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")
        cls.wf = yaml.safe_load(cls.text)

    def test_manual_read_only_no_release(self):
        on = self.wf.get("on", self.wf.get(True))
        self.assertEqual(list(on), ["workflow_dispatch"])
        self.assertEqual(self.wf["permissions"], {"contents": "read"})
        for word in ("secrets.", "gh release", "softprops", "telegram", "contents: write", "git push"):
            self.assertNotIn(word, self.text)

    def test_matrix_pinned_by_digest(self):
        inc = self.wf["jobs"]["build"]["strategy"]["matrix"]["include"]
        self.assertEqual([i["kmi"] for i in inc], list(KMIS))
        for i in inc:
            self.assertRegex(i["image"], r"^ghcr\.io/ylarod/ddk-min@sha256:[0-9a-f]{64}$")
        self.assertFalse(self.wf["jobs"]["build"]["strategy"]["fail-fast"])

    def test_build_uses_upstream_modpost_and_verifies(self):
        steps = "\n".join(s.get("run", "") for s in self.wf["jobs"]["build"]["steps"])
        self.assertIn("exec_gate_lkm.py restore-modpost", steps)
        self.assertIn('MODPOST="$GITHUB_WORKSPACE/out/modpost"', steps)
        self.assertIn("exec_gate_lkm.py verify", steps)
        self.assertIn("kmi-imports.json", steps)
        self.assertLess(steps.index("restore-modpost"), steps.index("modules"))
        self.assertLess(steps.index(" modules"), steps.index("exec_gate_lkm.py verify"))

    def test_bundle_is_a_separate_artifact(self):
        bundle = self.wf["jobs"]["bundle"]
        uploads = [s for s in bundle["steps"] if "upload-artifact" in s.get("uses", "")]
        self.assertEqual(uploads[0]["with"]["name"], "krilikd-exec-gate-lkm")
        runs = "\n".join(s.get("run", "") for s in bundle["steps"])
        self.assertIn("SHA256SUMS", runs)
        self.assertIn("manifest", runs)
        self.assertNotIn("KriZygisk-", runs)


class DocsTest(unittest.TestCase):
    def test_research_and_proposal_exist(self):
        doc = DOC.read_text(encoding="utf-8")
        for needle in ("android13-5.15", "android14-6.1", "android15-6.6", "android16-6.12", "task_work_add",
                       "for_each_kernel_tracepoint", "not_tested_on_device", "English summary",
                       "/data/adb/krizygisk/exec_gate"):
            self.assertIn(needle, doc)
        prop = PROPOSAL.read_text(encoding="utf-8")
        self.assertIn("KernelSU Next", prop)
        self.assertIn("SukiSU", prop)
        self.assertIn("draft", prop.lower())


if __name__ == "__main__":
    unittest.main()
