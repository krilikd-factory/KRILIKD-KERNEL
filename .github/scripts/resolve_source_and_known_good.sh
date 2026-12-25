#!/usr/bin/env bash
# Sourced by main.yml (resolve-sources / "Resolve latest component commits").
# Lives in its own file because GitHub caps a run: block that contains
# expressions at 21000 characters. Expects in the environment: COMMIT_MODE,
# GITHUB_OUTPUT and IN_KERNEL_SOURCE, IN_OS_PATCH_LEVEL, IN_KVER,
# IN_ONEPLUS_BRANCH, IN_ROOT (the dispatch inputs). Leaves for the caller:
# KERNEL_SOURCE, EFFECTIVE_OPL, OEM_REPO, OEM_BRANCH, OEM_TIP, OEM_COMMIT, OEM_MANIFEST_REPO,
# OEM_MANIFEST_COMMIT, OEM_MANIFEST_FILE, OEM_COMMON_PATH, OEM_VENDOR_PINS (merged into
# extra_pins as OEM_MANIFEST_PINS), KG_KEY
# and the KG_* known-good pins.

# ---- Kernel source selection (requested auto | aosp | oneplus) ----
# Explicit oneplus is fail-closed. Auto uses OnePlus only after the remote branch,
# Makefile identity, stock minima, patch-level matrix and Kleaf files all check out;
# otherwise it selects AOSP and exports a stable, non-secret fallback reason.
# ---- Held-back components ----
# A guard that swaps a newer upstream commit for an older one keeps a build
# green, so the swap alone went unnoticed: KernelSU-Next sat on an old commit
# for days while its guard misread a new dev-susfs. Every such swap is listed
# here (component, wanted, used, reason) and published as the held_back output;
# the held-back-issue job turns it into a GitHub issue that notifies the owner.
HELD_BACK_FILE="${RUNNER_TEMP:-/tmp}/krilikd_held_back.tsv"
true > "$HELD_BACK_FILE"
held_back() { # component wanted used reason
  printf '%s\t%s\t%s\t%s\n' "$1" "${2:-?}" "${3:-?}" "${4:-unknown}" >> "$HELD_BACK_FILE"
  { echo "held_back<<HELD_BACK_EOF"; cat "$HELD_BACK_FILE"; echo "HELD_BACK_EOF"; } >> "$GITHUB_OUTPUT"
}
# NoMount - kernel driver and metamodule, one SHA - comes from upstream's dev branch in a latest
# build, as in the releases since krilikd-2026.12.24.1: the automatic builds took master and handed
# out a kernel with an older NoMount than the released one. latest-nomount-stable is the same build
# with master. Not an input of its own: workflow_dispatch takes 25 inputs at most, all 25 in use.
# update_check.py watches the same branch.
NOMOUNT_REF=master
case "${COMMIT_MODE:-}" in
  latest) NOMOUNT_REF=dev ;;
  latest-nomount-stable) COMMIT_MODE=latest ;;
esac
echo "commit_mode=${COMMIT_MODE:-}" >> "$GITHUB_OUTPUT"

oem_retry() { local i; for i in 1 2 3 4 5; do "$@" && return 0; sleep $((i*3)); done; return 1; }
# ASB group builds name their run through oneplus_branch ("ASB-group-<run>-..."; main.yml
# run-name), which is how asb_group_build.py finds the run it dispatched. A OnePlus-source leg
# (OnePlus 13R) also has to name its phone there, so it sends "ASB-group-...@<phone selector>":
# the marker stays the run name and only the part after "@" is the phone/branch selector.
IN_GROUP_REQUEST=""
if [[ "${IN_ONEPLUS_BRANCH:-}" == ASB-group-* ]]; then
  IN_GROUP_REQUEST="${IN_ONEPLUS_BRANCH%%@*}"
  if [[ "$IN_ONEPLUS_BRANCH" == *@* ]]; then
    IN_ONEPLUS_BRANCH="${IN_ONEPLUS_BRANCH#*@}"
  fi
