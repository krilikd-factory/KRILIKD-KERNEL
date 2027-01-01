#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".github/scripts"
PATCH = ROOT / ".github/actions/bore/patches/0001-linux6.12.37-bore-7.0.6.patch"
PATCH_SHA256 = "993f7e21b76b84923df3c4e90f91086286acedb51d2605d8342c9b2cd6e36049"

FAIR = """\
unsigned int sysctl_sched_tunable_scaling = SCHED_TUNABLESCALING_LOG;

/*
 * Minimal preemption granularity for CPU-bound tasks:
 */
unsigned int sysctl_sched_base_slice\t\t\t= 700000ULL;
EXPORT_SYMBOL_GPL(sysctl_sched_base_slice);
static unsigned int normalized_sysctl_sched_base_slice\t= 700000ULL;

static struct sched_entity *__pick_eevdf(struct cfs_rq *cfs_rq, bool protect)
{
\tif (curr && protect && protect_slice(curr))
\t\treturn curr;
\treturn se;
}

static void update_curr(struct cfs_rq *cfs_rq)
{
\tif (entity_is_task(curr)) {
\t\t/*
\t\t * If the fair_server is active, we need to account for the
\t\t * fair_server time whether or not the task is running on
#ifdef CONFIG_SCHED_BORE
\t\tupdate_curr_bore(p, delta_exec);
#endif /* CONFIG_SCHED_BORE */
\t\t * behalf of fair_server or not:
\t\t */
\t}
}
"""


def run(args, **kw):
    return subprocess.run(args, text=True, capture_output=True, **kw)


