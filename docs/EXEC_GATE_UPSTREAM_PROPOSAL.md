# Draft: an exec gate interface in KernelSU Next and SukiSU (K7)

**Status: draft for the owner, not posted anywhere.** Written 07.12.2026. Language: English,
as the projects' issue trackers use it. Russian notes for the owner are at the end.

---

## Title

Proposal: an optional, fail-safe "hold after exec" interface for a root Zygisk monitor

## Summary

Zygisk providers that run outside Magisk (NeoZygisk, NyaZygisk, ReZygisk, KriZygisk, …) catch
Zygote by tracing `init` with ptrace for the whole boot, because there is no other way to stop
`app_process` before its first instruction. KernelSU Next and SukiSU already run code in every
user's kernel. We propose a small, opt-in kernel interface that tells one root monitor that a
watched binary has just been exec'd and holds that task until the monitor lets it go, with a
hard time limit and an automatic safe mode. With it, `init` is never traced.

The interface already exists and ships: as a built-in driver in the KRILIKD kernel and as a
loadable module for stock GKI (`krilikd_exec_gate`, GPL-2.0-only). We would like the same
protocol in the root implementations, so that no separate module is needed.

## What it does

- `sched_process_exec` probe: if the exec'd path is on the monitor's watch list (exact paths,
  at most 8), queue `task_work_add(TWA_RESUME)`; the task waits in that task_work, killable, at
  most 3000 ms, before it returns to user space.
- The monitor reads `exec <pid> <index>`, does `PTRACE_SEIZE` + `PTRACE_INTERRUPT`, writes
  `release <pid>`; the task then reports the ptrace stop before executing any user code.
- Fail-safe: nothing is held unless a monitor holds the handle open and has armed it; closing
  the handle (including monitor death) releases everything; more than 5 "counted" holds in 60 s
  (Zygote restarts by init, or holds the monitor let time out) switch it off until reboot; any
  allocation or queue failure means "do not hold".
- Versioned: `version <n>` (protocol 1 today); a monitor falls back to ptrace on any answer it
  does not know.

Full protocol: `docs/krilikd-exec-gate.md` in the KRILIKD build project. Source: one file,
about 650 lines.

## Proposed shape in KernelSU Next / SukiSU

Instead of a misc device, the root implementation's existing control path:

1. A new command on the existing ksu fd / ioctl interface, e.g.
   `KSU_IOCTL_EXEC_GATE_OPEN`, available only to the manager-approved root daemon, that returns
   an anonymous fd speaking the text protocol above (read/write/poll). Closing it = release all.
2. A feature flag (`ksud feature set exec_gate 0|1`), off by default, so users and module
   authors opt in.
3. No new exports, no changes to shared kernel types; the code reuses the tracepoint the
   implementation can already reach (built-in: `register_trace_sched_process_exec`; LKM mode:
   `for_each_kernel_tracepoint` + `tracepoint_probe_register`).
4. For LKM mode on 5.15–6.6, where `task_work_add` is not exported: the implementation already
   resolves non-exported symbols; the same resolver applies.

## Why in the root implementation

- It is the only kernel code every user of these managers already runs; a separate module
  needs a per-KMI build and a user who copies it.
- One interface for all providers instead of each provider shipping its own kernel module
  (YukiZygisk) or tracing init.
- Smaller attack surface than a public misc device: the handle is reachable only through the
  root implementation's own authenticated path.

## Risks and how they are bounded

- Boot hang: bounded by the 3 s hold, the safe mode and release-on-close.
- A monitor bug can delay Zygote start by at most 3 s per exec, 5 times per minute.
- Behaviour without a monitor: one flag check per exec.

## What we offer

- The code under GPL-2.0-only, the host tests of its counting rule and its protocol, and a
  monitor implementation (KriZygisk) that already speaks it with a ptrace fallback.
- Review of an integration PR, and device testing on our side (OnePlus 15, android16-6.12).

## Questions for the maintainers

1. Is a feature like this in scope, or should it stay a separate module?
2. Preferred transport: ioctl on the existing fd, or a new anonymous-fd command?
3. Policy: which processes may open it (manager-allowlisted root only, or any root)?

---

## Заметки для владельца (по-русски)

- Это только черновик. Я его никуда не отправлял; публиковать или нет — решаете вы.
- До отправки стоит иметь хотя бы одну проверку модуля на стоковом GKI (см.
  `docs/EXEC_GATE_LKM.md`, раздел 7): с ней предложение убедительнее.
- KernelSU Next и SukiSU — разные проекты; текст подходит обоим, вопрос 2 у них решается по-разному
  (у SukiSU свой набор ioctl).
- Лицензия: шлюз — GPL-2.0-only, как и KernelSU; передать код можно без перелицензирования.
