<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/SukiSU_Nova-v3.0.1-16a34a?style=for-the-badge" alt="SukiSU Nova 3.0.1">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/NoMount-v2.4.1_·_922-7c3aed?style=for-the-badge" alt="NoMount v2.4.1 build 922">
  <img src="https://img.shields.io/badge/FAIR-6.12.69-e11d48?style=for-the-badge" alt="FAIR scheduler on 6.12.69">
  <img src="https://img.shields.io/badge/BORE_%2B_ADIOS-all_kernels-dc2626?style=for-the-badge" alt="BORE and ADIOS in every kernel">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### ⚡ KRILIKD — BORE and ADIOS in every kernel, SukiSU Nova 3.0.1

GKI kernels for **OnePlus**, built with **SukiSU Nova** instead of KernelSU-Next, **SUSFS** and the **KRILIKD exec gate**. SukiSU Nova is the new name of SukiSU Ultra, so the kernel files still carry `SukiSU-Ultra` in their names.

**This release stands beside the KernelSU-Next one and does not replace it.** The kernels with KernelSU-Next, and the No Root kernel for Magisk, are in [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**New** compared with [krilikd-2026.12.31](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.31):

- **BORE is on by default in every kernel.** Until now only the 6.12 kernels had it. The OnePlus 13 / 13T / Ace 6 (`6.6.118`) and the OnePlus 12, 13R and Ace 5 (`6.1.157`) get BORE 7.0.6, in the port by [Bouteillepleine](https://github.com/Bouteillepleine/kernel_patches). BORE gives short, interactive work precedence over long background load.
- **It can be turned off without flashing.** `echo 0 > /proc/sys/kernel/sched_bore` in a root shell, `1` turns it on again. After a reboot it is on.
- **ADIOS in every kernel.** The I/O scheduler was missing on the OnePlus 13 / 13T / Ace 6, OnePlus 12, 13R and Ace 5. They get ADIOS 4.0.0-rc1, in a port by the same author. It is built in but not forced: `cat /sys/block/sda/queue/scheduler` lists it, `echo adios > /sys/block/sda/queue/scheduler` in a root shell selects it until the reboot.
- **Re-Kernel and the ASB wakeup blocker** are now in the 6.6 and 6.1 kernels too. The blocker list is empty until you fill it.
- **KriZygisk sockets are hidden from `/proc/net/unix`** on 6.6 and 6.1, as on 6.12.
- **OnePlus 13 confirmed.** The `6.6.118` kernel of the previous release boots on a OnePlus 13, and recovery and fastbootd work.

The two 6.12 kernels are the same files as in the previous release. If you have one of them, there is nothing to flash. SukiSU, SUSFS, NoMount, VPN Hide, Baseband Guard and DroidSpaces were already at their newest versions.

Install the 3.0.1 manager from this release together with the kernel. The 3.0.0 manager does not work with these kernels.

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03), BORE + ADIOS **+ FAIR** | ✅ built and checked in CI, boots on a OnePlus 15 |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09), BORE + ADIOS | ✅ built and checked in CI |
| **OnePlus 13 / 13T / Ace 6** | `6.6.118-android15` (2026-01), **BORE + ADIOS** | ✅ built and checked in CI. One kernel for the three phones on the Snapdragon 8 Elite |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, AOSP GKI | ✅ built and checked in CI. **OnePlus 12 only**: does not boot on Ace 5 / 13R |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, **OnePlus source** (13R branch, same board) | ✅ built and checked in CI — the second option if the GKI build above does not suit it |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, OnePlus source | ✅ built and checked in CI |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, OnePlus source (13R branch) | ✅ built and checked in CI |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (both) | 6.1 OnePlus 13R · Ace 5 |
|---|---|:-:|:-:|:-:|:-:|
| 🔑 | **SukiSU Nova** v3.0.1, driver 35207 (`c776d8ab`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (build 922) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (built-in) · **Ptrace** and **Unicode** leak fixes | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — blocks unauthorized writes to critical partitions | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · **DroidSpaces** containers | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — USB gadget and ISO/CD-ROM modes | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | **BORE** scheduler | ✅ 7.0.0 | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 |
| 🗄 | **ADIOS** I/O scheduler | ✅ 3.3.0 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 |
| 🏁 | **FAIR** (Sultan sched/fair + 16 ms PELT) | ✅ 6.12.69 · — 6.12.38 | — | — | — |
| 🧮 | Small **kernfs** writes without allocation · unbound **RCU** workers | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (empty by default) | ✅ | ✅ | ✅ | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — USB data-port charging limit 500 → 900 mA | ✅ | — | — | — |

### 📦 Files

| File | What it is |
|---|---|
| `6.12.69-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15 / 15R (with FAIR) |
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15R / Ace 6T (firmware on 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 13, 13T and Ace 6 |
| `6.1.157-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 12 only**, AOSP GKI |
| `6.1.157-…-SukiSU-Ultra-OnePlus12-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 12 only**, **from OnePlus sources** |
| `6.1.157-…-SukiSU-Ultra-OnePlus13R-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus 13R** (OnePlus source) |
| `6.1.157-…-SukiSU-Ultra-Ace5-KRILIKD-AnyKernel3.zip` | Kernel for **OnePlus Ace 5** (OnePlus source) |
| `SukiSU_Nova_v3.0.1_…-release.apk` | SukiSU Nova manager 3.0.1, the authors' own build and signature |
| `NoMount-Metamodule-v2.4.1-….zip` | NoMount metamodule from the same commit as the kernels (install in the manager) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Companion for the built-in VPN Hide (do **not** add `vpnhide-kmod` on top) |
| `SHA256SUMS.txt` | Checksums of every file above |

### 🛠 Install

1. **Back up your stock `boot` / `init_boot`** and keep a way to restore it (fastboot or a PC).
2. Check the kernel version: `uname -r` (Settings → About → kernel) on the stock kernel. On a phone with KRILIKD or another SUSFS kernel that string can be spoofed; `cat /proc/version` shows the real one. Whether KRILIKD already runs: `cat /sys/kernel/krilikd/caps` in a root shell (the file exists only on KRILIKD). The two 6.12 builds differ by sublevel, take the one that matches. On a **13R** take the `OnePlus13R` file, on an **Ace 5** the `Ace5` file, never a OnePlus 12 one. **On a OnePlus 12** start with the AOSP GKI file (no `OnePlus12` in the name); the `OnePlus12` file is the OnePlus-source build to try instead if that one does not suit the phone. Flash the AnyKernel3 ZIP for **your** device with a kernel flasher (Kernel Flasher, Horizon, or recovery) — see [installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md).
3. Install the **SukiSU Nova 3.0.1 manager** from this release over the old one, reboot, then the **NoMount** and **VPN Hide** modules if you use them.
4. For the exec gate: install **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — it arms the gate on its own; nothing to configure.

> [!WARNING]
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover.

### 🔗 Links

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md) · [Telegram](https://t.me/KRILIKD)

---

## 🇷🇺 Русский

### ⚡ KRILIKD — BORE и ADIOS во всех ядрах, SukiSU Nova 3.0.1

GKI-ядра для **OnePlus** с **SukiSU Nova** вместо KernelSU-Next, с **SUSFS** и **KRILIKD exec gate**. SukiSU Nova — новое имя SukiSU Ultra, поэтому в именах файлов ядер осталось `SukiSU-Ultra`.

**Этот релиз стоит рядом с релизом на KernelSU-Next и не заменяет его.** Ядра с KernelSU-Next и ядро без root для Magisk — в [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**Новое** по сравнению с [krilikd-2026.12.31](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.31):

- **BORE включён по умолчанию во всех ядрах.** Раньше он был только в ядрах 6.12. OnePlus 13 / 13T / Ace 6 (`6.6.118`) и OnePlus 12, 13R, Ace 5 (`6.1.157`) получили BORE 7.0.6 в переносе [Bouteillepleine](https://github.com/Bouteillepleine/kernel_patches). BORE отдаёт коротким интерактивным задачам приоритет перед долгой фоновой нагрузкой.
- **Его можно выключить без перепрошивки.** `echo 0 > /proc/sys/kernel/sched_bore` в root-оболочке, `1` включает снова. После перезагрузки он опять включён.
- **ADIOS во всех ядрах.** На OnePlus 13 / 13T / Ace 6, OnePlus 12, 13R и Ace 5 этого планировщика ввода-вывода не было. Теперь там ADIOS 4.0.0-rc1 в переносе того же автора. Он встроен, но не навязан: `cat /sys/block/sda/queue/scheduler` показывает его в списке, `echo adios > /sys/block/sda/queue/scheduler` в root-оболочке включает до перезагрузки.
- **Re-Kernel и ASB wakeup blocker** теперь есть и в ядрах 6.6 и 6.1. Список блокировщика пуст, пока вы его не заполните.
- **Сокеты KriZygisk скрыты из `/proc/net/unix`** и на 6.6 и 6.1, как на 6.12.
- **OnePlus 13 подтверждён.** Ядро `6.6.118` из прошлого релиза загружается на OnePlus 13, рекавери и fastbootd работают.

Два ядра 6.12 — те же файлы, что и в прошлом релизе. Если у вас стоит одно из них, прошивать ничего не нужно. SukiSU, SUSFS, NoMount, VPN Hide, Baseband Guard и DroidSpaces уже были на новейших версиях.

Ставьте менеджер 3.0.1 из этого релиза вместе с ядром. Менеджер 3.0.0 с этими ядрами не работает.

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03), BORE + ADIOS **+ FAIR** | ✅ собрано и проверено в CI, загружается на OnePlus 15 |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09), BORE + ADIOS | ✅ собрано и проверено в CI |
| **OnePlus 13 / 13T / Ace 6** | `6.6.118-android15` (2026-01), **BORE + ADIOS** | ✅ собрано и проверено в CI. Одно ядро для трёх телефонов на Snapdragon 8 Elite |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, AOSP GKI | ✅ собрано и проверено в CI. **Только OnePlus 12**: на Ace 5 / 13R не загружается |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, **исходники OnePlus** (ветка 13R, тот же борт) | ✅ собрано и проверено в CI — второй вариант, если GKI-сборка выше не подошла |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, исходники OnePlus | ✅ собрано и проверено в CI |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), **BORE + ADIOS**, исходники OnePlus (ветка 13R) | ✅ собрано и проверено в CI |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (оба) | 6.1 OnePlus 13R · Ace 5 |
|---|---|:-:|:-:|:-:|:-:|
| 🔑 | **SukiSU Nova** v3.0.1, driver 35207 (`c776d8ab`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (сборка 922) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (встроенный) · исправления утечек **Ptrace** и **Unicode** | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — запрет несанкционированной записи в критичные разделы | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · контейнеры **DroidSpaces** | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — режимы USB-гаджета и ISO/CD-ROM | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | Планировщик **BORE** | ✅ 7.0.0 | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 |
| 🗄 | I/O-планировщик **ADIOS** | ✅ 3.3.0 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 |
| 🏁 | **FAIR** (Sultan sched/fair + PELT 16 мс) | ✅ 6.12.69 · — 6.12.38 | — | — | — |
| 🧮 | Мелкие записи **kernfs** без выделения памяти · потоки **RCU** без привязки к ядру | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (по умолчанию пустой) | ✅ | ✅ | ✅ | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — лимит зарядки от USB-порта данных 500 → 900 мА | ✅ | — | — | — |

### 📦 Файлы

| Файл | Что это |
|---|---|
| `6.12.69-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15 / 15R (с FAIR) |
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15R / Ace 6T (прошивка на 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 13, 13T и Ace 6 |
| `6.1.157-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Ядро **только для OnePlus 12**, AOSP GKI |
| `6.1.157-…-SukiSU-Ultra-OnePlus12-KRILIKD-AnyKernel3.zip` | Ядро **только для OnePlus 12**, **из исходников OnePlus** |
| `6.1.157-…-SukiSU-Ultra-OnePlus13R-KRILIKD-AnyKernel3.zip` | Ядро для **OnePlus 13R** (исходники OnePlus) |
| `6.1.157-…-SukiSU-Ultra-Ace5-KRILIKD-AnyKernel3.zip` | Ядро для **OnePlus Ace 5** (исходники OnePlus) |
| `SukiSU_Nova_v3.0.1_…-release.apk` | Менеджер SukiSU Nova 3.0.1, сборка и подпись авторов |
| `NoMount-Metamodule-v2.4.1-….zip` | Метамодуль NoMount из того же коммита, что и ядра (ставится через менеджер) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Компаньон встроенного VPN Hide (`vpnhide-kmod` поверх **не** ставить) |
| `SHA256SUMS.txt` | Контрольные суммы всех файлов |

### 🛠 Установка

1. **Сохраните стоковый `boot` / `init_boot`** и держите способ восстановления (fastboot или ПК).
2. Посмотрите версию ядра: `uname -r` (Настройки → О телефоне → ядро) на стоковом ядре. На телефоне с KRILIKD или другим ядром с SUSFS эта строка может быть подменена; настоящую показывает `cat /proc/version`. Стоит ли уже KRILIKD: `cat /sys/kernel/krilikd/caps` в root-оболочке (файл есть только у KRILIKD). Две сборки 6.12 различаются подверсией, берите совпадающую. На **13R** берите файл с `OnePlus13R`, на **Ace 5** — файл с `Ace5`, и ни то ни другое — для OnePlus 12. **На OnePlus 12** начинайте с AOSP-файла GKI (без `OnePlus12` в имени); файл с `OnePlus12` — сборка из исходников OnePlus, её пробуют взамен, если первая телефону не подошла. Прошейте AnyKernel3 ZIP **для своего** устройства через Kernel Flasher, Horizon или recovery — см. [установку](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md).
3. Поставьте **менеджер SukiSU Nova 3.0.1** из этого релиза поверх старого, перезагрузитесь, затем модули **NoMount** и **VPN Hide**, если пользуетесь ими.
4. Для exec gate установите **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — он сам включает шлюз, настраивать ничего не нужно.

> [!WARNING]
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить.

### 🔗 Ссылки

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Установка](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md) · [Telegram](https://t.me/KRILIKD)

---

<sub>Built on the work of Android Common Kernel / GKI, OnePlusOSS kernel sources, Wild Kernels, KernelSU, SukiSU Nova, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE and ADIOS (6.6 and 6.1 ports by Bouteillepleine), Sultan's sched/fair, PELT, kernfs and RCU work, and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>
