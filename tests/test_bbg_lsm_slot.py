import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github/scripts/bbg_lsm_slot.py"
HEADER = """#include <linux/args.h>
#define CAPABILITIES_ENABLED 1,
#if IS_ENABLED(CONFIG_BPF_LSM)
#define BPF_LSM_ENABLED 1,
#else
#define BPF_LSM_ENABLED
#endif

/*
 *  There is a trailing comma that we need to be accounted for. This is done by
 *  using a skipped argument in __COUNT_LSMS
 */
#define __COUNT_LSMS(skipped_arg, args...) COUNT_ARGS(args...)
#define COUNT_LSMS(args...) __COUNT_LSMS(args)

#define MAX_LSM_COUNT\t\t\t\\
\tCOUNT_LSMS(\t\t\t\\
\t\tCAPABILITIES_ENABLED\t\\
\t\tBPF_LSM_ENABLED)
"""


class BbgLsmSlot(unittest.TestCase):
    def run_on(self, header, security="MAX_LSM_COUNT"):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "security").mkdir()
            (root / "security/security.c").write_text(security)
            path = root / "include/linux/lsm_count.h"
            path.parent.mkdir(parents=True)
            if header is not None:
                path.write_text(header)
            out = subprocess.run([sys.executable, str(SCRIPT), d], capture_output=True, text=True)
            return out, path.read_text() if path.is_file() else None

    def test_counted_once(self):
        out, text = self.run_on(HEADER)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("\t\tBPF_LSM_ENABLED\t\t\\\n\t\tBBG_ENABLED)\n", text)
        self.assertIn("#if IS_ENABLED(CONFIG_BBG)\n#define BBG_ENABLED 1,\n", text)
        again, same = self.run_on(text)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(same, text)

    def test_older_kernel_is_left_alone(self):
        out, text = self.run_on(None, "LSM_COUNT")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIsNone(text)

    def test_unknown_layout_stops_the_build(self):
        for header, security in ((HEADER.replace("BPF_LSM_ENABLED)", "BPF_LSM_ENABLED, 1)"), "MAX_LSM_COUNT"),
                                 (HEADER + "/* CONFIG_BBG */", "MAX_LSM_COUNT"), (None, "MAX_LSM_COUNT")):
            self.assertNotEqual(self.run_on(header, security)[0].returncode, 0)

    def test_action_runs_it(self):
        action = (ROOT / ".github/actions/bbg/action.yml").read_text()
        self.assertIn('.github/scripts/bbg_lsm_slot.py" common', action)


if __name__ == "__main__":
    unittest.main()
