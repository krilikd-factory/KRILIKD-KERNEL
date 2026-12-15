<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/KernelSU_Next-v3.4.2_·_33759-16a34a?style=for-the-badge" alt="KernelSU-Next 33759">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### 🆕 What changed since [krilikd-2026.12.05](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/tag/krilikd-2026.12.05)

- 🔢 KernelSU-Next version code **33758 → 33759**

| | Component | Was | Now | Changes | Kernels |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root manager in the kernel | `bcece1a` | [`8360ee1`](https://github.com/pershoot/KernelSU-Next/compare/bcece1a0da3cdc634633983c6662afb6e374a512...8360ee10c0195560eddd8542eef816101663d873) | 15 commits | 6.12 · 6.6 · 6.1 · 6.12 · 2025-09 |
| 📦 | **DroidSpaces** · containers | `e2d58ff` | [`7bf4efa`](https://github.com/ravindu644/Droidspaces-OSS/compare/e2d58ff86338f84baf5e5ece80bb740642354c80...7bf4efabf8b8ce9a23feabbb323a79c28bb38672) | 1 commit | 6.12 · 6.6 · 6.1 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 15 commits</summary>

- `8360ee1` kernel: susfs: Implement coexistence with LKM variant
- `3f0faf8` kernel: setup: Update owner/repo
- `6624bd8` kernel: setup: Add support for AOSP
- `cc2730e` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `7f0acf0` kernel: kbuild: Use strip for CONFIG conditional checks
- `c201c95` kernel: apk_sign: Allow for more signature pairs
- `77bcc35` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `9a89d1a` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `0670f9f` kernel: susfs (v2.4.0): Introduce SuSFS
- `06b27f4` kernel: selinux_hide: Add Samsung RKP fallback (inode_setxattr)
- `b5cf0d6` kernel: compat: samsung_kdp: Fix build on kernels >= 6.12
- `3a33680` kernel: compat: samsung_kdp: Fix ucounts typedef on kernels < 6.1
- … and 3 — [full list](https://github.com/pershoot/KernelSU-Next/compare/bcece1a0da3cdc634633983c6662afb6e374a512...8360ee10c0195560eddd8542eef816101663d873)

</details>

<details>
<summary>📦 <b>DroidSpaces</b> — 1 commit</summary>

- `7bf4efa` droidspaces: bump v7.3.0

</details>

Unchanged: AnyKernel3, Baseband Guard, Kernel source, NoMount, Re-Kernel, SUSFS, USB Arsenal, VPN Hide, kernel_patches.


### ⚡ KRILIKD — fresh build with the new KernelSU-Next

GKI kernels for **OnePlus**, built with **KernelSU-Next**, **SUSFS** and the **KRILIKD exec gate**, made to work together with [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) and [KriZygisk](https://github.com/krilikd-factory/KriZygisk). These are the same files that were published in the [ASB Telegram group](https://t.me/KRILIKD).

**New:** all four kernels rebuilt on **KernelSU-Next v3.4.2 (version code 33759)**. Upstream moved the root-app tracker (throne tracker) into its own kernel thread, so it no longer runs inside the caller, and brought compatibility and documentation fixes. The feature set is the same as in the previous release.

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 built in CI — the previous 6.12 build runs on the author's phone, this one is not flashed yet |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 built in CI — check that it boots on yours |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI — check that it boots on yours |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: do not flash this ZIP.** OnePlus 12: boot not confirmed. |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 |
|---|---|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33759) | ✅ | ✅ | ✅ |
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
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15R / Ace 6T (firmware on 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Kernel for Ace 6 |
| `6.1.157-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 12. ⚠️ **Ace 5 / OnePlus 13R: do not flash this ZIP.** OnePlus 12: boot not confirmed. |
| `KernelSU_Next_v3.4.2-404-…_33759-release.apk` | KernelSU-Next manager, the same version code as the kernels |
| `NoMount-Metamodule-v2.3.1-….zip` | NoMount metamodule (install in the manager) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Companion for the built-in VPN Hide (do **not** add `vpnhide-kmod` on top) |
| `SHA256SUMS.txt` | Checksums of every file above |

### 🛠 Install

1. **Back up your stock `boot` / `init_boot`** and keep a way to restore it (fastboot or a PC).
2. Check `uname -r` (Settings → About → kernel): the two 6.12 builds differ by sublevel, take the one that matches. Flash the AnyKernel3 ZIP for **your** device with a kernel flasher (Kernel Flasher, Horizon, or recovery) — see [installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md).
3. Reboot, install the **KernelSU-Next manager** from this release, then the **NoMount** and **VPN Hide** modules if you use them.
4. For the exec gate: install **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — it arms the gate on its own; nothing to configure.

> [!WARNING]
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover. All four builds have been built and checked in CI; the author has not booted these exact builds yet.

### 🔗 Links

[Build run 6.12.69](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643449676) · [Build run 6.12.38](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643449405) · [Build run 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643448510) · [Build run 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643447436) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/KRILIKD)

---

## 🇷🇺 Русский

### 🆕 Что изменилось с [krilikd-2026.12.05](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/tag/krilikd-2026.12.05)

- 🔢 KernelSU-Next version code **33758 → 33759**

| | Компонент | Было | Стало | Изменения | Ядра |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root в ядре | `bcece1a` | [`8360ee1`](https://github.com/pershoot/KernelSU-Next/compare/bcece1a0da3cdc634633983c6662afb6e374a512...8360ee10c0195560eddd8542eef816101663d873) | 15 коммитов | 6.12 · 6.6 · 6.1 · 6.12 · 2025-09 |
| 📦 | **DroidSpaces** · контейнеры | `e2d58ff` | [`7bf4efa`](https://github.com/ravindu644/Droidspaces-OSS/compare/e2d58ff86338f84baf5e5ece80bb740642354c80...7bf4efabf8b8ce9a23feabbb323a79c28bb38672) | 1 коммит | 6.12 · 6.6 · 6.1 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 15 коммитов</summary>

- `8360ee1` kernel: susfs: Implement coexistence with LKM variant
- `3f0faf8` kernel: setup: Update owner/repo
- `6624bd8` kernel: setup: Add support for AOSP
- `cc2730e` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `7f0acf0` kernel: kbuild: Use strip for CONFIG conditional checks
- `c201c95` kernel: apk_sign: Allow for more signature pairs
- `77bcc35` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `9a89d1a` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `0670f9f` kernel: susfs (v2.4.0): Introduce SuSFS
- `06b27f4` kernel: selinux_hide: Add Samsung RKP fallback (inode_setxattr)
- `b5cf0d6` kernel: compat: samsung_kdp: Fix build on kernels >= 6.12
- `3a33680` kernel: compat: samsung_kdp: Fix ucounts typedef on kernels < 6.1
- … и ещё 3 — [весь список](https://github.com/pershoot/KernelSU-Next/compare/bcece1a0da3cdc634633983c6662afb6e374a512...8360ee10c0195560eddd8542eef816101663d873)

</details>

<details>
<summary>📦 <b>DroidSpaces</b> — 1 коммит</summary>

- `7bf4efa` droidspaces: bump v7.3.0

</details>

Без изменений: AnyKernel3, Baseband Guard, Kernel source, NoMount, Re-Kernel, SUSFS, USB Arsenal, VPN Hide, kernel_patches.


### ⚡ KRILIKD — свежая сборка с новым KernelSU-Next

GKI-ядра для **OnePlus** с **KernelSU-Next**, **SUSFS** и **KRILIKD exec gate**, сделанные для совместной работы с [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) и [KriZygisk](https://github.com/krilikd-factory/KriZygisk). Это те же файлы, что опубликованы в [Telegram-группе ASB](https://t.me/KRILIKD).

**Новое:** все четыре ядра пересобраны на **KernelSU-Next v3.4.2 (version code 33759)**. В апстриме отслеживание root-приложений (throne tracker) вынесено в отдельный поток ядра, чтобы оно не выполнялось внутри вызывающего процесса, плюс исправления совместимости и документации. Набор функций тот же, что в прошлом релизе.

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 собрано в CI — прошлая сборка 6.12 работает у автора, эту он ещё не прошивал |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 собрано в CI — загрузку проверьте у себя |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI — загрузку проверьте у себя |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: не прошивать этот ZIP.** OnePlus 12: загрузка не подтверждена. |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 |
|---|---|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33759) | ✅ | ✅ | ✅ |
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
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15R / Ace 6T (прошивка на 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Ядро для Ace 6 |
| `6.1.157-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 12. ⚠️ **Ace 5 / OnePlus 13R: не прошивать этот ZIP.** OnePlus 12: загрузка не подтверждена. |
| `KernelSU_Next_v3.4.2-404-…_33759-release.apk` | Менеджер KernelSU-Next, тот же version code, что у ядер |
| `NoMount-Metamodule-v2.3.1-….zip` | Метамодуль NoMount (ставится через менеджер) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Компаньон встроенного VPN Hide (`vpnhide-kmod` поверх **не** ставить) |
| `SHA256SUMS.txt` | Контрольные суммы всех файлов |

### 🛠 Установка

1. **Сохраните стоковый `boot` / `init_boot`** и держите способ восстановления (fastboot или ПК).
2. Посмотрите `uname -r` (Настройки → О телефоне → ядро): две сборки 6.12 различаются подверсией, берите совпадающую. Прошейте AnyKernel3 ZIP **для своего** устройства через Kernel Flasher, Horizon или recovery — см. [установку](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md).
3. Перезагрузитесь, поставьте **менеджер KernelSU-Next** из этого релиза, затем модули **NoMount** и **VPN Hide**, если пользуетесь ими.
4. Для exec gate установите **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — он сам включает шлюз, настраивать ничего не нужно.

> [!WARNING]
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить. Все четыре сборки собраны и проверены в CI; именно эти сборки автор ещё не загружал.

### 🔗 Ссылки

[Сборка 6.12.69](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643449676) · [Сборка 6.12.38](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643449405) · [Сборка 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643448510) · [Сборка 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47643447436) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/KRILIKD)

---

<sub>Built on the work of Android Common Kernel / GKI, Wild Kernels, KernelSU, KernelSU-Next, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>