fi
REQUESTED_KERNEL_SOURCE="${IN_KERNEL_SOURCE:-aosp}"
case "$REQUESTED_KERNEL_SOURCE" in auto|aosp|oneplus) ;; *) echo "::error::invalid kernel_source '$REQUESTED_KERNEL_SOURCE'"; exit 1 ;; esac
KERNEL_SOURCE="$REQUESTED_KERNEL_SOURCE"
KERNEL_SOURCE_FALLBACK_REASON="none"
EFFECTIVE_OPL="${IN_OS_PATCH_LEVEL:-}"
OEM_REPO=""; OEM_BRANCH=""; OEM_TIP=""; OEM_SUBLEVEL=""; OEM_FAILURE_REASON=""; OEM_TMP=""
OEM_MANIFEST_REPO=""; OEM_MANIFEST_COMMIT=""; OEM_MANIFEST_FILE=""; OEM_COMMON_PATH=""; OEM_VENDOR_PINS=""

oem_reject() {
  OEM_FAILURE_REASON="$1"
  echo "::notice::OnePlus source preflight rejected: $OEM_FAILURE_REASON"
  [ -z "$OEM_TMP" ] || rm -rf "$OEM_TMP"
  OEM_TMP=""
  return 1
}

# GKI family of the dispatch (6.12.x-android16 -> android16-6.12) and the families with a
# OnePlusOSS source in .github/oneplus-devices.json. The phone rides in oneplus_branch
# (the form is at GitHub's 25-input limit): "", <device>, <device>:<branch> or <branch>;
# see .github/scripts/oneplus_device.py.
OEM_FAMILY=""
if [[ "${IN_KVER:-}" =~ ^([0-9]+\.[0-9]+)\.x-(android[0-9]+)$ ]]; then
  OEM_FAMILY="${BASH_REMATCH[2]}-${BASH_REMATCH[1]}"
fi
OEM_DEVICE=""; OEM_DEVICE_EXPLICIT=0; OEM_MODEL=""; OEM_SOC=""; OEM_BRANCH_PATTERN=""
OEM_PY="$(dirname "${BASH_SOURCE[0]}")/oneplus_device.py"
OEM_CATALOG=.github/oneplus-devices.json
[ -f "$OEM_CATALOG" ] || OEM_CATALOG="$(dirname "${BASH_SOURCE[0]}")/../oneplus-devices.json"
oem_device() { python3 -I "$OEM_PY" "$@" --catalog "$OEM_CATALOG" --device-json .github/device.json; }
# auto probes OnePlus only for OnePlus 15's family, or when the dispatch named a phone
# (a plain branch or an ASB-group marker is not a phone name).
oem_names_device() {
  local sel="${IN_ONEPLUS_BRANCH:-}" key
  [ -n "$sel" ] || return 1
  key="${sel%%:*}"
  jq -e --arg k "$key" --arg f "$OEM_FAMILY" '.devices[$k].family == $f' "$OEM_CATALOG" >/dev/null 2>&1
}

