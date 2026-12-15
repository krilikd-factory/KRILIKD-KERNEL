#!/usr/bin/env python3
"""OnePlus SM8650 6.1 boot fixes: duplicate test_task_ux export (OnePlusOSS sm8650 issue #42) and
the task_struct KABI slot order WildKernels restores on 6.1.157+ (commit ae58d5e). Snippets are
from oneplus/sm8650_b_16.0.0_oneplus_13r (blk-mq.c:2357, sched.h:1558-1567)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/oneplus_sm8650_boot_fixes.py"
BUILD = ROOT / ".github/workflows/build.yml"
BLK = ("bool test_task_ux(struct task_struct *task)\n{\n\treturn false;\n}\n"
       "EXPORT_SYMBOL_GPL(test_task_ux);\n\nstatic inline bool need_high_pri_worker(void)\n")
SCHED = ("\tunion rv_task_monitor\t\trv[RV_PER_TASK_MONITORS];\n#endif\n\n"
         "\tANDROID_KABI_USE(1, unsigned int saved_state);\n"
         "#ifdef CONFIG_SLIM_SCHED\n"
         "\tANDROID_KABI_USE(2, unsigned long sched_prop);\n"
         "\tANDROID_KABI_USE(3, struct sched_ext_entity *scx);\n"
         "\tANDROID_KABI_USE(4, struct task_dma_buf_info *dmabuf_info);\n"
         "#else\n"
         "\tANDROID_KABI_USE(2, struct task_dma_buf_info *dmabuf_info);\n"
         "\tANDROID_KABI_RESERVE(3);\n"
         "\tANDROID_KABI_RESERVE(4);\n"
         "#endif\n"
         "\tANDROID_KABI_RESERVE(5);\n")


class BootFixes(unittest.TestCase):
    def tree(self, blk=BLK, sched=SCHED):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "block").mkdir()
        (tmp / "include/linux").mkdir(parents=True)
        (tmp / "block/blk-mq.c").write_text(blk)
        (tmp / "include/linux/sched.h").write_text(sched)
        return tmp

    def run_fix(self, tree, sublevel=157):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(tree), "--sublevel", str(sublevel)],
                              capture_output=True, text=True)

    def test_13r_tree_is_fixed_once(self):
        tree = self.tree()
        out = self.run_fix(tree)
        self.assertEqual(out.returncode, 0, out.stderr)
        blk = (tree / "block/blk-mq.c").read_text()
        self.assertNotIn("EXPORT_SYMBOL_GPL(test_task_ux);", blk)
        self.assertIn("bool test_task_ux(struct task_struct *task)", blk)  # f2fs still calls it
        sched = (tree / "include/linux/sched.h").read_text()
        self.assertIn("unsigned int saved_state);\n\tANDROID_KABI_USE(2, struct task_dma_buf_info *dmabuf_info);\n"
                      "#ifdef CONFIG_SLIM_SCHED\n\tANDROID_KABI_USE(3, unsigned long sched_prop);\n"
                      "\tANDROID_KABI_USE(4, struct sched_ext_entity *scx);\n#else\n\tANDROID_KABI_RESERVE(3);", sched)
        self.assertEqual(sched.count("dmabuf_info"), 1)
        self.assertIn("dropped", out.stdout)
        self.assertIn("slot 2", out.stdout)
        again = self.run_fix(tree)  # rerun on a fixed tree is a no-op, not an error
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("already slot 2", again.stdout)

    def test_older_or_other_trees_are_left_alone(self):
        tree = self.tree(blk="int x;\n")
        out = self.run_fix(tree, sublevel=141)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("not exported", out.stdout)
        self.assertEqual((tree / "include/linux/sched.h").read_text(), SCHED)
        self.assertIn("6.1.141", out.stdout)
        other = self.tree(sched="\tANDROID_KABI_RESERVE(2);\n")
        out = self.run_fix(other)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("not recognised", out.stdout)

    def test_two_exports_fail_closed(self):
        out = self.run_fix(self.tree(blk=BLK + BLK))
        self.assertEqual(out.returncode, 1)

    def test_workflow_gates_the_step_to_oneplus_61(self):
        text = BUILD.read_text()
        step = text[text.index("- name: OnePlus SM8650 boot fixes"):]
        self.assertIn("if: env.KERNEL_SOURCE == 'oneplus' && inputs.version == 'android14-6.1'", step[:300])
        self.assertLess(text.index("- name: OnePlus SM8650 boot fixes"), text.index("- name: Reject KowSU with SUSFS"))


if __name__ == "__main__":
    unittest.main()
