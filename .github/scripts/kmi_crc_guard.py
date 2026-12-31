#!/usr/bin/env python3
"""KMI CRC guard: refuse a GKI build whose exported symbol CRCs drifted.

Stock vendor modules (vendor_boot / vendor_dlkm) were built against the GKI
KMI and carry the modversions CRC of every kernel symbol they import. If a
config or patch changes the layout of a type reachable from such a symbol
(e.g. CONFIG_FANOTIFY growing enum ucount_type), the CRC changes, the module
loader rejects the module with "disagrees about version of symbol", and the
device never gets past the boot logo. The build itself stays green, because
Kleaf's kmi_symbol_list_violations check only looks at symbol *names*.

This script compares the CRCs in the freshly built vmlinux.symvers against
the CRCs recorded in the tree's ABI representation (gki/aarch64/abi.stg),
restricted to the vendor symbol lists given (default: qcom + oplus, the
lists OnePlus / Snapdragon devices load against).

abi.stg also describes symbols exported by the GKI *modules* that live on
system_dlkm (bluetooth.ko, can-dev.ko, nfc.ko, libarc4.ko, ...). Those never
appear in vmlinux.symvers and are not replaced by an AnyKernel3 flash, so
they are not drift. With --sysmap (the vmlinux System.map) a symbol missing
from vmlinux.symvers only counts as an error when vmlinux defines it but no
longer exports it; a symbol vmlinux does not contain at all is reported as
"module-provided" and ignored. Without --sysmap missing exports only warn.

With --device-symbols (KRILIKD plan N7) the CRCs are also compared with the list ASB's
asbdiag reads from the phone's own vendor modules (.github/device-vendor-symbols.txt): the
truth for that firmware, where abi.stg only describes the tree. A list read on another kernel
family is reported and skipped.

With --known-drift every other symbol of abi.stg is compared too. The vendor lists do not name all
the symbols the phone's modules import: build 101 passed this guard, had changed the CRC of
alarmtimer_get_rtcdev (OnePlus's charger sources call it, no qcom or oplus list names it), and the
phone hung on the logo. The file holds the drift of builds that are known to boot; any other drift
fails a family that has entries there and is only reported for the rest.

With --stock-symvers the build is also compared with the vmlinux.symvers of the GKI build the phone
ships. It covers the exports abi.stg does not record, and it stays fixed when the source pin moves.
It is used only for a build of the same family and sublevel. C symbols obey --known-drift. Rust
symbols (_R...) are only reported: Google's rust_binder.ko is their user, and the kernel falls back
to the C Binder without it.

Exit 0 = every checked vmlinux symbol matches; exit 1 = CRC drift or a
vmlinux symbol that lost its export.
"""
import argparse
import os
import re
import sys


def parse_stg(path):
    """Return {symbol_name: crc_int} from a text-proto STG file."""
    crcs = {}
    name = None
    in_sym = False
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            s = line.strip()
            if s == "elf_symbol {":
                in_sym, name = True, None
                continue
            if not in_sym:
                continue
            if s == "}":
                in_sym = False
                continue
            if s.startswith("name: "):
                name = s[len("name: "):].strip().strip('"')
            elif s.startswith("crc: ") and name is not None:
                crcs[name] = int(s[len("crc: "):].strip(), 16)
    return crcs


def parse_symvers(path):
    crcs = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2 and parts[0].startswith("0x"):
                crcs[parts[1]] = int(parts[0], 16)
    return crcs


def parse_sysmap(path):
    """Names of every symbol defined in vmlinux (System.map)."""
    names = set()
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) >= 3:
                names.add(parts[2])
    return names


def parse_symbol_list(path):
    syms = set()
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("["):
                continue
            syms.add(s.split()[0])
    return syms


def parse_device_symbols(path):
    """KRILIKD plan N7: the list asbdiag reads from the phone's own vendor modules.

    Returns (family, {symbol: set(crc)}); family is "android16-6.12" from the "# kernel=" line
    (the kernel the list was read on), "" when absent. Lines are "0x<crc><TAB><symbol>"."""
    family, wanted = "", {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            s = line.strip()
            if s.startswith("# kernel="):
                m = re.match(r"(\d+\.\d+)\.\d+-(android\d+)", s[len("# kernel="):])
                if m:
                    family = f"{m.group(2)}-{m.group(1)}"
                continue
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) >= 2 and re.fullmatch(r"0x[0-9a-fA-F]{1,16}", parts[0]):
                wanted.setdefault(parts[1], set()).add(int(parts[0], 16))
    return family, wanted


