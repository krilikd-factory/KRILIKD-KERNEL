"""The three-hourly look for a newer SukiSU driver and manager."""
import importlib.util
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sukisu_watch", ROOT / ".github/scripts/sukisu_watch.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
KEY = ROOT / ".github/keys/shirkneko1.asc"


def asset(code, abi="arm64-v8a"):
    name = f"SukiSU_Nova_v3.0.2_{code}-{abi}-release.apk"
    return {"name": name, "browser_download_url": f"https://github.com/x/{name}"}


class SukisuWatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = self.tmp.name
        mod.git(self.repo, "init", "-q")
        self.old = self.commit("ShirkNeko1", "old", 1000)

    def commit(self, author, subject, when):
        subprocess.run(["git", "-C", self.repo, "-c", f"user.name={author}", "-c", "user.email=a@b", "-c", "commit.gpgsign=false",
                        "commit", "-q", "--allow-empty", "-m", subject], check=True,
                       env={"PATH": "/usr/bin:/bin", "GIT_COMMITTER_DATE": f"@{when} +0000", "GIT_AUTHOR_DATE": f"@{when} +0000"})
        return mod.git(self.repo, "rev-parse", "HEAD")

    def refs(self, branch, official, mirror):
        for name, sha in (("official", official), ("mirror", mirror)):
            mod.git(self.repo, "update-ref", f"refs/{name}/{branch}", sha)

    def test_nothing_new(self):
        self.refs("builtin", self.old, self.old)
        self.refs("main", self.old, self.old)
        seen = {"driver": self.old, "driver_date": 1000, "manager": 30997}
        self.assertIsNone(mod.newer_driver(self.repo, seen, KEY))
        self.assertIsNone(mod.newer_manager(self.repo, seen))
        self.assertEqual(mod.fingerprint({}), "")

    def test_newer_commits_of_the_mirror_without_its_own(self):
        new = self.commit("shirkneko", "kernel: fix", 2000)
        sync = self.commit("github-actions[bot]", "Strip workflows before sync", 3000)
        self.refs("builtin", self.old, sync)
        self.refs("main", self.old, sync)
        seen = {"driver": self.old, "driver_date": 1000, "manager": 30997}
        driver, manager = mod.newer_driver(self.repo, seen, KEY), mod.newer_manager(self.repo, seen)
        self.assertEqual((driver["sha"], driver["commits"], driver["signed"]), (new, ["kernel: fix"], False))
        self.assertEqual((manager["code"], manager["commits"]), (30998, ["kernel: fix"]))
        text = mod.message({"driver": driver, "manager": manager})
        self.assertIn("не подтверждена", text)
        self.assertIn("APK на GitHub нет", text)

    def test_a_frozen_official_branch_is_not_news(self):
        self.commit("shirkneko", "known", 2000)
        self.refs("builtin", self.old, self.old)
        self.assertIsNone(mod.newer_driver(self.repo, {"driver": "f" * 40, "driver_date": 2000, "manager": 0}, KEY))

    def test_only_a_newer_published_arm64_apk(self):
        releases = [{"tag_name": "v3.0.2", "html_url": "p", "assets": [asset(35300, "x86_64"), asset(35300)]},
                    {"tag_name": "v3.0.0", "html_url": "p", "assets": [asset(35000)]},
                    {"tag_name": "v9", "draft": True, "html_url": "p", "assets": [asset(39999)]}]
        self.assertEqual(mod.newer_apk(releases, {"manager": 35207})["code"], 35300)
        self.assertIsNone(mod.newer_apk(releases, {"manager": 35300}))

    def test_commit_titles_are_escaped(self):
        driver = {"sha": "a" * 40, "url": "u", "signed": True, "commits": ["<b>&"] * 12}
        text = mod.message({"driver": driver})
        self.assertIn("• &lt;b&gt;&amp;", text)
        self.assertIn("и ещё 4", text)


if __name__ == "__main__":
    unittest.main()