class BoreWiring(unittest.TestCase):
    def test_patch_is_the_reviewed_file(self):
        self.assertEqual(hashlib.sha256(PATCH.read_bytes()).hexdigest(), PATCH_SHA256)
        self.assertIn("From: Masahito S <firelzrd@gmail.com>", PATCH.read_text(encoding="utf-8")[:300])

    def test_dispatch_is_opt_in_and_schedule_scopes_bore_to_612(self):
        main = (ROOT / ".github/workflows/main.yml").read_text()
        i = main.index("workflow_dispatch:")
        j = main.index("\njobs:", i)
        names = re.findall(r"^      ([a-z_0-9]+):\n        description", main[i:j], re.M)
        self.assertLessEqual(len(names), 25, "GitHub allows 25 workflow_dispatch inputs")
        self.assertNotIn("use_bore", names)
        block = main[main.index("      use_perf:"):main.index("      power_app_features:")]
        for token in ('- "true"', '- "false"', "- bore", 'default: bore_adios', "experimental"):
            self.assertIn(token, block)
        for token in ('true)  F_PERF=true;  F_BORE=false',
                      'false) F_PERF=false; F_BORE=false',
                      'bore)  F_PERF=true;  F_BORE=true',
                      '[ "$F_BORE" = "true" ] && FEATURES="${FEATURES}BORE+"',
                      'building with use_perf=true"\n                  F_BORE=false; F_ADIOS=false'):
            self.assertIn(token, main)
        sched = main[main.index('if [ "${{ github.event_name }}" = "schedule" ]; then'):main.index("          else\n            F_SUSFS")]
        self.assertIn("F_BORE=true", sched, "scheduled new-commit builds request BORE")
        self.assertNotIn("F_BORE=false", sched)
        self.assertIn('FEATURES_NO_BORE="${FEATURES//BORE+/}"', main)
        self.assertIn("feature_set_no_bore=${FEATURES_NO_BORE%+}", main)
        non_612 = main.count("feature_set: ${{ needs.resolve-sources.outputs.feature_set_no_bore }}")
        self.assertEqual(non_612, 5, "every family without a BORE port must strip BORE")
        for family in ("android15-6.6", "android14-6.1"):
            block = main[main.index(f"config_file: .github/config/{family}.json"):]
            self.assertIn("feature_set: ${{ needs.resolve-sources.outputs.feature_set_bore }}", block[:200])
        self.assertIn("feature_set_bore=${FEATURES_BORE%+}", main)
        block_612 = main[main.index("config_file: .github/config/android16-6.12.json"):]
        self.assertIn("feature_set: ${{ needs.resolve-sources.outputs.feature_set }}", block_612[:500])
        self.assertIn("USE_BORE: ${{ contains(needs.resolve-sources.outputs.feature_set, 'BORE') }}", main)
        digest = (SCRIPTS / "telegram_digest.py").read_text()
        self.assertIn('if fam not in ("build-android16-6-12", "build-android15-6-6", "build-android14-6-1"):', digest)

    def test_build_applies_bore_only_when_asked_and_only_on_wired_families(self):
        build = (ROOT / ".github/workflows/build.yml").read_text()
        step = build[build.index("- name: Apply BORE scheduler (experimental)"):]
        step = step[:step.index("- name: Inventory patches")]
        self.assertIn("contains(inputs.feature_set, 'BORE')", step)
        self.assertIn("(inputs.version == 'android16-6.12' || inputs.version == 'android15-6.6' || inputs.version == 'android14-6.1')", step[:step.index("uses:")])
        self.assertLess(build.index("Apply Performance Patches"), build.index("Apply BORE scheduler"))
        action = (ROOT / ".github/actions/bore/action.yml").read_text()
        self.assertIn("CONFIG_SCHED_BORE=y", action)
        self.assertIn("sha256sum", action)
        self.assertIn("bore_apply.sh", action)
        script = (SCRIPTS / "bore_apply.sh").read_text()
        self.assertNotIn('patch -p1 -F3 --forward --no-backup-if-mismatch < "$PATCH" || true', script)
        self.assertIn('patch_rc=$?', script)
        self.assertIn('*) die "patch exited with serious error $patch_rc; no fixup was attempted"', script)
        upload = build[build.index("- name: Upload Build Summary + Metadata"):]
        upload = upload[:upload.index("- name: Record component pins")]
        self.assertIn("if: always()", upload)
        self.assertIn("asb-wakeup-blocker-provenance.json", upload)
        self.assertIn("asb-wakeup-blocker-preflight.log", upload)
        self.assertIn("build-delta.json", upload)

    def test_release_notes_and_summary_know_the_feature(self):
        summary = (SCRIPTS / "build_summary.py").read_text()
        self.assertIn('"BORE"', summary)
        self.assertIn("No battery or frame-rate gain is claimed", summary)
        for name in ("render_kernel_notes.py",):
            # The workflows run .github/scripts only; a stale second copy at
            # .github/ root is what left old notes behind, so it must not return.
            self.assertFalse((ROOT / ".github" / name).exists())
            text = (SCRIPTS / name).read_text()
            self.assertIn('in ("true","bore")', text)
            self.assertIn("BORE scheduler (experimental; android16-6.12, android15-6.6, android14-6.1)", text)

    def test_scripts_parse(self):
        for name in ("bore_gki612_fixups.py", "bore_kabi_612.py", "bore12_state.py", "bore12_flat.py"):
            compile((SCRIPTS / name).read_text(), name, "exec")
        for name in ("bore_apply.sh", "bore_apply_port.sh"):
            self.assertEqual(run(["bash", "-n", str(SCRIPTS / name)]).returncode, 0)


