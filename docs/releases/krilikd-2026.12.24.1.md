<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/KernelSU_Next-v3.4.2_·_33768-16a34a?style=for-the-badge" alt="KernelSU-Next 33768">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/NoMount-v2.4.0_·_dev_895-7c3aed?style=for-the-badge" alt="NoMount v2.4.0 dev 895">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### ⚡ KRILIKD — newer NoMount from its development branch

GKI kernels for **OnePlus**, built with **KernelSU-Next**, **SUSFS** and the **KRILIKD exec gate**, made to work together with [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) and [KriZygisk](https://github.com/krilikd-factory/KriZygisk).

**New** since [krilikd-2026.12.24](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.24) (the full list with commits is in the table below):

- **NoMount is now taken from its development branch** (commit `3c8e224`, version 895 instead of 880). It is 15 commits ahead of the stable branch, 11 of them in the kernel part.
- **Folders with replaced files are read with less work**: fewer passes over the same list, and programs that jump inside the list get the right place.
- **Rules for separate apps** cover isolated processes and the full range of app IDs more reliably.
- **Replaced files report their size and read position correctly** after their size changes or an app jumps to another place.
- **Lookup errors are no longer taken for "no such file".** For example, a short lack of memory could make a file look absent.
- **Install the NoMount module from this release together with the kernel**: both are built from the same commit.
- **Two KernelSU-Next managers in the files**: the regular one and the spoofed one (another package name). Install either.

Nothing else differs from the previous release: KernelSU-Next 33768, SUSFS, the sleep changes and the rest are the same. If you do not use NoMount, there is no need to update.

<!-- krilikd:changes:en -->

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | ✅ boots on the author's OnePlus 15 — this exact file |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 built in CI — check that it boots on yours |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI — earlier 6.6.118 builds booted on an Ace 6 with Android 17 (user logs 02–06.12) |
| **OnePlus 12** | `6.1.157-android14` (2025-12), AOSP GKI | 🧪 built in CI, not confirmed on a device. **OnePlus 12 only**: does not boot on Ace 5 / 13R |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **OnePlus source** (13R branch, same board) | 🧪 built in CI, **not tried on a OnePlus 12** — the second option if the GKI build above does not suit it |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), OnePlus source | 🧪 built in CI with the 13R boot fix; an earlier build boots on a OnePlus 13R (user report) |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), OnePlus source (13R branch) | 🧪 built in CI, not confirmed on a phone yet |
| **OnePlus 15R — No Root** | `6.12.69-android16` (2026-03), no root | 🧪 built in CI — for Magisk: flash, then install Magisk |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (both) | 6.1 OnePlus 13R · Ace 5 | 6.12.69 No Root |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33768) | ✅ | ✅ | ✅ | ✅ | — (Magisk) |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ | — |
| 📂 | **NoMount** v2.4.0 (development build 895) | ✅ | ✅ | ✅ | ✅ | ✅ |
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
| `6.1.157-…-KernelSU-Next-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 12 only**, AOSP GKI |
| `6.1.157-…-KernelSU-Next-OnePlus12-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 12 only**, **from OnePlus sources** |
| `6.1.157-…-KernelSU-Next-OnePlus13R-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 13R** (OnePlus source) |
| `6.1.157-…-KernelSU-Next-Ace5-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus Ace 5** (OnePlus source) |
| `6.12.69-…-NoRoot-KRILIKD-AnyKernel3.zip` | OnePlus 15R kernel **without root**, for Magisk |
| `KernelSU_Next_v3.4.2-…_33768-release.apk` | KernelSU-Next manager, the same version code as the kernels (not for the No Root kernel) |
| `KernelSU_Next_v3.4.2-…-spoofed_33768-release.apk` | The same manager under another package name. Install **one** of the two |
| `NoMount-Metamodule-v2.4.0-….zip` | NoMount metamodule from the same commit as the kernels (install in the manager) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Companion for the built-in VPN Hide (do **not** add `vpnhide-kmod` on top) |
| `SHA256SUMS.txt` | Checksums of every file above |

### 🛠 Install

