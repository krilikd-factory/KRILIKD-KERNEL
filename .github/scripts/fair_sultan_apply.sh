#!/usr/bin/env bash
# Apply the reviewed Sultan sched/fair + PELT optimizations (6.12, 6.6, 6.1) atomically.
# Usage: fair_sultan_apply.sh <kernel/common> <patch>
set -euo pipefail

COMMON="${1:?kernel/common directory}"
PATCH="$(readlink -f "${2:?patch file}")"
die() { echo "fair-sultan: $*" >&2; exit 1; }

[ -s "$PATCH" ] || die "patch is missing or empty: $PATCH"
cd "$COMMON"
[ -f kernel/sched/fair.c ] || die "$COMMON is not a kernel tree (kernel/sched/fair.c absent)"
[ -f kernel/sched/sched-pelt.h ] || die "kernel/sched/sched-pelt.h absent"
grep -q '^VERSION = 6$' Makefile && grep -qE '^PATCHLEVEL = (12|6|1)$' Makefile \
  || die "fair-sultan is wired for Linux 6.12, 6.6 and 6.1 only"
LINUX="6.$(sed -n 's/^PATCHLEVEL = //p' Makefile)"
# 6.12.38 has its own patch: its fair.c still counts h_nr_running.
[ "$LINUX.$(sed -n 's/^SUBLEVEL = //p' Makefile)" != 6.12.38 ] || LINUX=6.12.38
case "$(basename "$PATCH")" in
  *"linux$LINUX-"*) ;;
  *) die "$(basename "$PATCH") is not the patch for $LINUX" ;;
esac
! grep -q '#define LOAD_AVG_PERIOD 16' kernel/sched/sched-pelt.h || die "tree already carries the 16ms PELT table"
! grep -q '/lib/modules' "$PATCH" || die "desktop host-module targets must not enter an Android in-tree patch"

# git apply is atomic: a failed check or apply leaves no partially patched tree.
git apply --check "$PATCH"
git apply "$PATCH"

grep -q '#define LOAD_AVG_PERIOD 16' kernel/sched/sched-pelt.h || die "16ms PELT half-life missing after apply"
grep -q '#define LOAD_AVG_MAX 24130' kernel/sched/sched-pelt.h || die "16ms PELT LOAD_AVG_MAX missing after apply"
grep -qE 'sysctl_sched_migration_cost[[:space:]]+=[[:space:]]+0UL' kernel/sched/fair.c || die "migration-cost=0 missing after apply"
echo "fair-sultan: applied; sched/fair placement + 16ms PELT half-life in place"
