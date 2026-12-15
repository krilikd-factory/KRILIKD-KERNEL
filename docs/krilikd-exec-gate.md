# KRILIKD exec gate (`CONFIG_KRILIKD_EXEC_GATE`)

Opt-in kernel helper for the KriZygisk monitor, a root user-space daemon that
injects into Zygote with ptrace. The gate lets the monitor catch Zygote right
after `execve()` without ptrace-tracing `init` for the whole boot. It is
built in only when a build selects it (table below; scheduled builds never do)
and, when built in, does nothing until a monitor connects and arms it.

Stock GKI kernels without the built-in gate: the same source as a loadable module,
`krilikd_exec_gate.ko`, see `docs/EXEC_GATE_LKM.md` (opt-in, not tested on a device yet).

Reviewed families: `android14-6.1`, `android15-6.6`, `android16-6.12`
(source checked against 6.1.157, 6.6.118 and 6.12.69). Other families skip the
step with a warning.

## How a build gets it

| Entry point | Setting | Default |
|---|---|---|
| `main.yml` (Build Kernels) | `compatibility_patches` = `both+exec-gate`, `ptrace+exec-gate`, `unicode+exec-gate` or `none+exec-gate` | `both+exec-gate` (gate built in) |
| `asb-kernel-topic.yml` (ASB group build) | `krilikd_exec_gate: true` | `false` |
| Update Check / known-good | feature token `EXECGATE` in the recorded `feature_set` | absent |

`main.yml` has no free `workflow_dispatch` slot (GitHub allows 25), so the
gate rides on the compatibility choice as a `+exec-gate` suffix. The selection
becomes the feature token `EXECGATE`; the legacy `feature_set == "All"` never
implies it, and scheduled builds never include it.

With the token, `build.yml` runs `.github/actions/krilikd-exec-gate`:

1. `.github/scripts/krilikd_exec_gate_apply.py` preflights the tree (family and
   Makefile version, the `sched_process_exec` tracepoint prototype,
   `task_work_add`/`TWA_RESUME`, `misc_register`, the `drivers/misc` end-of-file
   anchors), then copies `.github/kernel-src/krilikd_exec_gate/krilikd_exec_gate.c`
   to `drivers/misc/`, appends `config KRILIKD_EXEC_GATE` (bool, default n,
   depends on `TRACEPOINTS`) before the final `endmenu` of
   `drivers/misc/Kconfig` and `obj-$(CONFIG_KRILIKD_EXEC_GATE) += krilikd_exec_gate.o`
   to `drivers/misc/Makefile`. A second run on the same tree is a no-op; a
   partial or different integration is refused before anything is written.
2. `CONFIG_KRILIKD_EXEC_GATE=y` is requested through `set-kernel-config`, and
   the capability report requires `app.krilikd_exec_gate` in the **final**
   resolved `.config`, so a dependency that silently drops it fails the build.
3. `krilikd-exec-gate-provenance.json` (source SHA-256, kernel version, status)
   is uploaded with BuildInfo; the build summary and release notes list the
   feature.

The driver is built in only. It exports no symbols and changes no shared type,
so the KMI symbol list and the KMI CRC guard (`kmi_crc_guard.py`) are
unaffected; it adds no module parameters, debugfs, procfs or sysfs files.

## Fail-safe guarantees

- **Nothing without a monitor.** The exec probe returns after one flag check
  unless a monitor holds the device open *and* has armed the gate.
- **Bounded hold.** A gated task waits at most **3000 ms** (killable). If the
  monitor does not release it in time, it continues and the timeout is counted
  and logged (`pr_warn_ratelimited`).
- **Every gated exec is logged.** One `pr_info_ratelimited` line per gated
  exec names the task, its parent and whether it counts towards safe mode:
  `krilikd_exec_gate: gated pid 812 (main), parent 1 (init), path 0, counted`.
- **Release on close.** Closing the device - including the monitor crashing or
  being killed - disarms the gate, forgets the watch list, drops queued events
  and lets every held task continue immediately.
- **Safe mode.** If a 6th *counted* exec arrives within a sliding **60 s**
  window (that is, more than 5), the gate releases every held task and switches
  itself off for the rest of the boot (one `pr_warn`, one `safemode` event).
  `arm` then fails with `EPERM`. This stops a Zygote crash loop from being
  slowed down by the gate. What counts:
  - a gated exec whose parent is init (PID 1): that is how Zygote is started
    and restarted, so 6 Zygote (re)starts within a minute still trip safe mode;
  - any other gated exec only if the monitor lets it run into the 3000 ms
    timeout (the monitor stopped answering).

  A watched binary that some other process runs again (a shell tool, another
  Zygisk helper) and that the monitor releases in time is gated as before but
  does not count. Until 2026-12-07 every gated exec counted, which put the gate
  into safe mode on every boot of a device where such execs happen while the
  monitor keeps the gate armed.
- **Fail open on errors.** If the per-exec record cannot be allocated
  (`GFP_ATOMIC`), `task_work_add()` fails, or the event queue (16 entries) is
  full, the task is not gated and just runs.
- **No boot dependency.** Android boots exactly as without the gate when no
  monitor connects; there is no default watch list.

## Device and access