class BorePorts(unittest.TestCase):
    DIR = ROOT / ".github/actions/bore/patches"
    PATCHES = {6: (DIR / "bore-7.0.6-android15-6.6.patch",
                   "e2b195a807d41aeea1c9815bd740074e5f1e66c317d19ab8a59b2144d8283997"),
               1: (DIR / "bore-7.0.6-android14-6.1.patch",
                   "ed42cbb23d36ff70cad44f2c95f828346a24d73b30e51bef561744fc37e27d3b")}

    def features(self, perf, version, level="2026-01"):
        """Run the real selection code of main.yml, from use_perf to the three outputs."""
        main = (ROOT / ".github/workflows/main.yml").read_text()
        start = main.index('            F_FAIR=false; F_SCHEDUTIL=false\n            case "${{ inputs.use_perf }}"')
        code = main[start:main.index('            F_VPN="${{ inputs.use_vpnhide }}"', start)]
        start = main.index('          FEATURES=""\n')
        code += main[start:main.index("\n\n", main.index("feature_set_no_bore=${FEATURES_NO_BORE%+}", start))]
        for name, value in (("inputs.use_perf", perf), ("inputs.kernel_build_version", version),
                            ("inputs.os_patch_level", level)):
            code = code.replace("${{ %s }}" % name, value)
        self.assertNotIn("${{", code)
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            names = re.findall(r'\[ "\$(F_[A-Z]+)" = "true" \] && FEATURES=', code)
            result = run(["bash", "-euo", "pipefail", "-c", code],
                         env=dict({n: "false" for n in names}, PATH=os.environ["PATH"], GITHUB_OUTPUT=str(out)))
            self.assertEqual(result.returncode, 0, result.stderr)
            return dict(line.split("=", 1) for line in out.read_text().splitlines())

    def test_patches_are_the_reviewed_files(self):
        for patch, digest in self.PATCHES.values():
            self.assertEqual(hashlib.sha256(patch.read_bytes()).hexdigest(), digest)

    def test_bore_is_the_default_where_a_port_exists(self):
        main = (ROOT / ".github/workflows/main.yml").read_text()
        self.assertIn("default: bore_adios", main)
        for version in ("6.6.x-android15", "6.1.x-android14"):
            for perf, want in (("bore", "Perf+BORE"), ("bore_adios", "Perf+BORE+ADIOS"), ("bore_adios_fair", "Perf+BORE+ADIOS")):
                out = self.features(perf, version, "2025-06")
                self.assertEqual((out["feature_set"], out["feature_set_bore"]), (want, want))
            self.assertEqual(self.features("true", version)["feature_set_bore"], "Perf")
        self.assertEqual(self.features("bore_adios", "5.15.x-android13")["feature_set"], "Perf")
        for version in ("6.12.x-android16", "All"):
            out = self.features("bore_adios", version)
            self.assertEqual((out["feature_set"], out["feature_set_bore"], out["feature_set_no_bore"]),
                             ("Perf+BORE+ADIOS", "Perf+BORE+ADIOS", "Perf"))

    def test_fair_only_on_the_sublevel_its_patch_was_made_for(self):
        full, plain = "Perf+BORE+ADIOS+FAIR", "Perf+BORE+ADIOS"
        for version, level, main, ports in (
                ("6.12.x-android16", "2026-03", full, plain), ("6.12.x-android16", "2025-09", full, plain), ("6.12.x-android16", "2025-12", plain, plain),
                ("6.6.x-android15", "2026-01", full, full), ("6.6.x-android15", "2025-12", plain, plain),
                ("6.1.x-android14", "2025-12", full, full), ("6.1.x-android14", "2026-01", plain, plain),
                ("All", "2026-03", full, plain)):
            with self.subTest(version=version, level=level):
                out = self.features("bore_adios_fair", version, level)
                self.assertEqual((out["feature_set"], out["feature_set_bore"], out["feature_set_no_bore"]), (main, ports, "Perf"))

    def test_another_kernel_or_a_misfit_is_refused_untouched(self):
        p66, p61 = self.PATCHES[6][0], self.PATCHES[1][0]
        for level, patch, message in ((12, p66, "6.6 and 6.1 only"), (6, p66, "does not fit"), (1, p61, "does not fit"),
                                      (6, p61, "not the patch for 6.6"), (1, p66, "not the patch for 6.1")):
            with self.subTest(level=level, patch=patch.name), tempfile.TemporaryDirectory() as d:
                tree = Path(d)
                (tree / "include/linux").mkdir(parents=True)
                (tree / "kernel/sched").mkdir(parents=True)
                (tree / "Makefile").write_text(f"VERSION = 6\nPATCHLEVEL = {level}\n")
                (tree / "include/linux/sched.h").write_text("struct task_struct {};\n")
                (tree / "kernel/sched/fair.c").write_text("/* fixture */\n")
                result = run(["bash", str(SCRIPTS / "bore_apply_port.sh"), d, str(patch)])
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertFalse((tree / "kernel/sched/bore.c").exists())
                self.assertEqual((tree / "include/linux/sched.h").read_text(), "struct task_struct {};\n")

    def test_full_apply(self):
        for level, (patch, _) in self.PATCHES.items():
            source = os.environ.get(f"BORE_KERNEL_TREE_6{level}")
            if not source:
                continue  # set BORE_KERNEL_TREE_66 / _61 to a common tree to run it
            with self.subTest(level=level), tempfile.TemporaryDirectory() as d:
                tree = Path(d) / "common"
                shutil.copytree(source, tree, symlinks=True, ignore=shutil.ignore_patterns(".git"))
                args = ["bash", str(SCRIPTS / "bore_apply_port.sh"), str(tree), str(patch)]
                result = run(args)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(list(tree.rglob("*.rej")), [])
                self.assertNotEqual(run(args).returncode, 0, "a second apply must refuse an already patched tree")


