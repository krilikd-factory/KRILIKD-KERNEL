"""Only SukiSU's own key may sign the manager, in the 3.0.1 tree too."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / ".github/scripts/trim_sukisu_managers.py"
OWN = "947ae944f3de4ed4c21a7e4f7953ecf351bfa2b36239da37a34111ad29993eef"
MK = f"KSU_EXPECTED_SIZE := 0x35c\nKSU_EXPECTED_HASH := {OWN}\n"


def check(size, digest):
    return f"\tif (check_v2_signature(path, {size}, {digest}))\n\t\treturn true;\n\n"


def source(*checks):
    return "int x;\nbool is_manager_apk(char *path)\n{\n" + "".join(checks) + "\treturn false;\n}\nint y;\n"


DEBUG = check("0x363", '"' + "4" * 64 + '"')
EXPECTED = check("EXPECTED_SIZE", "EXPECTED_HASH")


class TrimSukisuManagersTest(unittest.TestCase):
    def trim(self, text, mk=MK):
        with tempfile.TemporaryDirectory() as tmp:
            kernel = pathlib.Path(tmp, "kernel")
            (kernel / "manager").mkdir(parents=True)
            (kernel / "kbuild-config").mkdir()
            (kernel / "manager/apk_sign.c").write_text(text)
            (kernel / "kbuild-config/manager.mk").write_text(mk)
            run = subprocess.run([sys.executable, SCRIPT, tmp], capture_output=True, text=True)
            return run.returncode, (kernel / "manager/apk_sign.c").read_text()

    def test_foreign_keys_go(self):
        code, text = self.trim(source(DEBUG, EXPECTED, check("0x375", '"' + "5" * 64 + '"')))
        self.assertEqual(code, 0)
        self.assertEqual(text.count("check_v2_signature("), 1)
        self.assertIn("return check_v2_signature(path, EXPECTED_SIZE, EXPECTED_HASH);", text)
        self.assertTrue(text.startswith("int x;\n") and text.endswith("}\nint y;\n"))

    def test_anything_unknown_stops_the_build(self):
        good = source(DEBUG, EXPECTED)
        for text, mk in ((source(DEBUG), MK), (good, MK.replace("947a", "0000")), ("int x;\n", MK),
                         (source(EXPECTED, "\tif (other(path))\n\t\treturn true;\n"), MK)):
            code, after = self.trim(text, mk)
            self.assertNotEqual(code, 0)
            self.assertEqual(after, text)


if __name__ == "__main__":
    unittest.main()
