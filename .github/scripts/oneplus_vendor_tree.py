#!/usr/bin/env python3
"""Complete a OnePlus kernel/common tree with the OnePlus files it links to.

OnePlus does not publish kernel/common as a self-contained tree. Their repo manifest
(OnePlusOSS/kernel_manifest, branch oneplus/<soc>, one XML per phone and Android release)
checks the common repository out at kernel_platform/common and the
android_kernel_modules_and_devicetree_<soc> repository at the top ("./"), and common/
carries symlinks that leave the tree, e.g. on SM8650:

  kernel/oplus_cpu               -> ../../../vendor/oplus/kernel/cpu
  kernel/locking/oplus_locking.c -> ../../../../vendor/oplus/kernel/synchronize/oplus_locking.c
  drivers/soc/oplus/storage      -> ../../../../../vendor/oplus/kernel/storage

init/Kconfig sources kernel/oplus_cpu/sched/Kconfig and kernel/locking/Makefile builds
oplus_locking.o into the GKI Image, so those files are part of the GKI build, not optional
vendor modules. This script never stubs them: it fetches exactly the paths the links point
to, from the manifest project that owns them, at the commit pinned when the source was
resolved, and puts them where the manifest layout puts them (the manifest root is the
directory <common-path> levels above common/; in CI kernel/common -> the workspace).

Commands (refusals print "reason=<code>" and exit 3):
  select       read a kernel_manifest checkout, print the phone's manifest file, the path of
               common in it and its OnePlusOSS projects (JSON) for the commit pins
  links        list the symlinks of a common tree that leave it (JSON)
  materialize  fetch and place the linked paths, verify every link resolves, write provenance
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ONEPLUS_PREFIX = "https://github.com/OnePlusOSS/"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
NAME_RE = re.compile(r"^[A-Za-z0-9._/-]+$")


class Refusal(Exception):
    """A fail-closed refusal with a stable, non-secret reason code."""


def _norm_repo(url: str) -> str:
    url = url.strip().rstrip("/")
    return url[:-4] if url.endswith(".git") else url


def _clean_rel(path: str) -> str:
    """Manifest project path -> "" for the top ("./"), else a normalized relative path."""
    p = os.path.normpath(path or ".").replace(os.sep, "/")
    if p in (".", ""):
        return ""
    if p.startswith("../") or p == ".." or p.startswith("/"):
        raise Refusal("oneplus_manifest_invalid")
    return p


def parse_manifest(text: str) -> dict:
    """Projects of one repo manifest: [{name, path, repo, revision}] (repo = remote fetch + name)."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise Refusal("oneplus_manifest_invalid") from err
    remotes = {r.get("name"): (r.get("fetch") or "").rstrip("/") for r in root.findall("remote")}
    default = root.find("default")
    d_remote = default.get("remote") if default is not None else None
    d_rev = default.get("revision") if default is not None else None
    projects = []
    for p in root.findall("project"):
        remote = p.get("remote") or d_remote
        name = p.get("name") or ""
        fetch = remotes.get(remote, "")
        if not name or not NAME_RE.fullmatch(name):
            raise Refusal("oneplus_manifest_invalid")
        projects.append({
            "name": name,
            "path": _clean_rel(p.get("path") or name),
            "repo": f"{fetch}/{name}" if fetch else "",
            "revision": p.get("revision") or d_rev or "",
        })
    return {"projects": projects}


