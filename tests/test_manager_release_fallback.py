"""FinaSU and SukiSU managers come from the official release when upstream CI has no build of the
kernel's commit (30.12.2026: the 2.2.1 manager was delivered with a 2.2.3 FinaSU kernel)."""
import json
import os
import pathlib
import subprocess
import tempfile
import unittest

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
KERNEL = "a" * 40
OLD = "b" * 40

GH = r"""#!/bin/bash
a="$*"
filter=.; while [ $# -gt 0 ]; do [ "$1" = --jq ] && filter="$2"; shift; done
case "$a" in
  *"/runs?head_sha="*) printf '%s' "$RUN_JSON" ;;
  *"/runs?branch="*) printf '{"workflow_runs":[{"id":55,"head_sha":"%s"}]}' "$OLD_SHA" ;;
  *"/releases/latest"*) [ -n "$REL_JSON" ] || { echo '{"message":"Not Found"}'; exit 1; }; printf '%s' "$REL_JSON" ;;
  *"/commits/"*) printf '{"sha":"%s"}' "$TAG_SHA" ;;
  *) echo "unexpected gh $a" >&2; exit 9 ;;
esac | jq -r "$filter"
exit "${PIPESTATUS[0]}"
"""

CURL = r"""#!/bin/bash
for a in "$@"; do last="$a"; done
out=""; while [ $# -gt 0 ]; do [ "$1" = -o ] && out="$2"; shift; done
case "$last" in
  *api.github.com/repos/*/releases/latest) printf '%s' "$REL_JSON" ;;
  https://dl/*) echo apk > "$out" ;;
  *) echo "unexpected curl $last" >&2; exit 9 ;;
esac
"""


def release(*names):
    return json.dumps({"tag_name": "v2.2.3", "assets": [
        {"name": n, "browser_download_url": "https://dl/" + n} for n in names]})


def step(action):
    data = yaml.safe_load((ROOT / f".github/actions/{action}/action.yml").read_text(encoding="utf-8"))
    return data["runs"]["steps"][0]["run"]


def run(action, **env):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "bin").mkdir()
        (tmp / ".github").mkdir()
        (tmp / ".github/sukisu.json").write_text('{"interface": 7}', encoding="utf-8")
        for name, text in (("gh", GH), ("curl", CURL)):
            (tmp / "bin" / name).write_text(text, encoding="utf-8")
            (tmp / "bin" / name).chmod(0o755)
        full = dict(os.environ, PATH=f"{tmp}/bin:{os.environ['PATH']}", GITHUB_OUTPUT=str(tmp / "o"),
                    GITHUB_WORKSPACE=str(tmp), GH_TOKEN="x", OLD_SHA=OLD, TAG_SHA=KERNEL,
                    RUN_JSON='{"workflow_runs":[]}', REL_JSON="")
        full.update(env)
        p = subprocess.run(["bash", "-c", step(action)], cwd=tmp, env=full, capture_output=True, text=True)
        out = (tmp / "o").read_text(encoding="utf-8") if (tmp / "o").exists() else ""
        return p, json.loads(out.split("=", 1)[1]) if out else None


def resolve(flavor="FinaSU", key="finasu", **env):
    matrix = json.dumps([{"root_flavor": key, "root_commit": KERNEL}])
    p, out = run("resolve-managers", INPUT_ROOT_FLAVOR=flavor, INPUT_ROOT_MATRIX=matrix, **env)
    return p, out[0] if out else None


class ReleaseFallback(unittest.TestCase):
    def test_release_apk_when_ci_has_no_build_of_the_commit(self):
        for flavor, key in (("FinaSU", "finasu"), ("SukiSU-Ultra", "sukisu-ultra")):
            p, rec = resolve(flavor, key, REL_JSON=release("m-release.apk"))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual((rec["flavor"], rec["source"], rec["run_id"], rec["stock"]), (key, "release", None, KERNEL))

    def test_exact_ci_build_still_wins(self):
        _, rec = resolve(RUN_JSON='{"workflow_runs":[{"id":77}]}', REL_JSON=release("m-release.apk"))
        self.assertEqual((rec["source"], rec["run_id"], rec["stock"]), ("run", 77, KERNEL))

    def test_older_ci_build_only_without_a_usable_release(self):
        for rel in ("", release("ksud.zip"), release("m-debug.apk")):
            p, rec = resolve(REL_JSON=rel)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual((rec["source"], rec["run_id"], rec["stock"]), ("run", 55, OLD))

    def test_strict_mode_takes_only_a_release_of_the_same_commit(self):
        p, rec = resolve(REL_JSON=release("m.apk"), INPUT_ALLOW_FALLBACK="false")
        self.assertEqual((p.returncode, rec["source"]), (0, "release"))
        p, _ = resolve(REL_JSON=release("m.apk"), INPUT_ALLOW_FALLBACK="false", TAG_SHA=OLD)
        self.assertNotEqual(p.returncode, 0)

    def test_other_managers_keep_the_ci_fallback(self):
        _, rec = resolve("BakaSU", "bakasu", REL_JSON=release("m.apk"))
        self.assertEqual((rec["source"], rec["run_id"]), ("run", 55))

    def test_release_record_is_downloaded_without_debug_apks(self):
        rec = [{"flavor": "finasu", "owner": "LyraVoid", "repo": "FinaSU", "source": "release", "run_id": None,
                "stock": KERNEL, "want": "", "note": "release"}]
        p, apks = run("list-manager-apks", MANAGER_LIST=json.dumps(rec), REL_JSON=release("m-release.apk", "m-debug.apk", "k.ko"))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(apks, [{"owner": "LyraVoid", "repo": "FinaSU", "apk": "m-release.apk"}])

    def test_release_split_per_abi_gives_only_arm64(self):
        rec = [{"flavor": "sukisu-ultra", "owner": "SukiSU-Ultra", "repo": "SukiSU-Ultra", "source": "release",
                "run_id": None, "stock": KERNEL, "want": "", "note": "release"}]
        p, apks = run("list-manager-apks", MANAGER_LIST=json.dumps(rec),
                      REL_JSON=release("m-arm64-v8a-release.apk", "m-x86_64-release.apk", "m-armeabi-v7a-release.apk"))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual([a["apk"] for a in apks], ["m-arm64-v8a-release.apk"])

    def test_interface_7_never_ships_the_3_0_0_manager(self):
        rec = [{"flavor": "sukisu-ultra", "owner": "SukiSU-Ultra", "repo": "SukiSU-Ultra", "source": "release",
                "run_id": None, "stock": KERNEL, "want": "", "note": "release"}]
        for tag, count in (("v3.0.0", 0), ("v3.0.1", 1)):
            rel = json.loads(release("m-arm64-v8a-release.apk")) | {"tag_name": tag}
            p, apks = run("list-manager-apks", MANAGER_LIST=json.dumps(rec), REL_JSON=json.dumps(rel))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(len(apks), count, tag)


if __name__ == "__main__":
    unittest.main()