- Node: `/dev/krilikd_exec_gate`, misc device, mode `0600` (root only).
- `open()` requires `CAP_SYS_ADMIN` (`EPERM` otherwise); only one opener at a
  time (`EBUSY` for a second one). Open it with `O_CLOEXEC` and do not pass the
  descriptor to children: the release on close happens on the *last* close of
  the open file. A child the monitor has forked but that has not yet exec'd
  still shares it, so an immediate reopen can briefly get `EBUSY`; retry.
- SELinux: no policy change is shipped. The node gets the default `device`
  label from the stock `file_contexts`; the KriZygisk monitor runs as root in
  the root manager's (KernelSU-Next) `su` domain, which may open it. A monitor
  in a confined domain would need its own rule.

## Protocol

Plain text. One command per `write()`; a trailing `\n` is optional. Every
successful `write()` returns the full byte count. One line per `read()`.

### Commands (write)

| Command | Effect | Errors |
|---|---|---|
| `watch <absolute path>` | Add an exact-match path (compared with the path passed to `execve()`, i.e. `bprm->filename`). Duplicates are accepted and not added twice. | `EINVAL` not starting with `/`, shorter than 2 bytes or containing control characters; `ENAMETOOLONG` 128 bytes or more (max 127); `ENOSPC` 8 paths already |
| `clear` | Remove every watched path. Held tasks stay held until released or timed out. | - |
| `arm` | Start gating execs of watched paths. | `EPERM` in safe mode |
| `disarm` | Stop gating new execs. Held tasks stay held until released or timed out. | - |
| `release <pid>` | Let the held task `<pid>` (global PID) continue. | `EINVAL` not a positive integer; `ESRCH` no task with that PID is held (already released, timed out or killed) |
| `status` | The next `read()` returns a status line before any event. | - |
| `version <n>` | The monitor states the protocol version it speaks (this gate: `1`). Nothing changes. | `EINVAL` not a number; `EPROTONOSUPPORT` this gate does not speak `<n>` |

A gate built before `version` existed answers it with `EINVAL`; it speaks
protocol 1 (everything above except `version`). A monitor that gets
`EPROTONOSUPPORT` should not use the gate and fall back to its old way.

The KriZygisk monitor writes `version 1` first and uses the gate only when
that write succeeds or fails with `EINVAL`; on any other answer it closes the
device, traces init as on a kernel without the gate and writes
`monitor_gate_fallback=protocol` into its status (`open` when the device exists
but cannot be opened, `refused` when `watch`/`arm` fail). A monitor from before
the handshake never sends `version`; nothing else changed, so it keeps working.
Both directions run on the host in `tests/test_krilikd_exec_gate.py`
(`ProtocolHostTest`): this gate's `kxg_write`/`kxg_command`/`kxg_cmd_version`
and the first shipped protocol-1 code (53e076f4, kept verbatim in
`tests/fixtures/`), each driven with the old and the new client's commands.

Anything else, an embedded NUL or a write of 256 bytes or more returns
`EINVAL`.

### Lines (read)

| Line | Meaning |
|---|---|
| `exec <pid> <index>` | Task `<pid>` exec'd watched path number `<index>` (0-based position in the watch list at that moment) and is now held. |
| `safemode` | Safe mode has tripped (emitted once). Held tasks have been released. |
| `status armed=<0\|1> safemode=<0\|1> gated=<n> timeouts=<n> watched=<n>` | Reply to `status`. `gated` and `timeouts` count since boot. |

Order: a requested `status` line first, then `safemode`, then `exec` events in
order. `read()` blocks until a line is available, or fails with `EAGAIN` under
`O_NONBLOCK`. Use a buffer of at least 128 bytes: a smaller one gets `EINVAL`
and the line stays queued. `poll()`/`epoll` report `EPOLLIN` when a line is
queued; the device is always writable.

### Timing of a held task

The task is held in a `task_work` that runs after the new program image is in
place and before the first user-space instruction (`TWA_RESUME`), so
`/proc/<pid>/exe` and `/proc/<pid>/maps` already show the new binary.
The wait is killable but not interruptible: `PTRACE_SEIZE` and
`PTRACE_INTERRUPT` on the held task succeed, and after `release <pid>` the task
reports the ptrace stop (`PTRACE_EVENT_STOP`) before executing any user code.

### Typical monitor session

```text
open("/dev/krilikd_exec_gate", O_RDWR | O_CLOEXEC)
write "watch /system/bin/app_process64\n"
write "watch /system/bin/app_process32\n"
write "arm\n"
loop:
  read  -> "exec 812 0\n"
  ptrace(PTRACE_SEIZE, 812, ...); ptrace(PTRACE_INTERRUPT, 812, ...)
  write "release 812\n"            # within 3000 ms
  waitpid(812) -> PTRACE_EVENT_STOP, inject, detach
```

When the monitor exits, the kernel releases everything it still held.

## Evidence scope

The build records source/config evidence only. When the feature was added the
C source was compiled for arm64 with clang (`W=1`, `CONFIG_WERROR`,
`CONFIG_CFI_CLANG`) against upstream 6.1.157, 6.6.118 and 6.12.69, and an
x86_64 6.12.69 kernel with KASAN, lockdep and `DEBUG_ATOMIC_SLEEP` was booted
in QEMU to exercise the protocol (hold, release, 3000 ms timeout, ptrace
stop, close and monitor-death release, safe mode) and a race stress of
release vs. timeout, `SIGKILL`, close/reopen and safe mode with tasks held.
That is not Android: Zygote start-up, KriZygisk injection and SELinux on a
given ROM must be validated on the device.
