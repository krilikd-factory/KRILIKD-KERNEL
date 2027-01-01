#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / ".github/actions/adios/patches/0001-linux6.12-ADIOS-4.0.0-rc1.patch"
PATCH_SHA256 = "061c0c44bbd62e4022b85dddd876c20751f4fb1edbcf830e23c8f1d85a4eedb2"
PORTS = {6: ("adios-4.0.0-rc1-android15-6.6.patch", "5141699d594097598fff5632aa9a3ae57917ae5fc9edf5f903d0989f8a923a52"),
         1: ("adios-4.0.0-rc1-android14-6.1.patch", "08f24b91ef1d9dea6b6d3c5481834f97a80a7f368cba02f8c2226fbdd4a68cd1")}


class AdiosIntegration(unittest.TestCase):
    def test_reviewed_patch_and_android_makefile(self):
        raw = PATCH.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), PATCH_SHA256)
        text = raw.decode()
        self.assertIn('#define ADIOS_VERSION "4.0.0-rc1"', text)
        self.assertNotIn('/lib/modules/$(shell uname -r)', text)
        paths = [line.split()[2][2:] for line in text.splitlines() if line.startswith('diff --git a/')]
        self.assertEqual(paths, ['block/Kconfig.iosched', 'block/Makefile', 'block/adios.c', 'block/elevator.c'])

    def test_ports_for_66_and_61_are_the_reviewed_files(self):
        sources = []
        for name, digest in PORTS.values():
            raw = (PATCH.parent / name).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
            text = raw.decode()
            self.assertIn('#define ADIOS_VERSION "4.0.0-rc1"', text)
            self.assertNotIn('/lib/modules/$(shell uname -r)', text)
            paths = [line.split()[2][2:] for line in text.splitlines() if line.startswith('diff --git a/')]
            self.assertEqual(paths, ['block/Kconfig.iosched', 'block/Makefile', 'block/adios.c', 'block/elevator.c'])
            sources.append([x for x in text.split('+++ b/block/adios.c')[1].split('diff --git')[0].splitlines() if x[:1] == '+'])
        self.assertEqual(sources[0], sources[1], 'one adios.c serves both kernels')

    def test_apply_script_takes_only_the_patch_of_the_kernel(self):
        for patchlevel, patch in ((6, PATCH), (12, PATCH.parent / PORTS[6][0])):
            with self.subTest(patchlevel=patchlevel), tempfile.TemporaryDirectory() as td:
                tree = Path(td)
                (tree / 'block').mkdir()
                for name in ('Kconfig.iosched', 'Makefile', 'elevator.c'):
                    (tree / 'block' / name).write_text('unchanged\n')
                (tree / 'Makefile').write_text(f'VERSION = 6\nPATCHLEVEL = {patchlevel}\n')
                proc = subprocess.run(['bash', str(ROOT / '.github/scripts/adios_apply.sh'), str(tree), str(patch)],
                                      text=True, capture_output=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn('the patch is for another kernel', proc.stderr)

    def test_fail_closed_apply_and_config(self):
        script = (ROOT / '.github/scripts/adios_apply.sh').read_text()
        self.assertIn('git apply --check "$PATCH"', script)
        self.assertIn('git apply "$PATCH"', script)
        self.assertNotIn('|| true', script)
        self.assertNotIn('patch -p', script)
        action = (ROOT / '.github/actions/adios/action.yml').read_text()
        self.assertIn('CONFIG_MQ_IOSCHED_ADIOS=y', action)
        self.assertIn('CONFIG_MQ_IOSCHED_DEFAULT_ADIOS=n', action)
        build = (ROOT / '.github/workflows/build.yml').read_text()
        self.assertIn("contains(inputs.feature_set, 'ADIOS') && (inputs.version == 'android16-6.12' || inputs.version == 'android15-6.6' || inputs.version == 'android14-6.1')", build)
        self.assertLess(build.index('Apply Performance Patches'), build.index('Apply ADIOS I/O scheduler'))
        self.assertLess(build.index('Apply ADIOS I/O scheduler'), build.index('Apply BORE scheduler'))

    def test_dispatch_and_family_scope(self):
        main = (ROOT / '.github/workflows/main.yml').read_text()
        self.assertIn('- bore_adios', main)
        self.assertIn('F_BORE=true;   F_ADIOS=true', main)
        self.assertIn('[ "$F_ADIOS" = "true" ] && FEATURES="${FEATURES}ADIOS+"', main)
        self.assertIn('FEATURES_NO_BORE="${FEATURES_NO_BORE//ADIOS+/}"', main)
        self.assertIn("USE_ADIOS: ${{ contains(needs.resolve-sources.outputs.feature_set, 'ADIOS') }}", main)

    def test_apply_script_rejects_another_kernel_before_touching_tree(self):
        with tempfile.TemporaryDirectory() as td:
            tree = Path(td)
            (tree / 'block').mkdir()
            for name in ('Kconfig.iosched', 'Makefile', 'elevator.c'):
                (tree / 'block' / name).write_text('unchanged\n')
            (tree / 'Makefile').write_text('VERSION = 6\nPATCHLEVEL = 18\n')
            env = dict(os.environ)
            proc = subprocess.run(['bash', str(ROOT / '.github/scripts/adios_apply.sh'), str(tree), str(PATCH)],
                                  text=True, capture_output=True, env=env)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn('wired for Linux 6.12, 6.6 and 6.1 only', proc.stderr)
            self.assertEqual((tree / 'block/Makefile').read_text(), 'unchanged\n')


if __name__ == '__main__':
    unittest.main()
