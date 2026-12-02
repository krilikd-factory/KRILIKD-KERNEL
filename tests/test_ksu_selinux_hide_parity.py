import importlib.util, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("parity", ROOT / ".github/scripts/ksu_selinux_hide_parity.py")
parity = importlib.util.module_from_spec(spec); spec.loader.exec_module(parity)

UPSTREAM = (
    "static int backup_string_to_context_struct(struct policydb *pol, struct policydb *live_pol, struct sidtab *sidtabp,\n"
    "    char *scontext, struct context *ctx, u32 policy_generation, u32 def_sid);\n"
    "static void f(void) { (void)policy->latest_granting; }\n"
    + parity.DECL_ANCHOR +
    "static int __nocfi my_setprocattr(const char *name, void *value, size_t size)\n{\n"
    "    if (size && str[0] && str[0] != '\\n') {\n"
    "        if (str[size - 1] == '\\n') {\n            str[size - 1] = 0;\n            size--;\n        }\n"
    + parity.BLOCK_OLD + "    return 0;\n}\n")


class Parity(unittest.TestCase):
    def test_patches_once_and_keeps_the_parse_path(self):
        out, st = parity.patch_text(UPSTREAM)
        self.assertEqual(st, "patched")
        self.assertEqual(out.count("krilikd_setprocattr_parity(str + 1, size - 1);"), 1)
        self.assertIn("security_context_to_sid_live(value, size, &sid);", out)
        self.assertLess(out.index("static noinline void krilikd_setprocattr_parity"), out.index(parity.DECL_ANCHOR))
        again, st2 = parity.patch_text(out)
        self.assertEqual((again, st2), (out, "already_patched"))

    def test_changed_upstream_is_left_alone(self):
        changed = UPSTREAM.replace("// stale type mark, use the dual parse", "// changed upstream")
        out, st = parity.patch_text(changed)
        self.assertEqual(out, changed)
        self.assertTrue(st.startswith("anchor_missing"))

    def test_workflow_runs_it_after_susfs(self):
        wf = (ROOT / ".github/workflows/build.yml").read_text()
        self.assertLess(wf.index("- name: SUSFS"), wf.index("ksu_selinux_hide_parity.py"))


if __name__ == "__main__":
    unittest.main()
