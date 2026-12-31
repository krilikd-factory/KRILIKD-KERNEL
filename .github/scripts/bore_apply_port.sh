#!/usr/bin/env bash
# Apply BORE 7.0.6 to an android15-6.6 or android14-6.1 common tree.
# Usage: bore_apply_port.sh <kernel/common> <bore.patch>
# The patch is Bouteillepleine's KMI-safe port of firelzrd's BORE: the state lives in reserved KABI
# slots of sched_rt_entity and signal_struct, hidden from genksyms. The hooks that
# port leaves to the builder are inserted here by anchor. Anything that does not fit stops the build.
set -euo pipefail

COMMON="${1:?kernel/common directory}"
PATCH="$(readlink -f "${2:?patch file}")"
SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
die() { echo "bore: $*" >&2; exit 1; }

[ -s "$PATCH" ] || die "patch is missing or empty: $PATCH"
cd "$COMMON"
[ -f include/linux/sched.h ] && [ -f kernel/sched/fair.c ] || die "$COMMON is not a kernel tree"
LEVEL="$(sed -n 's/^PATCHLEVEL = //p' Makefile)"
grep -q '^VERSION = 6$' Makefile && [[ "$LEVEL" =~ ^(1|6)$ ]] || die "the 7.0.6 ports are for 6.6 and 6.1 only"
[[ "$PATCH" == *"-6.$LEVEL.patch" ]] || die "$(basename "$PATCH") is not the patch for 6.$LEVEL"
[ ! -e kernel/sched/bore.c ] || die "tree already carries BORE"

# OnePlus 6.6 trees ship a 0.75 ms base slice; the hunk carries the GKI line. BORE replaces the value.
# Not on 6.1: there the same number is the live minimum granularity.
[ "$LEVEL" != 6 ] || sed -i 's/750000ULL/700000ULL/g; s/0\.75 msec/0.70 msec/g' kernel/sched/fair.c

# Dry run first: a hunk that does not fit must not leave a half-patched scheduler.
patch -p1 -F2 --forward --dry-run < "$PATCH" >/dev/null || die "patch does not fit this tree"
patch -p1 -F2 --forward --no-backup-if-mismatch < "$PATCH"

python3 -I - "$LEVEL" kernel/sched/fair.c kernel/sched/core.c <<'PY'
import re
import sys

level, fair, core = sys.argv[1:]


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
if level == "6":  # the 6.1 patch carries this one itself
    insert(core, r"^\twait_bit_init\(\);\n",
           "#ifdef CONFIG_SCHED_BORE\n"
           "\tsched_bore_init();\n"
           "#endif /* CONFIG_SCHED_BORE */\n\n", False, "sched_bore_init")
PY

python3 -I "$SCRIPTS/verify_bore_6$LEVEL.py" "$PWD" || die "hook placement check failed"
echo "bore: 7.0.6 applied, KABI layout preserved"
