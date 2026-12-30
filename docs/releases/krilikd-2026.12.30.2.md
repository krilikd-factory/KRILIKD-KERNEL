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
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### ⚡ KRILIKD — SukiSU Nova with the 3.0.1 driver

GKI kernels for **OnePlus**, built with **SukiSU Nova** instead of KernelSU-Next, **SUSFS** and the **KRILIKD exec gate**. SukiSU Nova is the new name of SukiSU Ultra, so the kernel files still carry `SukiSU-Ultra` in their names.

**This release stands beside the KernelSU-Next one and does not replace it.** The kernels with KernelSU-Next, and the No Root kernel for Magisk, are in [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**New** compared with [krilikd-2026.12.30.1](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30.1):

- **The driver is the one for SukiSU Nova 3.0.1, interface version 7.** Upstream's branch for built-in kernels with SUSFS stopped in November at interface 6. KRILIKD brings the newer driver changes over from `main` (`4d2be92`): policy notifications, larger manager certificates, steadier package tracking. The driver reports `35198`.
- **The kernel and the manager go together.** These kernels need the 3.0.1 manager from this release. The 3.0.0 manager does not work with them, and the 3.0.1 manager does not work with the kernels of krilikd-2026.12.30.1.
- **No more false safe mode.** A volume key held during boot was counted as several presses and could switch safe mode on. Only separate presses count now.
- **SELinux hiding gives one answer.** Apps saw policy number 1 in one place and the real one in another; both now agree.
- **NoMount `v2.4.1`, build 922 (`8ec44f4`)**, up from 918. Install the module from this release together with the kernel.

Not in these kernels: the KRILIKD timing fix for SELinux hiding, which is written for KernelSU-Next and does not fit the SukiSU source.

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03), **+ FAIR** | 🧪 built in CI, not booted with this driver yet |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09), BORE + ADIOS | 🧪 built in CI, not booted with this driver yet |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI, not booted with this driver yet |
| **OnePlus 12** | `6.1.157-android14` (2025-12), AOSP GKI | 🧪 built in CI, not booted with this driver yet. **OnePlus 12 only**: does not boot on Ace 5 / 13R |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **OnePlus source** (13R branch, same board) | 🧪 built in CI, not booted with this driver yet — the second option if the GKI build above does not suit it |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), OnePlus source | 🧪 built in CI, not booted with this driver yet |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), OnePlus source (13R branch) | 🧪 built in CI, not booted with this driver yet |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (both) | 6.1 OnePlus 13R · Ace 5 |
|---|---|:-:|:-:|:-:|:-:|
| 🔑 | **SukiSU Nova** v3.0.1, interface 7 (`4bec532` + `4d2be92`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (build 922) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (built-in) · **Ptrace** and **Unicode** leak fixes | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — blocks unauthorized writes to critical partitions | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · **DroidSpaces** containers | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — USB gadget and ISO/CD-ROM modes | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | **BORE** scheduler + **ADIOS** I/O scheduler | ✅ | — | — | — |
| 🏁 | **FAIR** (Sultan sched/fair + 16 ms PELT) | ✅ 6.12.69 · — 6.12.38 | — | — | — |
| 🧮 | Small **kernfs** writes without allocation · unbound **RCU** workers | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (empty by default) | ✅ | — | — | — |
| ⚡ | **OPLUS SDP 900 mA** — USB data-port charging limit 500 → 900 mA | ✅ | — | — | — |

### 📦 Files

| File | What it is |
|---|---|
| `6.12.69-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15 / 15R (with FAIR) |
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15R / Ace 6T (firmware on 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Kernel for Ace 6 |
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
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover. All builds have been built and checked in CI; at publication none of them had been booted on a phone yet. The OnePlus 12 build from OnePlus sources has never been booted on a OnePlus 12 by anyone — treat it as a test.

### 🔗 Links

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md) · [Telegram](https://t.me/KRILIKD)

---

## 🇷🇺 Русский

### ⚡ KRILIKD — SukiSU Nova с драйвером 3.0.1

GKI-ядра для **OnePlus** с **SukiSU Nova** вместо KernelSU-Next, с **SUSFS** и **KRILIKD exec gate**. SukiSU Nova — новое имя SukiSU Ultra, поэтому в именах файлов ядер осталось `SukiSU-Ultra`.

**Этот релиз стоит рядом с релизом на KernelSU-Next и не заменяет его.** Ядра с KernelSU-Next и ядро без root для Magisk — в [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**Новое** по сравнению с [krilikd-2026.12.30.1](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30.1):

- **Драйвер от SukiSU Nova 3.0.1, версия интерфейса 7.** Ветка авторов для встраивания в ядро вместе с SUSFS остановилась в ноябре на интерфейсе 6. KRILIKD перенёс новые правки драйвера из ветки `main` (`4d2be92`): уведомления о правах приложений, сертификаты менеджера большего размера, более надёжное отслеживание пакетов. Драйвер показывает `35198`.
- **Ядро и менеджер ставятся вместе.** Этим ядрам нужен менеджер 3.0.1 из этого релиза. Менеджер 3.0.0 с ними не работает, а менеджер 3.0.1 не работает с ядрами krilikd-2026.12.30.1.
- **Нет ложного безопасного режима.** Удержание громкости при загрузке считалось за несколько нажатий и могло включить безопасный режим. Теперь считаются только отдельные нажатия.
- **Скрытие SELinux отвечает одинаково.** Приложения видели номер политики 1 в одном месте и настоящий в другом, теперь они совпадают.
- **NoMount `v2.4.1`, сборка 922 (`8ec44f4`)**, была 918. Модуль ставьте из этого же релиза вместе с ядром.

Чего в этих ядрах нет: исправления KRILIKD для времени ответа при скрытии SELinux. Оно написано для KernelSU-Next и к коду SukiSU не подходит.

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03), **+ FAIR** | 🧪 собрано в CI, с этим драйвером ещё не загружалось |
| **OnePlus 15R / Ace 6T** | `6.12.38-android16` (2025-09), BORE + ADIOS | 🧪 собрано в CI, с этим драйвером ещё не загружалось |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI, с этим драйвером ещё не загружалось |
| **OnePlus 12** | `6.1.157-android14` (2025-12), AOSP GKI | 🧪 собрано в CI, с этим драйвером ещё не загружалось. **Только OnePlus 12**: на Ace 5 / 13R не загружается |
| **OnePlus 12** | `6.1.157-android14` (2025-12), **исходники OnePlus** (ветка 13R, тот же борт) | 🧪 собрано в CI, с этим драйвером ещё не загружалось — второй вариант, если GKI-сборка выше не подошла |
| **OnePlus 13R** | `6.1.157-android14` (2025-12), исходники OnePlus | 🧪 собрано в CI, с этим драйвером ещё не загружалось |
| **OnePlus Ace 5** | `6.1.157-android14` (2025-12), исходники OnePlus (ветка 13R) | 🧪 собрано в CI, с этим драйвером ещё не загружалось |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 OnePlus 12 (оба) | 6.1 OnePlus 13R · Ace 5 |
|---|---|:-:|:-:|:-:|:-:|
| 🔑 | **SukiSU Nova** v3.0.1, interface 7 (`4bec532` + `4d2be92`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (сборка 922) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (встроенный) · исправления утечек **Ptrace** и **Unicode** | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — запрет несанкционированной записи в критичные разделы | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · контейнеры **DroidSpaces** | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — режимы USB-гаджета и ISO/CD-ROM | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | Планировщик **BORE** + I/O-планировщик **ADIOS** | ✅ | — | — | — |
| 🏁 | **FAIR** (Sultan sched/fair + PELT 16 мс) | ✅ 6.12.69 · — 6.12.38 | — | — | — |
| 🧮 | Мелкие записи **kernfs** без выделения памяти · потоки **RCU** без привязки к ядру | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (по умолчанию пустой) | ✅ | — | — | — |
| ⚡ | **OPLUS SDP 900 mA** — лимит зарядки от USB-порта данных 500 → 900 мА | ✅ | — | — | — |

### 📦 Файлы

| Файл | Что это |
|---|---|
| `6.12.69-…-SukiSU-Ultra-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15 / 15R (с FAIR) |
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15R / Ace 6T (прошивка на 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Ядро для Ace 6 |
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
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить. Все сборки собраны и проверены в CI; на момент публикации ни одну из них ещё не загружали на телефоне. Сборку для OnePlus 12 из исходников OnePlus на OnePlus 12 не загружал ещё никто — считайте её пробной.

### 🔗 Ссылки

[Exec gate](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/krilikd-exec-gate.md) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Установка](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md) · [Telegram](https://t.me/KRILIKD)

---

<sub>Built on the work of Android Common Kernel / GKI, OnePlusOSS kernel sources, Wild Kernels, KernelSU, SukiSU Nova, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS, Sultan's sched/fair, PELT, kernfs and RCU work, and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>
