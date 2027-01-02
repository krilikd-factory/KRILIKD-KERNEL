# Kernel Features - Documentation Index

Per-feature documentation for the GKI2 kernels built from this repository.

---

## Root Implementations

Kernel-based su and root access management for Android.

| Root Flavor | Description | Source |
| ------------- | ------------- | -------- |
| KernelSU | Original implementation by [tiann](https://github.com/tiann) — the foundation from which all other variants are derived. | [tiann/KernelSU](https://github.com/tiann/KernelSU) |
| KernelSU-Next | Created by [rifsxd](https://github.com/rifsxd). SUSFS-integrated builds sourced from pershoot. | [KernelSU-Next/KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next) (upstream) · [pershoot/KernelSU-Next](https://github.com/pershoot/KernelSU-Next) (SUSFS-integrated) |
| BakaSU (formerly ReSukiSU) | Fork of SukiSU Ultra/KernelSU with the goal of enhancing stability and security; also has its own SUSFS-integrated support, in addition to multi-support for other KSU fork managers. | [Baka-SU/BakaSU](https://github.com/Baka-SU/BakaSU) |
| FinaSU | KernelSU fork with built-in SUSFS support (kernel-side supercall dispatch, selinux sid tracking); manager with FolkZygisk. | [LyraVoid/FinaSU](https://github.com/LyraVoid/FinaSU) |
| SukiSU Nova | Fork of KernelSU with built-in SUSFS support; took the place of SukiSU Ultra. Use the Nova manager: Ultra managers do not work with it. | [SukiSU Nova](https://github.com/sukisu-ultra/sukisu-ultra) |
| KowSU | Fork of KernelSU maintained by [KOWX712](https://github.com/KOWX712). | [KowSU](https://github.com/KOWX712/KernelSU) |

---

## Root Hiding

| Feature | Description | Source |
| --------- | ------------- | -------- |
| susfs4ksu | Root-hiding add-on for KernelSU using kernel patches and a userspace module. Recommended module: [sidex15/susfs4ksu-module](https://github.com/sidex15/susfs4ksu-module). The KRILIKD stack's own module is [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS); it disables competing SUSFS modules when it is installed. | [simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu) |
| Ptrace Leak Fix | Fixes ptrace info leak on kernels older than 5.16. Internal to root hiding. | [patch](https://github.com/WildKernels/kernel_patches/blob/main/gki_ptrace.patch) |
| Unicode Fix | Prevents path traversal via non-printable Unicode (experimental). Internal to root hiding. | [patch 6.1-](https://github.com/WildKernels/kernel_patches/blob/main/common/unicode_bypass_fix_6.1-.patch) · [patch 6.1+](https://github.com/WildKernels/kernel_patches/blob/main/common/unicode_bypass_fix_6.1+.patch) |

Play Integrity and keystore attestation are not kernel features: in the KRILIKD stack they belong to [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY).

---

## Meta Module

| Module | Description | Source |
|--------|-------------|--------|
| NoMount | Metamodule providing mount-related functionality alongside root implementations. | [maxsteeel/nomount](https://github.com/maxsteeel/nomount) |
| Mountify | Globally mounted modules via OverlayFS. | [backslashxx/mountify](https://github.com/backslashxx/mountify) |

> [!NOTE]
> Only one is required if mounting modules.

<details>
<summary>Which one should I use?</summary>

- **NoMount** — recommended, bundled as `nomount-metamodule` in CI.
- **Mountify** — alternative OverlayFS approach, not bundled — install latest compatible module manually.

</details>

---

## Security

| Feature | Description | Source |
|---------|-------------|--------|
| Baseband Guard | Lightweight LSM blocking unauthorized writes to critical partitions and device nodes. | [vc-teahouse/Baseband-guard](https://github.com/vc-teahouse/Baseband-guard) |

---

## Networking

| Feature | Description | Source |
| --------- | ------------- | -------- |
| TCP Congestion Control | BBRv1, BBRv3, CUBIC, BIC, Westwood, HTCP | `CONFIG_TCP_CONG_BBR` / `CONFIG_TCP_CONG_CUBIC` etc |
| WireGuard | Built-in VPN support | `CONFIG_WIREGUARD` |
| CAKE | Queue discipline for ASB network policy; selected NET builds require it in the final resolved config | `CONFIG_NET_SCH_CAKE` |
| IP Set / IPv6 NAT | Advanced firewall capabilities; selected NET builds require the full IP set family and xt_set in the final config | `CONFIG_IP_SET` / `CONFIG_NETFILTER_XT_SET` / `CONFIG_IP6_NF_NAT` |
| Conntrack / connmark | Connection marking for packet classification | `CONFIG_NF_CONNTRACK` / `CONFIG_NET_ACT_CONNMARK` |
| CIFS | SMB/CIFS network filesystem | `CONFIG_CIFS` |
| TTL Target | Network packet manipulation | `CONFIG_IP_NF_TARGET_TTL` / `CONFIG_IP6_NF_TARGET_HL` |

---

## App event delivery & power policy

| Feature | Description | Source / ABI |
| --------- | ------------- | -------- |
| Re-Kernel | Optional built-in Generic Netlink binder/signal/network event source for compatible third-party freezers; `android16-6.12`, `android15-6.6`, `android14-6.1`, feature token `RK` | [Sakion-Team/Re-Kernel](https://github.com/Sakion-Team/Re-Kernel) / `CONFIG_REKERNEL` |
| ASB wakeup blocker | Optional empty-by-default root-only exact-name policy, maximum 16 names; no patterns, arbitrary paths or default rules; `android16-6.12`, `android15-6.6`, `android14-6.1`, feature token `AWL` | `/sys/kernel/asb_wakeup/blocklist` / `CONFIG_ASB_WAKEUP_BLOCKER` |
| OPLUS SDP 900 mA | Optional early-boot device-tree edit raising only the USB data-port (SDP) input limit from 500 to 900 mA; status in `/proc/sdp900ma`, boot parameter `oplus_sdp_900ma=0` disables; 6.12, 6.6 and 6.1, feature token `SDP900` | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches) |

Final config presence does not prove freezer compatibility, safe blocking of a particular wakeup source or physical power savings.

---

## KriZygisk exec gate (opt-in)

| Feature | Description | Source / ABI |
| --------- | ------------- | -------- |
| KRILIKD exec gate | Off by default. Lets the KriZygisk monitor (root, ptrace-based Zygisk) hold a task that has just exec'd one of up to 8 exact paths (e.g. `/system/bin/app_process64`) before its first user-space instruction, so it can catch Zygote without tracing `init` for the whole boot. `android14-6.1`, `android15-6.6`, `android16-6.12`; feature token `EXECGATE` | `/dev/krilikd_exec_gate` / `CONFIG_KRILIKD_EXEC_GATE`, built-in `drivers/misc/krilikd_exec_gate.c` |

Fail-safe by construction:

- Nothing is held unless a monitor has the device open (root, `CAP_SYS_ADMIN`, one opener) **and** has armed it; Android boots exactly as without it otherwise.
- A held task waits at most **3000 ms** (killable) and then runs; timeouts are counted and logged.
- Closing the device, including the monitor crashing or being killed, disarms the gate and releases every held task at once.
- More than 5 counted gated execs within 60 s switch the gate off for the rest of the boot (safe mode), so a Zygote crash loop is never slowed down by it. An exec counts when init started it (a Zygote start or restart) or when the monitor did not release it in time; a watched binary that another process runs again and that the monitor releases in time does not count.
- Allocation, `task_work` or event-queue failures mean "do not hold".
- Built in only, no exported symbols and no shared type changes: the KMI and the KMI CRC guard are unaffected. No module parameters, debugfs, procfs or sysfs files.

Enable it with `compatibility_patches` = `both+exec-gate` (or `ptrace+`/`unicode+`/`none+exec-gate`) in **Build Kernels**, or `krilikd_exec_gate: true` in the ASB group build. `All` and scheduled builds never include it. SELinux policy is not changed: the node keeps the default `device` label and the monitor runs in the root manager's domain. Text protocol for the client: [krilikd-exec-gate.md](krilikd-exec-gate.md). Build evidence is not proof of Zygote or KriZygisk behavior on a device.

---

## Debugging, Tracing & BPF

| Feature | Description | Source |
|---------|-------------|--------|
| BTF / eBPF / FUSE-BPF | BPF Type Format, extended BPF, FUSE-BPF interaction | `CONFIG_DEBUG_INFO_BTF` / `CONFIG_BPF_SYSCALL` / `CONFIG_FUSE_BPF` |

---

## Performance

| Feature | Description | Source |
|---------|-------------|--------|
| NTSync | High-performance synchronization primitives compatible with Windows NT kernel API. | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches/tree/main/common/ntsync) |
| BORE | Burst-Oriented Response Enhancer on top of the fair scheduler, on from boot; runtime switch `/proc/sys/kernel/sched_bore`. `android16-6.12`, `android15-6.6` and `android14-6.1`, with any `use_perf=bore…` value (the default). Turn off without flashing: `echo 0 > /proc/sys/kernel/sched_bore`. | [firelzrd/bore-scheduler](https://github.com/firelzrd/bore-scheduler), 6.6 and 6.1 ports by [Bouteillepleine](https://github.com/Bouteillepleine/kernel_patches) |
| ADIOS | Adaptive Deadline I/O Scheduler for block devices; built in but not made the default, selected at runtime. 4.0.0-rc1 (testing) on `android16-6.12`, `android15-6.6` and `android14-6.1`, through `use_perf=bore_adios`. | [firelzrd/adios](https://github.com/firelzrd/adios); 6.6 and 6.1 ports by [Bouteillepleine](https://github.com/Bouteillepleine/kernel_patches) |
| FAIR + PELT | Sultan's reviewed `sched/fair` placement patch with a 16 ms PELT half-life (`LOAD_AVG_PERIOD` 32->16, `LOAD_AVG_MAX` 47742->24130); the fair-class migration cost is pinned to 0 so a waking task reaches an idle CPU sooner, idle load balance iterates CPUs in ascending order, and a lone task is not needlessly pulled to a bigger CPU. Always active, not governor-gated; no exported symbol, struct-layout or KMI change. `6.12.69`, `6.12.38`, `6.6.118` and `6.1.157`, through `use_perf=bore_adios_fair` (feature token `FAIR`, also applied on `feature_set == 'All'` for 6.12). ASB's Smart engine manages the live migration cost at `sched/migration_cost_ns`. | [Sultan Alsawaf](https://github.com/kerneltoast) via [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches/tree/main/common) |
| kernfs · RCU | Sultan's two small patches: writes under 64 bytes to sysfs and cgroup files use a stack buffer instead of an allocation; RCU grace-period workers are not tied to a CPU. Always on in the `6.1`, `6.6` and `6.12` builds, no runtime switch, no KMI change. | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches/tree/main/common) |
| Security fixes | Vulnerability backports and f2fs, FUSE-BPF and ashmem fixes missing from the released sources, applied before every other patch. Always on in the `6.1`, `6.6` and `6.12` builds; the result of each fix is in `security-fixes.json` in BuildInfo. | [Bouteillepleine/kernel_patches](https://github.com/Bouteillepleine/kernel_patches), from Linux stable and ACK |
| Performance Tuning | Kernel configuration and tuning options | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches/tree/main/common) |

---

## Container Runtime

| Feature | Description | Source |
|---------|-------------|--------|
| DroidSpaces-OSS | LXC-inspired container runtime for Android/Linux | [ravindu644/Droidspaces-OSS](https://github.com/ravindu644/Droidspaces-OSS) |

---

> [!TIP]
> **Installation** — see [Installation Guide](installation.md).