# OnePlus composes the build tree with a repo manifest (families[].manifest in the catalog):
# SM8650 kernel/common links out of the tree into vendor/oplus/kernel/* of the project the
# manifest checks out at the top. Pin the manifest and every OnePlusOSS project of the phone's
# manifest file (the one that checks out this common branch); the build fetches the linked
# paths at these commits (.github/scripts/oneplus_vendor_tree.py materialize). Families
# without a manifest entry (OnePlus 15) are unchanged.
OEM_VT_PY="$(dirname "${BASH_SOURCE[0]}")/oneplus_vendor_tree.py"
resolve_oneplus_manifest() {
  local repo branch dir sel rc=0 name path url rev sha pins='[]'
  repo="$(jq -r --arg f "$OEM_FAMILY" '.families[$f].manifest.repo // empty' "$OEM_CATALOG")"
  branch="$(jq -r --arg f "$OEM_FAMILY" '.families[$f].manifest.branch // empty' "$OEM_CATALOG")"
  [ -n "$repo" ] || return 0
  [[ "$repo" == https://github.com/OnePlusOSS/* ]] && [ -n "$branch" ] || { oem_reject oneplus_manifest_invalid; return 1; }
  dir="$OEM_TMP/manifest"
  git init -q "$dir" || { oem_reject oneplus_temporary_repository_failed; return 1; }
  oem_retry git -C "$dir" fetch -q --depth=1 "$repo" "refs/heads/$branch" || { oem_reject oneplus_manifest_fetch_failed; return 1; }
  git -C "$dir" checkout -q --detach FETCH_HEAD || { oem_reject oneplus_manifest_fetch_failed; return 1; }
  OEM_MANIFEST_COMMIT="$(git -C "$dir" rev-parse HEAD)"
  sel="$(python3 -I "$OEM_VT_PY" select --manifest-dir "$dir" --common-repo "$OEM_REPO" --common-branch "$OEM_BRANCH" 2>/dev/null)" || rc=$?
  if [ "$rc" -ne 0 ]; then
    oem_reject "$(printf '%s\n' "$sel" | sed -n 's/^reason=//p' | head -n1)"; return 1
  fi
  OEM_MANIFEST_FILE="$(jq -r '.file' <<<"$sel")"
  OEM_COMMON_PATH="$(jq -r '.common_path' <<<"$sel")"
  # \x1f, not a tab: read collapses empty whitespace-separated fields (the top project's path is "").
  while IFS=$'\x1f' read -r name path url rev; do
    [ -n "$name" ] || continue
    if [[ "$rev" =~ ^[0-9a-f]{40}$ ]]; then
      sha="$rev"
    else
      sha="$(oem_retry git ls-remote "$url" "refs/heads/$rev" | awk 'NR==1{print $1}')" || sha=""
    fi
    [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { oem_reject oneplus_manifest_project_unavailable; return 1; }
    pins="$(jq -c --arg n "$name" --arg p "$path" --arg u "$url" --arg r "$rev" --arg c "$sha" \
            '. + [{name: $n, path: $p, repo: $u, revision: $r, commit: $c}]' <<<"$pins")"
  done < <(jq -r '.projects[] | [.name, .path, .repo, .revision] | join("\u001f")' <<<"$sel")
  [ "$pins" != '[]' ] || { oem_reject oneplus_manifest_project_unavailable; return 1; }
  OEM_MANIFEST_REPO="$repo"
  OEM_VENDOR_PINS="$pins"
  echo "[+] OnePlus manifest $repo @ $branch (${OEM_MANIFEST_COMMIT:0:12}) $OEM_MANIFEST_FILE: common at $OEM_COMMON_PATH"
  jq -r '.[] | "    \(.name) (\(if .path == "" then "./" else .path end)) \(.revision) @ \(.commit[0:12])"' <<<"$pins"
  return 0
}

resolve_oneplus_source() {
  local sel out rc=0
  sel="$(oem_device select --family "${OEM_FAMILY:-none}" --selector "${IN_ONEPLUS_BRANCH:-}" 2>/dev/null)" || rc=$?
  if [ "$rc" -ne 0 ]; then
    out="$(printf '%s\n' "$sel" | sed -n 's/^reason=//p' | head -n1)"
    case "$out" in family_without_oneplus_source|'') out=family_not_oneplus15_stock ;; esac
    oem_reject "$out"; return 1
  fi
  OEM_DEVICE=""; OEM_DEVICE_EXPLICIT=0; OEM_REPO=""; OEM_EXPLICIT_BRANCH=""; OEM_KERNEL=""; STOCK_SUB=""; STOCK_OPL=""
  eval "$sel"
  OEM_BRANCH="$OEM_EXPLICIT_BRANCH"
  if [ -z "$OEM_BRANCH" ]; then
    OEM_BRANCH="$(oem_retry git ls-remote --heads "$OEM_REPO" 2>/dev/null | sed 's#.*refs/heads/##' \
                  | oem_device pick --family "$OEM_FAMILY" --device "$OEM_DEVICE" 2>/dev/null)" || OEM_BRANCH=""
  fi
  local explicit_flag=""
  [ "$OEM_DEVICE_EXPLICIT" = 1 ] && explicit_flag=--explicit-device
  OEM_BRANCH_PATTERN="$(oem_device check-branch --family "$OEM_FAMILY" --device "$OEM_DEVICE" \
                        --branch "$OEM_BRANCH" $explicit_flag 2>/dev/null)" || { oem_reject oneplus_branch_unavailable; return 1; }
  OEM_TMP="$(mktemp -d)"
  git -C "$OEM_TMP" init -q || { oem_reject oneplus_temporary_repository_failed; return 1; }
  oem_retry git -C "$OEM_TMP" fetch -q --depth=1 --filter=blob:none "$OEM_REPO" "refs/heads/$OEM_BRANCH" || {
    oem_reject oneplus_fetch_failed; return 1; }
  OEM_TIP="$(git -C "$OEM_TMP" rev-parse FETCH_HEAD 2>/dev/null)" || { oem_reject oneplus_tip_unavailable; return 1; }
  [[ "$OEM_TIP" =~ ^[0-9a-f]{40}$ ]] || { oem_reject oneplus_tip_invalid; return 1; }
  OEM_VERSION="$(git -C "$OEM_TMP" show FETCH_HEAD:Makefile 2>/dev/null | sed -n 's/^VERSION = //p' | head -n1)"
  OEM_PATCHLEVEL="$(git -C "$OEM_TMP" show FETCH_HEAD:Makefile 2>/dev/null | sed -n 's/^PATCHLEVEL = //p' | head -n1)"
  OEM_SUBLEVEL="$(git -C "$OEM_TMP" show FETCH_HEAD:Makefile 2>/dev/null | sed -n 's/^SUBLEVEL = //p' | head -n1)"
  [ "$OEM_VERSION.$OEM_PATCHLEVEL" = "$OEM_KERNEL" ] || { oem_reject oneplus_makefile_family_mismatch; return 1; }
  case "$OEM_SUBLEVEL" in ''|*[!0-9]*) oem_reject oneplus_sublevel_missing; return 1 ;; esac
  [ "$OEM_SUBLEVEL" -ge "$STOCK_SUB" ] || { oem_reject oneplus_source_older_than_stock; return 1; }
  # The fetch above is a blobless partial clone, so `cat-file -e <blob>` would pull each file from
  # the promisor remote and can fail on a network hiccup alone (group run 50370803666: the OnePlus 12
  # leg was rejected as oneplus_kleaf_files_incomplete while all three files were in the branch).
  # ls-tree reads the tree objects the fetch already brought, so presence is answered offline.
  for _kleaf in BUILD.bazel build.config.gki.aarch64 arch/arm64/configs/gki_defconfig; do
    [ -n "$(git -C "$OEM_TMP" ls-tree -r --name-only FETCH_HEAD -- "$_kleaf" 2>/dev/null)" ] \
      || { oem_reject oneplus_kleaf_files_incomplete; return 1; }
  done
  OEM_MSG="$(git -C "$OEM_TMP" log -1 --format=%B FETCH_HEAD)"
  OEM_FAMILY_RE="${OEM_FAMILY//./\\.}"
  OEM_OPL="$(printf '%s' "$OEM_MSG" | grep -oE "${OEM_FAMILY_RE}-[0-9]{4}-[0-9]{2}" | head -n1 | sed "s/^${OEM_FAMILY_RE}-//")" || OEM_OPL=""
  if [ -z "$OEM_OPL" ]; then
    OEM_OPL="$(jq -r --arg s "$OEM_SUBLEVEL" '[.include[] | select(.sublevel == $s) | .date] | first // empty' ".github/config/${OEM_FAMILY}.json")"
  fi
  if [ -n "$OEM_OPL" ] && [[ "$OEM_OPL" < "$STOCK_OPL" ]]; then
    oem_reject oneplus_patch_level_older_than_stock; return 1
  fi
  if [ -z "$OEM_OPL" ] || ! jq -e --arg d "$OEM_OPL" 'any(.include[]; .date == $d)' ".github/config/${OEM_FAMILY}.json" >/dev/null; then
    oem_reject oneplus_kleaf_base_missing; return 1
  fi
  resolve_oneplus_manifest || return 1
  rm -rf "$OEM_TMP"; OEM_TMP=""
  EFFECTIVE_OPL="$OEM_OPL"
  echo "[+] OnePlus source for ${OEM_MODEL:-$OEM_DEVICE} ($OEM_DEVICE): $OEM_REPO @ $OEM_BRANCH (${OEM_TIP:0:12}), kernel ${OEM_KERNEL}.${OEM_SUBLEVEL}, base ${OEM_OPL}"
  return 0
}

if [ "$REQUESTED_KERNEL_SOURCE" = auto ] && [ "${IN_KVER:-}" != "6.12.x-android16" ] && ! oem_names_device; then
  KERNEL_SOURCE="aosp"
  KERNEL_SOURCE_FALLBACK_REASON="family_not_oneplus15_stock"
elif [ "$REQUESTED_KERNEL_SOURCE" != aosp ]; then
  if resolve_oneplus_source; then
    KERNEL_SOURCE="oneplus"
  else
    if [ "$REQUESTED_KERNEL_SOURCE" = auto ] && [ "${IN_KVER:-}" != "6.12.x-android16" ] && oem_names_device; then
      # A phone named for a family without a default phone (the SM8650 6.1 phones) runs an
      # OEM-built kernel: the AOSP GKI bootloops there (13R, 07.12.2026). No AOSP fallback.
      echo "::error::kernel_source=auto refused for ${IN_ONEPLUS_BRANCH}: ${OEM_FAILURE_REASON:-oneplus_preflight_failed}; the AOSP GKI is not a fallback for this phone." >&2
      exit 1
    elif [ "$REQUESTED_KERNEL_SOURCE" = auto ]; then
      KERNEL_SOURCE="aosp"
      KERNEL_SOURCE_FALLBACK_REASON="${OEM_FAILURE_REASON:-oneplus_preflight_failed}"
      EFFECTIVE_OPL="${IN_OS_PATCH_LEVEL:-}"
      OEM_REPO=""; OEM_BRANCH=""; OEM_TIP=""; OEM_SUBLEVEL=""; OEM_DEVICE=""; OEM_BRANCH_PATTERN=""
      OEM_MANIFEST_REPO=""; OEM_MANIFEST_COMMIT=""; OEM_MANIFEST_FILE=""; OEM_COMMON_PATH=""; OEM_VENDOR_PINS=""
      echo "::warning::kernel_source=auto fallback to AOSP: $KERNEL_SOURCE_FALLBACK_REASON"
      # Waiting for OnePlus (no branch yet, or older than the phone's kernel) is
      # the normal state, not a hold. Anything else means OnePlus published a
      # usable-looking tree that this workflow failed to take.
      case "$KERNEL_SOURCE_FALLBACK_REASON" in
        oneplus_branch_unavailable|oneplus_source_older_than_stock|oneplus_patch_level_older_than_stock|family_not_oneplus15_stock) ;;
        *) held_back "Kernel source (OnePlus)" "oneplus" "aosp" "$KERNEL_SOURCE_FALLBACK_REASON" ;;
      esac
    else
      echo "::error::kernel_source=oneplus refused: ${OEM_FAILURE_REASON:-oneplus_preflight_failed}. Use auto for a recorded AOSP fallback." >&2
      exit 1
    fi
  fi
