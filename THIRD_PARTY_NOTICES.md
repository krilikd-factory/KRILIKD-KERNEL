# Third-Party Notices — KRILIKD

KRILIKD's build workflows and scripts were originally derived from [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS) (GPL-3.0-or-later) and have since been modified; the original copyright and license notices are kept in [NOTICE](NOTICE); the full GPL-3.0 text is in [LICENSE](LICENSE).

> [!NOTE]
> This file lists third-party code fetched during CI and included in the build's output zip(s). None of it is vendored in this repo — each dependency is pulled fresh at build time and retains its own original license.

| Component | Upstream | License |
|-----------|----------|---------|
| Kernel Source | [kernel/common](https://android.googlesource.com/kernel/common) | GPL-2.0 |
| KernelSU | [tiann/KernelSU](https://github.com/tiann/KernelSU) | GPL-3.0 |
| KernelSU-Next | [KernelSU-Next/KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next) | GPL-3.0 |
| ReSukiSU | [ReSukiSU/ReSukiSU](https://github.com/ReSukiSU/ReSukiSU) | GPL-3.0 |
| SukiSU-Ultra | [SukiSU-Ultra/SukiSU-Ultra](https://github.com/SukiSU-Ultra/SukiSU-Ultra) | GPL-3.0 |
| KowSU | [KOWX712/KernelSU](https://github.com/KOWX712/KernelSU) | GPL-3.0 |
| KSU-Next SUSFS | [pershoot/KernelSU-Next](https://github.com/pershoot/KernelSU-Next) | GPL-3.0 |
| susfs4ksu | [simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu) | GPL-3.0+ |
| NoMount | [maxsteeel/nomount](https://github.com/maxsteeel/nomount) | GPL-3.0 |
| kernel_patches | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches) | GPL-2.0 |
| Baseband Guard | [vc-teahouse/Baseband-guard](https://github.com/vc-teahouse/Baseband-guard) | GPL-2.0 |
| AnyKernel3 | [WildKernels/AnyKernel3](https://github.com/WildKernels/AnyKernel3) | BSD |
| magiskboot | [topjohnwu/Magisk](https://github.com/topjohnwu/Magisk) via AnyKernel3 | GPL-3.0 |
| DroidSpaces | [ravindu644/Droidspaces-OSS](https://github.com/ravindu644/Droidspaces-OSS) | GPL-3.0 |
| Re-Kernel | [Sakion-Team/Re-Kernel](https://github.com/Sakion-Team/Re-Kernel) | GPL-2.0 |
| BORE | [firelzrd/bore-scheduler](https://github.com/firelzrd/bore-scheduler) 7.1.0r2 (testing) for 6.12, its `/proc/bore` removed at build time; the 7.0.6 ports for 6.6 and 6.1 from [Bouteillepleine/kernel_patches](https://github.com/Bouteillepleine/kernel_patches) at `c866d17`, with their placement checks, vendored unmodified | GPL-2.0 |
| ADIOS | [firelzrd/adios](https://github.com/firelzrd/adios) 4.0.0-rc1 (testing) for 6.12, without its desktop Makefile targets; the 4.0.0-rc1 ports for 6.6 and 6.1 from [Bouteillepleine/kernel_patches](https://github.com/Bouteillepleine/kernel_patches) at `c866d17`, the 6.6 one with its `block/elevator.c` context regenerated for 6.6.118 | GPL-2.0 |
| Security and data-loss fixes | backports collected by [Bouteillepleine/kernel_patches](https://github.com/Bouteillepleine/kernel_patches) (`common/cve`, `common/fixes`) at `9063c86`, from Linux stable and the Android Common Kernel, vendored unmodified; each patch names its author | GPL-2.0 |
| oplus_sdp_900ma | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches) `oneplus/0001-misc-oplus-sdp-900ma.patch` at `a9ccf6e`, vendored unmodified | GPL-2.0-only |

<details>
<summary> About magiskboot binaries</summary>

`magiskboot` / `magiskpolicy` are prebuilt binaries bundled inside `AnyKernel3/tools/`. Source at [topjohnwu/Magisk](https://github.com/topjohnwu/Magisk) (GPL-3.0). They are not separate clones — shipped only via AnyKernel3.

</details>

> [!IMPORTANT]
> If we have used your code and not credited you correctly, or have listed the wrong license, please let us know — open an issue or reach out and we'll fix it promptly. No omission is intentional; we want to credit everyone properly.
