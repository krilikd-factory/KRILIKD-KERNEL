"""SukiSU builtin on 6.8+: LSM hooks registered without an lsm_id of their own (30.12.2026: 6.12
did not compile, and an own id would overflow lsm_idlist and panic at boot)."""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/sukisu_lsm_id.py"
spec = importlib.util.spec_from_file_location("sukisu_lsm_id", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

UPSTREAM = '''void __init ksu_lsm_hook_init(void)
{
#if LINUX_VERSION_CODE >= KERNEL_VERSION(4, 11, 0)
    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), "ksu");
#else
    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks));
#endif
}
'''

# security_add_hooks() as in android16-6.12, with a full list as after Baseband Guard.
HARNESS = r'''
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define __init
#define KERNEL_VERSION(a, b, c) (((a) << 16) + ((b) << 8) + (c))
#define LINUX_VERSION_CODE KERNEL_VERSION(6, 12, 0)
#define ARRAY_SIZE(x) (sizeof(x) / sizeof((x)[0]))
#define WARN_ON(x) (x)
#define MAX_LSM_COUNT 3
struct lsm_id { const char *name; int id; };
struct security_hook_list { const struct lsm_id *lsmid; };
static const struct lsm_id ids[3] = {{"capability", 100}, {"selinux", 101}, {"baseband_guard", 995}};
unsigned lsm_active_cnt = 3;
const struct lsm_id *lsm_idlist[MAX_LSM_COUNT] = {&ids[0], &ids[1], &ids[2]};
static struct security_hook_list ksu_hooks[1];
static void security_add_hooks(struct security_hook_list *h, int n, const struct lsm_id *id)
{
    if (lsm_active_cnt == 0 || lsm_idlist[lsm_active_cnt - 1] != id) {
        if (lsm_active_cnt >= MAX_LSM_COUNT) { puts("panic"); exit(1); }
        lsm_idlist[lsm_active_cnt++] = id;
    }
    while (n--) h[n].lsmid = id;
}
'''


class LsmId(unittest.TestCase):
    def test_applies_once_and_keeps_old_kernels(self):
        text, result = mod.patch(UPSTREAM)
        self.assertEqual(result, "applied")
        self.assertIn("KERNEL_VERSION(6, 8, 0)", text)
        self.assertIn('#elif LINUX_VERSION_CODE >= KERNEL_VERSION(4, 11, 0)\n'
                      '    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), "ksu");', text)
        self.assertEqual(mod.patch(text), (text, "already_applied"))

    def test_full_lsm_list_does_not_panic(self):
        text = mod.patch(UPSTREAM)[0].replace("#include <linux/security.h>\n", "")
        with tempfile.TemporaryDirectory() as tmp:
            source, binary = pathlib.Path(tmp, "t.c"), pathlib.Path(tmp, "t")
            source.write_text(HARNESS + text + "int main(void) { ksu_lsm_hook_init();"
                              " return !(lsm_active_cnt == 3 && ksu_hooks[0].lsmid == &ids[2]); }\n")
            subprocess.run(["cc", "-Wall", "-Werror", "-o", binary, source], check=True)
            self.assertEqual(subprocess.run([binary]).returncode, 0)

    def test_other_tree_untouched_and_drift_fails(self):
        self.assertEqual(mod.patch("int x;\n"), ("int x;\n", "not_needed"))
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp, "kernel/hook/lsm_hook.c")
            path.parent.mkdir(parents=True)
            path.write_text(UPSTREAM.replace('"ksu"', "KSU_NAME"))
            run = subprocess.run([sys.executable, SCRIPT, tmp], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("changed upstream", run.stderr)

    def test_build_runs_it_for_sukisu(self):
        text = (ROOT / ".github/workflows/build.yml").read_text()
        step = text[text.index("- name: SukiSU LSM hooks on 6.8+"):]
        step = step[:step.index("\n      - name:", 1)]
        self.assertIn("if: inputs.root_flavor == 'sukisu-ultra'", step)
        self.assertIn("sukisu_lsm_id.py\" SukiSU-Ultra", step)


if __name__ == "__main__":
    unittest.main()
