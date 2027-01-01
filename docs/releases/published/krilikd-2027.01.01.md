<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/SukiSU_Nova-v3.0.1-16a34a?style=for-the-badge" alt="SukiSU Nova 3.0.1">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/NoMount-v2.4.1_·_923-7c3aed?style=for-the-badge" alt="NoMount v2.4.1 build 923">
  <img src="https://img.shields.io/badge/BORE-7.0.6_everywhere-15803d?style=for-the-badge" alt="BORE 7.0.6 in every kernel">
  <img src="https://img.shields.io/badge/FAIR-6.12_·_6.6_·_6.1-e11d48?style=for-the-badge" alt="FAIR scheduler on 6.12, 6.6 and 6.1">
  <img src="https://img.shields.io/badge/BORE_%2B_ADIOS-all_kernels-dc2626?style=for-the-badge" alt="BORE and ADIOS in every kernel">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### 🆕 What changed since [krilikd-2026.12.31.3](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/tag/krilikd-2026.12.31.3)

External components and the feature set are the same. What changed inside the kernels is listed under "New" below.


### ⚡ KRILIKD — shorter suspend, fewer memory stalls, BORE 7.0.6 everywhere

GKI kernels for **OnePlus**, built with **SukiSU Nova** instead of KernelSU-Next, **SUSFS** and the **KRILIKD exec gate**. SukiSU Nova is the new name of SukiSU Ultra, so the kernel files still carry `SukiSU-Ultra` in their names.