def parse_known_drift(path):
    """-> {family: {symbol}} from "<family> <symbol>" lines."""
    known = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.split("#", 1)[0].split()
            if len(parts) >= 2:
                known.setdefault(parts[0], set()).add(parts[1])
    return known


def check_whole_abi(stg, built, in_vmlinux, listed, known, family):
    """Compare the abi.stg symbols that no vendor list names. Returns (lines, failed)."""
    accepted = known.get(family)
    rest = [s for s in sorted(stg) if s not in listed]
    drift = [s for s in rest if s in built and built[s] != stg[s]]
    lost = [s for s in rest if s not in built and in_vmlinux is not None and s in in_vmlinux]
    new = [s for s in drift + lost if s not in (accepted or ())]
    lines = [f"Whole ABI (symbols in no vendor list): {len(rest)} symbols, {len(drift)} CRC mismatches, "
             f"{len(lost)} missing vmlinux exports, {len(new)} not known to boot"]
    for sym in new[:200]:
        got = f"built 0x{built[sym]:08x}" if sym in built else "no longer exported"
        lines.append(f"  NEW  {sym}: stock 0x{stg[sym]:08x} != {got}")
    if new and accepted is None:
        lines.append(f"  (advisory: no booting build of {family or 'this family'} is recorded)")
    return lines, bool(new) and accepted is not None


def check_device_symbols(path, family, built, in_vmlinux):
    """Compare the CRCs the firmware's vendor modules import with the built vmlinux.symvers.

    Returns (lines, failed). A list read on another kernel family is skipped, not failed."""
    listed_family, wanted = parse_device_symbols(path)
    name = os.path.basename(path)
    if not wanted:
        return [f"Device symbols ({name}): empty list, not checked"], False
    if family and listed_family and listed_family != family:
        return [f"Device symbols ({name}): read on {listed_family}, this build is {family}; not checked"], False
    mismatched, missing, from_modules = [], [], 0
    for sym in sorted(wanted):
        if sym in built:
            if built[sym] not in wanted[sym] or len(wanted[sym]) > 1:
                mismatched.append((sym, sorted(wanted[sym]), built[sym]))
        elif in_vmlinux is not None and sym in in_vmlinux:
            missing.append(sym)
        else:
            from_modules += 1
    lines = [f"Device symbols ({name}, phone's own vendor modules): {len(wanted)} imports, "
             f"{len(mismatched)} CRC mismatches, {len(missing)} missing vmlinux exports, "
             f"{from_modules} provided by modules or unknown without System.map (not checked)"]
    for sym, want, got in mismatched[:200]:
        lines.append(f"  DEV  {sym}: phone " + "/".join(f"0x{w:08x}" for w in want) + f" != built 0x{got:08x}")
    for sym in missing[:100]:
        lines.append(f"  DEV-MISS {sym}: the phone's modules import it; vmlinux defines it but no longer exports it")
    return lines, bool(mismatched or missing)


