# Security and data-loss fixes

Source: `Bouteillepleine/kernel_patches`, commit `4c49e032429bee25a91a909444069cd1eb9ffdce`,
`common/cve/<kernel>` and `common/fixes/<kernel>`, vendored unmodified and pinned in
`patches/SHA256SUMS`. The patches are backports of commits from Linux stable and the Android
Common Kernel; each keeps its author and, where there is one, the upstream commit in its header.
The `ashmem` checks are the collection's own.

`fixes/0101`-`0105` come from the Android Common Kernel (`android16-6.12`, December 2026) instead,
with the context adapted to each tree: two shorten entering and leaving suspend (the list of frozen
tasks and the workqueues that cannot be frozen are no longer walked in full), the third stops a
throttled memcg from being reported as memory pressure of the whole phone, `0104` lets a large
allocation fall back to vmalloc instead of stalling the caller, and `0105` (6.12 only) fixes a page
leak in binder. The time saved was
measured by Google on a Pixel 9, not here.

Left out: `*-android-folder-names.patch`. The `Unicode` feature already covers invisible
characters in folder names.

| Set | What it covers |
|---|---|
| `cve` | network stack, AF_UNIX, epoll, aio, futex, signals, binder, pipes, exFAT, HID |
| `fixes` | f2fs data loss on fsync during a checkpoint, FUSE-BPF use-after-free and stale entries, an ashmem range check, shorter suspend and resume, memcg pressure accounting |

## How it is applied

`security_fixes_apply.py` runs before SUSFS and every feature patch, because the fixes were made
against the plain sources. No fuzz. For each fix:

- it applies: applied;
- it reverses cleanly, or the `markers` file names text that proves the fix: already present;
- the `markers` file says the affected code is not in this tree: not applicable;
- none of these: the build stops on the sublevels we release (6.12.69, 6.12.38, 6.6.118, 6.1.157).
  On another sublevel it is a warning, because the set was not checked against that source.

The result of every fix is in `security-fixes.json` in the BuildInfo artifact.

| Source | Applied | Already present |
|---|---|---|
| AOSP 6.12.69 (2026-03) | 31: 23 CVE, 8 other | 27 |
| AOSP 6.12.38 (2025-09) | 37: 27 CVE, 10 other | 21 |
| AOSP 6.6.118 (2026-01) | 30: 22 CVE, 8 other | 25 |
| AOSP 6.1.157 (2025-12) | 26: 18 CVE, 8 other | 28 |
| OnePlus sm8650 6.1.157 (13R branch) | 40: 29 CVE, 11 other | 14 |
