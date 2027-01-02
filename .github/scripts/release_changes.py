#!/usr/bin/env python3
"""What changed between the kernels of a new publication and the previous GitHub release.

Both the GitHub release (release-group.yml) and the Telegram group post (asb_group_build.py)
use this, so they say the same thing:

* every component pin each build recorded (its "-Pins" artifact: KernelSU-Next, SUSFS, NoMount,
  Baseband Guard, DroidSpaces, kernel_patches, AnyKernel3, USB Arsenal, Re-Kernel, VPN Hide,
  kernel source), compared with the same kernel family in the previous release, with the
  upstream commit subjects in between (the same history KRILIKD Update Check reads);
* the kernel version, patch level, KernelSU-Next version code and the feature set;
* the applied patches from each BuildInfo (patch-inventory.json + performance-patch-audit.json):
  added, removed, and updated (same name, different SHA-256).

The previous release is the newest GitHub release built from other runs. Its pins come from its
build-pins.json asset (written here for every new release), or, for older releases, from the
Build Kernels runs its notes link to.

  release_changes.py --runs 6.12,6.6,6.1-run-ids [--notes in.md --notes-out out.md]
                     [--snapshot build-pins.json] [--tg out.html] [--md out.md]

The owner's private Telegram delivery (main.yml, notify-owner) uses the same diff against the
previous delivery instead of a release: --owner-art reads the run's downloaded artifacts (pins,
BuildInfo, manager APK and module artifact names), --owner-prev is the snapshot kept with the
previous delivery, --owner-out gets the Russian HTML message and --owner-snapshot the snapshot to
keep for the next one.

  release_changes.py --owner-art art --owner-prev prev.json --owner-out changes.html
                     --owner-snapshot owner-pins.json [--run-number N]

Read-only towards GitHub and upstream; it never fails a publication on its own: callers treat an
error as "no changes block".
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kernel_names import root_name  # noqa: E402
import update_check  # noqa: E402  (commits_between: the same history reads as Update Check)

HEX40 = re.compile(r"[0-9a-f]{40}")
FAMILY_LABEL = {"android16-6.12": "6.12", "android15-6.6": "6.6", "android14-6.1": "6.1"}
FAMILY_ORDER = ("android16-6.12", "android15-6.6", "android14-6.1")

ROOT_SOURCES = {
    "KernelSU-Next": ("https://github.com/pershoot/KernelSU-Next", "refs/heads/dev-susfs"),
    "KernelSU": ("https://github.com/tiann/KernelSU", "HEAD"),
    "BakaSU": ("https://github.com/Baka-SU/BakaSU", "HEAD"),
    "SukiSU-Nova": ("https://github.com/SukiSU-Ultra/SukiSU-Ultra", "HEAD"),
    "KowSU": ("https://github.com/KOWX712/KernelSU", "HEAD"),
    "FinaSU": ("https://github.com/LyraVoid/FinaSU", "HEAD"),
}

# field, icon, name, url, ref ("{family}" is filled in), English and Russian one-line role.
COMPONENTS = (
    ("root_commit", "🔑", None, None, None, "root manager in the kernel", "root в ядре"),
    ("susfs_commit", "🛡", "SUSFS", "https://gitlab.com/simonpunk/susfs4ksu", "refs/heads/gki-{family}",
     "root hiding", "скрытие root"),
    ("nomount_commit", "🧩", "NoMount", "https://github.com/maxsteeel/nomount", "refs/heads/master",
     "metamodule mounting", "монтирование метамодулей"),
    ("bbg_commit", "🧱", "Baseband Guard", "https://github.com/vc-teahouse/Baseband-guard", "refs/heads/main",
     "partition write guard", "защита разделов"),
    ("droidspaces_commit", "📦", "DroidSpaces", "https://github.com/ravindu644/Droidspaces-OSS", "refs/heads/main",
     "containers", "контейнеры"),
    ("kernel_patches_commit", "🩹", "kernel_patches", "https://github.com/WildKernels/kernel_patches",
     "refs/heads/main", "WildKernels patch set", "набор патчей WildKernels"),
    ("anykernel3_commit", "📲", "AnyKernel3", "https://github.com/WildKernels/AnyKernel3", "refs/heads/gki-2.0",
     "flashable ZIP", "установочный ZIP"),
    ("usb_arsenal_commit", "🔌", "USB Arsenal", "https://github.com/ravindu644/USB-Arsenal", "refs/heads/main",
     "USB gadget modes", "режимы USB"),
    ("rekernel_commit", "🔋", "Re-Kernel", "https://github.com/Sakion-Team/Re-Kernel", "refs/heads/main",
     "app freezer bridge", "заморозка приложений"),
    ("vpnhide_commit", "🕵️", "VPN Hide", "https://github.com/okhsunrog/vpnhide", "HEAD",
     "VPN detection hiding", "скрытие VPN"),
    ("kernel_source_commit", "🐧", "Kernel source", None, None, "GKI source tree", "исходники ядра GKI"),
)
FEATURE_NAMES = {"SUSFS": "SUSFS", "NM": "NoMount", "BBG": "Baseband Guard", "NET": "NET", "DS": "DroidSpaces",
                 "NTSYNC": "NTSync", "BPF": "BPF", "VPN": "VPN Hide", "USB": "USB Arsenal", "PERF": "Perf",
                 "BORE": "BORE", "ADIOS": "ADIOS", "RK": "Re-Kernel", "WB": "ASB wakeup blocker",
                 "SDP": "SDP 900 mA", "EXECGATE": "KRILIKD exec gate"}
MAX_MD_COMMITS = 12
MAX_TG_COMMITS = 4


def gh(*args: str, binary: bool = False):
    r = subprocess.run(["gh", *args], capture_output=True, check=True)
    return r.stdout if binary else json.loads(r.stdout or b"null")


def repo() -> str:
    return os.environ.get("GITHUB_REPOSITORY", "krilikd-factory/KRILIKD-KERNEL")


# ---------------------------------------------------------------------------------------------
# Snapshots: per kernel family, the pins and applied patches of one build

def _applied(folder: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for name in ("patch-inventory.json", "performance-patch-audit.json"):
        for path in folder.rglob(name):
            try:
                rows = json.loads(path.read_text()).get("patches", [])
            except (ValueError, OSError, AttributeError):
                continue
            for row in rows if isinstance(rows, list) else []:
                if isinstance(row, dict) and row.get("decision") == "apply" and row.get("name"):
                    out[str(row["name"])] = str(row.get("sha256") or out.get(str(row["name"]), ""))
    return out


PINS_KEY = re.compile(r"(android\d+-\d+\.\d+)-(\d{4}-\d{2}|lts)/(.+)$")


def family_key(family: str, flavor: str) -> str:
    """KernelSU-Next builds keep the plain family key (as in releases); other root flavours of the
    same family are told apart."""
    return family if flavor == "KernelSU-Next" else f"{family}/{flavor}"


def _flavor_label(flavor: str) -> str:
    """Root flavour of a family key as readers know it: NoRoot -> No Root; a "+oneplus" build
    (kernel from the phone's OnePlus source, e.g. the 13R) says so; a second OnePlus-source phone of
    the same family ("+oneplus#ace_5") names its phone."""
    flavor, _, device = flavor.partition("#")
    base = flavor.removesuffix("+oneplus")
    text = {"NoRoot": "No Root"}.get(base, base)
    if flavor.endswith("+oneplus"):
        text = ("" if base == "KernelSU-Next" else text + " ") + "OnePlus source"
    return text + (f" ({device.replace('_', ' ').title()})" if device else "")


def _label(fam: str) -> str:
    base, _, flavor = fam.partition("/")
    base, _, level = base.partition("@")
    flavor = _flavor_label(flavor) if flavor else ""
    return FAMILY_LABEL.get(base, base) + (f" · {level}" if level else "") + (f" {flavor}" if flavor else "")


def snapshot_from_runs(run_ids: list[str]) -> dict:
    families: dict[str, dict] = {}
    for run_id in run_ids:
        arts = gh("api", f"repos/{repo()}/actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]
        names = {a["name"] for a in arts if not a.get("expired")}
        for pins_name in sorted(n for n in names if n.endswith("-Pins")):
            with tempfile.TemporaryDirectory() as tmp:
                subprocess.run(["gh", "run", "download", run_id, "--repo", repo(), "--name", pins_name, "--dir", tmp],
                               capture_output=True, check=True)
                data = json.loads(root_name((Path(tmp) / "known-good-candidate.json").read_text()))
            for key, pins in data.items():
                m = PINS_KEY.match(key)
                if not m or not isinstance(pins, dict):
                    continue
                entry = {"family": m[1], "patch_level": m[2], "root_flavor": m[3], "run_id": int(run_id),
                         "pins": {k: v for k, v in pins.items() if isinstance(v, (str, int))}, "patches": {}}
                info_name = pins_name[:-len("-Pins")] + "-BuildInfo"
                if info_name in names:
                    with tempfile.TemporaryDirectory() as tmp:
                        r = subprocess.run(["gh", "run", "download", run_id, "--repo", repo(), "--name", info_name,
                                            "--dir", tmp], capture_output=True)
                        if r.returncode == 0:
                            entry["patches"] = _applied(Path(tmp))
                # A second build of one family on another patch level (6.12.69 / 2026-03 and
                # 6.12.38 / 2025-09) is its own entry; the first keeps the plain family key. Another
                # root flavour (the No Root kernel) or a OnePlus-source build (13R, "+oneplus") of
                # the same family is its own entry too (family_key), so it is in build-pins.json.
                key = family_key(m[1], m[3])
                if key in families and families[key]["patch_level"] != m[2]:
                    key = family_key(f"{m[1]}@{m[2]}", m[3])
                # Two OnePlus-source phones of one family and patch level (13R, then Ace 5 built
                # from the same tree): the later one is keyed by its phone so it is not dropped.
                device = str(entry["pins"].get("oem_device", ""))
                if key in families and device and families[key]["pins"].get("oem_device", "") != device:
                    key += "#" + device
                families.setdefault(key, entry)
    return {"schema": 1, "runs": [int(r) for r in run_ids], "families": families}


def root_flavors(snap: dict) -> set[str]:
    """Root managers a snapshot was built with, without No Root and the OnePlus-source mark."""
    names = {str(e.get("root_flavor", "")).removesuffix("+oneplus") for e in snap.get("families", {}).values()}
    return names - {"", "NoRoot"}


def previous_release(current_runs: set[int], flavors: set[str] | None = None) -> tuple[str, dict] | None:
    """Newest published release built from other runs, with its snapshot. With flavors, only a
    release of the same root manager counts: a SukiSU release beside the KernelSU-Next ones must
    not become the base either of them is compared with."""
    for rel in gh("api", f"repos/{repo()}/releases?per_page=30"):
        if rel.get("draft"):
            continue
        tag = rel["tag_name"]
        asset = next((a for a in rel.get("assets", []) if a["name"] == "build-pins.json"), None)
        if asset:
            raw = gh("api", "-H", "Accept: application/octet-stream",
                     f"repos/{repo()}/releases/assets/{asset['id']}", binary=True)
            snap = json.loads(root_name(raw if isinstance(raw, str) else raw.decode()))
        else:
            ids = list(dict.fromkeys(re.findall(r"/actions/runs/(\d+)", rel.get("body") or "")))
            if not ids:
                continue
            try:
                snap = snapshot_from_runs(ids)
            except subprocess.CalledProcessError:
                # Its builds are gone from Actions: this release cannot be a base, an older one may.
                print(f"{tag}: its build runs are no longer available, skipped", file=sys.stderr)
                continue
        if set(snap.get("runs", [])) == current_runs or not snap.get("families"):
            continue
        if flavors and not flavors & root_flavors(snap):
            continue
        snap["asset_names"] = [a["name"] for a in rel.get("assets", [])]
        return tag, snap
    return None


# ---------------------------------------------------------------------------------------------
# Diff

def _component_source(field: str, family: str, entry: dict) -> tuple[str, str, str]:
    for f, _icon, name, url, ref, _en, _ru in COMPONENTS:
        if f != field:
            continue
        if field == "root_commit":
            flavor = str(entry["root_flavor"]).removesuffix("+oneplus")
            url, ref = ROOT_SOURCES.get(flavor, ("", ""))
            return flavor, url, ref
        if field == "kernel_source_commit":
            pins = entry["pins"]
            if pins.get("kernel_source") == "oneplus" and pins.get("oem_repo"):
                return "Kernel source (OnePlus)", str(pins["oem_repo"]), f"refs/heads/{pins.get('oem_branch', '')}"
            return "Kernel source", "https://android.googlesource.com/kernel/common", \
                f"refs/heads/{family}-{entry['patch_level']}"
        return name, url or "", (ref or "").format(family=family)
    return field, "", ""


def _history(url: str, ref: str, old: str, new: str, cache: dict) -> tuple[list[str], str]:
    key = (url, ref, old, new)
    if key not in cache:
        try:
            log, note = update_check.commits_between(url, ref, old, new) if url and ref else ([], "no source")
        except Exception as exc:  # network trouble must not stop a publication
            log, note = [], f"history unavailable ({type(exc).__name__})"
        subjects = []
        for line in log:
            parts = line.split(" ", 2)  # "<hash> <date> <subject>"
            if len(parts) == 3:
                subjects.append((parts[0], re.sub(r"[\x00-\x1f\x7f]+", " ", parts[2]).strip()[:140]))
        cache[key] = (subjects if not note else [], note)
    return cache[key]


def update_check_compare(url: str, old: str, new: str) -> str:
    if not url:
        return ""
    if "googlesource.com" in url:
        return f"{url}/+log/{old}..{new}"
    if "gitlab.com" in url:
        return f"{url}/-/compare/{old}...{new}"
    return f"{url}/compare/{old}...{new}"


def diff(base: dict, cur: dict) -> dict:
    """Changes grouped so identical moves on several kernel families are listed once."""
    groups: dict[tuple, dict] = {}
    scalars: list[dict] = []
    patches = {"added": {}, "removed": {}, "updated": {}}
    unchanged: dict[str, set] = {}
    cache: dict = {}
    fams = [f for f in FAMILY_ORDER if f in cur["families"]] + \
        sorted(f for f in cur["families"] if f not in FAMILY_ORDER)
    for fam in fams:
        new_e = cur["families"][fam]
        old_e = base["families"].get(fam)
        label = _label(fam)
        if not old_e:
            scalars.append({"kind": "new_family", "families": [label]})
            continue
        np_, op_ = new_e["pins"], old_e["pins"]
        # kernel version, patch level, root version code, features
        for kind, old, new in (
            ("kernel", str(op_.get("kernel_version_string", "")).split("-")[0],
             str(np_.get("kernel_version_string", "")).split("-")[0]),
            ("patch_level", old_e["patch_level"], new_e["patch_level"]),
            ("root_version_code", str(op_.get("root_version_code", "")), str(np_.get("root_version_code", ""))),
        ):
            if old and new and old != new:
                scalars.append({"kind": kind, "old": old, "new": new, "families": [label]})
        of = set(str(op_.get("feature_set", "")).split("+")) - {""}
        nf = set(str(np_.get("feature_set", "")).split("+")) - {""}
        if of and nf and of != nf:
            scalars.append({"kind": "features", "added": sorted(nf - of), "removed": sorted(of - nf),
                            "families": [label]})
        for field, *_ in COMPONENTS:
            old, new = str(op_.get(field, "")), str(np_.get(field, ""))
            name, url, ref = _component_source(field, fam, new_e)
            if not HEX40.fullmatch(new):
                continue
            if old == new:
                unchanged.setdefault(name, set()).add(label)
                continue
            if not HEX40.fullmatch(old):
                continue
            gkey = (field, name, old, new)
            g = groups.setdefault(gkey, {"field": field, "name": name, "old": old, "new": new, "url": url,
                                         "ref": ref, "families": []})
            g["families"].append(label)
        for pname, sha in new_e.get("patches", {}).items():
            olds = old_e.get("patches", {})
            if pname not in olds:
                patches["added"].setdefault(pname, []).append(label)
            elif sha and olds[pname] and sha != olds[pname]:
                patches["updated"].setdefault(pname, []).append(label)
        for pname in old_e.get("patches", {}):
            if pname not in new_e.get("patches", {}):
                patches["removed"].setdefault(pname, []).append(label)
    comps = []
    for g in groups.values():
        if g["field"] == "kernel_source_commit":
            g["commits"], g["note"] = [], ""
        else:
            g["commits"], g["note"] = _history(g["url"], g["ref"], g["old"], g["new"], cache)
        g["compare"] = update_check_compare(g["url"], g["old"], g["new"])
        comps.append(g)
    order = [c[0] for c in COMPONENTS]
    comps.sort(key=lambda g: order.index(g["field"]))
    # merge scalar rows that are identical across families
    merged: dict[tuple, dict] = {}
    for s in scalars:
        k = (s["kind"], s.get("old"), s.get("new"), tuple(s.get("added", ())), tuple(s.get("removed", ())))
        merged.setdefault(k, {**s, "families": []})["families"] += s["families"]
    changed_names = {g["name"] for g in comps}
    return {"components": comps, "scalars": list(merged.values()), "patches": patches,
            "unchanged": sorted(n for n in unchanged if n not in changed_names)}


def _icon(field: str) -> str:
    return next(c[1] for c in COMPONENTS if c[0] == field)


def _role(field: str, lang: str) -> str:
    c = next(c for c in COMPONENTS if c[0] == field)
    return c[5] if lang == "en" else c[6]


def _fams(fams: list[str], total: int) -> str:
    return "" if len(fams) == total else " · ".join(fams)


def plural(n: int, lang: str, en: str, ru: tuple[str, str, str]) -> str:
    if lang == "en":
        return f"{n} {en}{'' if n == 1 else 's'}"
    form = ru[0] if n % 10 == 1 and n % 100 != 11 else ru[1] if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else ru[2]
    return f"{n} {form}"


COMMITS_RU = ("коммит", "коммита", "коммитов")
FEATURE_TXT = {"en": ("added", "removed"), "ru": ("добавлено", "убрано")}


def _scalar_line(s: dict, lang: str, total: int, esc=lambda x: x) -> str:
    fam = _fams(s["families"], total)
    fam = f" ({fam})" if fam else ""
    if s["kind"] == "kernel":
        return (f"🐧 Kernel **{s['old']} → {s['new']}**{fam}" if lang == "en"
                else f"🐧 Ядро **{s['old']} → {s['new']}**{fam}")
    if s["kind"] == "patch_level":
        return (f"🗓 Patch level **{s['old']} → {s['new']}**{fam}" if lang == "en"
                else f"🗓 Уровень патчей **{s['old']} → {s['new']}**{fam}")
    if s["kind"] == "root_version_code":
        return f"🔢 KernelSU-Next version code **{s['old']} → {s['new']}**{fam}"
    if s["kind"] == "features":
        a, r = FEATURE_TXT[lang]
        parts = []
        if s["added"]:
            parts.append(f"➕ {a}: " + ", ".join(FEATURE_NAMES.get(x, x) for x in s["added"]))
        if s["removed"]:
            parts.append(f"➖ {r}: " + ", ".join(FEATURE_NAMES.get(x, x) for x in s["removed"]))
        return ("⚙️ Features " if lang == "en" else "⚙️ Функции ") + " · ".join(parts) + fam
    if s["kind"] == "new_family":
        return ("🆕 New kernel family: " if lang == "en" else "🆕 Новое семейство ядер: ") + ", ".join(s["families"])
    return ""


# ---------------------------------------------------------------------------------------------
# Rendering

def render_md(d: dict, prev_tag: str, lang: str, total: int) -> str:
    en = lang == "en"
    out = [f"### 🆕 {'What changed since' if en else 'Что изменилось с'} "
           f"[{prev_tag}](https://github.com/{repo()}/releases/tag/{prev_tag})", ""]
    if not d["components"] and not d["scalars"] and not any(d["patches"].values()):
        out += ['External components and the feature set are the same. What changed inside the kernels is listed under "New" below.' if en
                else "Внешние компоненты и набор функций те же. Что изменилось в самих ядрах, перечислено ниже, в разделе «Новое».", ""]
        return "\n".join(out)
    for s in d["scalars"]:
        out.append(f"- {_scalar_line(s, lang, total)}")
    if d["scalars"]:
        out.append("")
    if d["components"]:
        out += [f"| | {'Component' if en else 'Компонент'} | {'Was' if en else 'Было'} | "
                f"{'Now' if en else 'Стало'} | {'Changes' if en else 'Изменения'} | {'Kernels' if en else 'Ядра'} |",
                "|:-:|---|---|---|---|---|"]
        for g in d["components"]:
            n = len(g["commits"])
            if g["field"] == "kernel_source_commit":
                what = "new source revision" if en else "новая ревизия исходников"
            elif n:
                what = plural(n, lang, "commit", COMMITS_RU)
            else:
                what = "see compare" if en else "см. сравнение"
            new = f"[`{g['new'][:7]}`]({g['compare']})" if g["compare"] else f"`{g['new'][:7]}`"
            out.append(f"| {_icon(g['field'])} | **{g['name']}** · {_role(g['field'], lang)} | `{g['old'][:7]}` | "
                       f"{new} | {what} | {' · '.join(g['families'])} |")
        out.append("")
        for g in d["components"]:
            if not g["commits"]:
                continue
            n = len(g["commits"])
            out += ["<details>", f"<summary>{_icon(g['field'])} <b>{html.escape(g['name'])}</b> — "
                    f"{plural(n, lang, 'commit', COMMITS_RU)}</summary>", ""]
            for h, subj in g["commits"][:MAX_MD_COMMITS]:
                out.append(f"- `{h}` {subj.replace('|', '/')}")
            if n > MAX_MD_COMMITS:
                more = n - MAX_MD_COMMITS
                out.append(f"- … {'and' if en else 'и ещё'} {more} — [{'full list' if en else 'весь список'}]"
                           f"({g['compare']})")
            out += ["", "</details>", ""]
    p = d["patches"]
    if any(p.values()):
        out.append(f"**🩹 {'Patches' if en else 'Патчи'}**")
        out.append("")
        for key, icon, en_t, ru_t in (("added", "➕", "added", "добавлены"), ("updated", "🔄", "updated", "обновлены"),
                                      ("removed", "➖", "removed", "убраны")):
            if p[key]:
                items = ", ".join(f"`{n}`" + (f" ({' · '.join(f)})" if len(f) != total else "")
                                  for n, f in sorted(p[key].items()))
                out.append(f"- {icon} {en_t if en else ru_t}: {items}")
        out.append("")
    if d["unchanged"]:
        out += [("Unchanged: " if en else "Без изменений: ") + ", ".join(d["unchanged"]) + ".", ""]
    return "\n".join(out)


def _tg_lines(d: dict, total: int, max_commits: int) -> list[str]:
    e = html.escape
    lines = []
    for s in d["scalars"]:
        line = _scalar_line(s, "ru", total)
        lines.append(re.sub(r"\*\*(.+?)\*\*", lambda m: f"<b>{m[1]}</b>", e(line)))
    for g in d["components"]:
        fam = _fams(g["families"], total)
        n = len(g["commits"])
        cnt = ("новая ревизия" if g["field"] == "kernel_source_commit"
               else plural(n, "ru", "commit", COMMITS_RU) if n else "обновлён")
        lines.append(f"{_icon(g['field'])} <b>{e(g['name'])}</b> {e(g['old'][:7])} → "
                     f"<a href=\"{e(g['compare'])}\">{e(g['new'][:7])}</a> · {cnt}"
                     + (f" ({e(fam)})" if fam else ""))
        if g["commits"] and max_commits:
            quote = [f"▫️ {e(s)}" for _h, s in g["commits"][:max_commits]]
            if n > max_commits:
                quote.append(f"…и ещё {n - max_commits}")
            lines.append("<blockquote expandable>" + "\n".join(quote) + "</blockquote>")
    p = d["patches"]
    parts = []
    for key, icon in (("added", "➕"), ("updated", "🔄"), ("removed", "➖")):
        if p[key]:
            parts.append(icon + " " + ", ".join(e(n) for n in sorted(p[key])))
    if parts:
        lines.append("🩹 <b>Патчи:</b> " + " · ".join(parts))
    return lines


def _empty(d: dict) -> bool:
    return not d["components"] and not d["scalars"] and not any(d["patches"].values())


def _fit(build, budget: int) -> str:
    text = ""
    for k in (MAX_TG_COMMITS, 2, 1, 0):
        text = build(k)
        if len(text) <= budget:
            return text
    return text[:budget].rsplit("\n", 1)[0]


def render_tg(d: dict, prev_tag: str, total: int, budget: int = 2600) -> str:
    """Russian HTML block for the group post; commit lists go into expandable quotes."""
    e = html.escape
    head = f"🆕 <b>Что изменилось с прошлого релиза</b> ({e(prev_tag)})"
    if _empty(d):
        return head + "\nВнешние компоненты и набор функций те же. Что нового в самих ядрах — в пункте «Главное» и в релизе."

    def build(max_commits: int) -> str:
        lines = [head] + _tg_lines(d, total, max_commits)
        if d["unchanged"]:
            lines.append("Без изменений: " + e(", ".join(d["unchanged"])))
        return "\n".join(lines)

    return _fit(build, budget)


# ---------------------------------------------------------------------------------------------
# The owner's private delivery: what changed since the previous delivery

APK_NAME = re.compile(r"^(?P<name>.+?)_(?P<ver>v[^_]+?)(?P<spoofed>-spoofed)?_(?P<code>\d+)-release\.apk$")
MODULE_NAMES = (("NoMount", re.compile(r"^NoMount-Metamodule-(?P<ver>.+)$")),
                ("VPN Hide", re.compile(r"^VPNHide-Builtin-Module-(?P<ver>.+)$")))


def named_versions(names) -> tuple[dict[str, str], dict[str, str]]:
    """Manager and module versions from artifact or release asset names (.apk/.zip kept or not)."""
    managers: dict[str, str] = {}
    modules: dict[str, str] = {}
    for name in names:
        m = APK_NAME.match(name)
        if m and not m["spoofed"]:
            managers[m["name"].replace("_", " ")] = f"{m['ver']} ({m['code']})"
            continue
        stem = name[:-4] if name.endswith(".zip") else name
        for label, rx in MODULE_NAMES:
            m = rx.match(stem)
            if m:
                modules[label] = m["ver"]
    return managers, modules


def snapshot_from_dir(art: Path, run_number: str = "") -> dict:
    """Snapshot of one run from its downloaded artifacts (one folder per artifact)."""
    families: dict[str, dict] = {}
    folders = sorted(p for p in art.iterdir() if p.is_dir())
    managers, modules = named_versions(p.name for p in folders)
    for folder in folders:
        name = folder.name
        if name.endswith("-Pins"):
            try:
                data = json.loads(root_name((folder / "known-good-candidate.json").read_text()))
            except (ValueError, OSError):
                data = {}
            for key, pins in (data.items() if isinstance(data, dict) else ()):
                m = PINS_KEY.match(str(key))
                if not m or not isinstance(pins, dict):
                    continue
                info = art / (name[:-len("-Pins")] + "-BuildInfo")
                families.setdefault(family_key(m[1], m[3]), {
                    "family": m[1], "patch_level": m[2], "root_flavor": m[3],
                    "pins": {k: v for k, v in pins.items() if isinstance(v, (str, int))},
                    "patches": _applied(info) if info.is_dir() else {}})
    return {"schema": 1, "run_number": str(run_number), "families": families,
            "managers": managers, "modules": modules}


def merge_snapshots(prev: dict, cur: dict) -> dict:
    """What the owner has after this delivery: the previous state with this run's builds on top."""
    out = {"schema": 1, "run_number": cur.get("run_number", ""), "date": cur.get("date", "")}
    for key in ("families", "managers", "modules"):
        out[key] = {**(prev.get(key) or {}), **(cur.get(key) or {})}
    return out


def _versions(prev: dict, cur: dict, key: str, icon: str, kind: str) -> tuple[list[str], list[str]]:
    e = html.escape
    lines, same = [], []
    old_all = prev.get(key) or {}
    for name, ver in sorted((cur.get(key) or {}).items()):
        old = old_all.get(name)
        if old == ver:
            same.append(f"{kind.lower()} {name}")
        elif old:
            lines.append(f"{icon} {kind} <b>{e(name)}</b> {e(old)} → <b>{e(ver)}</b>")
        elif old_all:
            lines.append(f"{icon} {kind} <b>{e(name)}</b> {e(ver)} · впервые")
    return lines, same


def render_owner(prev: dict, cur: dict, since: str, budget: int = 3500) -> str:
    """Russian HTML message for the owner: kernel components, patches, features, manager and
    module versions that differ from the previous delivery."""
    e = html.escape
    head = f"🆕 <b>Что изменилось {e(since)}</b>"
    mgr, mgr_same = _versions(prev, cur, "managers", "📱", "Менеджер")
    mod, mod_same = _versions(prev, cur, "modules", "🧩", "Модуль")
    fams = cur.get("families") or {}
    d = diff({"families": prev.get("families") or {}}, {"families": fams}) if fams else None
    total = len(fams)

    def build(max_commits: int) -> str:
        lines = [head]
        if d is not None:
            if _empty(d):
                lines.append("🐧 Ядро: компоненты, патчи и функции те же — пересборка.")
            else:
                lines += _tg_lines(d, total, max_commits)
        lines += mgr + mod
        same = ([f"ядро: {', '.join(d['unchanged'])}"] if d is not None and d["unchanged"] else []) \
            + mgr_same + mod_same
        if len(lines) == 1:
            lines.append("Версии те же, что в прошлой отправке.")
        elif same:
            lines.append("Без изменений — " + e("; ".join(same)))
        return "\n".join(lines)

    return _fit(build, budget)


def owner_main(a) -> int:
    cur = snapshot_from_dir(Path(a.owner_art), a.run_number)
    cur["date"] = os.environ.get("DELIVERY_DATE", "")
    prev: dict = {}
    if a.owner_prev and Path(a.owner_prev).is_file():
        try:
            prev = json.loads(root_name(Path(a.owner_prev).read_text()))
        except ValueError:
            prev = {}
    prev = prev if isinstance(prev, dict) else {}
    since = ""
    if prev.get("families") or prev.get("managers") or prev.get("modules"):
        when = " · ".join(x for x in (f"запуск #{prev['run_number']}" if prev.get("run_number") else "",
                                      prev.get("date", "")) if x)
        since = "с прошлой отправки" + (f" ({when})" if when else "")
    elif cur["families"]:
        try:
            found = previous_release(set(), root_flavors(cur))
        except Exception as exc:  # no release to compare with is not an error
            print(f"previous release unavailable: {type(exc).__name__}")
            found = None
        if found:
            tag, base = found
            managers, modules = named_versions(base.get("asset_names") or [])
            prev = {"families": base.get("families") or {}, "managers": managers, "modules": modules}
            since = f"с прошлого релиза ({tag})"
    text = render_owner(prev, cur, since) if since else ""
    Path(a.owner_out).write_text(text)
    if a.owner_snapshot:
        keep = merge_snapshots(prev if since.startswith("с прошлой") else {}, cur)
        Path(a.owner_snapshot).write_text(json.dumps(keep, indent=1, sort_keys=True) + "\n")
    print(f"owner delivery changes: {'compared ' + since if since else 'nothing to compare with'}; "
          f"{len(cur['families'])} kernel build(s), {len(cur['managers'])} manager(s), {len(cur['modules'])} module(s)")
    return 0


def insert_into_notes(notes: str, en: str, ru: str) -> str:
    out = notes
    for marker, block, heading in (("<!-- krilikd:changes:en -->", en, "## 🇬🇧 English"),
                                   ("<!-- krilikd:changes:ru -->", ru, "## 🇷🇺 Русский")):
        if marker in out:
            out = out.replace(marker, block, 1)
            continue
        idx = out.find(heading)
        if idx >= 0:
            end = out.find("\n", idx)
            end = len(out) if end < 0 else end
            out = out[:end] + "\n\n" + block + out[end:]
        else:
            out = out.rstrip("\n") + "\n\n" + block + "\n"
    return out


def compute(run_ids: list[str]) -> tuple[dict, str | None, dict | None]:
    cur = snapshot_from_runs(run_ids)
    prev = previous_release(set(cur["runs"]), root_flavors(cur))
    if not prev:
        return cur, None, None
    tag, base = prev
    return cur, tag, diff(base, cur)


def tg_block(run_ids: list[str]) -> str:
    cur, tag, d = compute(run_ids)
    return render_tg(d, tag, len(cur["families"])) if d is not None else ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="")
    ap.add_argument("--owner-art", default="")
    ap.add_argument("--owner-prev", default="")
    ap.add_argument("--owner-out", default="")
    ap.add_argument("--owner-snapshot", default="")
    ap.add_argument("--run-number", default="")
    ap.add_argument("--notes", default="")
    ap.add_argument("--notes-out", default="")
    ap.add_argument("--snapshot", default="")
    ap.add_argument("--md", default="")
    ap.add_argument("--tg", default="")
    a = ap.parse_args()
    if a.owner_art:
        if not a.owner_out:
            raise SystemExit("--owner-art needs --owner-out")
        return owner_main(a)
    ids = [x.strip() for x in a.runs.split(",") if x.strip()]
    if not ids or not all(x.isdecimal() for x in ids):
        raise SystemExit("--runs takes comma-separated run IDs")
    cur, tag, d = compute(ids)
    if a.snapshot:
        Path(a.snapshot).write_text(json.dumps(cur, indent=1, sort_keys=True) + "\n")
    total = len(cur["families"])
    en = render_md(d, tag, "en", total) if d is not None else ""
    ru = render_md(d, tag, "ru", total) if d is not None else ""
    if a.md:
        Path(a.md).write_text(en + "\n\n" + ru + "\n")
    if a.tg:
        Path(a.tg).write_text(render_tg(d, tag, total) if d is not None else "")
    if a.notes and a.notes_out:
        notes = Path(a.notes).read_text()
        Path(a.notes_out).write_text(insert_into_notes(notes, en, ru) if d is not None else notes)
    print(f"previous release: {tag or 'none'}; changed components: "
          f"{', '.join(g['name'] for g in d['components']) if d else '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