def select(manifest_dir: Path, common_repo: str, common_branch: str) -> dict:
    """Find the manifest whose common project is <common_repo> at <common_branch>.

    Returns {file, common_path, projects}: projects are the manifest's other OnePlusOSS
    projects (the Kleaf toolchain/prebuilts come from the AOSP manifest, not from here).
    Several files naming the same common branch must agree on those projects.
    """
    want = _norm_repo(common_repo)
    found = []
    for xml in sorted(manifest_dir.glob("*.xml")):
        try:
            data = parse_manifest(xml.read_text(encoding="utf-8"))
        except Refusal:
            continue
        common = [p for p in data["projects"]
                  if _norm_repo(p["repo"]) == want and p["revision"] == common_branch]
        if len(common) != 1:
            continue
        others = [p for p in data["projects"] if p is not common[0]
                  and p["repo"].startswith(ONEPLUS_PREFIX) and _norm_repo(p["repo"]) != want]
        found.append({"file": xml.name, "common_path": common[0]["path"], "projects": others})
    if not found:
        raise Refusal("oneplus_manifest_missing")
    first = found[0]
    for other in found[1:]:
        if (other["common_path"], other["projects"]) != (first["common_path"], first["projects"]):
            raise Refusal("oneplus_manifest_ambiguous")
    if not first["common_path"]:
        raise Refusal("oneplus_manifest_invalid")
    return first


def escaping_links(common: Path) -> list[dict]:
    """Symlinks inside common/ whose target lies outside it: [{link, target}] (target as an
    absolute normalized path). Links that stay inside the tree are the kernel's own."""
    common = Path(os.path.abspath(common))
    out = []
    for dirpath, dirnames, filenames in os.walk(common):
        if dirpath == str(common) and ".git" in dirnames:
            dirnames.remove(".git")
        for name in list(dirnames) + filenames:
            path = Path(dirpath) / name
            if not path.is_symlink():
                continue
            target = os.path.normpath(os.path.join(dirpath, os.readlink(path)))
            if target != str(common) and not target.startswith(str(common) + os.sep):
                out.append({"link": path.relative_to(common).as_posix(), "target": target})
    return sorted(out, key=lambda x: x["link"])


def manifest_root(common: Path, common_path: str) -> Path:
    depth = len([p for p in _clean_rel(common_path).split("/") if p])
    if depth < 1:
        raise Refusal("oneplus_manifest_invalid")
    root = Path(os.path.abspath(common))
    for _ in range(depth):
        root = root.parent
    return root


def owner(rel: str, projects: list[dict]) -> dict | None:
    """The project whose path is the longest prefix of rel ("" = the manifest top)."""
    best = None
    for p in projects:
        pre = p["path"]
        if pre == "" or rel == pre or rel.startswith(pre + "/"):
            if best is None or len(pre) > len(best["path"]):
                best = p
    return best


def plan(common: Path, common_path: str, pins: list[dict]) -> dict:
    """What to fetch: every link leaving common/ mapped to (project, path inside project)."""
    root = manifest_root(common, common_path)
    links = []
    for item in escaping_links(common):
        rel = os.path.relpath(item["target"], root).replace(os.sep, "/")
        if rel == ".." or rel.startswith("../"):
            raise Refusal("oneplus_link_outside_manifest_root")
        proj = owner(rel, pins)
        if proj is None:
            raise Refusal("oneplus_vendor_project_missing")
        sub = rel[len(proj["path"]) + 1:] if proj["path"] else rel
        links.append({"link": item["link"], "target": rel, "project": proj["name"], "project_path": sub})
    return {"root": str(root), "links": links}


def covering(items: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """(target, project path) pairs without the ones inside another: a link to
    vendor/.../cpu/sched/x.h is satisfied by the link to vendor/.../cpu, and placing the
    file first would leave cpu/ holding only that file."""
    out: list[tuple[str, str]] = []
    for target, sub in sorted(set(items), key=lambda x: (x[0].count("/"), x[0])):
        if any(target == t or target.startswith(t + "/") for t, _ in out):
            continue
        out.append((target, sub))
    return out


def _git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(cwd), *args], text=True, capture_output=True, check=check)