1. **Back up your stock `boot` / `init_boot`** and keep a way to restore it (fastboot or a PC).
2. Check the kernel version: `uname -r` (Settings → About → kernel) on the stock kernel. On a phone with KRILIKD or another SUSFS kernel that string can be spoofed; `cat /proc/version` shows the real one. Whether KRILIKD already runs: `cat /sys/kernel/krilikd/caps` in a root shell (the file exists only on KRILIKD). The two 6.12 builds differ by sublevel, take the one that matches. On a **13R** take the `OnePlus13R` file, on an **Ace 5** the `Ace5` file, never a OnePlus 12 one. **On a OnePlus 12** start with the AOSP GKI file (no `OnePlus12` in the name); the `OnePlus12` file is the OnePlus-source build to try instead if that one does not suit the phone. Flash the AnyKernel3 ZIP for **your** device with a kernel flasher (Kernel Flasher, Horizon, or recovery) — see [installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md).
3. Reboot, install the **KernelSU-Next manager** from this release, then the **NoMount** and **VPN Hide** modules if you use them.
4. **No Root kernel (OnePlus 15R, Magisk):** flash the `NoRoot` ZIP the same way and reboot, then install or patch **Magisk** as usual. Do not install the KernelSU-Next manager for it.
5. For the exec gate: install **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — it arms the gate on its own; nothing to configure.

> [!WARNING]
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover. All builds have been built and checked in CI; only the 6.12.69 KernelSU-Next kernel has been booted by the author, on a OnePlus 15. The OnePlus 12 build from OnePlus sources has never been booted on a OnePlus 12 by anyone — treat it as a test.

### 🔗 Links

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md) · [Telegram](https://t.me/KRILIKD)

---

## 🇷🇺 Русский

### ⚡ KRILIKD — свежий NoMount из ветки разработки

GKI-ядра для **OnePlus** с **KernelSU-Next**, **SUSFS** и **KRILIKD exec gate**, сделанные для совместной работы с [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) и [KriZygisk](https://github.com/krilikd-factory/KriZygisk).

**Новое** по сравнению с [krilikd-2026.12.24](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.24) (полный список с коммитами — в таблице ниже):

- **NoMount взят из ветки разработки** (коммит `3c8e224`, версия 895 вместо 880). Она впереди стабильной на 15 коммитов, 11 из них — в части ядра.
- **Папки с подменёнными файлами читаются с меньшими затратами**: один и тот же список обходится меньше раз, а программы, которые переходят внутри списка, попадают в верное место.
- **Правила для отдельных приложений** надёжнее работают с изолированными процессами и со всем диапазоном номеров приложений.
- **Подменённые файлы верно сообщают размер и место чтения** после изменения размера и перехода к другому месту файла.
- **Ошибка поиска больше не выглядит как «файла нет».** Например, из-за короткой нехватки памяти файл мог показаться отсутствующим.
- **Модуль NoMount ставьте из этого же релиза вместе с ядром**: они собраны из одного коммита.
- **Два менеджера KernelSU-Next в файлах**: обычный и spoofed (другое имя пакета). Ставьте любой из них.

Больше от прошлого релиза ничего не отличается: KernelSU-Next 33768, SUSFS, правки сна и остальное те же. Если вы не пользуетесь NoMount, обновляться не обязательно.

<!-- krilikd:changes:ru -->

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | ✅ загружается на OnePlus 15 автора — именно этот файл |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09) | 🧪 собрано в CI — загрузку проверьте у себя |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI — прошлые сборки 6.6.118 загружались на Ace 6 с Android 17 (логи пользователя 02–06.12) |
| **OnePlus 12** | `6.1.157-android14` (2025-12), AOSP GKI | 🧪 собрано в CI, на устройстве не подтверждено. **Только OnePlus 12**: на Ace 5 / 13R не загружается |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **исходники OnePlus** (ветка 13R, тот же борт) | 🧪 собрано в CI, **на OnePlus 12 не пробовалось** — второй вариант, если GKI-сборка выше не подошла |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), исходники OnePlus | 🧪 собрано в CI с исправлением загрузки 13R; прошлая сборка загружается на OnePlus 13R (отчёт пользователя) |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), исходники OnePlus (ветка 13R) | 🧪 собрано в CI, на телефоне ещё не проверено |
| **OnePlus 15R — без root** | `6.12.69-android16` (2026-03), без root | 🧪 собрано в CI — для Magisk: прошить ядро, затем поставить Magisk |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (оба) | 6.1 OnePlus 13R · Ace 5 | 6.12.69 без root |
|---|---|:-:|:-:|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33768) | ✅ | ✅ | ✅ | ✅ | — (Magisk) |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ | — |
| 📂 | **NoMount** v2.4.0 (сборка 895 из ветки разработки) | ✅ | ✅ | ✅ | ✅ | ✅ |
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
| `6.1.157-…-KernelSU-Next-KRILIKD-AnyKernel3.zip` | Ядро **только для OnePlus 12**, AOSP GKI |
| `6.1.157-…-KernelSU-Next-OnePlus12-KRILIKD-AnyKernel3.zip` | Ядро **только для OnePlus 12**, **из исходников OnePlus** |
| `6.1.157-…-KernelSU-Next-OnePlus13R-KRILIKD-AnyKernel3.zip` | Ядро для **OnePlus 13R** (исходники OnePlus) |
| `6.1.157-…-KernelSU-Next-Ace5-KRILIKD-AnyKernel3.zip` | Ядро для **OnePlus Ace 5** (исходники OnePlus) |
| `6.12.69-…-NoRoot-KRILIKD-AnyKernel3.zip` | Ядро OnePlus 15R **без root**, для Magisk |
| `KernelSU_Next_v3.4.2-…_33768-release.apk` | Менеджер KernelSU-Next, тот же version code, что у ядер (не для ядра без root) |
| `KernelSU_Next_v3.4.2-…-spoofed_33768-release.apk` | Тот же менеджер под другим именем пакета (spoofed). Ставьте **один** из двух |
| `NoMount-Metamodule-v2.4.0-….zip` | Метамодуль NoMount из того же коммита, что и ядра (ставится через менеджер) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Компаньон встроенного VPN Hide (`vpnhide-kmod` поверх **не** ставить) |
| `SHA256SUMS.txt` | Контрольные суммы всех файлов |

