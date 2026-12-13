<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/KernelSU_Next-v3.4.2_·_33764-16a34a?style=for-the-badge" alt="KernelSU-Next 33764">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### ⚡ KRILIKD — KernelSU-Next 33764 with built-in SUSFS v2.4.0 support

GKI kernels for **OnePlus**, built with **KernelSU-Next**, **SUSFS** and the **KRILIKD exec gate**, made to work together with [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) and [KriZygisk](https://github.com/krilikd-factory/KriZygisk). These are the same files that were published in the [ASB Telegram group](https://t.me/KRILIKD).

**New:** all six kernels and the manager are rebuilt on **KernelSU-Next v3.4.2 (version code 33764)**. The feature set is the same as in the previous release (33762); what changed comes from upstream.

- **KernelSU-Next 33764** (16 upstream commits). SUSFS v2.4.0 support is now part of KernelSU-Next itself, and SUSFS can coexist with the LKM build. Path flagging, syscall hooks and Zygote detection were optimized; the throne tracker (manager/app list scan) moved to a kernel thread so it no longer runs in the caller's context. Also: Samsung KDP/RKP compatibility and AOSP setup support. Kernel and manager are built from the same commit, so install the manager from this release.
- **SUSFS v2.4.0** — one upstream sync commit (upstream sync and symbol list); version unchanged, our KernelSU-Next ↔ SUSFS compatibility check passed.
- **DroidSpaces** — 15 upstream commits: app and daemon fixes, Debian 13 toolchain, BusyBox built from source.
- **KRILIKD patches** (exec gate, BORE + ADIOS, Re-Kernel, ASB wakeup blocker, SDP 900 mA and the rest) are unchanged and applied cleanly on the new base. Kernel source, NoMount, Baseband Guard, AnyKernel3, USB Arsenal, Re-Kernel and VPN Hide are the same as in 33762.

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 built in CI — earlier 6.12.69 builds run on the author's OnePlus 15, this one is not flashed yet |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 built in CI — check that it boots on yours |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI — earlier 6.6.118 builds booted on an Ace 6 with Android 17 (user logs 02–06.12) |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | 🧪 built in CI, not confirmed on a device. **OnePlus 12 only**: does not boot on Ace 5 / 13R |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), OnePlus source | 🧪 built in CI, not confirmed on a phone yet |
| **OnePlus 15R — No Root** | `6.12.69-android16` (2026-03), no root | 🧪 built in CI — for Magisk: flash, then install Magisk |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 | 6.1 OnePlus 13R | 6.12.69 No Root |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33764) | ✅ | ✅ | ✅ | ✅ | — (Magisk) |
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
| `6.12.69-…-NoRoot-KRILIKD-AnyKernel3.zip` | OnePlus 15R kernel **without root**, for Magisk |
| `KernelSU_Next_v3.4.2-…_33764-release.apk` | KernelSU-Next manager, the same version code as the kernels (not for the No Root kernel) |
| `NoMount-Metamodule-v2.3.1-….zip` | NoMount metamodule (install in the manager) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Companion for the built-in VPN Hide (do **not** add `vpnhide-kmod` on top) |
| `SHA256SUMS.txt` | Checksums of every file above |

### 🛠 Install

1. **Back up your stock `boot` / `init_boot`** and keep a way to restore it (fastboot or a PC).
2. Check the kernel version: `uname -r` (Settings → About → kernel) on the stock kernel. On a phone with KRILIKD or another SUSFS kernel that string can be spoofed; `cat /proc/version` shows the real one. Whether KRILIKD already runs: `cat /sys/kernel/krilikd/caps` in a root shell (the file exists only on KRILIKD). The two 6.12 builds differ by sublevel, take the one that matches. On a **13R** take the `OnePlus13R` file, never the OnePlus 12 one. Flash the AnyKernel3 ZIP for **your** device with a kernel flasher (Kernel Flasher, Horizon, or recovery) — see [installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md).
3. Reboot, install the **KernelSU-Next manager** from this release, then the **NoMount** and **VPN Hide** modules if you use them.
4. **No Root kernel (OnePlus 15R, Magisk):** flash the `NoRoot` ZIP the same way and reboot, then install or patch **Magisk** as usual. Do not install the KernelSU-Next manager for it.
5. For the exec gate: install **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — it arms the gate on its own; nothing to configure.

> [!WARNING]
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover. All builds have been built and checked in CI; the author has not booted these exact builds yet, and the 13R kernel has not been booted on any phone yet.