def fetch_paths(repo: str, commit: str, paths: list[str], work: Path, retries: int = 5) -> Path:
    """Sparse, shallow checkout of <paths> of <repo> at <commit> in a new dir under work."""
    dest = Path(tempfile.mkdtemp(prefix="oneplus-vendor-", dir=work))
    _git(dest, "init", "-q")
    _git(dest, "config", "core.sparseCheckout", "true")
    (dest / ".git/info").mkdir(parents=True, exist_ok=True)
    (dest / ".git/info/sparse-checkout").write_text(
        "".join(f"/{p}\n/{p}/\n" for p in sorted(set(paths))), encoding="utf-8")
    ok = False
    for attempt in range(retries):
        for extra in (["--filter=blob:none"], []):
            if _git(dest, "fetch", "-q", "--depth=1", *extra, repo, commit, check=False).returncode == 0:
                ok = True
                break
        if ok:
            break
        time.sleep(min(30, 5 * (attempt + 1)))
    if not ok:
        raise Refusal("oneplus_vendor_fetch_failed")
    if _git(dest, "checkout", "-q", "--detach", "FETCH_HEAD", check=False).returncode != 0:
        raise Refusal("oneplus_vendor_checkout_failed")
    if _git(dest, "rev-parse", "HEAD").stdout.strip() != commit:
        raise Refusal("oneplus_vendor_commit_mismatch")
    return dest


def release_tag(subject: str) -> str:
    """OnePlus sync commits read "Synchronize code for OnePlus <models/firmware> Based on QCOM ...";
    the part before "Based on" names the firmware release both repositories were synced for."""
    m = re.match(r"\s*(Synchronize code for .*?)\s+Based on\b", subject or "")
    return m.group(1).strip() if m else ""


def _subject(tree: Path) -> str:
    res = _git(tree, "log", "-1", "--format=%s", check=False)
    return res.stdout.strip() if res.returncode == 0 else ""


def load_pins(raw: str) -> list[dict]:
    raw = (raw or "").strip()
    if raw.startswith("@"):
        raw = Path(raw[1:]).read_text(encoding="utf-8")
    if not raw:
        return []
    try:
        pins = json.loads(raw)
    except ValueError as err:
        raise Refusal("oneplus_vendor_pins_invalid") from err
    if not isinstance(pins, list):
        raise Refusal("oneplus_vendor_pins_invalid")
    out = []
    for p in pins:
        if not isinstance(p, dict):
            raise Refusal("oneplus_vendor_pins_invalid")
        repo = str(p.get("repo", ""))
        if not repo.startswith(ONEPLUS_PREFIX):
            raise Refusal("oneplus_vendor_pins_invalid")
        if not SHA_RE.fullmatch(str(p.get("commit", ""))):
            raise Refusal("oneplus_vendor_pins_invalid")
        out.append({"name": str(p.get("name", "")), "path": _clean_rel(str(p.get("path", ""))),
                    "repo": repo, "revision": str(p.get("revision", "")), "commit": p["commit"]})
    return out


