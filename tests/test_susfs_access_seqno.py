import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / ".github/scripts/susfs_access_seqno.py"
spec = importlib.util.spec_from_file_location("susfs_access_seqno", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

HEAD = "extern struct page *fake_status;\nstatic ssize_t susfs_sel_write_access(void)\n{\n"


class AccessSeqno(unittest.TestCase):
    def test_both_shapes(self):
        for args in ("ssid", "state, ssid"):  # 6.6+, up to 6.1
            source = HEAD + f"\tsusfs_security_compute_av_user({args}, tsid, tclass, &avd);\n\n\tlength = 1;\n}}\n"
            new, result = mod.patch(source)
            self.assertEqual(result, "applied")
            self.assertLess(new.index("&avd);"), new.index("avd.seqno ="))
            self.assertLess(new.index("avd.seqno ="), new.index("length = 1"))
            self.assertEqual(mod.patch(new), (new, "already_applied"))

    def test_other_sources_are_left_alone(self):
        self.assertEqual(mod.patch("int x;\n"), ("int x;\n", "not_needed"))
        self.assertEqual(mod.patch(HEAD), (HEAD, "changed_upstream"))