fi
# Target phone for the build legs (extra_pins device/soc): .github/device.json (OnePlus 15)
# unless a OnePlus source build named another phone in .github/oneplus-devices.json.
TARGET_MODEL="$(jq -r '.model // empty' .github/device.json 2>/dev/null || true)"
TARGET_SOC="$(jq -r '.soc // empty' .github/device.json 2>/dev/null || true)"
if [ "$KERNEL_SOURCE" = oneplus ]; then
  [ -z "${OEM_MODEL:-}" ] || TARGET_MODEL="$OEM_MODEL"
  [ -z "${OEM_SOC:-}" ] || TARGET_SOC="$OEM_SOC"
  echo "oneplus_device=${OEM_DEVICE}" >> "$GITHUB_OUTPUT"
else
  OEM_DEVICE=""; OEM_DEVICE_EXPLICIT=0; OEM_SUBLEVEL=""
  OEM_MANIFEST_REPO=""; OEM_MANIFEST_COMMIT=""; OEM_MANIFEST_FILE=""; OEM_COMMON_PATH=""; OEM_VENDOR_PINS=""
fi
echo "effective_os_patch_level=${EFFECTIVE_OPL}" >> "$GITHUB_OUTPUT"
echo "kernel_source_requested=${REQUESTED_KERNEL_SOURCE}" >> "$GITHUB_OUTPUT"
echo "kernel_source_actual=${KERNEL_SOURCE}" >> "$GITHUB_OUTPUT"
echo "kernel_source_fallback_reason=${KERNEL_SOURCE_FALLBACK_REASON}" >> "$GITHUB_OUTPUT"

