<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/KernelSU_Next-v3.4.2_·_33758-16a34a?style=for-the-badge" alt="KernelSU-Next 33758">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### 🆕 What changed since [krilikd-2026.12.02](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.02)

- 🔢 KernelSU-Next version code **33756 → 33758**

| | Component | Was | Now | Changes | Kernels |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root manager in the kernel | `51ec491` | [`a0915d2`](https://github.com/pershoot/KernelSU-Next/compare/51ec4910fcfae2dadfa9a383954f5e6d4d3de1cb...a0915d206d41e3bb6ea1dd1fb2ccd7191e7edb48) | 16 commits | 6.12 · 6.6 · 6.1 |
| 🛡 | **SUSFS** · root hiding | `936738f` | [`6fad341`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/936738f95f99304812a1a6056ee89a30edefb247...6fad341f99050199f34c523ab0605e0a6395f0e6) | 3 commits | 6.12 |
| 🛡 | **SUSFS** · root hiding | `27dd26e` | [`4f03042`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/27dd26e169d1ccec7b4d48bb2d157aaa90bb18a5...4f030429ac86e832948578010e163ff07914a321) | 3 commits | 6.6 |
| 🛡 | **SUSFS** · root hiding | `795ea7a` | [`662d50f`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/795ea7abd1049927665d36935b546a13a9d04a4f...662d50f09ab71ff570279ee8869460b703b74ed3) | 4 commits | 6.1 |
| 🧱 | **Baseband Guard** · partition write guard | `028ff7f` | [`48d9fde`](https://github.com/vc-teahouse/Baseband-guard/compare/028ff7fd509e2104596da7cc1ef8e6ce2a0c9082...48d9fdea643bcb41d204541400e9d8656b97a54f) | 1 commit | 6.12 |
| 📦 | **DroidSpaces** · containers | `77e6332` | [`624c9c5`](https://github.com/ravindu644/Droidspaces-OSS/compare/77e63323c937ae69e260aa8432d6f664997312c1...624c9c55c59a7187f84ec8bb6d01865d46506024) | 19 commits | 6.12 · 6.6 · 6.1 |
| 🔌 | **USB Arsenal** · USB gadget modes | `7558e91` | [`dc6773c`](https://github.com/ravindu644/USB-Arsenal/compare/7558e91203111151aae2585125811eb8e673a545...dc6773c76ef17a72febf317b2ea0016c764e9100) | 2 commits | 6.12 · 6.6 · 6.1 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 16 commits</summary>

- `a0915d2` kernel: susfs: Implement coexistence with LKM variant
- `daf7990` kernel: setup: Update owner/repo
- `43b5148` kernel: setup: Add support for AOSP
- `444632e` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `d248cb9` kernel: kbuild: Use strip for CONFIG conditional checks
- `13385ea` kernel: apk_sign: Allow for more signature pairs
- `af9f418` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `1f78e56` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `f85e7e0` kernel: susfs (v2.4.0): Introduce SuSFS
- `f6ecaec` kernel: selinux_hide: Add Samsung RKP fallback (inode_setxattr)
- `fe132b2` kernel: compat: samsung_kdp: Fix build on kernels >= 6.12
- `ad3eb18` kernel: compat: samsung_kdp: Fix ucounts typedef on kernels < 6.1
- … and 4 — [full list](https://github.com/pershoot/KernelSU-Next/compare/51ec4910fcfae2dadfa9a383954f5e6d4d3de1cb...a0915d206d41e3bb6ea1dd1fb2ccd7191e7edb48)

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 3 commits</summary>

- `6fad341` kernel: selinux_hide: optimize susfs_av_rule_hash() and susfs_add_sus_avd_allowed_by_type()
- `012ce5e` KernelSU: Sync with upstream
- `7e87db4` kernel: selinux_hide: store and compare type_value in SUS_TYPE_HLIST

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 3 commits</summary>

- `4f03042` kernel: selinux_hide: optimize susfs_av_rule_hash() and susfs_add_sus_avd_allowed_by_type()
- `e6602e4` KernelSU: Sync with upstream
- `76117ca` kernel: selinux_hide: store and compare type_value in SUS_TYPE_HLIST

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 4 commits</summary>

- `662d50f` kernel: selinux_hide: optimize susfs_av_rule_hash() and susfs_add_sus_avd_allowed_by_type()
- `20e26d2` KernelSU: Sync with upstream
- `8bd87bb` Merge branch 'fix/sus-type-hlist-collision' into 'gki-android14-6.1'
- `b93780e` kernel: susfs: store and compare type_value in SUS_TYPE_HLIST

</details>

<details>
<summary>🧱 <b>Baseband Guard</b> — 1 commit</summary>

- `48d9fde` feat: add Android18-7.3 support (#92)

</details>

<details>
<summary>📦 <b>DroidSpaces</b> — 19 commits</summary>

- `624c9c5` docs: fix, group and point to the searchable devices list
- `2abd28f` fix: stop truncating argv[0] into a 64-byte prog_name
- `64900d8` fix(security): switch SELinux back to enforcing only if we switched it
- `08acbab` app: fix: drop GrapheneOS from the Daemon Mode text and the unused backend_corrupted string
- `63281f0` fix: correct the gateway bridge default and list mode in help
- `ffead56` fix: keep an -E env file outside the workspace across starts
- `8b683d5` fix: drop the duplicate swap_allowed key from info --json
- `9703237` fix: probe seccomp filter support for real in check
- `a2fc4af` docs: rewrite the user docs against the source
- `d5a7617` Add Galaxy M12 (SM-M127G) to community-supported devices (#416)
- `cddfb8c` docs: make the 4.14 systemd hang entry kernel-generic
- `8a5aa46` net: stop port-forward MASQUERADE from hiding client source IPs
- … and 7 — [full list](https://github.com/ravindu644/Droidspaces-OSS/compare/77e63323c937ae69e260aa8432d6f664997312c1...624c9c55c59a7187f84ec8bb6d01865d46506024)

</details>

<details>
<summary>🔌 <b>USB Arsenal</b> — 2 commits</summary>

- `dc6773c` docs: split the user docs into an app guide, recipes and a CLI reference
- `195481c` docs: Ventoy on an rw drive, and a compact README

</details>

Unchanged: AnyKernel3, Kernel source, NoMount, Re-Kernel, VPN Hide, kernel_patches.


### ⚡ KRILIKD — fresh build with the latest KernelSU-Next

GKI kernels for **OnePlus**, built with **KernelSU-Next**, **SUSFS** and the **KRILIKD exec gate**, made to work together with [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) and [KriZygisk](https://github.com/krilikd-factory/KriZygisk). These are the same files that were published in the [ASB Telegram group](https://t.me/AutoSystemBoost).

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 built in CI — the previous 6.12 build runs on the author's phone, this one is not flashed yet |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI — check that it boots on yours |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: do not flash this ZIP.** OnePlus 12: boot not confirmed. |

### 🧩 What is inside

| | Feature | 6.12 | 6.6 | 6.1 |
|---|---|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33758) | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 · **NoMount** metamodule | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (built-in) · **Ptrace** and **Unicode** leak fixes | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — blocks unauthorized writes to critical partitions | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · **DroidSpaces** containers | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — USB gadget and ISO/CD-ROM modes | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** — KriZygisk catches Zygote through the kernel, without ptrace-tracing init all boot | ✅ | ✅ | ✅ |
| ⚙️ | **BORE** scheduler + **ADIOS** I/O scheduler | ✅ | — | — |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (empty by default) | ✅ | — | — |
| ⚡ | **OPLUS SDP 900 mA** — USB data-port charging limit 500 → 900 mA | ✅ | — | — |

### 📦 Files

| File | What it is |
|---|---|
| `6.12.69-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15 / 15R |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Kernel for Ace 6 |
| `6.1.157-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 12. ⚠️ **Ace 5 / OnePlus 13R: do not flash this ZIP.** OnePlus 12: boot not confirmed. |
| `KernelSU_Next_v3.4.2-403-…_33758-release.apk` | KernelSU-Next manager, the same version code as the kernels |
| `NoMount-Metamodule-v2.3.1-….zip` | NoMount metamodule (install in the manager) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Companion for the built-in VPN Hide (do **not** add `vpnhide-kmod` on top) |
| `SHA256SUMS.txt` | Checksums of every file above |

### 🛠 Install

1. **Back up your stock `boot` / `init_boot`** and keep a way to restore it (fastboot or a PC).
2. Flash the AnyKernel3 ZIP for **your** device with a kernel flasher (Kernel Flasher, Horizon, or recovery) — see [installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md).
3. Reboot, install the **KernelSU-Next manager** from this release, then the **NoMount** and **VPN Hide** modules if you use them.
4. For the exec gate: install **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — it arms the gate on its own; nothing to configure.

> [!WARNING]
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover. All three builds have been built and checked in CI; the author has not booted these exact builds yet.

### 🔗 Links

[Build run 6.12](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47427358020) · [Build run 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47427368328) · [Build run 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47427380557) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/AutoSystemBoost)

---

## 🇷🇺 Русский

### 🆕 Что изменилось с [krilikd-2026.12.02](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.02)

- 🔢 KernelSU-Next version code **33756 → 33758**

| | Компонент | Было | Стало | Изменения | Ядра |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root в ядре | `51ec491` | [`a0915d2`](https://github.com/pershoot/KernelSU-Next/compare/51ec4910fcfae2dadfa9a383954f5e6d4d3de1cb...a0915d206d41e3bb6ea1dd1fb2ccd7191e7edb48) | 16 коммитов | 6.12 · 6.6 · 6.1 |
| 🛡 | **SUSFS** · скрытие root | `936738f` | [`6fad341`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/936738f95f99304812a1a6056ee89a30edefb247...6fad341f99050199f34c523ab0605e0a6395f0e6) | 3 коммита | 6.12 |
| 🛡 | **SUSFS** · скрытие root | `27dd26e` | [`4f03042`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/27dd26e169d1ccec7b4d48bb2d157aaa90bb18a5...4f030429ac86e832948578010e163ff07914a321) | 3 коммита | 6.6 |
| 🛡 | **SUSFS** · скрытие root | `795ea7a` | [`662d50f`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/795ea7abd1049927665d36935b546a13a9d04a4f...662d50f09ab71ff570279ee8869460b703b74ed3) | 4 коммита | 6.1 |
| 🧱 | **Baseband Guard** · защита разделов | `028ff7f` | [`48d9fde`](https://github.com/vc-teahouse/Baseband-guard/compare/028ff7fd509e2104596da7cc1ef8e6ce2a0c9082...48d9fdea643bcb41d204541400e9d8656b97a54f) | 1 коммит | 6.12 |
| 📦 | **DroidSpaces** · контейнеры | `77e6332` | [`624c9c5`](https://github.com/ravindu644/Droidspaces-OSS/compare/77e63323c937ae69e260aa8432d6f664997312c1...624c9c55c59a7187f84ec8bb6d01865d46506024) | 19 коммитов | 6.12 · 6.6 · 6.1 |
| 🔌 | **USB Arsenal** · режимы USB | `7558e91` | [`dc6773c`](https://github.com/ravindu644/USB-Arsenal/compare/7558e91203111151aae2585125811eb8e673a545...dc6773c76ef17a72febf317b2ea0016c764e9100) | 2 коммита | 6.12 · 6.6 · 6.1 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 16 коммитов</summary>

- `a0915d2` kernel: susfs: Implement coexistence with LKM variant
- `daf7990` kernel: setup: Update owner/repo
- `43b5148` kernel: setup: Add support for AOSP
- `444632e` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `d248cb9` kernel: kbuild: Use strip for CONFIG conditional checks
- `13385ea` kernel: apk_sign: Allow for more signature pairs
- `af9f418` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `1f78e56` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `f85e7e0` kernel: susfs (v2.4.0): Introduce SuSFS
- `f6ecaec` kernel: selinux_hide: Add Samsung RKP fallback (inode_setxattr)
- `fe132b2` kernel: compat: samsung_kdp: Fix build on kernels >= 6.12
- `ad3eb18` kernel: compat: samsung_kdp: Fix ucounts typedef on kernels < 6.1
- … и ещё 4 — [весь список](https://github.com/pershoot/KernelSU-Next/compare/51ec4910fcfae2dadfa9a383954f5e6d4d3de1cb...a0915d206d41e3bb6ea1dd1fb2ccd7191e7edb48)

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 3 коммита</summary>

- `6fad341` kernel: selinux_hide: optimize susfs_av_rule_hash() and susfs_add_sus_avd_allowed_by_type()
- `012ce5e` KernelSU: Sync with upstream
- `7e87db4` kernel: selinux_hide: store and compare type_value in SUS_TYPE_HLIST

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 3 коммита</summary>

- `4f03042` kernel: selinux_hide: optimize susfs_av_rule_hash() and susfs_add_sus_avd_allowed_by_type()
- `e6602e4` KernelSU: Sync with upstream
- `76117ca` kernel: selinux_hide: store and compare type_value in SUS_TYPE_HLIST

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 4 коммита</summary>

- `662d50f` kernel: selinux_hide: optimize susfs_av_rule_hash() and susfs_add_sus_avd_allowed_by_type()
- `20e26d2` KernelSU: Sync with upstream
- `8bd87bb` Merge branch 'fix/sus-type-hlist-collision' into 'gki-android14-6.1'
- `b93780e` kernel: susfs: store and compare type_value in SUS_TYPE_HLIST

</details>

<details>
<summary>🧱 <b>Baseband Guard</b> — 1 коммит</summary>

- `48d9fde` feat: add Android18-7.3 support (#92)

</details>

<details>
<summary>📦 <b>DroidSpaces</b> — 19 коммитов</summary>

- `624c9c5` docs: fix, group and point to the searchable devices list
- `2abd28f` fix: stop truncating argv[0] into a 64-byte prog_name
- `64900d8` fix(security): switch SELinux back to enforcing only if we switched it
- `08acbab` app: fix: drop GrapheneOS from the Daemon Mode text and the unused backend_corrupted string
- `63281f0` fix: correct the gateway bridge default and list mode in help
- `ffead56` fix: keep an -E env file outside the workspace across starts
- `8b683d5` fix: drop the duplicate swap_allowed key from info --json
- `9703237` fix: probe seccomp filter support for real in check
- `a2fc4af` docs: rewrite the user docs against the source
- `d5a7617` Add Galaxy M12 (SM-M127G) to community-supported devices (#416)
- `cddfb8c` docs: make the 4.14 systemd hang entry kernel-generic
- `8a5aa46` net: stop port-forward MASQUERADE from hiding client source IPs
- … и ещё 7 — [весь список](https://github.com/ravindu644/Droidspaces-OSS/compare/77e63323c937ae69e260aa8432d6f664997312c1...624c9c55c59a7187f84ec8bb6d01865d46506024)

</details>

<details>
<summary>🔌 <b>USB Arsenal</b> — 2 коммита</summary>

- `dc6773c` docs: split the user docs into an app guide, recipes and a CLI reference
- `195481c` docs: Ventoy on an rw drive, and a compact README

</details>

Без изменений: AnyKernel3, Kernel source, NoMount, Re-Kernel, VPN Hide, kernel_patches.


### ⚡ KRILIKD — свежая сборка с новейшим KernelSU-Next

GKI-ядра для **OnePlus** с **KernelSU-Next**, **SUSFS** и **KRILIKD exec gate**, сделанные для совместной работы с [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) и [KriZygisk](https://github.com/krilikd-factory/KriZygisk). Это те же файлы, что опубликованы в [Telegram-группе ASB](https://t.me/AutoSystemBoost).

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 собрано в CI — прошлая сборка 6.12 работает у автора, эту он ещё не прошивал |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI — загрузку проверьте у себя |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: не прошивать этот ZIP.** OnePlus 12: загрузка не подтверждена. |

### 🧩 Что внутри

| | Функция | 6.12 | 6.6 | 6.1 |
|---|---|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33758) | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 · метамодуль **NoMount** | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (встроенный) · исправления утечек **Ptrace** и **Unicode** | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — запрет несанкционированной записи в критичные разделы | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · контейнеры **DroidSpaces** | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — режимы USB-гаджета и ISO/CD-ROM | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** — KriZygisk ловит Zygote через ядро, без ptrace-трассировки init всю загрузку | ✅ | ✅ | ✅ |
| ⚙️ | Планировщик **BORE** + I/O-планировщик **ADIOS** | ✅ | — | — |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (по умолчанию пустой) | ✅ | — | — |
| ⚡ | **OPLUS SDP 900 mA** — лимит зарядки от USB-порта данных 500 → 900 мА | ✅ | — | — |

### 📦 Файлы

| Файл | Что это |
|---|---|
| `6.12.69-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15 / 15R |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Ядро для Ace 6 |
| `6.1.157-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 12. ⚠️ **Ace 5 / OnePlus 13R: не прошивать этот ZIP.** OnePlus 12: загрузка не подтверждена. |
| `KernelSU_Next_v3.4.2-403-…_33758-release.apk` | Менеджер KernelSU-Next, тот же version code, что у ядер |
| `NoMount-Metamodule-v2.3.1-….zip` | Метамодуль NoMount (ставится через менеджер) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Компаньон встроенного VPN Hide (`vpnhide-kmod` поверх **не** ставить) |
| `SHA256SUMS.txt` | Контрольные суммы всех файлов |

### 🛠 Установка

1. **Сохраните стоковый `boot` / `init_boot`** и держите способ восстановления (fastboot или ПК).
2. Прошейте AnyKernel3 ZIP **для своего** устройства через Kernel Flasher, Horizon или recovery — см. [установку](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md).
3. Перезагрузитесь, поставьте **менеджер KernelSU-Next** из этого релиза, затем модули **NoMount** и **VPN Hide**, если пользуетесь ими.
4. Для exec gate установите **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — он сам включает шлюз, настраивать ничего не нужно.

> [!WARNING]
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить. Все три сборки собраны и проверены в CI; именно эти сборки автор ещё не загружал.

### 🔗 Ссылки

[Сборка 6.12](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47427358020) · [Сборка 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47427368328) · [Сборка 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47427380557) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/AutoSystemBoost)

---

<sub>Built on the work of Android Common Kernel / GKI, Wild Kernels, KernelSU, KernelSU-Next, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>



---
Build attestations of these files (made in the original repository): `attestations.jsonl`.
Check a file with `gh attestation verify <file> --bundle attestations.jsonl --owner krilikd-factory`.

