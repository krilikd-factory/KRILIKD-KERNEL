#!/usr/bin/env python3
"""KRILIKD: timing parity for KernelSU(-Next) selinux_hide's setprocattr hook.

An app process allowed to set its own context (app_zygote) can time two failing writes to
/proc/self/attr/current: A, a context with an unknown type, which the hook parses, and B, the
same length with a leading newline, which skips the parse and fails after prepare_creds(). On a
stock kernel A is the cheaper one; with the hook's live/backup parser A became the dearer one,
and detectors read that sign as "SELinux hide present" (Duck Detector: App Zygote attr/current
timing, positive A-B).

The patch gives B the lookups A's parse makes (user, role and type searched in the backup policy
on the bytes after the newline, every token even after a miss, results discarded, no state
written), so B costs the parse plus prepare_creds() again, as on a stock kernel. The first version
ran the hook's parser, which stops at the first miss: Duck Detector's B ("\n:r:<type>:s0") has an
empty user, so B gained almost nothing and A stayed ~50 ns dearer (field, 03.12). A, every successful write and every error code stay exactly as they were.

Applied only where the reviewed anchors match exactly; otherwise the file is left untouched and
the result says why. Idempotent.
"""
import argparse, json, pathlib, re, sys

MARK = "krilikd_setprocattr_parity"
# The function head, in both upstream shapes (static in older trees; exported where SUSFS's
# kernel hook calls it). The helper goes right before it, outside any #ifdef.
HEAD_RE = re.compile(r"^(?:static )?int __nocfi my_setprocattr\(const char \*name, void \*value, size_t size\)\n\{\n",
                     re.M)
HELPER = '''/* KRILIKD timing parity (see .github/scripts/ksu_selinux_hide_parity.py in KRILIKD-kernel):
 * a newline-prefixed write skips the parse; give it the lookups an unknown type costs (user, role
 * and type searched in the backup policy, as the live parse does), so it stays the dearer path, as
 * on a stock kernel. Every token is looked up even after a miss: a detector's B payload starts with
 * an empty user (Duck Detector "\\n:r:<type>:s0"), and stopping there cost B almost nothing.
 * Read-only: nothing is written and the results are discarded. */
static noinline void krilikd_setprocattr_parity(const char *scontext, size_t len)
{
    struct selinux_policy *policy;
    struct symtab *tabs[3];
    char *s2, *p, *tok;
    void *hit;
    int i;

    if (!len || len > PAGE_SIZE || !backup_sepolicy)
        return;
    s2 = kmemdup_nul(scontext, len, GFP_KERNEL);
    if (!s2)
        return;
    tabs[0] = &backup_sepolicy->policydb.p_users;
    tabs[1] = &backup_sepolicy->policydb.p_roles;
    tabs[2] = &backup_sepolicy->policydb.p_types;
    rcu_read_lock();
    policy = rcu_dereference(selinux_state.policy);
    tok = p = s2;
    for (i = 0; policy && i < 3; i++) {
        while (*p && *p != ':')
            p++;
        if (*p)
            *p++ = 0;
        hit = symtab_search(tabs[i], tok);
        OPTIMIZER_HIDE_VAR(hit);
        tok = p;
    }
    rcu_read_unlock();
    kfree(s2);
}

'''
# The parse block of my_setprocattr; the backup helper is security_context_to_sid_with_policy or
# __security_context_to_sid_with_policy depending on the upstream revision.
BLOCK_RE = re.compile(
    r"(        error = security_context_to_sid_live\(value, size, &sid\);\n"
    r"        if \(error == -EAGAIN\) \{\n"
    r"            // stale type mark, use the dual parse\n"
    r"            error2 = (?:__)?security_context_to_sid_with_policy\(backup_sepolicy, value, size, &tmp_sid, SECSID_NULL,\n"
    r"[ \t]+GFP_KERNEL, &sid, &error\);\n"
    r"            if \(error2 \|\| error\)\n"
    r"                return error2 \?: error;\n"
    r"        \} else if \(error\) \{\n"
    r"            return error;\n"
    r"        \}\n)"
    r"(    \}\n\n    new = prepare_creds\(\);\n)")
ADD = """    } else if (size > 1 && str[0] == '\\n') {
        krilikd_setprocattr_parity(str + 1, size - 1);
    }

    new = prepare_creds();
"""


def patch_text(text: str) -> tuple[str, str]:
    if MARK in text:
        return text, "already_patched"
    heads = HEAD_RE.findall(text)
    if len(heads) != 1:
        return text, "anchor_missing:my_setprocattr"
    blocks = BLOCK_RE.findall(text)
    if len(blocks) != 1:
        return text, "anchor_missing:parse_block"
    if "symtab_search(&pol->p_types" not in text or "backup_sepolicy->policydb" not in text:
        return text, "anchor_missing:backup_parser"
    text = HEAD_RE.sub(lambda m: HELPER + m.group(0), text, count=1)
    text = BLOCK_RE.sub(lambda m: m.group(1) + ADD, text, count=1)
    return text, "patched"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--output", default="")
    a = ap.parse_args()
    results = []
    for f in sorted(pathlib.Path(a.tree).rglob("selinux_hide.c")):
        if ".git" in f.parts:
            continue
        text = f.read_text(encoding="utf-8")
        new, status = patch_text(text)
        if status == "patched":
            f.write_text(new, encoding="utf-8")
        results.append({"file": str(f), "status": status})
        print(f"{status}: {f}")
    if not results:
        print("no selinux_hide.c: nothing to do")
    if a.output:
        pathlib.Path(a.output).write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
