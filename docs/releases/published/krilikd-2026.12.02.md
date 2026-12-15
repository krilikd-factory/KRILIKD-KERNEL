<p align="center">
  <img src="https://raw.githubusercontent.com/krilikd-factory/KRILIKD-kernel/main/docs/assets/banner.png" alt="KRILIKD Kernel" width="90%">
</p>

<p align="center">
  <b>🇬🇧 <a href="#-english">English</a></b> · <b>🇷🇺 <a href="#-русский">Русский</a></b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/KernelSU_Next-v3.4.2_·_33756-16a34a?style=for-the-badge" alt="KernelSU-Next 33756">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-0f766e?style=for-the-badge" alt="SUSFS">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### ⚡ KRILIKD — the first GitHub release

GKI kernels for **OnePlus**, built with **KernelSU-Next**, **SUSFS** and the **KRILIKD exec gate**, made to work together with [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) and [KriZygisk](https://github.com/krilikd-factory/KriZygisk). These are the same files that were published in the [ASB Telegram group](https://t.me/AutoSystemBoost).

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | ✅ installed and running on the author's phone |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI — check that it boots on yours |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: do not flash this ZIP.** OnePlus 12: boot not confirmed. |

### 🧩 What is inside

| | Feature | 6.12 | 6.6 | 6.1 |
|---|---|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33756) | ✅ | ✅ | ✅ |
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
| `KernelSU_Next_v3.4.2-401-…_33756-release.apk` | KernelSU-Next manager, the same version code as the kernels |
| `NoMount-Metamodule-v2.3.1-….zip` | NoMount metamodule (install in the manager) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Companion for the built-in VPN Hide (do **not** add `vpnhide-kmod` on top) |
| `SHA256SUMS.txt` | Checksums of every file above |

### 🛠 Install

1. **Back up your stock `boot` / `init_boot`** and keep a way to restore it (fastboot or a PC).
2. Flash the AnyKernel3 ZIP for **your** device with a kernel flasher (Kernel Flasher, Horizon, or recovery) — see [installation](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/installation.md).
3. Reboot, install the **KernelSU-Next manager** from this release, then the **NoMount** and **VPN Hide** modules if you use them.
4. For the exec gate: install **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — it arms the gate on its own; nothing to configure.

> [!WARNING]
> A kernel is the lowest layer of the system. Flash only the build for your device and firmware branch, keep your stock image, and do not flash on a phone you cannot recover. 6.6 and 6.1 have been built and checked in CI but not booted by the author.

### 🔗 Links

[Build run 6.12](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/46908198164) · [Build run 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/46908199782) · [Build run 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/46908203050) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/AutoSystemBoost)

---

## 🇷🇺 Русский

### ⚡ KRILIKD — первый релиз на GitHub

GKI-ядра для **OnePlus** с **KernelSU-Next**, **SUSFS** и **KRILIKD exec gate**, сделанные для совместной работы с [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) и [KriZygisk](https://github.com/krilikd-factory/KriZygisk). Это те же файлы, что опубликованы в [Telegram-группе ASB](https://t.me/AutoSystemBoost).

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | ✅ установлено и работает у автора |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI — загрузку проверьте у себя |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: не прошивать этот ZIP.** OnePlus 12: загрузка не подтверждена. |

### 🧩 Что внутри

| | Функция | 6.12 | 6.6 | 6.1 |
|---|---|:-:|:-:|:-:|
| 🔑 | **KernelSU-Next** v3.4.2 (version code 33756) | ✅ | ✅ | ✅ |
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
| `KernelSU_Next_v3.4.2-401-…_33756-release.apk` | Менеджер KernelSU-Next, тот же version code, что у ядер |
| `NoMount-Metamodule-v2.3.1-….zip` | Метамодуль NoMount (ставится через менеджер) |
| `VPNHide-Builtin-Module-v1.3.1-….zip` | Компаньон встроенного VPN Hide (`vpnhide-kmod` поверх **не** ставить) |
| `SHA256SUMS.txt` | Контрольные суммы всех файлов |

### 🛠 Установка

1. **Сохраните стоковый `boot` / `init_boot`** и держите способ восстановления (fastboot или ПК).
2. Прошейте AnyKernel3 ZIP **для своего** устройства через Kernel Flasher, Horizon или recovery — см. [установку](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/README.ru.md).
3. Перезагрузитесь, поставьте **менеджер KernelSU-Next** из этого релиза, затем модули **NoMount** и **VPN Hide**, если пользуетесь ими.
4. Для exec gate установите **[KriZygisk](https://github.com/krilikd-factory/KriZygisk)** — он сам включает шлюз, настраивать ничего не нужно.

> [!WARNING]
> Ядро — самый нижний слой системы. Прошивайте только сборку для своего устройства и ветки прошивки, сохраните стоковый образ и не прошивайте телефон, который не сможете восстановить. 6.6 и 6.1 собраны и проверены в CI, но автор их не загружал.

### 🔗 Ссылки

[Сборка 6.12](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/46908198164) · [Сборка 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/46908199782) · [Сборка 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/46908203050) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/AutoSystemBoost)

---

<sub>Built on the work of Android Common Kernel / GKI, Wild Kernels, KernelSU, KernelSU-Next, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>


