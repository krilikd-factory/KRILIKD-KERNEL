<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/KernelSU_Next-v3.4.2_·_33765-16a34a?style=for-the-badge" alt="KernelSU-Next 33765">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### ⚡ KRILIKD — KernelSU-Next 33765, a new Ace 5 kernel and a boot fix for 13R

GKI kernels for **OnePlus**, built with **KernelSU-Next**, **SUSFS** and the **KRILIKD exec gate**, made to work together with [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) and [KriZygisk](https://github.com/krilikd-factory/KriZygisk). These are the same files that were published in the [ASB Telegram group](https://t.me/KRILIKD).

**New** since [krilikd-2026.12.14](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.14) (the full list with commits is in the table below):

- **KernelSU-Next 33765** — the new upstream commit is a `ksud` fix: a soft reboot now also resets the crash-recovery properties (`crashrecovery.rescue_boot_count`) to their initial state ([9dce8be](https://github.com/KernelSU-Next/KernelSU-Next/commit/9dce8be)). Nothing in the kernel part of KernelSU-Next changed. Install the manager from this release.
- **New: OnePlus Ace 5 kernel** (`Ace5` file), built from OnePlus's own SM8650 source. The Ace 5 and the 13R are the same board; the Ace 5's own source branch is 6.1.141, older than its stock 6.1.157 kernel, so the Ace 5 kernel is built from the 13R branch (6.1.157). Its installer accepts only the Ace 5 (PKG110).
- **13R and Ace 5 boot fix** — OnePlus's SM8650 Android 16 sources export `test_task_ux` from the kernel although the vendor module `oplus_bsp_sched_assist.ko` exports it too; the module then fails to load and the phone loops in first-stage boot ([OnePlusOSS issue #42](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8650/issues/42)). The kernel export is removed. The `task_struct` KABI slots are also put back in the stock order (`dmabuf_info` in slot 2), as Wild Kernels does for these 6.1.157 sources.
- **6.12.69 kernel source** — three upstream backports in `android16-6.12-2026-03`: two TCP fixes (time-wait hashing, ehash/lhash2 transitions) and an `xfrm` reinject fix (RCU lock, `skb_dst_force`, `dev_hold`).
- **Baseband Guard** — upstream's newest commit adds Android 18 / kernel 7.3 support; none of these kernels is 7.3, so it changes nothing for them. The table below shows the Baseband Guard commit each kernel carries.
- **No HMBird** — OnePlus's HMBird scheduler is not in these kernels: OnePlus has not published HMBird's source for SM8650, and the public tree uses `SLIM_SCHED` + `sched_ext` instead. A kernel built from the public source runs without HMBird, as the Wild Kernels 13R / Ace 5 builds do.
- **KRILIKD patches** (exec gate, BORE + ADIOS, Re-Kernel, ASB wakeup blocker, SDP 900 mA and the rest), SUSFS v2.4.0, NoMount, DroidSpaces, AnyKernel3, USB Arsenal, Re-Kernel and VPN Hide are unchanged.

### 🆕 What changed since [krilikd-2026.12.14](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/tag/krilikd-2026.12.14)

- 🔢 KernelSU-Next version code **33764 → 33765** (6.12 · 6.6 · 6.1 · 6.1 OnePlus source · 6.12 · 2025-09)
- 🆕 New kernel family: 6.1 OnePlus source (Ace 5)

| | Component | Was | Now | Changes | Kernels |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root manager in the kernel | `6f53fa6` | [`8f41fd0`](https://github.com/pershoot/KernelSU-Next/compare/6f53fa665f1cc6f1fef4306c9c1d502cc7931f4b...8f41fd04a15b639bdfe8424058631830a3635bf1) | 16 commits | 6.12 · 6.6 · 6.1 · 6.1 OnePlus source · 6.12 · 2025-09 |
| 🐧 | **Kernel source** · GKI source tree | `95cd55b` | [`59e950b`](https://android.googlesource.com/kernel/common/+log/95cd55b76051f55bb6d5492e1eadaa80b22ebcdc..59e950b986359004da664f624e59c8cc400b85e6) | new source revision | 6.12 · 6.12 No Root |
| 🐧 | **Kernel source** · GKI source tree | `9868f53` | [`d510d34`](https://android.googlesource.com/kernel/common/+log/9868f5333da09b7ba282867c77919d08ea2fbc5e..d510d347fe9342b6c8ea7cc5118876b8d631627e) | new source revision | 6.6 |
| 🐧 | **Kernel source** · GKI source tree | `a7f531b` | [`e0511f7`](https://android.googlesource.com/kernel/common/+log/a7f531b7e79e132da0ed7510407071655c6435d9..e0511f7c5db6f97138de8e283c2ebb54640458a6) | new source revision | 6.1 |
| 🐧 | **Kernel source** · GKI source tree | `49fb29a` | [`b059e02`](https://android.googlesource.com/kernel/common/+log/49fb29a3373bd3eb0a9b59c89478bd34a4d9ace5..b059e02d4f1b0c8858aa54810e778feb252d306b) | new source revision | 6.12 · 2025-09 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 16 commits</summary>

- `8f41fd0` kernel: susfs: Implement coexistence with LKM variant
- `5a10692` kernel: setup: Update owner/repo
- `e35738d` kernel: setup: Add support for AOSP
- `bc6c3b0` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `4b85eab` kernel: kbuild: Use strip for CONFIG conditional checks
- `fa378eb` kernel: apk_sign: Allow for more signature pairs
- `dac9654` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `a3cd12d` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `f213ac8` kernel: susfs (v2.4.0): Introduce SuSFS
- `ee81d73` ci/kernel: Enable Samsung compat configs for arm64 LKM
- `771b809` kernel: selinux_hide: Add Samsung RKP fallback (inode_setxattr)
- `88c8455` kernel: compat: samsung_kdp: Fix build on kernels >= 6.12
- … and 4 — [full list](https://github.com/pershoot/KernelSU-Next/compare/6f53fa665f1cc6f1fef4306c9c1d502cc7931f4b...8f41fd04a15b639bdfe8424058631830a3635bf1)

</details>

Unchanged: AnyKernel3, Baseband Guard, DroidSpaces, Kernel source (OnePlus), NoMount, Re-Kernel, SUSFS, USB Arsenal, VPN Hide, kernel_patches.


### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 built in CI — earlier 6.12.69 builds run on the author's OnePlus 15, this one is not flashed yet |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 built in CI — check that it boots on yours |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI — earlier 6.6.118 builds booted on an Ace 6 with Android 17 (user logs 02–06.12) |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | 🧪 built in CI, not confirmed on a device. **OnePlus 12 only**: does not boot on Ace 5 / 13R |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), OnePlus source | ✅ built in CI with the boot fix above; boots on a OnePlus 13R (user report) |
| **OnePlus Ace 5** · new | `6.1.157-android14` (2025-12), OnePlus source (13R branch) | 🧪 built in CI, not confirmed on a phone yet |
| **OnePlus 15R — No Root** | `6.12.69-android16` (2026-03), no root | 🧪 built in CI — for Magisk: flash, then install Magisk |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 | 6.1 OnePlus 13R · Ace 5 | 6.12.69 No Root |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33765) | ✅ | ✅ | ✅ | ✅ | — (Magisk) |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ | — |
| 📂 | **NoMount** | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (built-in) · **Ptrace** and **Unicode** leak fixes | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — blocks unauthorized writes to critical partitions | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · **DroidSpaces** containers | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — USB gadget and ISO/CD-ROM modes | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | **BORE** scheduler + **ADIOS** I/O scheduler | ✅ | — | — | — | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (empty by default) | ✅ | — | — | — | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — USB data-port charging limit 500 → 900 mA | ✅ | — | — | — | ✅ |

### 📦 Files

| File | What it is |
|---|---|
| `6.12.69-…-KernelSU-Next-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15 / 15R |
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15R / Ace 6T (firmware on 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Kernel for Ace 6 |
| `6.1.157-…-KernelSU-Next-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 12 only** |
| `6.1.157-…-KernelSU-Next-OnePlus13R-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 13R** (OnePlus source) |
| `6.1.157-…-KernelSU-Next-Ace5-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus Ace 5** (OnePlus source) |
| `6.12.69-…-NoRoot-KRILIKD-AnyKernel3.zip` | OnePlus 15R kernel **without root**, for Magisk |
| `KernelSU_Next_v3.4.2-…_33765-release.apk` | KernelSU-Next manager, the same version code as the kernels (not for the No Root kernel) |
| `NoMount-Metamodule-v2.3.1-….zip` | NoMount metamodule (install in the manager) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Companion for the built-in VPN Hide (do **not** add `vpnhide-kmod` on top) |
| `SHA256SUMS.txt` | Checksums of every file above |

### 🛠 Install

1. **Back up your stock `boot` / `init_boot`** and keep a way to restore it (fastboot or a PC).
2. Check the kernel version: `uname -r` (Settings → About → kernel) on the stock kernel. On a phone with KRILIKD or another SUSFS kernel that string can be spoofed; `cat /proc/version` shows the real one. Whether KRILIKD already runs: `cat /sys/kernel/krilikd/caps` in a root shell (the file exists only on KRILIKD). The two 6.12 builds differ by sublevel, take the one that matches. On a **13R** take the `OnePlus13R` file, on an **Ace 5** the `Ace5` file, never the OnePlus 12 one. Flash the AnyKernel3 ZIP for **your** device with a kernel flasher (Kernel Flasher, Horizon, or recovery) — see [installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md).
3. Reboot, install the **KernelSU-Next manager** from this release, then the **NoMount** and **VPN Hide** modules if you use them.
4. **No Root kernel (OnePlus 15R, Magisk):** flash the `NoRoot` ZIP the same way and reboot, then install or patch **Magisk** as usual. Do not install the KernelSU-Next manager for it.
5. For the exec gate: install **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — it arms the gate on its own; nothing to configure.

> [!WARNING]
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover. All builds have been built and checked in CI; the author has not booted these exact builds yet, the 13R kernel boots on a OnePlus 13R (user report), and the Ace 5 kernel has not been booted on any phone yet.

### 🔗 Links

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md) · [Telegram](https://t.me/KRILIKD)

---

## 🇷🇺 Русский

### ⚡ KRILIKD — KernelSU-Next 33765, новое ядро для Ace 5 и исправление загрузки 13R

GKI-ядра для **OnePlus** с **KernelSU-Next**, **SUSFS** и **KRILIKD exec gate**, сделанные для совместной работы с [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) и [KriZygisk](https://github.com/krilikd-factory/KriZygisk). Это те же файлы, что опубликованы в [Telegram-группе ASB](https://t.me/KRILIKD).

**Новое** по сравнению с [krilikd-2026.12.14](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.14) (полный список с коммитами — в таблице ниже):

- **KernelSU-Next 33765** — новый коммит разработчиков исправляет `ksud`: при мягкой перезагрузке свойства восстановления после сбоев (`crashrecovery.rescue_boot_count`) теперь тоже сбрасываются в исходное состояние ([9dce8be](https://github.com/KernelSU-Next/KernelSU-Next/commit/9dce8be)). Ядерная часть KernelSU-Next не менялась. Менеджер ставьте из этого релиза.
- **Новое: ядро для OnePlus Ace 5** (файл `Ace5`), собранное из исходников OnePlus для SM8650. Ace 5 и 13R — одна и та же плата; собственная ветка исходников Ace 5 — 6.1.141, старше стокового ядра 6.1.157, поэтому ядро для Ace 5 собрано из ветки 13R (6.1.157). Установщик принимает только Ace 5 (PKG110).
- **Исправление загрузки 13R и Ace 5** — исходники OnePlus SM8650 для Android 16 экспортируют `test_task_ux` из ядра, хотя его экспортирует и вендорный модуль `oplus_bsp_sched_assist.ko`; модуль из-за этого не загружается, и телефон зацикливается на первой стадии загрузки ([OnePlusOSS issue #42](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8650/issues/42)). Экспорт из ядра убран. Слоты KABI в `task_struct` тоже возвращены в стоковый порядок (`dmabuf_info` в слоте 2), как это делает Wild Kernels для этих исходников 6.1.157.
- **Исходники ядра 6.12.69** — три бэкпорта upstream в `android16-6.12-2026-03`: два исправления TCP (хэширование time-wait, переходы между ehash и lhash2) и исправление повторной отправки `xfrm` (блокировка RCU, `skb_dst_force`, `dev_hold`).
- **Baseband Guard** — новый коммит разработчиков добавляет поддержку Android 18 / ядра 7.3; ни одно из этих ядер не 7.3, так что для них ничего не меняется. Какой коммит Baseband Guard в каждом ядре — в таблице ниже.
- **Без HMBird** — планировщика HMBird от OnePlus в этих ядрах нет: OnePlus не опубликовала его исходники для SM8650, а в открытых исходниках вместо него `SLIM_SCHED` + `sched_ext`. Ядро из открытых исходников работает без HMBird, как и сборки Wild Kernels для 13R / Ace 5.
- **Патчи KRILIKD** (exec gate, BORE + ADIOS, Re-Kernel, ASB wakeup blocker, SDP 900 мА и остальные), SUSFS v2.4.0, NoMount, DroidSpaces, AnyKernel3, USB Arsenal, Re-Kernel и VPN Hide не менялись.

### 🆕 Что изменилось с [krilikd-2026.12.14](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/tag/krilikd-2026.12.14)

- 🔢 KernelSU-Next version code **33764 → 33765** (6.12 · 6.6 · 6.1 · 6.1 OnePlus source · 6.12 · 2025-09)
- 🆕 Новое семейство ядер: 6.1 OnePlus source (Ace 5)

| | Компонент | Было | Стало | Изменения | Ядра |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root в ядре | `6f53fa6` | [`8f41fd0`](https://github.com/pershoot/KernelSU-Next/compare/6f53fa665f1cc6f1fef4306c9c1d502cc7931f4b...8f41fd04a15b639bdfe8424058631830a3635bf1) | 16 коммитов | 6.12 · 6.6 · 6.1 · 6.1 OnePlus source · 6.12 · 2025-09 |
| 🐧 | **Kernel source** · исходники ядра GKI | `95cd55b` | [`59e950b`](https://android.googlesource.com/kernel/common/+log/95cd55b76051f55bb6d5492e1eadaa80b22ebcdc..59e950b986359004da664f624e59c8cc400b85e6) | новая ревизия исходников | 6.12 · 6.12 No Root |
| 🐧 | **Kernel source** · исходники ядра GKI | `9868f53` | [`d510d34`](https://android.googlesource.com/kernel/common/+log/9868f5333da09b7ba282867c77919d08ea2fbc5e..d510d347fe9342b6c8ea7cc5118876b8d631627e) | новая ревизия исходников | 6.6 |
| 🐧 | **Kernel source** · исходники ядра GKI | `a7f531b` | [`e0511f7`](https://android.googlesource.com/kernel/common/+log/a7f531b7e79e132da0ed7510407071655c6435d9..e0511f7c5db6f97138de8e283c2ebb54640458a6) | новая ревизия исходников | 6.1 |
| 🐧 | **Kernel source** · исходники ядра GKI | `49fb29a` | [`b059e02`](https://android.googlesource.com/kernel/common/+log/49fb29a3373bd3eb0a9b59c89478bd34a4d9ace5..b059e02d4f1b0c8858aa54810e778feb252d306b) | новая ревизия исходников | 6.12 · 2025-09 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 16 коммитов</summary>

- `8f41fd0` kernel: susfs: Implement coexistence with LKM variant
- `5a10692` kernel: setup: Update owner/repo
- `e35738d` kernel: setup: Add support for AOSP
- `bc6c3b0` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `4b85eab` kernel: kbuild: Use strip for CONFIG conditional checks
- `fa378eb` kernel: apk_sign: Allow for more signature pairs
- `dac9654` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `a3cd12d` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `f213ac8` kernel: susfs (v2.4.0): Introduce SuSFS
- `ee81d73` ci/kernel: Enable Samsung compat configs for arm64 LKM
- `771b809` kernel: selinux_hide: Add Samsung RKP fallback (inode_setxattr)
- `88c8455` kernel: compat: samsung_kdp: Fix build on kernels >= 6.12
- … и ещё 4 — [весь список](https://github.com/pershoot/KernelSU-Next/compare/6f53fa665f1cc6f1fef4306c9c1d502cc7931f4b...8f41fd04a15b639bdfe8424058631830a3635bf1)

</details>

Без изменений: AnyKernel3, Baseband Guard, DroidSpaces, Kernel source (OnePlus), NoMount, Re-Kernel, SUSFS, USB Arsenal, VPN Hide, kernel_patches.


### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 собрано в CI — прошлые сборки 6.12.69 работают на OnePlus 15 автора, эту он ещё не прошивал |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 собрано в CI — загрузку проверьте у себя |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI — прошлые сборки 6.6.118 загружались на Ace 6 с Android 17 (логи пользователя 02–06.12) |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | 🧪 собрано в CI, на устройстве не подтверждено. **Только OnePlus 12**: на Ace 5 / 13R не загружается |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), исходники OnePlus | ✅ собрано в CI с исправлением загрузки выше; загружается на OnePlus 13R (отчёт пользователя) |
| **OnePlus Ace 5** · новое | `6.1.157-android14` (2025-12), исходники OnePlus (ветка 13R) | 🧪 собрано в CI, на телефоне ещё не проверено |
| **OnePlus 15R — без root** | `6.12.69-android16` (2026-03), без root | 🧪 собрано в CI — для Magisk: прошить ядро, затем поставить Magisk |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 | 6.1 OnePlus 13R · Ace 5 | 6.12.69 без root |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33765) | ✅ | ✅ | ✅ | ✅ | — (Magisk) |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ | — |
| 📂 | **NoMount** | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (встроенный) · исправления утечек **Ptrace** и **Unicode** | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — запрет несанкционированной записи в критичные разделы | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · контейнеры **DroidSpaces** | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — режимы USB-гаджета и ISO/CD-ROM | ✅ | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | Планировщик **BORE** + I/O-планировщик **ADIOS** | ✅ | — | — | — | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (по умолчанию пустой) | ✅ | — | — | — | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — лимит зарядки от USB-порта данных 500 → 900 мА | ✅ | — | — | — | ✅ |

### 📦 Файлы

| Файл | Что это |
|---|---|
| `6.12.69-…-KernelSU-Next-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15 / 15R |
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15R / Ace 6T (прошивка на 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Ядро для Ace 6 |
| `6.1.157-…-KernelSU-Next-KRILIKD-AnyKernel3.zip` | Ядро **только для OnePlus 12** |
| `6.1.157-…-KernelSU-Next-OnePlus13R-KRILIKD-AnyKernel3.zip` | Ядро для **OnePlus 13R** (исходники OnePlus) |
| `6.1.157-…-KernelSU-Next-Ace5-KRILIKD-AnyKernel3.zip` | Ядро для **OnePlus Ace 5** (исходники OnePlus) |
| `6.12.69-…-NoRoot-KRILIKD-AnyKernel3.zip` | Ядро OnePlus 15R **без root**, для Magisk |
| `KernelSU_Next_v3.4.2-…_33765-release.apk` | Менеджер KernelSU-Next, тот же version code, что у ядер (не для ядра без root) |
| `NoMount-Metamodule-v2.3.1-….zip` | Метамодуль NoMount (ставится через менеджер) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Компаньон встроенного VPN Hide (`vpnhide-kmod` поверх **не** ставить) |
| `SHA256SUMS.txt` | Контрольные суммы всех файлов |

### 🛠 Установка

1. **Сохраните стоковый `boot` / `init_boot`** и держите способ восстановления (fastboot или ПК).
2. Посмотрите версию ядра: `uname -r` (Настройки → О телефоне → ядро) на стоковом ядре. На телефоне с KRILIKD или другим ядром с SUSFS эта строка может быть подменена; настоящую показывает `cat /proc/version`. Стоит ли уже KRILIKD: `cat /sys/kernel/krilikd/caps` в root-оболочке (файл есть только у KRILIKD). Две сборки 6.12 различаются подверсией, берите совпадающую. На **13R** берите файл с `OnePlus13R`, на **Ace 5** — файл с `Ace5`, а не ядро для OnePlus 12. Прошейте AnyKernel3 ZIP **для своего** устройства через Kernel Flasher, Horizon или recovery — см. [установку](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md).
3. Перезагрузитесь, поставьте **менеджер KernelSU-Next** из этого релиза, затем модули **NoMount** и **VPN Hide**, если пользуетесь ими.
4. **Ядро без root (OnePlus 15R, Magisk):** прошейте ZIP с `NoRoot` так же и перезагрузитесь, затем установите или пропатчите **Magisk** как обычно. Менеджер KernelSU-Next для него не нужен.
5. Для exec gate установите **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — он сам включает шлюз, настраивать ничего не нужно.

> [!WARNING]
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить. Все сборки собраны и проверены в CI; именно эти сборки автор ещё не загружал, ядро для 13R загружается на OnePlus 13R (отчёт пользователя), а ядро для Ace 5 пока не загружалось ни на одном телефоне.

### 🔗 Ссылки

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Установка](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md) · [Telegram](https://t.me/KRILIKD)

---

### 🧩 Works with · Работает вместе с

| | Latest · Последний | Tested with this release · Проверено с этим релизом |
|:---|:---|:---|
| ⚡ **AutoSystemBoost** | [releases/latest](https://github.com/krilikd-factory/AutoSystemBoost/releases/latest) | not tested together · вместе не проверялось |
| 🧬 **KriZygisk** | [releases/latest](https://github.com/krilikd-factory/KriZygisk/releases/latest) | not tested together · вместе не проверялось |

💬 [Kernel topic · Тема ядра](https://t.me/KRILIKD/3042): the same files and test builds · те же файлы и тестовые сборки

🐞 **Bug · Ошибка:** ASB WebUI → Logs → Send logs · Логи → Отправить логи (or a diagnostic report and `console-ramoops` · или журнал диагностики и `console-ramoops`) → [@KRILIKD_AI](https://t.me/KRILIKD_AI) privately · в личку; then an [issue](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) with the log number · затем задача с номером лога. Never attach logs to an issue · логи в задачу не прикладывайте ([log privacy](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md)).

---

<sub>Built on the work of Android Common Kernel / GKI, OnePlusOSS kernel sources, Wild Kernels, KernelSU, KernelSU-Next, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>