# known-good: reuse the exact component commits of a build that was
# flashed and booted (recorded by "Mark build as known-good" into
# .github/known-good.json). The set is per kernel family +
# patch level + root, so it only applies to a dispatch that names one
# family, one patch level and one root flavor. Anything missing falls
# back to the latest tip of that component, loudly.
KG_ROOT=""; KG_SUSFS=""; KG_COMMON=""; KG_NOMOUNT=""; KG_BBG=""
KG_DS=""; KG_KP=""; KG_AK3=""; KG_KEY=""; KG_VPN=""; KG_USB=""; KG_RK=""
KG_OEM_VENDOR_PINS=""; KG_OEM_MANIFEST_COMMIT=""; KG_OEM_MANIFEST_FILE=""
if [ "$COMMIT_MODE" = "known-good" ]; then
  KVER_IN="${IN_KVER:-}"
  OPL_IN="$EFFECTIVE_OPL"
  ROOT_IN="${IN_ROOT:-}"
  KG_FILE=".github/known-good.json"
  if [[ "$KVER_IN" =~ ^([0-9]+\.[0-9]+)\.x-(android[0-9]+)$ ]] && \
     [ -n "$OPL_IN" ] && [ "${OPL_IN,,}" != "all" ] && \
     [ -n "$ROOT_IN" ] && [[ "$ROOT_IN" != All* ]]; then
    KG_KEY="${BASH_REMATCH[2]}-${BASH_REMATCH[1]}-${OPL_IN}/${ROOT_IN}"
    [ "$KERNEL_SOURCE" = "oneplus" ] && KG_KEY="${KG_KEY}+oneplus"
  fi
  if [ -n "$KG_KEY" ] && [ -f "$KG_FILE" ] && jq -e --arg k "$KG_KEY" '.[$k].root_commit // empty' "$KG_FILE" >/dev/null 2>&1; then
    kg() { jq -r --arg k "$KG_KEY" --arg f "$1" '.[$k][$f] // empty' "$KG_FILE"; }
    KG_ROOT="$(kg root_commit)";        KG_SUSFS="$(kg susfs_commit)"
    KG_COMMON="$(kg kernel_source_commit)"; KG_NOMOUNT="$(kg nomount_commit)"
    KG_BBG="$(kg bbg_commit)";          KG_DS="$(kg droidspaces_commit)"
    KG_KP="$(kg kernel_patches_commit)"; KG_AK3="$(kg anykernel3_commit)"
    KG_VPN="$(kg vpnhide_commit)";       KG_USB="$(kg usb_arsenal_commit)"
    KG_RK="$(kg rekernel_commit)"
    # OnePlus files kernel/common links to (manifest projects), pinned with the tree.
    KG_OEM_VENDOR_PINS="$(jq -c --arg k "$KG_KEY" '.[$k].oem_vendor_pins // empty | select(type == "array" and length > 0)' "$KG_FILE")"
    KG_OEM_MANIFEST_COMMIT="$(kg oem_manifest_commit)"; KG_OEM_MANIFEST_FILE="$(kg oem_manifest_file)"
    if [ "$KERNEL_SOURCE" = oneplus ] && [ -n "$KG_COMMON" ]; then
      if [ -n "$KG_OEM_VENDOR_PINS" ]; then
        OEM_VENDOR_PINS="$KG_OEM_VENDOR_PINS"
        OEM_MANIFEST_COMMIT="${KG_OEM_MANIFEST_COMMIT:-$OEM_MANIFEST_COMMIT}"
        OEM_MANIFEST_FILE="${KG_OEM_MANIFEST_FILE:-$OEM_MANIFEST_FILE}"
        echo "[+] OnePlus manifest projects pinned to known-good: $(jq -r '[.[] | "\(.name)@\(.commit[0:12])"] | join(", ")' <<<"$OEM_VENDOR_PINS")"
      elif [ -n "$OEM_VENDOR_PINS" ]; then
        echo "::warning::known-good set '$KG_KEY' has no OnePlus manifest project pins; the current tips go with its kernel/common"
      fi
    fi
    echo "[+] known-good set '$KG_KEY' (recorded from $(kg from_run)):"
    jq --arg k "$KG_KEY" '.[$k]' "$KG_FILE"
    KG_EVIDENCE="$(jq -r --arg k "$KG_KEY" '.[$k].device_validation.status // empty' "$KG_FILE")"
    if [ "$KG_EVIDENCE" = "boot_attested_only" ]; then
      echo "::warning::This known-good set has URL-only manual boot attestation; the full device checklist was not attested."
    fi
    KG_POLICY="$(kg patch_policy_sha256)"
    if [ -n "$KG_POLICY" ]; then
      CURRENT_POLICY="$(sha256sum .github/patch-policy.json | cut -d' ' -f1)"
      [ "$KG_POLICY" = "$CURRENT_POLICY" ] || {
        echo "::error::patch-policy.json changed after this known-good set was validated. Review/enable patches and validate a new stable build; do not silently reuse the old verdict." >&2
        exit 1
      }
    fi
  else
    echo "::warning::commit_mode=known-good but no known-good set for '${KG_KEY:-this selection}' - building LATEST tips. After this build boots, paste its run URL into 'Mark build as known-good'."
  fi