**This release stands beside the KernelSU-Next one and does not replace it.** The kernels with KernelSU-Next, and the No Root kernel for Magisk, are in [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**New** compared with [krilikd-2026.12.31.3](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.31.3):

- **Shorter suspend and resume.** Each time the phone falls asleep or wakes up, the kernel no longer does extra work on tasks that are already frozen and on queues that are never frozen. Google measured about 4.5 ms and 0.7 ms per cycle on a Pixel 9.
- **Fewer stalls when memory is short.** When there is no large contiguous block, the kernel takes the memory in parts at once, and the app does not wait for the cleanup.
- **No false memory-pressure signals.** A single app group held at its own limit no longer looks like a shortage in the whole system.
- **BORE 7.0.6 on 6.12 too** (it was 7.0.0). It rates tasks that wait for storage and newly started processes more precisely. The 6.6 and 6.1 kernels already had this version.
- **Binder memory leak fixed** on 6.12: when two threads put in the same buffer page at once, that page was never freed.
- **ASB recognises FAIR at once.** The kernel now names FAIR in its own feature list, `/sys/kernel/krilikd/caps`. The scheduler itself has not changed.

| Kernel | Vulnerabilities closed | Other fixes |
|---|:-:|:-:|
| `6.12.69` OnePlus 15 / 15R | 22 | 8 |
| `6.12.38` OnePlus 15R / Ace 6T | 26 | 10 |
| `6.6.118` OnePlus 13 / 13T / Ace 6 | 21 | 8 |
| `6.1.157` OnePlus 12, AOSP GKI | 17 | 8 |
| `6.1.157` OnePlus 12 / 13R / Ace 5, OnePlus source | 28 | 11 |

The full list of fixes is in [security-fixes](https://github.com/krilikd-factory/KRILIKD-kernel/tree/main/.github/actions/security-fixes). Everything from the previous release stays, including the closed vulnerabilities. All seven kernels are new files.

The manager and the modules have not changed. If you already use SukiSU Nova 3.0.1 with the previous release, flash the kernel only. The 3.0.0 manager does not work with these kernels.

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03), BORE + ADIOS **+ FAIR** | ✅ built and checked in CI |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09), BORE + ADIOS **+ FAIR** | ✅ built and checked in CI |
| **OnePlus 13 / 13T / Ace 6** | `6.6.118-android15` (2026-01), **BORE + ADIOS + FAIR** | ✅ built and checked in CI. One kernel for the three phones on the Snapdragon 8 Elite |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, AOSP GKI | ✅ built and checked in CI. **OnePlus 12 only**: does not boot on Ace 5 / 13R |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, **OnePlus source** (13R branch, same board) | ✅ built and checked in CI — the second option if the GKI build above does not suit it |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, OnePlus source | ✅ built and checked in CI |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, OnePlus source (13R branch) | ✅ built and checked in CI |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (both) | 6.1 OnePlus 13R · Ace 5 |
|---|---|:-:|:-:|:-:|:-:|
| 🔑 | **SukiSU Nova** v3.0.1, driver 35207 (`c776d8ab`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (build 923) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (built-in) · **Ptrace** and **Unicode** leak fixes | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — blocks unauthorized writes to critical partitions | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · **DroidSpaces** containers | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — USB gadget and ISO/CD-ROM modes | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| 🩹 | **Security fixes** from Linux stable and Android | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | **BORE** scheduler | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 |
| 🗄 | **ADIOS** I/O scheduler | ✅ 3.3.0 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 |
| 🏁 | **FAIR** (Sultan sched/fair + 16 ms PELT) | ✅ | ✅ | ✅ | ✅ |
| 🧮 | Small **kernfs** writes without allocation · unbound **RCU** workers | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (empty by default) | ✅ | ✅ | ✅ | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — USB data-port charging limit 500 → 900 mA | ✅ | — | — | — |

### 📦 Files

| File | What it is |
|---|---|
| `6.12.69-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15 / 15R |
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

### 🆕 Что изменилось с [krilikd-2026.12.31.3](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/tag/krilikd-2026.12.31.3)

Внешние компоненты и набор функций те же. Что изменилось в самих ядрах, перечислено ниже, в разделе «Новое».


### ⚡ KRILIKD — быстрее сон, меньше пауз из-за памяти, BORE 7.0.6 везде

GKI-ядра для **OnePlus** с **SukiSU Nova** вместо KernelSU-Next, с **SUSFS** и **KRILIKD exec gate**. SukiSU Nova — новое имя SukiSU Ultra, поэтому в именах файлов ядер осталось `SukiSU-Ultra`.

**Этот релиз стоит рядом с релизом на KernelSU-Next и не заменяет его.** Ядра с KernelSU-Next и ядро без root для Magisk — в [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**Новое** по сравнению с [krilikd-2026.12.31.3](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.31.3):

- **Быстрее засыпание и пробуждение.** При каждом засыпании и пробуждении ядро больше не тратит время на уже замороженные задачи и на очереди, которые не замораживаются. На Pixel 9 Google намерила выигрыш около 4,5 и 0,7 мс за раз.
- **Меньше пауз при нехватке памяти.** Если большого цельного куска памяти нет, ядро сразу берёт её частями, и приложение не ждёт уборки.
- **Нет ложных сигналов о нехватке памяти.** Группа приложений, упёршаяся в собственный лимит, больше не выглядит как нехватка во всей системе.
- **BORE 7.0.6 и на 6.12** (был 7.0.0). Он точнее оценивает задачи, которые ждут накопитель, и только что запущенные процессы. В ядрах 6.6 и 6.1 эта версия уже была.
- **Исправлена утечка памяти в binder** на 6.12: если два потока одновременно подставляли одну и ту же страницу буфера, она никогда не освобождалась.
- **ASB сразу узнаёт FAIR.** Ядро теперь само называет FAIR в списке своих функций, `/sys/kernel/krilikd/caps`. Сам планировщик не изменился.

| Ядро | Закрыто уязвимостей | Другие исправления |
|---|:-:|:-:|
| `6.12.69` OnePlus 15 / 15R | 22 | 8 |
| `6.12.38` OnePlus 15R / Ace 6T | 26 | 10 |
| `6.6.118` OnePlus 13 / 13T / Ace 6 | 21 | 8 |
| `6.1.157` OnePlus 12, AOSP GKI | 17 | 8 |
| `6.1.157` OnePlus 12 / 13R / Ace 5, исходники OnePlus | 28 | 11 |

Полный список исправлений — в [security-fixes](https://github.com/krilikd-factory/KRILIKD-kernel/tree/main/.github/actions/security-fixes). Всё из прошлого релиза на месте, включая закрытые уязвимости. Все семь ядер — новые файлы.

Менеджер и модули не изменились. Если у вас уже стоит SukiSU Nova 3.0.1 с прошлым релизом, прошейте только ядро. Менеджер 3.0.0 с этими ядрами не работает.

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03), BORE + ADIOS **+ FAIR** | ✅ собрано и проверено в CI |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09), BORE + ADIOS **+ FAIR** | ✅ собрано и проверено в CI |
| **OnePlus 13 / 13T / Ace 6** | `6.6.118-android15` (2026-01), **BORE + ADIOS + FAIR** | ✅ собрано и проверено в CI. Одно ядро для трёх телефонов на Snapdragon 8 Elite |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, AOSP GKI | ✅ собрано и проверено в CI. **Только OnePlus 12**: на Ace 5 / 13R не загружается |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, **исходники OnePlus** (ветка 13R, тот же борт) | ✅ собрано и проверено в CI — второй вариант, если GKI-сборка выше не подошла |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, исходники OnePlus | ✅ собрано и проверено в CI |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), **BORE + ADIOS + FAIR**, исходники OnePlus (ветка 13R) | ✅ собрано и проверено в CI |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (оба) | 6.1 OnePlus 13R · Ace 5 |
|---|---|:-:|:-:|:-:|:-:|
| 🔑 | **SukiSU Nova** v3.0.1, driver 35207 (`c776d8ab`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (сборка 923) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (встроенный) · исправления утечек **Ptrace** и **Unicode** | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — запрет несанкционированной записи в критичные разделы | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · контейнеры **DroidSpaces** | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — режимы USB-гаджета и ISO/CD-ROM | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| 🩹 | **Исправления безопасности** из Linux stable и Android | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | Планировщик **BORE** | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 |
| 🗄 | I/O-планировщик **ADIOS** | ✅ 3.3.0 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 | ✅ 4.0.0-rc1 |
| 🏁 | **FAIR** (Sultan sched/fair + PELT 16 мс) | ✅ | ✅ | ✅ | ✅ |
| 🧮 | Мелкие записи **kernfs** без выделения памяти · потоки **RCU** без привязки к ядру | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (по умолчанию пустой) | ✅ | ✅ | ✅ | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — лимит зарядки от USB-порта данных 500 → 900 мА | ✅ | — | — | — |

### 📦 Файлы

| Файл | Что это |
|---|---|
| `6.12.69-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15 / 15R |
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

### 🧩 Works with · Работает вместе с

| | Latest · Последний | Tested with this release · Проверено с этим релизом |
|:---|:---|:---|
| ⚡ **AutoSystemBoost** | [releases/latest](https://github.com/krilikd-factory/AutoSystemBoost/releases/latest) | — |
| 🧬 **KriZygisk** | [releases/latest](https://github.com/krilikd-factory/KriZygisk/releases/latest) | — |

💬 [Kernel topic · Тема ядра](https://t.me/KRILIKD/3042): the same files and test builds · те же файлы и тестовые сборки

🐞 **Bug · Ошибка:** ASB WebUI → Logs → Send logs · Логи → Отправить логи (or a diagnostic report and `console-ramoops` · или журнал диагностики и `console-ramoops`) → [@KRILIKD_AI](https://t.me/KRILIKD_AI) privately · в личку; then an [issue](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) with the log number · затем задача с номером лога. Never attach logs to an issue · логи в задачу не прикладывайте ([log privacy](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md)).

---

<sub>Built on the work of Android Common Kernel / GKI, OnePlusOSS kernel sources, Wild Kernels, KernelSU, SukiSU Nova, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE and ADIOS (6.6 and 6.1 ports by Bouteillepleine), the vulnerability backports collected by Bouteillepleine, Sultan's sched/fair, PELT, kernfs and RCU work, fixes from Linux and the Android Common Kernel, and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>