class BoreFixups(unittest.TestCase):
    def run_fixups(self, text):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "fair.c"
            path.write_text(text)
            first = run([sys.executable, "-I", str(SCRIPTS / "bore_gki612_fixups.py"), str(path)])
            after = path.read_text()
            second = run([sys.executable, "-I", str(SCRIPTS / "bore_gki612_fixups.py"), str(path)])
            return first, second, after, path.read_text()

    def test_three_hand_ports_and_idempotence(self):
        first, second, after, again = self.run_fixups(FAIR)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(after, again, "a second run changed the file")
        self.assertIn("unsigned int sysctl_sched_min_base_slice       = CONFIG_MIN_BASE_SLICE_NS;", after)
        self.assertLess(after.index("#else /* !CONFIG_SCHED_BORE */\nunsigned int sysctl_sched_base_slice"),
                        after.index("EXPORT_SYMBOL_GPL(sysctl_sched_base_slice);"))
        self.assertIn("__maybe_unused", after)
        self.assertIn("sched_burst_protect_slice_cond_key", after)
        self.assertIn("!task_of(curr)->bore->futex_waiting", after)
        self.assertEqual(after.count("update_curr_bore("), 1)
        self.assertIn("if (entity_is_task(curr)) {\n#ifdef CONFIG_SCHED_BORE\n\t\tupdate_curr_bore(task_of(curr), delta_exec);",
                      after)
        self.assertNotIn("update_curr_bore(p,", after)

    def test_a_missing_anchor_stops_the_build(self):
        for old in ("\tif (curr && protect && protect_slice(curr))\n\t\treturn curr;\n",
                    "unsigned int sysctl_sched_tunable_scaling = SCHED_TUNABLESCALING_LOG;\n"):
            first, _, _, _ = self.run_fixups(FAIR.replace(old, "/* drifted */\n"))
            self.assertEqual(first.returncode, 1)
            self.assertIn("bore-gki612", first.stderr)

    def test_6_12_38_native_run_to_parity_form_gets_the_null_guard(self):
        native = ("\tif (sched_feat(RUN_TO_PARITY) && curr && protect_slice(curr)) {\n"
                  "#ifdef CONFIG_SCHED_BORE\n"
                  "\t\tif (static_branch_likely(&sched_bore_key)) {\n"
                  "\t\t\tif ((static_branch_likely(&sched_burst_protect_slice_cond_key) ||\n"
                  "\t\t\t     static_branch_unlikely(&sched_burst_protect_slice_prefer_key)) &&\n"
                  "\t\t\t    (!entity_is_task(curr) || !task_of(curr)->bore->futex_waiting))\n"
                  "\t\t\t\treturn curr;\n"
                  "\t\t} else\n"
                  "#endif /* CONFIG_SCHED_BORE */\n"
                  "\t\t\treturn curr;\n"
                  "\t}\n")
        first, second, after, again = self.run_fixups(
            FAIR.replace("\tif (curr && protect && protect_slice(curr))\n\t\treturn curr;\n", native))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(after, again, "a second run changed the file")
        self.assertIn("!task_of(curr)->bore ||\n\t\t\t     !task_of(curr)->bore->futex_waiting", after)
        self.assertEqual(after.count("sched_burst_protect_slice_cond_key"), 1)
        self.assertNotIn("curr && protect && protect_slice", after)

    def test_already_correct_call_is_left_alone(self):
        fixed = FAIR.replace(
            "\t\t * fair_server time whether or not the task is running on\n#ifdef CONFIG_SCHED_BORE\n\t\tupdate_curr_bore(p, delta_exec);\n#endif /* CONFIG_SCHED_BORE */\n",
            "\t\t * fair_server time whether or not the task is running on\n").replace(
            "\tif (entity_is_task(curr)) {\n",
            "\tif (entity_is_task(curr)) {\n#ifdef CONFIG_SCHED_BORE\n\t\tupdate_curr_bore(task_of(curr), delta_exec);\n#endif /* CONFIG_SCHED_BORE */\n")
        first, _, after, _ = self.run_fixups(fixed)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(after.count("update_curr_bore("), 1)