fi
echo "known_good_key=${KG_ROOT:+$KG_KEY}" >> "$GITHUB_OUTPUT"
# The OnePlus tree commit: the known-good one, else the resolved branch tip.
OEM_COMMIT=""
if [ "$KERNEL_SOURCE" = "oneplus" ]; then
  OEM_COMMIT="${KG_COMMON:-$OEM_TIP}"
  if [ -n "$KG_COMMON" ]; then echo "[+] OnePlus source pinned to known-good ${KG_COMMON:0:12}"; fi
fi
# OnePlus manifest pins as one object; main.yml merges it into extra_pins (its run: block is
# at GitHub's size limit). Empty strings for AOSP and OnePlus 15.
OEM_MANIFEST_PINS="$(jq -cn --arg oem_manifest_repo "$OEM_MANIFEST_REPO" --arg oem_manifest_commit "$OEM_MANIFEST_COMMIT" \
  --arg oem_manifest_file "$OEM_MANIFEST_FILE" --arg oem_common_path "$OEM_COMMON_PATH" \
  --arg oem_vendor_pins "$OEM_VENDOR_PINS" '$ARGS.named')"
echo "pin_susfs_commit=${KG_SUSFS}" >> "$GITHUB_OUTPUT"
if [ "$KERNEL_SOURCE" = "oneplus" ]; then
  echo "pin_kernel_common=" >> "$GITHUB_OUTPUT"   # OnePlus commit travels in extra_pins