def check_stock_symvers(path, family, version, built, known):
    """Compare with the stock GKI build's own exports. Returns (lines, failed)."""
    stock, release = {}, ""
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("# kernel="):
                release = line.strip()[len("# kernel="):]
            parts = line.split()
            if len(parts) == 2 and re.fullmatch(r"0x[0-9a-fA-F]{8}", parts[0]):
                stock[parts[1]] = int(parts[0], 16)
    m = re.match(r"((\d+\.\d+)\.\d+)-(android\d+)-", release)
    if not m or not stock:
        return [f"Stock GKI build ({os.path.basename(path)}): no kernel release or no symbols in the file"], True
    if (family, version) != (f"{m.group(3)}-{m.group(2)}", m.group(1)):
        return [f"Stock GKI build ({release}): this build is {family} {version or 'of unknown sublevel'}; not checked"], False
    drift = [s for s in sorted(stock) if s in built and built[s] != stock[s]]
    lost = [s for s in sorted(stock) if s not in built]
    changed = drift + lost
    rust = [s for s in changed if s.startswith("_R")]
    accepted = known.get(family, set())
    new = [s for s in changed if not s.startswith("_R") and s not in accepted]
    lines = [f"Stock GKI build ({release}): {len(stock)} exports, {len(drift)} CRC mismatches, {len(lost)} missing, "
             f"{len(new)} not known to boot, {len(rust)} Rust"]
    for sym in new[:200]:
        got = f"built 0x{built[sym]:08x}" if sym in built else "no longer exported"
        lines.append(f"  STOCK  {sym}: stock 0x{stock[sym]:08x} != {got}")
    if rust:
        lines.append(f"  (advisory: {len(rust)} Rust exports differ; the stock rust_binder.ko may not load, C Binder is unaffected)")
    return lines, bool(new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stg", required=True)
    ap.add_argument("--symvers", required=True)
    ap.add_argument("--lists", nargs="*", default=[],
                    help="vendor symbol list files; empty = every symbol in the STG")
    ap.add_argument("--sysmap", default="",
                    help="vmlinux System.map; tells vmlinux symbols from module ones")
    ap.add_argument("--report", default="")
    ap.add_argument("--device-symbols", default="",
                    help="KRILIKD N7: 0x<crc> <symbol> list read from the phone's vendor modules")
    ap.add_argument("--family", default="", help="this build's family, e.g. android16-6.12")
    ap.add_argument("--device-symbols-advisory", action="store_true",
                    help="report device-list problems without failing (generic GKI builds)")
    ap.add_argument("--known-drift", default="",
                    help="CRC drift of builds known to boot; also compares every other abi.stg symbol")
    ap.add_argument("--stock-symvers", default="",
                    help="0x<crc> <symbol> list of the GKI build the phone ships")
    ap.add_argument("--kernel-version", default="", help="this build's version, e.g. 6.12.69")
    args = ap.parse_args()

    stg = parse_stg(args.stg)
    built = parse_symvers(args.symvers)
    if not stg:
        print(f"ERROR: no CRCs parsed from {args.stg}", file=sys.stderr)
        return 2
    if not built:
        print(f"ERROR: no CRCs parsed from {args.symvers}", file=sys.stderr)
        return 2

    if args.lists:
        wanted = set()
        for lst in args.lists:
            wanted |= parse_symbol_list(lst)
        scope = ", ".join(os.path.basename(x) for x in args.lists)
    else:
        wanted = set(stg)
        scope = "full STG"
    # Only symbols the ABI actually records a CRC for can be compared.
    checked = sorted(s for s in wanted if s in stg)

    in_vmlinux = parse_sysmap(args.sysmap) if args.sysmap else None

    mismatched, missing, from_modules = [], [], []
    for sym in checked:
        if sym not in built:
            if in_vmlinux is not None and sym not in in_vmlinux:
                from_modules.append(sym)      # exported by a GKI module
            else:
                missing.append(sym)
        elif built[sym] != stg[sym]:
            mismatched.append((sym, stg[sym], built[sym]))

    lines = [f"KMI CRC guard ({scope}): {len(checked)} symbols checked, "
             f"{len(mismatched)} CRC mismatches, {len(missing)} missing vmlinux exports, "
             f"{len(from_modules)} provided by GKI modules (not checked)"]
    for sym, want, got in mismatched[:200]:
        lines.append(f"  CRC  {sym}: stock 0x{want:08x} != built 0x{got:08x}")
    if len(mismatched) > 200:
        lines.append(f"  ... and {len(mismatched) - 200} more mismatches")
    for sym in missing[:100]:
        where = "defined in vmlinux but no longer exported" if in_vmlinux is not None \
            else "not in vmlinux.symvers (no System.map to tell module symbols apart)"
        lines.append(f"  MISS {sym}: {where}")
    if len(missing) > 100:
        lines.append(f"  ... and {len(missing) - 100} more missing")
    abi_failed = False
    if args.known_drift:
        abi_lines, abi_failed = check_whole_abi(stg, built, in_vmlinux, set(checked),
                                                parse_known_drift(args.known_drift), args.family)
        lines.extend(abi_lines)
    stock_failed = False
    if args.stock_symvers:
        stock_lines, stock_failed = check_stock_symvers(
            args.stock_symvers, args.family, args.kernel_version, built,
            parse_known_drift(args.known_drift) if args.known_drift else {})
        lines.extend(stock_lines)
    device_failed = False
    if args.device_symbols:
        dev_lines, device_failed = check_device_symbols(args.device_symbols, args.family, built, in_vmlinux)
        if device_failed and args.device_symbols_advisory:
            dev_lines.append("  (advisory on a generic build: the list is one phone's firmware)")
            device_failed = False
        lines.extend(dev_lines)
    out = "\n".join(lines)
    print(out)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(out + "\n")
    if mismatched or abi_failed or stock_failed or device_failed:
        return 1
    if missing and in_vmlinux is not None:
        return 1
    if missing:
        print("WARNING: missing exports not classified (no --sysmap); not failing on them")
    return 0


if __name__ == "__main__":
    sys.exit(main())