def materialize(common: Path, common_path: str, pins: list[dict], work: Path, meta: dict) -> dict:
    common = Path(os.path.abspath(common))
    p = plan(common, common_path, pins) if pins else None
    if p is None:
        # No manifest pins (OnePlus 15 / android16-6.12): its tree has no such links. If a tree
        # without pins does link out, refuse instead of building with missing sources.
        if escaping_links(common):
            raise Refusal("oneplus_vendor_pins_missing")
        prov = {"schema": 1, **meta, "root": "", "links": [], "projects": [], "release_match": None}
        return prov
    root = Path(p["root"])
    by_project: dict[str, list[str]] = {}
    for link in p["links"]:
        dest = root / link["target"]
        if os.path.lexists(dest):
            # The workspace must not already hold something at a manifest path.
            raise Refusal("oneplus_vendor_path_exists")
        by_project.setdefault(link["project"], []).append(link["project_path"])
    common_tag = release_tag(_subject(common))
    projects = []
    work.mkdir(parents=True, exist_ok=True)
    for pin in pins:
        paths = sorted(set(by_project.get(pin["name"], [])))
        entry = dict(pin, used=bool(paths), paths=paths, release="", release_match=None)
        if paths:
            src = fetch_paths(pin["repo"], pin["commit"], paths, work)
            try:
                for sub in paths:
                    s = src / sub
                    if not os.path.lexists(s):
                        raise Refusal("oneplus_vendor_path_missing")
                for target, sub in covering([(l["target"], l["project_path"]) for l in p["links"]
                                             if l["project"] == pin["name"]]):
                    s = src / sub
                    d = root / target
                    d.parent.mkdir(parents=True, exist_ok=True)
                    if s.is_dir() and not s.is_symlink():
                        shutil.copytree(s, d, symlinks=True)
                    else:
                        shutil.copy2(s, d, follow_symlinks=False)
                entry["release"] = release_tag(_subject(src))
                if common_tag and entry["release"]:
                    entry["release_match"] = entry["release"] == common_tag
            finally:
                shutil.rmtree(src, ignore_errors=True)
        projects.append(entry)
    broken = [l["link"] for l in p["links"] if not os.path.exists(common / l["link"])]
    if broken:
        raise Refusal("oneplus_vendor_link_unresolved")
    used = [e for e in projects if e["used"]]
    matches = [e["release_match"] for e in used if e["release_match"] is not None]
    return {"schema": 1, **meta, "root": str(root), "common_release": common_tag,
            "links": p["links"], "projects": projects,
            "release_match": all(matches) if matches else None}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("select", "links", "materialize"))
    ap.add_argument("--manifest-dir", type=Path)
    ap.add_argument("--common-repo", default="")
    ap.add_argument("--common-branch", default="")
    ap.add_argument("--common", type=Path)
    ap.add_argument("--common-path", default="")
    ap.add_argument("--pins", default="", help="JSON list of {name,path,repo,revision,commit}, or @file")
    ap.add_argument("--manifest-repo", default="")
    ap.add_argument("--manifest-commit", default="")
    ap.add_argument("--manifest-file", default="")
    ap.add_argument("--work-dir", type=Path)
    ap.add_argument("--output", default="")
    a = ap.parse_args(argv)
    try:
        if a.command == "select":
            if not a.manifest_dir or not a.common_repo or not a.common_branch:
                raise Refusal("oneplus_manifest_arguments_missing")
            print(json.dumps(select(a.manifest_dir, a.common_repo, a.common_branch), sort_keys=True))
            return 0
        if not a.common or not (a.common / "Makefile").is_file():
            raise Refusal("oneplus_common_tree_missing")
        if a.command == "links":
            print(json.dumps(escaping_links(a.common), indent=2))
            return 0
        pins = load_pins(a.pins)
        if pins and not a.common_path:
            raise Refusal("oneplus_manifest_arguments_missing")
        meta = {"manifest": {"repo": a.manifest_repo, "commit": a.manifest_commit, "file": a.manifest_file},
                "common_path": a.common_path}
        work = a.work_dir or Path(tempfile.gettempdir())
        prov = materialize(a.common, a.common_path, pins, work, meta)
        if a.output:
            Path(a.output).write_text(json.dumps(prov, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        for link in prov["links"]:
            print(f"[+] {link['link']} -> {link['target']} ({link['project']})")
        for e in prov["projects"]:
            state = "used" if e["used"] else "not linked from common"
            print(f"    {e['name']} @ {e['commit'][:12]} ({e['revision'] or '?'}): {state}")
            if e["release_match"] is False:
                print(f"::warning title=OnePlus source::{e['name']} is synced for '{e['release']}', "
                      f"kernel/common for '{prov.get('common_release', '')}'")
        if not prov["links"]:
            print("[+] kernel/common has no links outside the tree")
        return 0
    except Refusal as refusal:
        print(f"reason={refusal}")
        return 3
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as err:
        print("reason=oneplus_vendor_tree_failed")
        print(f"oneplus_vendor_tree: {err}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