### 🔗 Links

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md) · [Telegram](https://t.me/KRILIKD)

---

## 🇷🇺 Русский

### ⚡ KRILIKD — KernelSU-Next 33764 со встроенной поддержкой SUSFS v2.4.0

GKI-ядра для **OnePlus** с **KernelSU-Next**, **SUSFS** и **KRILIKD exec gate**, сделанные для совместной работы с [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) и [KriZygisk](https://github.com/krilikd-factory/KriZygisk). Это те же файлы, что опубликованы в [Telegram-группе ASB](https://t.me/KRILIKD).

**Новое:** все шесть ядер и менеджер пересобраны на **KernelSU-Next v3.4.2 (version code 33764)**. Набор функций тот же, что в прошлом релизе (33762); изменения пришли от разработчиков компонентов.

- **KernelSU-Next 33764** (16 коммитов). Поддержка SUSFS v2.4.0 теперь встроена в сам KernelSU-Next, и SUSFS может работать вместе со сборкой LKM. Оптимизированы пометка путей, перехват системных вызовов и обнаружение Zygote; сканирование списка приложений (throne tracker) вынесено в отдельный поток ядра и больше не выполняется в контексте вызывающего процесса. Также: совместимость с Samsung KDP/RKP и поддержка первичной настройки AOSP. Ядро и менеджер собраны из одного коммита, поэтому ставьте менеджер из этого релиза.
- **SUSFS v2.4.0** — один коммит синхронизации (upstream и список символов); версия та же, наша проверка совместимости KernelSU-Next и SUSFS пройдена.
- **DroidSpaces** — 15 коммитов: исправления приложения и демона, тулчейн Debian 13, BusyBox собирается из исходников.
- **Патчи KRILIKD** (exec gate, BORE + ADIOS, Re-Kernel, ASB wakeup blocker, SDP 900 мА и остальные) не менялись и чисто легли на новую базу. Исходники ядра, NoMount, Baseband Guard, AnyKernel3, USB Arsenal, Re-Kernel и VPN Hide те же, что в 33762.

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 собрано в CI — прошлые сборки 6.12.69 работают на OnePlus 15 автора, эту он ещё не прошивал |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 собрано в CI — загрузку проверьте у себя |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI — прошлые сборки 6.6.118 загружались на Ace 6 с Android 17 (логи пользователя 02–06.12) |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | 🧪 собрано в CI, на устройстве не подтверждено. **Только OnePlus 12**: на Ace 5 / 13R не загружается |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), исходники OnePlus | 🧪 собрано в CI, на телефоне ещё не проверено |
| **OnePlus 15R — без root** | `6.12.69-android16` (2026-03), без root | 🧪 собрано в CI — для Magisk: прошить ядро, затем поставить Magisk |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 | 6.1 OnePlus 13R | 6.12.69 без root |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33764) | ✅ | ✅ | ✅ | ✅ | — (Magisk) |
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
| `6.12.69-…-NoRoot-KRILIKD-AnyKernel3.zip` | Ядро OnePlus 15R **без root**, для Magisk |
| `KernelSU_Next_v3.4.2-…_33764-release.apk` | Менеджер KernelSU-Next, тот же version code, что у ядер (не для ядра без root) |
| `NoMount-Metamodule-v2.3.1-….zip` | Метамодуль NoMount (ставится через менеджер) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Компаньон встроенного VPN Hide (`vpnhide-kmod` поверх **не** ставить) |
| `SHA256SUMS.txt` | Контрольные суммы всех файлов |

### 🛠 Установка

1. **Сохраните стоковый `boot` / `init_boot`** и держите способ восстановления (fastboot или ПК).
2. Посмотрите версию ядра: `uname -r` (Настройки → О телефоне → ядро) на стоковом ядре. На телефоне с KRILIKD или другим ядром с SUSFS эта строка может быть подменена; настоящую показывает `cat /proc/version`. Стоит ли уже KRILIKD: `cat /sys/kernel/krilikd/caps` в root-оболочке (файл есть только у KRILIKD). Две сборки 6.12 различаются подверсией, берите совпадающую. На **13R** берите файл с `OnePlus13R`, а не ядро для OnePlus 12. Прошейте AnyKernel3 ZIP **для своего** устройства через Kernel Flasher, Horizon или recovery — см. [установку](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md).
3. Перезагрузитесь, поставьте **менеджер KernelSU-Next** из этого релиза, затем модули **NoMount** и **VPN Hide**, если пользуетесь ими.
4. **Ядро без root (OnePlus 15R, Magisk):** прошейте ZIP с `NoRoot` так же и перезагрузитесь, затем установите или пропатчите **Magisk** как обычно. Менеджер KernelSU-Next для него не нужен.
5. Для exec gate установите **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — он сам включает шлюз, настраивать ничего не нужно.

> [!WARNING]
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить. Все сборки собраны и проверены в CI; именно эти сборки автор ещё не загружал, а ядро для 13R пока не загружалось ни на одном телефоне.

### 🔗 Ссылки

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Установка](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md) · [Telegram](https://t.me/KRILIKD)

---

<sub>Built on the work of Android Common Kernel / GKI, OnePlusOSS kernel sources, Wild Kernels, KernelSU, KernelSU-Next, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>