else
  echo "pin_kernel_common=${KG_COMMON}" >> "$GITHUB_OUTPUT"
fi
# Stable latest builds retain the BBG revision from the matching boot-attested
# build: the remaining components still resolve as latest. Never guess across a
# different family, patch level, root or OEM source, and fail closed when absent.
if [ -z "$KG_BBG" ] && [ "$COMMIT_MODE" = latest ] && [ "${IN_PATCH_CHANNEL:-stable}" = stable ] && \
   [[ "${IN_KVER:-}" =~ ^([0-9]+\.[0-9]+)\.x-(android[0-9]+)$ ]] && \
   [ -n "$EFFECTIVE_OPL" ] && [ -n "${IN_ROOT:-}" ] && [[ "$IN_ROOT" != All* ]]; then
  BBG_KEY="${BASH_REMATCH[2]}-${BASH_REMATCH[1]}-${EFFECTIVE_OPL}/${IN_ROOT}"
  [ "$KERNEL_SOURCE" = oneplus ] && BBG_KEY="${BBG_KEY}+oneplus"
  BBG_STATUS="$(jq -r --arg k "$BBG_KEY" '.[$k].device_validation.status // empty' .github/known-good.json)"
  if [ "$BBG_STATUS" = boot_attested_only ] || [ "$BBG_STATUS" = validated ]; then
    BBG_REVIEWED="$(jq -r --arg k "$BBG_KEY" '.[$k].bbg_commit // empty' .github/known-good.json)"
    if [[ "$BBG_REVIEWED" =~ ^[0-9a-f]{40}$ ]]; then
      KG_BBG="$BBG_REVIEWED"
      echo "::notice::Stable BBG retains the matching boot-attested commit $KG_BBG; other components remain latest."
    fi
  fi
