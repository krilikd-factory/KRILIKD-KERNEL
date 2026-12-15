"""T7: the per-family digest posts into a topic only in the KRILIKD group (its kernel topic).

The Wild Kernels family table (3, 5, 7, ...) is gone: in t.me/KRILIKD topic 3 is Bugs. Any other
chat gets an empty topic, and main.yml then sends no message_thread_id.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/telegram_digest.py"
spec = importlib.util.spec_from_file_location("telegram_digest", SCRIPT)
td = importlib.util.module_from_spec(spec)
spec.loader.exec_module(td)

JOBS = {"jobs": [{"name": "build-android16-6-12 (next, KernelSU-Next, " + "a" * 40 + ") / build / "
                          "6.12.69-android16-2026-03 (KernelSU-Next)", "conclusion": "success"}]}
ARTIFACTS = [{"name": "6.12.69-android16-2026-03-KernelSU-Next-AnyKernel3", "id": 7}]


class TopicForTest(unittest.TestCase):
    def test_krilikd_group_by_username_gets_the_kernel_topic(self):
        for chat in ("@KRILIKD", "@krilikd", "KRILIKD"):
            self.assertEqual(td.topic_for(chat, "", "@KRILIKD", "3042"), "3042", chat)

    def test_numeric_chat_id_needs_the_resolved_username(self):
        self.assertEqual(td.topic_for("-1001", "KRILIKD", "@KRILIKD", "3042"), "3042")
        self.assertEqual(td.topic_for("-1001", "", "@KRILIKD", "3042"), "")
        self.assertEqual(td.topic_for("-1001", "SomeOtherForum", "@KRILIKD", "3042"), "")

    def test_no_group_or_no_topic_means_no_topic(self):
        self.assertEqual(td.topic_for("@KRILIKD", "", "", "3042"), "")
        self.assertEqual(td.topic_for("@KRILIKD", "", "@KRILIKD", ""), "")

    def test_old_family_table_is_gone(self):
        self.assertFalse(hasattr(td, "TOPICS"))
        self.assertFalse(hasattr(td, "FALLBACK_TOPIC"))


class DigestRecordTest(unittest.TestCase):
    def run_digest(self, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            arts = Path(tmp) / "artifacts.json"
            arts.write_text(json.dumps(ARTIFACTS))
            out = subprocess.run(
                [sys.executable, str(SCRIPT), "--run-id", "1", "--branch", "main",
                 "--event", "workflow_dispatch", "--run-url", "u",
                 "--nightly-url", "https://nightly.link/o/r/actions/runs/1",
                 "--artifacts-file", str(arts), *extra],
                input=json.dumps(JOBS), text=True, capture_output=True, check=True).stdout
        return [r.split("\t") for r in out.split("\x1e") if r]

    def test_records_carry_the_kernel_topic_only_for_the_group(self):
        rec = self.run_digest("--chat-id", "@KRILIKD", "--group", "@KRILIKD", "--kernel-topic", "3042")
        self.assertEqual([(r[0], r[1]) for r in rec], [("@KRILIKD", "3042")])
        rec = self.run_digest("--chat-id", "-1001", "--group", "@KRILIKD", "--kernel-topic", "3042")
        self.assertEqual([(r[0], r[1]) for r in rec], [("-1001", "")])
        rec = self.run_digest("--chat-id", "@KRILIKD")
        self.assertEqual([r[1] for r in rec], [""])

    def test_workflow_sends_no_thread_id_without_a_topic(self):
        main = (ROOT / ".github/workflows/main.yml").read_text(encoding="utf-8")
        self.assertIn('TG_GROUP: "@KRILIKD"', main)
        self.assertIn('TG_KERNEL_TOPIC: "3042"', main)
        for arg in ('--chat-username "$TG_CHAT_USERNAME"', '--group "$TG_GROUP"',
                    '--kernel-topic "$TG_KERNEL_TOPIC"'):
            self.assertIn(arg, main)
        self.assertIn('[ -n "$topic" ] && TH=(--data-urlencode "message_thread_id=${topic}")', main)
        self.assertIn('if $topic == "" then {} else {message_thread_id:', main)
        self.assertNotIn('--data-urlencode "message_thread_id=${topic}" \\', main)


if __name__ == "__main__":
    unittest.main()
