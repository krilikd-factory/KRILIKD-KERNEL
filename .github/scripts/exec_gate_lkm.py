#!/usr/bin/env python3
"""KRILIKD exec gate as a loadable module for stock GKI (docs/EXEC_GATE_LKM.md): build helpers
and the checks that decide whether a built krilikd_exec_gate.ko may be handed out.

Subcommands:
  restore-modpost --src DDK/scripts/mod/modpost.c --out OUT/modpost.c
      The ylarod/ddk(-min) images ship a modpost with two statements commented out
      (`check_exports(mod);` and `s->module = exp->module;`), so their modules carry no symbol
      CRCs (an empty __versions) and load past every KMI check. This writes the upstream
      modpost back: exactly those two lines are un-commented, nothing else may be commented
      out, or it fails. Built with it, the module records a CRC for every import and the
      kernel refuses it ("disagrees about version of symbol") on a kernel whose KMI differs.
  verify --ko krilikd_exec_gate.ko --kmi android14-6.1 --allow kmi-imports.json --report out.json
      ELF64 AArch64 relocatable, module name krilikd_exec_gate, license GPL, vermagic with
      modversions, the kernel series of the KMI, a CRC for every undefined symbol and for
      module_layout, every import in the reviewed allowlist of that KMI, task_work_add imported
      only where it is exported (android16-6.12). Exit 1 on any failure.
  manifest --dir DIR --out manifest.json
      SHA-256 and size of every *.ko in DIR, with the KMI read from its name.
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys

MODULE_NAME = "krilikd_exec_gate"
KMIS = {"android13-5.15": "5.15", "android14-6.1": "6.1", "android15-6.6": "6.6", "android16-6.12": "6.12"}
# task_work_add is exported (and in the KMI) from android16-6.12 on; older modules must not
# import it (they look it up once at load, see krilikd_exec_gate_lkm.c).
TASK_WORK_ADD_EXPORTED = {"android16-6.12"}
DDK_DISABLED = ("check_exports(mod);", "s->module = exp->module;")


def restore_modpost(text):
    """Un-comment the two statements the DDK disabled; refuse anything else."""
    out, restored = [], []
    for line in text.split("\n"):
        m = re.match(r"^//(\t+)(.*)$", line)
        if m and m.group(2) in DDK_DISABLED:
            restored.append(m.group(2))
            line = m.group(1) + m.group(2)
        out.append(line)
    result = "\n".join(out)
    problems = []
    for stmt in DDK_DISABLED:
        live = [l for l in out if l.strip() == stmt]
        if len(live) != 1:
            problems.append("%s: expected once, found %d" % (stmt, len(live)))
    leftover = [l for l in out if l.startswith("//")]
    if leftover:
        problems.append("other commented-out lines: %s" % leftover[:3])
    return result, sorted(set(restored)), problems


def cmd_restore_modpost(a):
    with open(a.src, encoding="utf-8") as f:
        text = f.read()
    result, restored, problems = restore_modpost(text)
    for p in problems:
        print("ERROR: modpost: " + p, file=sys.stderr)
    if problems:
        return 1
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(result)
    print("modpost: restored %s" % (", ".join(restored) or "nothing (already upstream)"))
    return 0


class Elf:
    """Just enough ELF64 little-endian reading for a kernel module."""

    def __init__(self, data):
        if len(data) < 64 or data[:4] != b"\x7fELF":
            raise ValueError("not an ELF file")
        if data[4] != 2 or data[5] != 1:
            raise ValueError("not ELF64 little-endian")
        self.data = data
        (self.e_type, self.e_machine) = struct.unpack_from("<HH", data, 16)
        (e_shoff,) = struct.unpack_from("<Q", data, 40)
        (e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from("<HHH", data, 58)
        self.sections = []
        for i in range(e_shnum):
            off = e_shoff + i * e_shentsize
            name, stype, _flags, _addr, soff, size, link, _info, _align, entsize = struct.unpack_from(
                "<IIQQQQIIQQ", data, off)
            self.sections.append({"name_off": name, "type": stype, "off": soff, "size": size,
                                  "link": link, "entsize": entsize})
        shstr = self.sections[e_shstrndx]
        for s in self.sections:
            s["name"] = self._cstr(shstr["off"] + s["name_off"])

    def _cstr(self, off):
        end = self.data.index(b"\0", off)
        return self.data[off:end].decode("utf-8", "replace")

    def section(self, name):
        return next((s for s in self.sections if s["name"] == name), None)

    def body(self, s):
        return self.data[s["off"]:s["off"] + s["size"]]

    def modinfo(self):
        s = self.section(".modinfo")
        out = {}
        if s:
            for rec in self.body(s).split(b"\0"):
                if b"=" in rec:
                    k, v = rec.decode("utf-8", "replace").split("=", 1)
                    out.setdefault(k, v)
        return out

    def versions(self):
        """{symbol: crc} from __versions (struct modversion_info: unsigned long crc; char name[56])."""
        s = self.section("__versions")
        if s is None:
            return None
        body, out = self.body(s), {}
        for off in range(0, len(body) - 63, 64):
            (crc,) = struct.unpack_from("<Q", body, off)
            name = body[off + 8:off + 64].split(b"\0", 1)[0].decode("utf-8", "replace")
            out[name] = crc
        return out

    def undefined(self):
        s = self.section(".symtab")
        if s is None:
            return []
        strtab = self.sections[s["link"]]
        out = set()
        for off in range(s["off"], s["off"] + s["size"], 24):
            st_name, st_info, _other, st_shndx = struct.unpack_from("<IBBH", self.data, off)
            if st_shndx == 0 and st_name and (st_info >> 4) in (1, 2):  # SHN_UNDEF, GLOBAL/WEAK
                out.add(self._cstr(strtab["off"] + st_name))
        return sorted(out)


def verify(data, kmi, allow):
    problems = []
    if kmi not in KMIS:
        return {"result": "failed", "problems": ["unknown KMI %s" % kmi]}
    try:
        elf = Elf(data)
    except (ValueError, struct.error) as e:
        return {"result": "failed", "problems": [str(e)]}
    if elf.e_type != 1 or elf.e_machine != 183:
        problems.append("not an AArch64 relocatable object (type %d machine %d)" % (elf.e_type, elf.e_machine))
    info = elf.modinfo()
    if info.get("name") != MODULE_NAME:
        problems.append("module name %r, expected %s" % (info.get("name"), MODULE_NAME))
    if info.get("license") != "GPL":
        problems.append("license %r, expected GPL (tracepoint_probe_register is GPL-only)" % info.get("license"))
    magic = info.get("vermagic", "")
    release = magic.split(" ", 1)[0]
    series = KMIS[kmi]
    if not re.match(r"^%s\.\d+" % re.escape(series), release):
        problems.append("vermagic %r is not a %s kernel" % (magic, series))
    if " modversions " not in " %s " % magic:
        problems.append("vermagic %r without modversions" % magic)
    versions = elf.versions()
    undefined = elf.undefined()
    if versions is None:
        problems.append("no __versions section")
        versions = {}
    if "module_layout" not in versions:
        problems.append("no CRC for module_layout (built with the DDK's patched modpost?)")
    missing_crc = [s for s in undefined if s not in versions]
    if missing_crc:
        problems.append("no CRC for %d imports, e.g. %s" % (len(missing_crc), missing_crc[:5]))
    allowed = set(allow.get(kmi, []))
    outside = [s for s in undefined if s not in allowed]
    if outside:
        problems.append("imports outside the reviewed %s KMI allowlist: %s" % (kmi, outside))
    if "task_work_add" in undefined and kmi not in TASK_WORK_ADD_EXPORTED:
        problems.append("imports task_work_add, which %s does not export" % kmi)
    return {
        "schema": 1,
        "kmi": kmi,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
        "vermagic": magic,
        "imports": undefined,
        "crcs": len(versions),
        "result": "ok" if not problems else "failed",
        "problems": problems,
        # A build cannot say more than this; loading is decided on a phone.
        "loads_on_device": "not_tested_on_device",
    }


def cmd_verify(a):
    with open(a.ko, "rb") as f:
        data = f.read()
    with open(a.allow, encoding="utf-8") as f:
        allow = json.load(f)["imports"]
    report = verify(data, a.kmi, allow)
    with open(a.report, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")
    for p in report["problems"]:
        print("ERROR: %s: %s" % (a.kmi, p), file=sys.stderr)
    return 0 if report["result"] == "ok" else 1


def cmd_manifest(a):
    files = []
    for name in sorted(os.listdir(a.dir)):
        m = re.match(r"^krilikd_exec_gate-(android\d+-\d+\.\d+)\.ko$", name)
        if not m:
            continue
        path = os.path.join(a.dir, name)
        with open(path, "rb") as f:
            data = f.read()
        files.append({"file": name, "kmi": m.group(1), "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)})
    if not files:
        print("ERROR: no krilikd_exec_gate-<kmi>.ko in %s" % a.dir, file=sys.stderr)
        return 1
    manifest = {"schema": 1, "module": MODULE_NAME, "protocol": 1, "files": files,
                "install_dir": "/data/adb/krizygisk/exec_gate",
                "status": "not_tested_on_device"}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("restore-modpost")
    r.add_argument("--src", required=True)
    r.add_argument("--out", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--ko", required=True)
    v.add_argument("--kmi", required=True)
    v.add_argument("--allow", required=True)
    v.add_argument("--report", required=True)
    m = sub.add_parser("manifest")
    m.add_argument("--dir", required=True)
    m.add_argument("--out", required=True)
    a = p.parse_args(argv)
    return {"restore-modpost": cmd_restore_modpost, "verify": cmd_verify, "manifest": cmd_manifest}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
