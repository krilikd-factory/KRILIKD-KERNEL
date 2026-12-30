#!/usr/bin/env python3
"""What is newer in SukiSU than what the kernels ship: the driver, the manager, the released APK.

Upstream moved its work to a server of its own; its GitHub repository gets releases and some
branches. A public mirror on GitHub carries the newer commits in between, so both are read. A mirror
is only a hint: the author's signature is checked against .github/keys/shirkneko1.asc, commits the
mirror adds itself are skipped, and nothing found here is built or installed by this script.

sukisu.json "seen" holds what is already known. The version code of a commit on main is
30000 + its number of commits + 996 (upstream's own formula).
Usage: sukisu_watch.py --json watch.json --text watch.html
"""
import argparse
import hashlib
import html
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

GITHUB = pathlib.Path(__file__).resolve().parents[1]
OFFICIAL = "https://github.com/SukiSU-Ultra/SukiSU-Ultra"
MIRROR = "https://github.com/hankexin52-arch/SukiSU-Nova-Sync"
AUTHORS = {"ShirkNeko", "shirkneko", "ShirkNeko1", "NkBe"}
APK = re.compile(r"_(\d{5})-arm64-v8a-release\.apk$")


def git(repo, *args, check=True, env=None):
    run = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=env)
    if check and run.returncode:
        raise RuntimeError(f"git {args[0]}: {run.stderr.strip()[:200]}")
    return run.stdout.strip()


def fetch(repo, name, url):
    """Commits of main and builtin without files. A source that does not answer is reported, not fatal."""
    spec = [f"+refs/heads/{b}:refs/{name}/{b}" for b in ("main", "builtin")]
    run = subprocess.run(["git", "-C", str(repo), "fetch", "-q", "--no-tags", "--filter=tree:0", url, *spec],
                         capture_output=True, text=True)
    return run.returncode == 0


def upstream_tip(repo, ref):
    """Newest commit written by upstream: a mirror puts its own sync commits on top."""
    for line in git(repo, "log", "-50", "--first-parent", "--format=%H%x09%an", ref, check=False).splitlines():
        sha, author = line.split("\t", 1)
        if author in AUTHORS:
            return sha
    return ""


def signed(repo, sha, key):
    with tempfile.TemporaryDirectory() as home:
        env = {**os.environ, "GNUPGHOME": home}
        subprocess.run(["gpg", "--batch", "--quiet", "--import", str(key)], env=env, capture_output=True)
        return subprocess.run(["git", "-C", str(repo), "verify-commit", sha], env=env, capture_output=True).returncode == 0


def contains(repo, new, old):
    return subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", old, new],
                          capture_output=True).returncode == 0


def date(repo, sha):
    return int(git(repo, "show", "-s", "--format=%ct", sha))


def newer_driver(repo, seen, key):
    """Newest builtin commit by date over both sources, if it is not the known one or older."""
    best = None
    for name, url in (("official", OFFICIAL), ("mirror", MIRROR)):
        sha = upstream_tip(repo, f"refs/{name}/builtin")
        if sha and (best is None or date(repo, sha) > best["date"]):
            best = {"sha": sha, "date": date(repo, sha), "url": f"{url}/commit/{sha}", "source": name}
    if not best or best["sha"] == seen["driver"] or best["date"] <= seen["driver_date"]:
        return None
    span = f"{seen['driver']}..{best['sha']}" if contains(repo, best["sha"], seen["driver"]) else f"-10 {best['sha']}"
    best["commits"] = git(repo, "log", "--format=%s", "--no-merges", *span.split(), check=False).splitlines()
    best["signed"] = signed(repo, best["sha"], key)
    return best


def newer_manager(repo, seen):
    best = None
    for name, url in (("official", OFFICIAL), ("mirror", MIRROR)):
        sha = upstream_tip(repo, f"refs/{name}/main")
        if not sha:
            continue
        code = 30996 + int(git(repo, "rev-list", "--count", sha))
        if code > seen["manager"] and (best is None or code > best["code"]):
            best = {"sha": sha, "code": code, "url": f"{url}/commit/{sha}", "source": name,
                    "commits": git(repo, "log", "--format=%s", "--no-merges", f"-{code - seen['manager']}", sha).splitlines()}
    return best


def newer_apk(releases, seen):
    """Newest arm64 manager of a published release. The file name carries the version code."""
    best = None
    for release in releases:
        for asset in [] if release.get("draft") else release.get("assets", []):
            match = APK.search(asset["name"])
            if match and int(match[1]) > max(seen["manager"], best["code"] if best else 0):
                best = {"code": int(match[1]), "name": asset["name"], "url": asset["browser_download_url"],
                        "tag": release["tag_name"], "page": release["html_url"]}
    return best


def message(found):
    esc = lambda s: html.escape(str(s), quote=True)  # noqa: E731
    def commits(items, limit=8):
        lines = [f"• {esc(s[:110])}" for s in items[:limit]]
        return lines + ([f"… и ещё {len(items) - limit}"] if len(items) > limit else [])
    out = ["🔱 <b>SukiSU Nova: есть новое</b>"]
    if d := found.get("driver"):
        out += ["", f"⚙️ <b>Драйвер</b> <a href=\"{esc(d['url'])}\">{d['sha'][:8]}</a>, ветка builtin",
                "Подпись автора проверена." if d["signed"] else "Подпись автора не подтверждена.", *commits(d["commits"])]
    if m := found.get("manager"):
        out += ["", f"📱 <b>Код менеджера {m['code']}</b> <a href=\"{esc(m['url'])}\">{m['sha'][:8]}</a>", *commits(m["commits"])]
        if not found.get("apk"):
            out.append("Готового APK на GitHub нет.")
    if a := found.get("apk"):
        out += ["", f"📦 <b>APK менеджера {a['code']}</b>, релиз <a href=\"{esc(a['page'])}\">{esc(a['tag'])}</a>. Файл ниже."]
    return "\n".join(out)[:4000]


def fingerprint(found):
    marks = [str(found[k].get("sha") or found[k]["code"]) for k in ("driver", "manager", "apk") if found.get(k)]
    return hashlib.sha256("|".join(marks).encode()).hexdigest()[:16] if marks else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--text", required=True)
    args = ap.parse_args()
    seen = json.loads((GITHUB / "sukisu.json").read_text(encoding="utf-8"))["seen"]
    request = urllib.request.Request("https://api.github.com/repos/SukiSU-Ultra/SukiSU-Ultra/releases?per_page=10",
                                     headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GH_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as answer:
        releases = json.load(answer)
    with tempfile.TemporaryDirectory() as repo:
        git(repo, "init", "-q", "--bare")
        if not fetch(repo, "official", OFFICIAL):
            sys.exit("ERROR: the SukiSU repository did not answer")
        if not fetch(repo, "mirror", MIRROR):
            print("::warning::the SukiSU mirror did not answer, only the official repository was read")
        found = {"driver": newer_driver(repo, seen, GITHUB / "keys/shirkneko1.asc"),
                 "manager": newer_manager(repo, seen), "apk": newer_apk(releases, seen)}
    found = {k: v for k, v in found.items() if v}
    found["fingerprint"] = fingerprint(found)
    pathlib.Path(args.json).write_text(json.dumps(found, ensure_ascii=False, indent=1), encoding="utf-8")
    pathlib.Path(args.text).write_text(message(found), encoding="utf-8")
    print("newer:", ", ".join(k for k in found if k != "fingerprint") or "nothing")


if __name__ == "__main__":
    main()