fi
# A family without a boot-attested set of its own uses the owner's reviewed BBG pin
# (.github/bbg-reviewed-pins.json: a revision taken from a boot-attested set of
# another family, compile-checked on this one). No pin there still fails closed.
if [ -z "$KG_BBG" ] && [ "$COMMIT_MODE" = latest ] && [ "${IN_PATCH_CHANNEL:-stable}" = stable ] && \
   [[ "${IN_KVER:-}" =~ ^([0-9]+\.[0-9]+)\.x-(android[0-9]+)$ ]] && [ -f .github/bbg-reviewed-pins.json ]; then
  BBG_FAMILY="${BASH_REMATCH[2]}-${BASH_REMATCH[1]}"
  BBG_PINNED="$(jq -r --arg k "$BBG_FAMILY" '.[$k].bbg_commit // empty' .github/bbg-reviewed-pins.json)"
  if [[ "$BBG_PINNED" =~ ^[0-9a-f]{40}$ ]]; then
    KG_BBG="$BBG_PINNED"
    echo "::notice::Stable BBG uses the reviewed pin for $BBG_FAMILY ($KG_BBG, from $(jq -r --arg k "$BBG_FAMILY" '.[$k].from' .github/bbg-reviewed-pins.json)); compile-checked on this family, not boot-attested."
  fi
fi
# The update-check candidate (dispatched by github-actions[bot]: release_type=CI, latest,
# stable) takes a BBG revision reviewed for a boot check (.github/bbg-candidate-pins.json) over
# the attested one. Without it the candidate built for a BBG update kept the old BBG, so the
# update could never be boot-checked and promoted. The owner's own builds, releases,
# known-good and verified builds never read this file. ASB group builds are dispatched by
# the bot too (release_type=CI) but always carry oneplus_branch=ASB-group-<run>: the
# 04.12.2026 group build took the candidate BBG through this gap, so they are excluded here.
if [ "${IN_BUILD_ACTOR:-}" = "github-actions[bot]" ] && [ "${IN_RELEASE_TYPE:-}" = CI ] && [ "$COMMIT_MODE" = latest ] && [ "${IN_PATCH_CHANNEL:-stable}" = stable ] && \
   [ -z "${IN_GROUP_REQUEST:-}" ] && [[ "${IN_ONEPLUS_BRANCH:-}" != ASB-group-* ]] && \
   [[ "${IN_KVER:-}" =~ ^([0-9]+\.[0-9]+)\.x-(android[0-9]+)$ ]] && [ -f .github/bbg-candidate-pins.json ]; then
  BBG_CFAM="${BASH_REMATCH[2]}-${BASH_REMATCH[1]}"
  BBG_CAND="$(jq -r --arg k "$BBG_CFAM" '.[$k].bbg_commit // empty' .github/bbg-candidate-pins.json)"
  if [[ "$BBG_CAND" =~ ^[0-9a-f]{40}$ ]] && [ "$BBG_CAND" != "$KG_BBG" ]; then
    echo "::notice::BBG candidate for $BBG_CFAM: $BBG_CAND (reviewed $(jq -r --arg k "$BBG_CFAM" '.[$k].reviewed' .github/bbg-candidate-pins.json)) instead of ${KG_BBG:-none}; needs a boot check before promotion."
    KG_BBG="$BBG_CAND"
  fi
fi
echo "pin_bbg_commit=${KG_BBG}" >> "$GITHUB_OUTPUT"
