import importlib.util, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("parity", ROOT / ".github/scripts/ksu_selinux_hide_parity.py")
parity = importlib.util.module_from_spec(spec); spec.loader.exec_module(parity)

UPSTREAM = (
    "static int backup_string_to_context_struct(struct policydb *pol, struct policydb *live_pol, struct sidtab *sidtabp,\n"
    "    char *scontext, struct context *ctx, u32 policy_generation, u32 def_sid);\n"
    "static void f(void) { (void)policy->latest_granting; }\n"
    "static void g(void) { symtab_search(&pol->p_types, s); (void)&backup_sepolicy->policydb; }\n"
    "typedef int (*setprocattr_fn)(const char *name, void *value, size_t size);\n"
    "static int __nocfi my_setprocattr(const char *name, void *value, size_t size)\n{\n"
    "    if (size && str[0] && str[0] != '\\n') {\n"
    "        if (str[size - 1] == '\\n') {\n            str[size - 1] = 0;\n            size--;\n        }\n"
    "        error = security_context_to_sid_live(value, size, &sid);\n"
    "        if (error == -EAGAIN) {\n"
    "            // stale type mark, use the dual parse\n"
    "            error2 = security_context_to_sid_with_policy(backup_sepolicy, value, size, &tmp_sid, SECSID_NULL,\n"
    "                                                         GFP_KERNEL, &sid, &error);\n"
    "            if (error2 || error)\n"
    "                return error2 ?: error;\n"
    "        } else if (error) {\n"
    "            return error;\n"
    "        }\n"
    "    }\n\n    new = prepare_creds();\n"
    "    return 0;\n}\n")
# The pinned upstream shape: exported function, __-prefixed helper.
PINNED = UPSTREAM.replace("static int __nocfi my_setprocattr", "int __nocfi my_setprocattr").replace(
    "error2 = security_context_to_sid_with_policy", "error2 = __security_context_to_sid_with_policy")


class Parity(unittest.TestCase):
    def test_patches_once_and_keeps_the_parse_path(self):
        out, st = parity.patch_text(UPSTREAM)
        self.assertEqual(st, "patched")
        self.assertEqual(out.count("krilikd_setprocattr_parity(str + 1, size - 1);"), 1)
        self.assertIn("security_context_to_sid_live(value, size, &sid);", out)
        self.assertIn("} else if (size > 1 && str[0] == '\\n') {", out)
        self.assertLess(out.index("static noinline void krilikd_setprocattr_parity"), out.index("my_setprocattr(const char"))
        again, st2 = parity.patch_text(out)
        self.assertEqual((again, st2), (out, "already_patched"))

    def test_b_gets_all_three_lookups(self):
        # Field 03.12 (Duck Detector 60afd96): B is "\\n:r:<type>:s0". The first helper ran the
        # parser, which stops at the empty user, so B gained almost nothing and A stayed dearer.
        out, _ = parity.patch_text(UPSTREAM)
        helper = out[out.index("static noinline void krilikd_setprocattr_parity"):out.index("my_setprocattr(const char")]
        for tab in ("p_users", "p_roles", "p_types"):
            self.assertIn("&backup_sepolicy->policydb." + tab, helper)
        self.assertIn("for (i = 0; policy && i < 3; i++)", helper)
        self.assertIn("OPTIMIZER_HIDE_VAR(hit);", helper)
        loop = helper[helper.index("for (i = 0;"):helper.index("rcu_read_unlock();")]
        self.assertNotIn("return", loop)
        self.assertNotIn("break", loop)
        self.assertNotIn("backup_string_to_context_struct", helper)

    def test_missing_backup_policy_symbols_leave_it_alone(self):
        changed = UPSTREAM.replace("symtab_search(&pol->p_types, s);", "")
        out, st = parity.patch_text(changed)
        self.assertEqual((out, st), (changed, "anchor_missing:backup_parser"))

    def test_pinned_upstream_shape(self):
        out, st = parity.patch_text(PINNED)
        self.assertEqual(st, "patched")
        self.assertIn("__security_context_to_sid_with_policy", out)
        self.assertEqual(out.count("krilikd_setprocattr_parity(str + 1, size - 1);"), 1)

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
