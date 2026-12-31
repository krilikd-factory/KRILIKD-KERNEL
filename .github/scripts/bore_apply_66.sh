#!/usr/bin/env bash
# Apply BORE 7.0.6 to an android15-6.6 common tree.
# Usage: bore_apply_66.sh <kernel/common> <bore.patch>
# The patch is Bouteillepleine's KMI-safe port of firelzrd's BORE: the state lives in reserved KABI
# slots of sched_rt_entity and signal_struct, hidden from genksyms. Two hooks are left to the builder
# by that port and are inserted here by anchor. Anything that does not fit stops the build.
set -euo pipefail

COMMON="${1:?kernel/common directory}"
PATCH="$(readlink -f "${2:?patch file}")"
SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
die() { echo "bore: $*" >&2; exit 1; }

[ -s "$PATCH" ] || die "patch is missing or empty: $PATCH"
cd "$COMMON"
[ -f include/linux/sched.h ] && [ -f kernel/sched/fair.c ] || die "$COMMON is not a kernel tree"
grep -q '^VERSION = 6$' Makefile && grep -q '^PATCHLEVEL = 6$' Makefile || die "this patch is for 6.6 only"
[ ! -e kernel/sched/bore.c ] || die "tree already carries BORE"

# OnePlus trees ship a 0.75 ms base slice; the hunk carries the GKI line. BORE replaces the value.
sed -i 's/750000ULL/700000ULL/g; s/0\.75 msec/0.70 msec/g' kernel/sched/fair.c

# Dry run first: a hunk that does not fit must not leave a half-patched scheduler.
patch -p1 -F2 --forward --dry-run < "$PATCH" >/dev/null || die "patch does not fit this tree"
patch -p1 -F2 --forward --no-backup-if-mismatch < "$PATCH"

python3 -I - kernel/sched/fair.c kernel/sched/core.c <<'PY'
import re
import sys

fair, core = sys.argv[1:]


def insert(path, pattern, block, after, what):
    text = open(path, encoding="utf-8").read()
    hits = list(re.finditer(pattern, text, re.M))
    if len(hits) != 1:
        sys.exit("bore: anchor for %s found %d times (expected 1)" % (what, len(hits)))
    at = hits[0].end() if after else hits[0].start()
    open(path, "w", encoding="utf-8").write(text[:at] + block + text[at:])


insert(fair, r"^\tutil_est_dequeue\(&rq->cfs, p\);\n",
       "#ifdef CONFIG_SCHED_BORE\n"
       "\tif (task_sleep) {\n"
       "\t\tcfs_rq = cfs_rq_of(se);\n"
       "\t\tif (cfs_rq->curr == se)\n"
       "\t\t\tupdate_curr(cfs_rq);\n"
       "\t\trestart_burst(se);\n"
       "\t}\n"
       "#endif /* CONFIG_SCHED_BORE */\n", True, "restart_burst")
insert(core, r"^\twait_bit_init\(\);\n",
       "#ifdef CONFIG_SCHED_BORE\n"
       "\tsched_bore_init();\n"
       "#endif /* CONFIG_SCHED_BORE */\n\n", False, "sched_bore_init")
PY

python3 -I "$SCRIPTS/verify_bore_66.py" "$PWD" || die "hook placement check failed"
echo "bore: 7.0.6 applied, KABI layout preserved"
