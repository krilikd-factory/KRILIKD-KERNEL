<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/🇬🇧%20English-16a34a?style=flat-square" alt="English"></a>
  <a href="docs/README.ru.md"><img src="https://img.shields.io/badge/🇷🇺%20Русский-1f2937?style=flat-square" alt="Русский"></a>
</p>

<div align="center">

<p align="center">
  <img src="docs/assets/readme-banner.svg" alt="KRILIKD Kernel — one system with KriZygisk and AutoSystemBoost" width="100%" align="top"><br><a href="https://github.com/krilikd-factory/KRILIKD-KERNEL"><img src="docs/assets/readme-link-1.svg" alt="KRILIKD Kernel" width="33.33%" align="top"></a><a href="https://github.com/krilikd-factory/KriZygisk"><img src="docs/assets/readme-link-2.svg" alt="KriZygisk" width="33.33%" align="top"></a><a href="https://github.com/krilikd-factory/AutoSystemBoost"><img src="docs/assets/readme-link-3.svg" alt="AutoSystemBoost" width="33.33%" align="top"></a>
</p>

**Custom GKI kernels for OnePlus devices**<br>
KernelSU · SUSFS · modern schedulers · AutoSystemBoost integration

![GKI 6.1, 6.6, 6.12](https://img.shields.io/badge/GKI-6.1_%C2%B7_6.6_%C2%B7_6.12-16a34a?style=for-the-badge)
![Root: KernelSU Next](https://img.shields.io/badge/Root-KernelSU_Next-0f766e?style=for-the-badge)
![SUSFS built in](https://img.shields.io/badge/SUSFS-Built--in-0ea5e9?style=for-the-badge)
![Scheduler: BORE + ADIOS](https://img.shields.io/badge/Scheduler-BORE_%2B_ADIOS-dc2626?style=for-the-badge)
![VPN Hide built in](https://img.shields.io/badge/VPN_Hide-Built--in-f59e0b?style=for-the-badge)

[![Latest release](https://img.shields.io/github/v/release/krilikd-factory/KRILIKD-KERNEL?style=for-the-badge&logo=github&label=Release&color=16a34a)](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest)
[![Last update](https://img.shields.io/github/last-commit/krilikd-factory/KRILIKD-KERNEL/main?style=for-the-badge&logo=github&label=Updated)](https://github.com/krilikd-factory/KRILIKD-KERNEL/commits/main)
[![GitHub stars](https://img.shields.io/github/stars/krilikd-factory/KRILIKD-KERNEL?style=for-the-badge&logo=github&label=Stars)](https://github.com/krilikd-factory/KRILIKD-KERNEL/stargazers)

[![Download](https://img.shields.io/badge/%E2%AC%87%EF%B8%8F_Download-16a34a?style=for-the-badge&logo=github&logoColor=white)](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest)
[![Docs](https://img.shields.io/badge/%F0%9F%93%9A_Docs-0f766e?style=for-the-badge&logo=github&logoColor=white)](docs/KRILIKD.md)
[![Changelog](https://img.shields.io/badge/%F0%9F%93%9D_Changelog-334155?style=for-the-badge&logo=github&logoColor=white)](CHANGELOG.md)
[![Telegram](https://img.shields.io/badge/Telegram-229ED9?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/KRILIKD/3042)
<a href="https://github.com/krilikd-factory/KriZygisk"><img src="https://img.shields.io/badge/KriZygisk-0b3b30?style=for-the-badge&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2NCA2NCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnIiB4MT0iMCIgeTE9IjAiIHgyPSIxIiB5Mj0iMSI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjMDBGMEI0Ii8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjMDA3QzYzIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjY0IiBoZWlnaHQ9IjY0IiByeD0iMTYiIGZpbGw9IiMwMDAiLz48cmVjdCB4PSI0IiB5PSI0IiB3aWR0aD0iNTYiIGhlaWdodD0iNTYiIHJ4PSIxMyIgZmlsbD0idXJsKCNnKSIvPjxnIGZpbGw9Im5vbmUiIHN0cm9rZT0iIzAwMCIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiPjxwYXRoIGQ9Ik0yMSAxMGMwIDE0IDIyIDExIDIyIDIycy0yMiA4LTIyIDIyIi8+PHBhdGggZD0iTTQzIDEwYzAgMTQtMjIgMTEtMjIgMjJzMjIgOCAyMiAyMiIvPjxwYXRoIGQ9Ik0yNiAxOS41aDEyIi8+PHBhdGggZD0iTTI2IDQ0LjVoMTIiLz48L2c+PC9zdmc+Cg==" alt="KriZygisk — the Zygisk made for ASB"></a>
<a href="https://github.com/krilikd-factory/AutoSystemBoost"><img src="https://img.shields.io/badge/AutoSystemBoost-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEVip52d5%2BEXa1gnnJISlHJo4NdSZGCUqaVg07Uy0bIKExDW3%2BhhhnyMxrfRoPXp2KD9cZcrQz0AVVX%2B12mopdLkiKE%2Fw8CDh28AAAALKiQONCz2%2BPcJKyTk6%2BkKIx3O2dVu18oAVQC4x8IJGRRSysMNMyswuLiouLNMWFSL5NUVQTgnpqgIJB6JlpLT4dzX5%2BQIZkw0WFKu6%2BUqOTN4iYWxwrvHycgzhXBRtK1ndnGx19AzSERWaGNHxLiYp6OS2M8%2B2Tc%2FAAAAQHRSTlP%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F8D%2F%2F%2F%2F%2F%2F8A%2Fv7%2Fu%2F%2F%2B%2F%2F8D%2F%2F%2F%2Fu%2F%2F%2F%2F%2F%2F%2B%2F7v%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FjDxDrwAABBZJREFUeNrtl%2Bl2ozgQhUusXrCTdJKZBgZBQxKWBGPM4gUM7%2F9WXQLbGBvndM%2FyZ07uObFkVPdTSciSAt%2F%2FoeAL8L8E%2FPj%2B41wX3%2F6LDD7%2B%2Bkyvr6%2Bftn98gNqTdqHhR%2Be6AJyzVEpVLWiLm1HDgKYnqnFA6romEKu07Vv7NUCbKeXIVNdXvu8TRNCh7IcBh4FqQHS9AViWJRJQtRuIW5MI2L0RtX7rxToRtE8B3Uyz%2Fo3Q92vmt%2FyV3xG024DOL5FI1yU4%2BFcoQmJ18E3C0BooVphAyJHGzgawIuKLOLwWYGAJ4QBW%2BtSz%2FNbPtH97s0AdIsDAEoxX%2FlSXofPvx28oMRjKAQaWMBBfN475M%2F%2Be%2BfkXRR0gDAC42ie6cdn%2F2%2FsbDP0m4NIfaBLxV7p%2B5X%2FnxfjXAEAsnEO2ADv%2FO4rfgHY9DXDlD4hv%2BZF%2FBPxxAPA8%2F94HaCfAuT%2FQYt8X69oS9%2FvNpu266Z4JiiAIPgOwRpWtn3rTCphaM4rbxMeojnAOwMpDXMpTEkWRofdkGNHOftqBFAdN3BUAP4oydc2jbwc7VsyAh4UesUxmh5bIrlIpUKnaAXDT0mKwe33yAs%2F8wsjiBZ0I%2FGgvbM6aIzeN1XanQwB9SM1%2BwvpOmAn4DARDN3b6QsB0eP4ixt5qtAWkUTvKTjrwugCMIwhgNoWAkF4IypQoA7i48xh9RYIgCwJGLYAXhMVOwDkQYHEZZeghVSE1TKaFuYjwb8Hqhsxhj1xmgIyZcrMdZ%2BN8LLNTJIY1gabhOVCZefstn5tHrTn84NbmeqkAt7Sz5RqUJWcfm6fzaUuyo60DsSl7SpWZ%2BfT53rQbZWvI7RwU2waOW8umu0Ypbt622tPpfG7mbrX1bFuj4MRZ6kycRL6%2Fv88zZnftqem6bma7rp3neYYFK8kuyxo8%2BufyxJlQ2U1wDlRHU6qwnEjP988PD95WCau7u8c7txXx62NtJZIwVUov8Z7mT0kihZWk0nYdOFoZVmFVeaqDuUwKBig8TypLmRBRlkrJkySsiROUQ5OtLMsVYHS3Hzi4FrdpKIfpViqKu8fHPycOagKiKJZN1cEqJJ6EUVWYSrFG6cWujA%2BSogmQw8zdbkuP5VCLM09ita3iymGIHZRekahHd39bbyhUnSRJgSRFHqFm9YwVgJAiSZI24hB8fS6ccqE4Lfx4PBIJYUMfj8drzaFdtwPb%2BunwPYYt12gTGUEcMQBHD%2BNU%2B%2Bc0vTpY2FtxqBMsOX4%2FarQHnltiBvhYvTofKdDrg0FtXi23XHKNWKk69OL4Ow4X6I37FV6PGjO6A027cdOibCXeInym07vv5uC3CGceNoSzVfF7dmb9Wxn0rzgfrXq329s6v%2BS2%2Bpev%2B%2Be3%2B2%2FfhqpXd%2F6v%2F5m%2BAEw%2FAWtlqKSwIQCZAAAAAElFTkSuQmCC" alt="AutoSystemBoost — the module KriZygisk and KRILIKD Kernel are built for"></a>

[Compatibility](#-compatibility) · [Features](#-features) · [Download and install](#-download-and-install) · [Build your own](#-build-your-own) · [Documentation](#-documentation)

</div>

> **KRILIKD** is an independent kernel project for OnePlus, built on the Android Common Kernel (GKI). It brings together root integrations, compatibility patches and device-tuning tools, with the upstream work it uses credited in [Credits](#-credits). The available features depend on the kernel family and build options.

> [!CAUTION]
> An incompatible kernel can leave your device unable to boot. Before installation, check the **stock kernel family**, firmware compatibility and memory page size; back up the affected partitions and prepare a recovery method for your specific device. A successful build does not prove that a kernel will boot or work correctly on your phone.

## 📱 Compatibility

The group workflow currently targets five **4 KB** builds, using KernelSU-Next by default, plus one extra OnePlus 15R kernel without root:

| Device | Kernel family and version | GKI patch level |
|---|---|---|
| **OnePlus 12** | `android14-6.1.157` | `2025-12` |
| **OnePlus Ace 6** | `android15-6.6.118` | `2026-01` |
| **OnePlus 15 / 15R** | `android16-6.12.69` | `2026-03` |
| **OnePlus 15R / Ace 6T** (firmware on 6.12.38) | `android16-6.12.38` | `2025-09` |
| **OnePlus 13R** (OnePlus source, file tag `OnePlus13R`) | `android14-6.1.157` | `2025-12` |
| **OnePlus 15R — No Root** (for Magisk; extra, no manager) | `android16-6.12.69` | `2026-03` |

The OnePlus 12 6.1 build is generic GKI built from AOSP common, not from OnePlus sources, and is not confirmed on any phone yet. It is for the **OnePlus 12 only**: it does **not** boot on the **Ace 5 / 13R** (bootloop at the ColorOS logo, report 07.12.2026), and its installer stops on those models. The **13R** gets its own kernel built from the OnePlusOSS SM8650 13R source (built in CI, not yet confirmed on a phone); on the Ace 5 use KernelSU-Next in LKM mode on the stock kernel for now. The **No Root** kernel carries no KernelSU and no SUSFS: flash it, then install or patch Magisk as usual. Sharing a GKI family alone does not guarantee a successful boot. The two 6.12 builds differ by sublevel: pick the one whose version matches the kernel on your phone (see below). The number after `android` in the kernel name identifies the GKI branch and can differ from your phone's Android version.

Find the running kernel in device settings or with:

```sh
adb shell uname -r
```

On a phone that already runs KRILIKD or another SUSFS kernel, `uname -r` and the version in Settings can be spoofed (SUSFS uname spoofing) and need not match the real kernel; the text can even change between boots. `cat /proc/version` still shows the real version, because SUSFS uname spoofing does not change it.

To check whether KRILIKD is running, use a root shell (a terminal app with `su`, or `adb shell su -c`):

```sh
cat /sys/kernel/krilikd/caps
```

- The file exists → KRILIKD is running. `stack_id=k-…` identifies the build, `tokens=` lists the components built in (format: [krilikd-caps.md](docs/krilikd-caps.md)).
- No such file, but `uname -r` ends in `-KRILIKD` → an older KRILIKD build (before 04.12.2026, without this file).
- Neither → not KRILIKD. A spoofed `uname -r` can still hide an older KRILIKD build.

Check the family, patch level, page size, root implementation and feature set **for the chosen file and its BuildInfo**. Build-verified does not mean boot-verified; test on your device.

## ✨ Features

| Feature | What it brings | Build and device notes |
|---|---|---|
| 👑 **Root** | KernelSU-Next, KernelSU, BakaSU, SukiSU Ultra, KowSU, FinaSU or a no-root build | Select a root implementation and use its matching manager. Compatibility with SUSFS depends on the selected variant. |
| 🛡️ **SUSFS** | Kernel-side privacy integration for compatible KernelSU setups | Requires a compatible userspace setup; availability does not guarantee that every app will accept the device. |
| 🧩 **NoMount** | Metamodule support for the module mounting setup | Provided separately when requested; install a compatible metamodule for your root setup. |
| 🔐 **Baseband Guard** | Protects critical partitions and device nodes from unauthorized writes | Applies when BBG is selected for the build. |
| 🌐 **Networking** | WireGuard, BBR/BBRv3, CUBIC, CAKE, IPSet, IPv4/IPv6 NAT, conntrack, CIFS, TTL/HL targets and requested xtables TPROXY/socket matching | Kconfig dependencies and userspace support vary; inspect the final configuration and verify on the device. |
| 🕵️ **VPN Hide** | Kernel-side VPN Hide integration | Use the matching built-in companion; do not install `vpnhide-kmod` on top. |
| 🔌 **USB Arsenal** | USB gadget features and ISO/DVD/CD-ROM support where applicable | Available modes depend on the kernel, device and firmware. |
| 🎮 **NTSync** | Windows NT-style synchronization primitives for compatible software | Available when selected for a compatible kernel family. |
| 📦 **DroidSpaces** | Container runtime support, including macvlan where configured | Container capabilities depend on the final config and userspace. |
| 🔎 **BPF & Perf** | BTF, eBPF, FUSE-BPF and performance/tracing capabilities | A built feature does not guarantee that a particular program will load or run. |
| 🧠 **BORE** | Burst-Oriented Response Enhancer, a CPU scheduler extension on top of EEVDF | Optional for `android16-6.12`; a runtime switch is exposed where supported. |
| 💾 **ADIOS** | Adaptive Deadline I/O Scheduler for block devices | Optional for `android16-6.12`; available for runtime selection and not forced as the default. |
| 🚀 **Performance tuning** | Reviewed scheduler, memory, wakeup, filesystem and logging patches | Selection and patch decisions are recorded in BuildInfo; no fixed speed gain is promised. |
| 🔋 **ASB wakeup blocker · AWL** | Optional exact-name wakeup-source rules | `android16-6.12`; starts with an empty root-only policy. |
| 🧊 **Re-Kernel** | Built-in app and network event delivery for compatible userspace tools | Optional `android16-6.12` integration; third-party freezer compatibility is not assumed. |
| ⚡ **SDP 900 mA** | Optional USB data-port input-limit adjustment | `android16-6.12`; actual charging behavior depends on the device and firmware. |
| 🔧 **Ptrace · Unicode** | Compatibility fixes selected for matching kernel trees | Availability is family- and source-dependent. |
| 🚪 **KRILIKD exec gate · EXECGATE** | Opt-in post-exec hold for the KriZygisk monitor (`/dev/krilikd_exec_gate`) | Off by default; `6.1`/`6.6`/`6.12`; disarmed until a root monitor arms it, 3000 ms cap, released on close. See [exec gate](docs/krilikd-exec-gate.md). |
| 🧠 **Memory & pressure** | MGLRU, PSI and zram-related capabilities | ASB discovers available interfaces at runtime; exact support depends on the kernel. |

**BORE, ADIOS, Re-Kernel, AWL and SDP 900 mA are available for the supported `android16-6.12` branch; they are not automatically present in every kernel.** AWL starts with an empty rule list. A configuration option alone does not guarantee that its interface is available or functional on a particular firmware.

Use the build's **BuildInfo**, final `.config` and on-device checks to establish what is actually available. Features can be enabled or disabled at build time; see the [feature reference](docs/features.md) and [ASB integration guide](docs/asb-integration.md).

### 🎛️ Working with AutoSystemBoost

[AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) controls available settings from userspace. Before applying supported settings, ASB checks the interface, saves the original value and reads back the result; some controls may be unavailable on unsupported kernels. Blocking wakeup sources by exact name requires a compatible kernel interface and user-defined rules.

`kernel_sched_nr_migrate` uses `/sys/kernel/debug/sched/nr_migrate` via a temporary private debugfs mount when available; existence and writability are determined on the device, not assumed from the build. See [ASB integration](docs/asb-integration.md).

### 🔍 Build evidence & artifacts

| Artifact | What you can inspect |
|---|---|
| 📦 **AnyKernel3** | Flashable kernel ZIP for the selected build |
| 📋 **BuildInfo** | Final `.config`, Source provenance, Patch lifecycle decisions, capabilities and safety checks |
| 📌 **Pins** | Exact component revisions and a device-validation template |
| 🧩 **Companion modules** | Matching VPN Hide and NoMount files when selected |
| 🛠️ **Rejects** | Patch rejects, when produced by the build |

Sources, component revisions and selected features are recorded per run. New upstream patches follow a reviewed lifecycle; a candidate build is not automatically treated as device-tested. See [the build guide](docs/build-from-fork.md) for details.

## 📥 Download and install

1. Download the ZIP for your device and stock GKI branch from the [latest release](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest) (older ones: [all releases](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases)). Release files need no sign-in and come with `SHA256SUMS.txt` and a GitHub build attestation. Other paths: the [kernel topic of the KRILIKD FACTORY group](https://t.me/KRILIKD/3042), where the same files are posted, and the artifacts of a matching [build run](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml); GitHub requires sign-in to download artifacts, and artifacts expire.
2. Check the build details and prepare backups and a recovery method suitable for your firmware and partition layout. Recovery depends on the device and installation method; no single set of partitions is assumed to work for every device.
3. Install the **AnyKernel3 ZIP** using a method appropriate for your phone. If the build requires a separate metamodule or manager, use its matching files and follow their instructions.
4. After rebooting, check that KRILIKD runs (`cat /sys/kernel/krilikd/caps` in a root shell, see [Compatibility](#-compatibility); the version in Settings can be spoofed), root, connectivity, audio, camera and other functions you need. If a problem occurs, save a diagnostic report and, if available, `console-ramoops`, send them privately to [@KRILIKD_AI](https://t.me/KRILIKD_AI) or to the [Bugs topic](https://t.me/KRILIKD/3), then open a [bug report](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) with the log number the bot returns. Do not attach logs to a public issue; see [Support](#-support).

[Installation guide](docs/installation.md) · [Kernel Flasher](docs/kernelflasher.md) · [After installation](docs/post-install.md)

> Built-in VPN Hide uses its matching companion module. Do not install `vpnhide-kmod` on top of it. NoMount is provided as a separate metamodule when selected for the build.

## 🏗️ Build your own

Open **Actions → [Build Kernels](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/main.yml) → Run workflow** and choose a specific family, patch level, root implementation and feature set. Avoid `All` for a first build: it starts many jobs. The **[KRILIKD · ASB group build](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml)** workflow prepares the builds listed above (the No Root kernel can be switched off with `extra_noroot_15r`) and supports root selection and feature exclusions; Telegram publishing is controlled separately and requires configured secrets.

Keep the **AnyKernel3**, **BuildInfo** and **Pins** artifacts for review. They contain source and component details, the final configuration and build checks. A candidate build is not automatically attested on a device. See the [build guide](docs/build-from-fork.md) for the full procedure.

## 📚 Documentation

- [Features and components](docs/features.md) · [ASB integration](docs/asb-integration.md)
- [OnePlus 15 / TOP and change history](docs/KRILIKD.md) · [Implementation status](docs/KRILIKD_IMPLEMENTATION_STATUS.md)
- [Build in your own fork](docs/build-from-fork.md) · [Installation](docs/installation.md) · [Post-install checks](docs/post-install.md)
- [License: GPL-3.0-or-later](LICENSE) · [Notice](NOTICE) · [Third-party notices and licenses](THIRD_PARTY_NOTICES.md)

## 💬 Support

| | Where to go |
|:---|:---|
| ❓ **Question** | Mention [@KRILIKD_AI](https://t.me/KRILIKD_AI) in the [KRILIKD FACTORY group](https://t.me/KRILIKD) or write to it in a private chat. |
| 🐞 **Bug** | Collect the log in the ASB WebUI (**Logs → Send logs**), or attach it in the bot's private chat or the [Bugs topic](https://t.me/KRILIKD/3); the bot answers with a log number. Then describe the bug in the GitHub Issues of the right project ([ASB](https://github.com/krilikd-factory/AutoSystemBoost/issues/new/choose) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/issues/new/choose) · [KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose)) and give that number. Never attach logs to a public issue. |
| 💡 **Idea** | The [Offers topic](https://t.me/KRILIKD/51) of the group. |
| 🔒 **Vulnerability** | Privately, as [SECURITY.md](.github/SECURITY.md) says: **Report a vulnerability** on the Security tab of the affected repository ([ASB](https://github.com/krilikd-factory/AutoSystemBoost/security) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/security) · [KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/security)). Never in public. |

What a log contains, who can read it and how to delete it sooner: [log privacy](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md). The bot answers members of the group.

## ⭐ Support the project

KRILIKD Kernel is built and tested in my free time. If it is useful to you, you can support its development:

<p align="center">
  <a href="https://paypal.me/lugaru46"><img src="https://img.shields.io/badge/PayPal-Support-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="PayPal"></a>
  <a href="https://revolut.me/dmytroa6f7"><img src="https://img.shields.io/badge/Revolut-Support-191C1F?style=for-the-badge&logo=revolut&logoColor=white" alt="Revolut"></a>
</p>

<details>
<summary><b>🪙 Crypto</b> — BTC · ETH · USDT · USDC · SOL · GRAM</summary>

| Asset | Network | Address |
|:--|:--|:--|
| <img src="https://img.shields.io/badge/BTC-F7931A?style=flat-square&logo=bitcoin&logoColor=white" alt="BTC"> | Bitcoin | `3FFogzCGvtJJN4dpxE9QVh1LXJmfFW76ij` |
| <img src="https://img.shields.io/badge/ETH-627EEA?style=flat-square&logo=ethereum&logoColor=white" alt="ETH"> | Ethereum | `0x7ecB66B9F29919D05f602Ba849AB7fAacbe8787e` |
| <img src="https://img.shields.io/badge/USDT-26A17B?style=flat-square&logo=tether&logoColor=white" alt="USDT"> | TRON · TRC-20 | `TWfAxWvU5MRjm87Qsy8uXep7Z3AFAiATuo` |
| <img src="https://img.shields.io/badge/USDC-2775CA?style=flat-square&logo=circle&logoColor=white" alt="USDC"> | Solana | `Epvu3PZR3AVqKYpJeHzQm1WUnn22uM2bEkgmqePMX6tN` |
| <img src="https://img.shields.io/badge/SOL-9945FF?style=flat-square&logo=solana&logoColor=white" alt="SOL"> | Solana | `Epvu3PZR3AVqKYpJeHzQm1WUnn22uM2bEkgmqePMX6tN` |
| <img src="https://img.shields.io/badge/GRAM-0098EA?style=flat-square&logo=ton&logoColor=white" alt="GRAM"> | TON | `UQBj9WmZLqZA7kVU3prBM9gxrbr8d569RrrFD7qLe6FblONc` |

<sub>Send only the listed asset on the listed network — a transfer on another network will not arrive.</sub>
</details>

## 🙏 Credits

This project builds on the work of [Android Common Kernel / GKI](https://android.googlesource.com/kernel/common/), [Wild Kernels](https://github.com/WildKernels/GKI_KernelSU_SUSFS), [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches) and the developer community. Thanks to the authors of [KernelSU](https://github.com/tiann/KernelSU), [KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next), [SUSFS](https://gitlab.com/simonpunk/susfs4ksu), [NoMount](https://github.com/maxsteeel/nomount), [Baseband Guard](https://github.com/vc-teahouse/Baseband-guard), [DroidSpaces](https://github.com/ravindu644/Droidspaces-OSS), [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel), [VPN Hide](https://github.com/okhsunrog/vpnhide), [USB Arsenal](https://github.com/ravindu644/USB-Arsenal), [BORE](https://github.com/firelzrd/bore-scheduler), [ADIOS](https://github.com/firelzrd/adios) and [AnyKernel3](https://github.com/osm0sis/AnyKernel3). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for full attribution and license details.
