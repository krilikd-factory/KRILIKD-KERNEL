import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / ".github/scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("release_changes", SCRIPTS / "release_changes.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

A, B, C = "a" * 40, "b" * 40, "c" * 40


def entry(family, level, pins, patches):
    return {"family": family, "patch_level": level, "root_flavor": "KernelSU-Next", "run_id": 1,
            "pins": pins, "patches": patches}


class ReleaseChangesTests(unittest.TestCase):
    def snapshots(self):
        base_pins = {"root_commit": A, "susfs_commit": A, "nomount_commit": A,
                     "kernel_version_string": "6.12.69-android16-6-KRILIKD", "root_version_code": "33756",
                     "feature_set": "SUSFS+NM+BORE"}
        old = {"families": {
            "android16-6.12": entry("android16-6.12", "2026-03", dict(base_pins), {"p1": "x", "p2": "y", "gone": "z"}),
            "android15-6.6": entry("android15-6.6", "2026-01", dict(base_pins), {"p1": "x"}),
        }}
        new612 = dict(base_pins, root_commit=B, susfs_commit=C, root_version_code="33757",
                      kernel_version_string="6.12.75-android16-6-KRILIKD", feature_set="SUSFS+NM+BORE+ADIOS")
        new66 = dict(base_pins, root_commit=B, root_version_code="33757")
        cur = {"runs": [3, 2], "families": {
            "android16-6.12": entry("android16-6.12", "2026-05", new612, {"p1": "x", "p2": "y2", "new_one": "w"}),
            "android15-6.6": entry("android15-6.6", "2026-01", new66, {"p1": "x"}),
        }}
        return old, cur

    def test_diff_groups_same_move_and_lists_everything_that_changed(self):
        old, cur = self.snapshots()
        log = ["bbbbbbb 2026-12-03 kernel: fix one", "ccccccc 2026-12-02 kernel: fix two"]
        with patch.object(rc.update_check, "commits_between", return_value=(log, "")) as hist:
            d = rc.diff(old, cur)
        root = next(g for g in d["components"] if g["name"] == "KernelSU-Next")
        self.assertEqual(root["families"], ["6.12", "6.6"], "one row for the same move on both kernels")
        self.assertEqual([s for _, s in root["commits"]], ["kernel: fix one", "kernel: fix two"])
        susfs = next(g for g in d["components"] if g["name"] == "SUSFS")
        self.assertEqual((susfs["families"], susfs["ref"]), (["6.12"], "refs/heads/gki-android16-6.12"))
        self.assertEqual(hist.call_count, 2, "history read once per distinct move")
        kinds = {s["kind"] for s in d["scalars"]}
        self.assertEqual(kinds, {"kernel", "patch_level", "root_version_code", "features"})
        self.assertEqual(d["patches"], {"added": {"new_one": ["6.12"]}, "updated": {"p2": ["6.12"]},
                                        "removed": {"gone": ["6.12"]}})
        self.assertEqual(d["unchanged"], ["NoMount"])

        en = rc.render_md(d, "krilikd-2026.12.02", "en", 2)
        self.assertIn("What changed since [krilikd-2026.12.02]", en)
        self.assertIn("Kernel **6.12.69 → 6.12.75** (6.12)", en)
        self.assertIn("| 🔑 | **KernelSU-Next**", en)
        self.assertIn("2 commits", en)
        self.assertIn("➕ added: `new_one` (6.12)", en)
        ru = rc.render_md(d, "krilikd-2026.12.02", "ru", 2)
        self.assertIn("Что изменилось с", ru)
        self.assertIn("2 коммита", ru)
        tg = rc.render_tg(d, "krilikd-2026.12.02", 2)
        self.assertIn("<blockquote expandable>▫️ kernel: fix one", tg)
        self.assertIn("🩹 <b>Патчи:</b> ➕ new_one · 🔄 p2 · ➖ gone", tg)
        self.assertNotIn("**", tg)

    def test_telegram_block_stays_within_budget(self):
        old, cur = self.snapshots()
        log = [f"{i:07x} 2026-12-03 " + "x" * 130 for i in range(40)]
        with patch.object(rc.update_check, "commits_between", return_value=(log, "")):
            d = rc.diff(old, cur)
        self.assertLessEqual(len(rc.render_tg(d, "t", 2, budget=900)), 900)

    def test_same_sources_say_so(self):
        old, _ = self.snapshots()
        d = rc.diff(old, old)
        self.assertIn("External components and the feature set are the same", rc.render_md(d, "t", "en", 2))
        self.assertIn("Внешние компоненты и набор функций те же", rc.render_tg(d, "t", 2))

    def test_notes_get_both_languages_at_their_headings_or_markers(self):
        notes = "intro\n\n## 🇬🇧 English\n\nEN text\n\n## 🇷🇺 Русский\n\nRU text\n"
        out = rc.insert_into_notes(notes, "EN-BLOCK", "RU-BLOCK")
        self.assertLess(out.index("## 🇬🇧 English"), out.index("EN-BLOCK"))
        self.assertLess(out.index("EN-BLOCK"), out.index("EN text"))
        self.assertLess(out.index("## 🇷🇺 Русский"), out.index("RU-BLOCK"))
        marked = rc.insert_into_notes("x <!-- krilikd:changes:en --> y <!-- krilikd:changes:ru -->", "E", "R")
        self.assertEqual(marked, "x E y R")
        self.assertTrue(rc.insert_into_notes("plain", "E", "R").endswith("E\n\nR\n"))


    def test_owner_delivery_reads_artifacts_and_compares_with_the_previous_delivery(self):
        with tempfile.TemporaryDirectory() as tmp:
            art = Path(tmp)
            pins = art / "6.12.69-android16-2026-03-KernelSU-Next-Pins"
            pins.mkdir()
            (pins / "known-good-candidate.json").write_text(json.dumps({"android16-6.12-2026-03/KernelSU-Next": {
                "root_commit": B, "susfs_commit": A, "root_version_code": "33757",
                "kernel_version_string": "6.12.69-android16-6-KRILIKD", "feature_set": "SUSFS+NM"}}))
            info = art / "6.12.69-android16-2026-03-KernelSU-Next-BuildInfo" / "deep"
            info.mkdir(parents=True)
            (info / "patch-inventory.json").write_text(json.dumps({"patches": [
                {"name": "p1", "decision": "apply", "sha256": "1"}, {"name": "skipped", "decision": "skip"}]}))
            for name in ("KernelSU_Next_v3.4.2-402-g4db69eac_33757-release.apk",
                         "KernelSU_Next_v3.4.2-402-g4db69eac-spoofed_33757-release.apk",
                         "NoMount-Metamodule-v2.3.1-786-6849f00", "VPNHide-Builtin-Module-v1.3.1-de336b6",
                         "6.12.69-android16-2026-03-KernelSU-Next-KRILIKD-AnyKernel3", "manager-apks"):
                (art / name).mkdir()
            cur = rc.snapshot_from_dir(art, "12")
        self.assertEqual(list(cur["families"]), ["android16-6.12"])
        self.assertEqual(cur["families"]["android16-6.12"]["patches"], {"p1": "1"})
        self.assertEqual(cur["managers"], {"KernelSU Next": "v3.4.2-402-g4db69eac (33757)"})
        self.assertEqual(cur["modules"], {"NoMount": "v2.3.1-786-6849f00", "VPN Hide": "v1.3.1-de336b6"})

        prev = json.loads(json.dumps(cur))
        prev["families"]["android16-6.12"]["pins"]["root_commit"] = A
        prev["families"]["android16-6.12"]["patches"] = {"p0": "0"}
        prev["managers"]["KernelSU Next"] = "v3.4.2-391-gbf1d3f0d (33746)"
        log = ["bbbbbbb 2026-12-03 kernel: fix one"]
        with patch.object(rc.update_check, "commits_between", return_value=(log, "")):
            text = rc.render_owner(prev, cur, "с прошлой отправки (запуск #11)")
        self.assertIn("Что изменилось с прошлой отправки (запуск #11)", text)
        self.assertIn("🔑 <b>KernelSU-Next</b> aaaaaaa →", text)
        self.assertIn("▫️ kernel: fix one", text)
        self.assertIn("🩹 <b>Патчи:</b> ➕ p1 · ➖ p0", text)
        self.assertIn("📱 Менеджер <b>KernelSU Next</b> v3.4.2-391-gbf1d3f0d (33746) → <b>v3.4.2-402-g4db69eac (33757)</b>",
                      text)
        self.assertIn("Без изменений — ядро: SUSFS; модуль NoMount; модуль VPN Hide", text)
        self.assertLessEqual(len(text), 3500)

        same = rc.render_owner(cur, cur, "с прошлой отправки")
        self.assertIn("🐧 Ядро: компоненты, патчи и функции те же — пересборка.", same)
        modules_only = {"families": {}, "managers": {}, "modules": {"NoMount": "v2"}}
        self.assertIn("Версии те же", rc.render_owner(modules_only, modules_only, "с прошлой отправки"))

        kept = rc.merge_snapshots({"families": {"android15-6.6": {"x": 1}}, "modules": {"NoMount": "v1"}}, cur)
        self.assertEqual(sorted(kept["families"]), ["android15-6.6", "android16-6.12"],
                         "families not built this time stay as last delivered")
        self.assertEqual(kept["modules"]["NoMount"], "v2.3.1-786-6849f00")

    def test_owner_fallback_to_the_release_compares_manager_and_modules_from_its_assets(self):
        managers, modules = rc.named_versions([
            "KernelSU_Next_v3.4.2-401-gc0f28980_33756-release.apk", "NoMount-Metamodule-v2.3.1-786-6849f00.zip",
            "VPNHide-Builtin-Module-v1.3.1-de336b6.zip", "SHA256SUMS.txt",
            "6.12.69-android16-2026-03-KernelSU-Next-KRILIKD-AnyKernel3.zip"])
        self.assertEqual(managers, {"KernelSU Next": "v3.4.2-401-gc0f28980 (33756)"})
        self.assertEqual(modules, {"NoMount": "v2.3.1-786-6849f00", "VPN Hide": "v1.3.1-de336b6"})
        fam = {"android16-6.12": entry("android16-6.12", "2026-03", {"root_commit": A}, {})}
        release = {"families": fam, "runs": [1], "asset_names": [
            "KernelSU_Next_v3.4.2-401-gc0f28980_33756-release.apk", "NoMount-Metamodule-v2.3.1-786-6849f00.zip"]}
        cur = {"schema": 1, "run_number": "216", "families": json.loads(json.dumps(fam)),
               "managers": {"KernelSU Next": "v3.4.2-402-g4db69eac (33757)"},
               "modules": {"NoMount": "v2.3.1-786-6849f00"}}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(rc, "snapshot_from_dir", return_value=cur), \
                patch.object(rc, "previous_release", return_value=("krilikd-2026.12.02", release)):
            out = Path(tmp) / "changes.html"
            args = type("A", (), {"owner_art": tmp, "run_number": "216", "owner_prev": "", "owner_out": str(out),
                                  "owner_snapshot": ""})()
            rc.owner_main(args)
            text = out.read_text()
        self.assertIn("с прошлого релиза (krilikd-2026.12.02)", text)
        self.assertIn("📱 Менеджер <b>KernelSU Next</b> v3.4.2-401-gc0f28980 (33756) → "
                      "<b>v3.4.2-402-g4db69eac (33757)</b>", text)
        self.assertIn("модуль NoMount", text)

    def test_previous_release_is_of_the_same_root_manager(self):
        def rel(tag, n):
            return {"tag_name": tag, "assets": [{"name": "build-pins.json", "id": n}]}

        def snap(run, *flavors):
            return {"runs": [run], "families": {f: {"root_flavor": f} for f in flavors}}
        snaps = {1: snap(11, "SukiSU-Ultra", "SukiSU-Ultra+oneplus"), 2: snap(12, "KernelSU-Next", "NoRoot")}

        def gh(*args, **_):
            path = args[-1]
            return json.dumps(snaps[int(path.rsplit("/", 1)[1])]) if "/assets/" in path else [rel("nova", 1), rel("ksun", 2)]
        with patch.object(rc, "gh", side_effect=gh), patch.object(rc, "repo", return_value="o/r"):
            self.assertEqual(rc.previous_release({9}, {"KernelSU-Next"})[0], "ksun")
            self.assertEqual(rc.previous_release({9}, {"SukiSU-Ultra"})[0], "nova")
            self.assertIsNone(rc.previous_release({11}, {"SukiSU-Ultra"}))
            self.assertEqual(rc.previous_release({9})[0], "nova")

    def test_a_release_whose_builds_are_gone_is_skipped(self):
        rels = [{"tag_name": "old-gone", "assets": [], "body": "https://github.com/o/r/actions/runs/5"},
                {"tag_name": "older", "assets": [{"name": "build-pins.json", "id": 1}]}]
        snap = {"runs": [4], "families": {"f": {"root_flavor": "SukiSU-Ultra"}}}

        def gh(*args, **_):
            path = args[-1]
            if "/runs/5/" in path:
                raise rc.subprocess.CalledProcessError(1, "gh")
            return json.dumps(snap) if "/assets/" in path else rels
        with patch.object(rc, "gh", side_effect=gh), patch.object(rc, "repo", return_value="o/r"):
            self.assertEqual(rc.previous_release({9}, {"SukiSU-Ultra"})[0], "older")
            rels.pop()
            self.assertIsNone(rc.previous_release({9}, {"SukiSU-Ultra"}))

    def test_other_root_flavours_are_their_own_family(self):
        self.assertEqual(rc.family_key("android16-6.12", "KernelSU-Next"), "android16-6.12")
        self.assertEqual(rc.family_key("android16-6.12", "KernelSU"), "android16-6.12/KernelSU")
        self.assertEqual(rc._label("android16-6.12/KernelSU"), "6.12 KernelSU")


    def test_second_612_patch_level_is_its_own_entry(self):
        pins = {"android16-6.12-2026-03/KernelSU-Next": {"root_commit": A},
                "android16-6.12-2025-09/KernelSU-Next": {"root_commit": B}}
        runs = {"11": "android16-6.12-2026-03/KernelSU-Next", "44": "android16-6.12-2025-09/KernelSU-Next"}
        def fake_gh(*args, binary=False):
            run_id = args[1].split("/")[-2]
            return {"artifacts": [{"name": f"k{run_id}-Pins", "expired": False}]}
        def fake_run(cmd, **kwargs):
            run_id, folder = cmd[3], Path(cmd[cmd.index("--dir") + 1])
            key = runs[run_id]
            (folder / "known-good-candidate.json").write_text(json.dumps({key: pins[key]}))
            class R: returncode = 0
            return R()
        with patch.object(rc, "gh", side_effect=fake_gh), patch.object(rc.subprocess, "run", side_effect=fake_run), \
             patch.object(rc, "repo", return_value="o/r"):
            snap = rc.snapshot_from_runs(["11", "44"])
        self.assertEqual(snap["families"]["android16-6.12"]["patch_level"], "2026-03")
        self.assertEqual(snap["families"]["android16-6.12@2025-09"]["pins"]["root_commit"], B)
        self.assertEqual(rc._label("android16-6.12@2025-09"), "6.12 · 2025-09")
        d = rc.diff({"families": {"android16-6.12": snap["families"]["android16-6.12"]}}, snap)
        self.assertIn({"kind": "new_family", "families": ["6.12 · 2025-09"]}, d["scalars"])

    def test_no_root_and_oneplus_source_builds_are_their_own_entries(self):
        """Group release 2026.12.07: 6.12.69 KernelSU-Next and No Root share family and patch level,
        so do the 6.1 OnePlus 12 GKI and the 13R OnePlus-source kernel; build-pins.json keeps all four."""
        keys = {"11": "android16-6.12-2026-03/KernelSU-Next", "66": "android16-6.12-2026-03/NoRoot",
                "33": "android14-6.1-2025-12/KernelSU-Next", "55": "android14-6.1-2025-12/KernelSU-Next+oneplus",
                "44": "android16-6.12-2025-09/KernelSU-Next", "77": "android14-6.1-2025-12/KernelSU-Next+oneplus"}
        devices = {"55": "oneplus_13r", "77": "ace_5"}  # Ace 5 is built from the 13R tree: same key
        def fake_gh(*args, binary=False):
            return {"artifacts": [{"name": f"k{args[1].split('/')[-2]}-Pins", "expired": False}]}
        def fake_run(cmd, **kwargs):
            run_id, folder = cmd[3], Path(cmd[cmd.index("--dir") + 1])
            (folder / "known-good-candidate.json").write_text(json.dumps({keys[run_id]: {"root_commit": A, "oem_device": devices.get(run_id, "")}}))
            class R: returncode = 0
            return R()
        with patch.object(rc, "gh", side_effect=fake_gh), patch.object(rc.subprocess, "run", side_effect=fake_run), \
             patch.object(rc, "repo", return_value="o/r"):
            snap = rc.snapshot_from_runs(["11", "44", "33", "55", "77", "66"])
        self.assertEqual(set(snap["families"]), {"android16-6.12", "android16-6.12@2025-09", "android14-6.1",
                                                 "android14-6.1/KernelSU-Next+oneplus", "android16-6.12/NoRoot",
                                                 "android14-6.1/KernelSU-Next+oneplus#ace_5"})
        self.assertEqual(snap["families"]["android14-6.1/KernelSU-Next+oneplus"]["run_id"], 55)
        self.assertEqual(snap["families"]["android14-6.1/KernelSU-Next+oneplus#ace_5"]["run_id"], 77)
        self.assertEqual(rc._label("android14-6.1/KernelSU-Next+oneplus#ace_5"), "6.1 OnePlus source (Ace 5)")
        self.assertEqual(snap["families"]["android16-6.12/NoRoot"]["run_id"], 66)
        self.assertEqual(rc._label("android16-6.12/NoRoot"), "6.12 No Root")
        self.assertEqual(rc._label("android14-6.1/KernelSU-Next+oneplus"), "6.1 OnePlus source")
        self.assertEqual(rc._component_source("root_commit", "android14-6.1",
                                              snap["families"]["android14-6.1/KernelSU-Next+oneplus"])[0], "KernelSU-Next")
        previous = {"families": {k: snap["families"][k] for k in ("android16-6.12", "android16-6.12@2025-09", "android14-6.1")}}
        d = rc.diff(previous, snap)
        new = [x for x in d["scalars"] if x["kind"] == "new_family"]
        self.assertEqual(sorted(f for x in new for f in x["families"]),
                         ["6.1 OnePlus source", "6.1 OnePlus source (Ace 5)", "6.12 No Root"])


if __name__ == "__main__":
    unittest.main()