class BorePatchFailureTest(unittest.TestCase):
    def test_patch_exit_codes_are_not_silently_accepted(self):
        for returncode, diagnostic in ((1, "without reject diagnostics"),
                                       (2, "serious error 2")):
            with self.subTest(returncode=returncode), tempfile.TemporaryDirectory() as d:
                root = Path(d); tree = root / "common"; tools = root / "tools"
                (tree / "include/linux").mkdir(parents=True)
                (tree / "kernel/sched").mkdir(parents=True)
                tools.mkdir()
                (tree / "Makefile").write_text("VERSION = 6\nPATCHLEVEL = 12\nSUBLEVEL = 92\n")
                (tree / "include/linux/sched.h").write_text("struct task_struct {};\n")
                (tree / "kernel/sched/fair.c").write_text("/* pristine fixture */\n")
                fake_patch = tools / "patch"
                fake_patch.write_text(f"#!/bin/sh\nexit {returncode}\n")
                fake_patch.chmod(0o755)
                env = dict(os.environ, PATH=f"{tools}{os.pathsep}{os.environ['PATH']}")
                result = run(["bash", str(SCRIPTS / "bore_apply.sh"), str(tree), str(PATCH)], env=env)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertEqual((tree / "kernel/sched/fair.c").read_text(), "/* pristine fixture */\n")


@unittest.skipUnless(os.environ.get("BORE_KERNEL_TREE"), "set BORE_KERNEL_TREE to an android16-6.12 common tree to run the full apply")
class BoreFullApply(unittest.TestCase):
    def test_apply_keeps_task_struct_layout(self):
        with tempfile.TemporaryDirectory() as d:
            tree = Path(d) / "common"
            shutil.copytree(os.environ["BORE_KERNEL_TREE"], tree, ignore=shutil.ignore_patterns(".git"))
            result = run(["bash", str(SCRIPTS / "bore_apply.sh"), str(tree), str(PATCH)])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            sched = (tree / "include/linux/sched.h").read_text()
            self.assertIn("ANDROID_KABI_USE(8, struct bore_ctx *bore);", sched)
            self.assertNotIn("struct bore_ctx bore;", sched)
            self.assertEqual(list(tree.rglob("*.rej")), [])
            again = run(["bash", str(SCRIPTS / "bore_apply.sh"), str(tree), str(PATCH)])
            self.assertNotEqual(again.returncode, 0, "a second apply must refuse an already patched tree")


if __name__ == "__main__":
    unittest.main(verbosity=2)