### 🛠 Установка

1. **Сохраните стоковый `boot` / `init_boot`** и держите способ восстановления (fastboot или ПК).
2. Посмотрите версию ядра: `uname -r` (Настройки → О телефоне → ядро) на стоковом ядре. На телефоне с KRILIKD или другим ядром с SUSFS эта строка может быть подменена; настоящую показывает `cat /proc/version`. Стоит ли уже KRILIKD: `cat /sys/kernel/krilikd/caps` в root-оболочке (файл есть только у KRILIKD). Две сборки 6.12 различаются подверсией, берите совпадающую. На **13R** берите файл с `OnePlus13R`, на **Ace 5** — файл с `Ace5`, и ни то ни другое — для OnePlus 12. **На OnePlus 12** начинайте с AOSP-файла GKI (без `OnePlus12` в имени); файл с `OnePlus12` — сборка из исходников OnePlus, её пробуют взамен, если первая телефону не подошла. Прошейте AnyKernel3 ZIP **для своего** устройства через Kernel Flasher, Horizon или recovery — см. [установку](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md).
3. Перезагрузитесь, поставьте **менеджер KernelSU-Next** из этого релиза, затем модули **NoMount** и **VPN Hide**, если пользуетесь ими.
4. **Ядро без root (OnePlus 15R, Magisk):** прошейте ZIP с `NoRoot` так же и перезагрузитесь, затем установите или пропатчите **Magisk** как обычно. Менеджер KernelSU-Next для него не нужен.
5. Для exec gate установите **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — он сам включает шлюз, настраивать ничего не нужно.

> [!WARNING]
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить. Все сборки собраны и проверены в CI; автор загружал только ядро 6.12.69 с KernelSU-Next, на OnePlus 15. Сборку для OnePlus 12 из исходников OnePlus на OnePlus 12 не загружал ещё никто — считайте её пробной.

### 🔗 Ссылки

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Установка](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md) · [Telegram](https://t.me/KRILIKD)

---

<sub>Built on the work of Android Common Kernel / GKI, OnePlusOSS kernel sources, Wild Kernels, KernelSU, KernelSU-Next, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>
