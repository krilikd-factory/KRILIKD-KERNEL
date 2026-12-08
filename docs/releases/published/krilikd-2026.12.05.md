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

### 🆕 What changed since [krilikd-2026.12.04](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.04)

- 🆕 New kernel family: 6.12 · 2025-09

| | Component | Was | Now | Changes | Kernels |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root manager in the kernel | `a0915d2` | [`bcece1a`](https://github.com/pershoot/KernelSU-Next/compare/a0915d206d41e3bb6ea1dd1fb2ccd7191e7edb48...bcece1a0da3cdc634633983c6662afb6e374a512) | 9 commits | 6.12 · 6.6 · 6.1 |
| 🛡 | **SUSFS** · root hiding | `6fad341` | [`eb82180`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/6fad341f99050199f34c523ab0605e0a6395f0e6...eb82180cc3dac1c7496c0b277ab0df4cfc1d779d) | 1 commit | 6.12 |
| 🛡 | **SUSFS** · root hiding | `4f03042` | [`58c8f25`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/4f030429ac86e832948578010e163ff07914a321...58c8f2585cb6c7d790d254cb72cf939c23ef978e) | 1 commit | 6.6 |
| 🛡 | **SUSFS** · root hiding | `662d50f` | [`6d4da32`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/662d50f09ab71ff570279ee8869460b703b74ed3...6d4da32f5c429585e237b7bcbaca3086681488af) | 1 commit | 6.1 |
| 🧱 | **Baseband Guard** · partition write guard | `48d9fde` | [`028ff7f`](https://github.com/vc-teahouse/Baseband-guard/compare/48d9fdea643bcb41d204541400e9d8656b97a54f...028ff7fd509e2104596da7cc1ef8e6ce2a0c9082) | see compare | 6.12 |
| 📦 | **DroidSpaces** · containers | `624c9c5` | [`e2d58ff`](https://github.com/ravindu644/Droidspaces-OSS/compare/624c9c55c59a7187f84ec8bb6d01865d46506024...e2d58ff86338f84baf5e5ece80bb740642354c80) | 16 commits | 6.12 · 6.6 · 6.1 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 9 commits</summary>

- `bcece1a` kernel: susfs: Implement coexistence with LKM variant
- `38aa1d1` kernel: setup: Update owner/repo
- `2695e09` kernel: setup: Add support for AOSP
- `5a17c3b` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `e977e20` kernel: kbuild: Use strip for CONFIG conditional checks
- `3af7134` kernel: apk_sign: Allow for more signature pairs
- `0a95bec` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `44bb313` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `e30209a` kernel: susfs (v2.4.0): Introduce SuSFS

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 1 commit</summary>

- `eb82180` kernel & KernelSU: Refactor KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 1 commit</summary>

- `58c8f25` kernel & KernelSU: Refactor KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 1 commit</summary>

- `6d4da32` kernel & KernelSU: Refactor KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS

</details>

<details>
<summary>📦 <b>DroidSpaces</b> — 16 commits</summary>

- `e2d58ff` fix: let other containers reach an IPv6 port forward
- `9565dd1` fix: tell the uplink MASQUERADE apart from a port forward's in the probe
- `7a270f0` docs: add Xiaomi Mi 9 Pro 5G (crux) to Non-GKI devices (#412)
- `204ef97` fix: bound the retries of a failed IPv6 port forward
- `8fcc5bc` fix: stop the route monitor reinstalling port forwards on iptables-nft
- `5152e8b` feat: add IPv6 port forwarding (tcp6/udp6) (#404)
- `0a9e83f` fix: show the app a pinned container's CPU usage against its own cores
- `4466d97` tests: wait for the rebooted container to take a command
- `7f7895a` fix: a reboot from inside a container keeps the config it booted with
- `72c8f14` app: ask before leaving the edit screen with unsaved changes
- `1ff3a64` app: pin a container to cores
- `ca87377` cgroup: pin a container to CPUs with --cpuset-cpus
- … and 4 — [full list](https://github.com/ravindu644/Droidspaces-OSS/compare/624c9c55c59a7187f84ec8bb6d01865d46506024...e2d58ff86338f84baf5e5ece80bb740642354c80)

</details>

Unchanged: AnyKernel3, Kernel source, NoMount, Re-Kernel, USB Arsenal, VPN Hide, kernel_patches.


### ⚡ KRILIKD — now with OnePlus 15R / Ace 6T on 6.12.38

GKI kernels for **OnePlus**, built with **KernelSU-Next**, **SUSFS** and the **KRILIKD exec gate**, made to work together with [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) and [KriZygisk](https://github.com/krilikd-factory/KriZygisk). These are the same files that were published in the [ASB Telegram group](https://t.me/KRILIKD).

**New:** a fourth build, `6.12.38-android16` (2025-09), for the **OnePlus 15R / Ace 6T** firmware that runs that kernel. It carries the full 6.12 feature set: BORE and the ASB wakeup blocker were ported to this sublevel.

### 📱 Builds

| Device | Kernel | Status |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 built in CI — the previous 6.12 build runs on the author's phone, this one is not flashed yet |
| **OnePlus 15R / Ace 6T** 🆕 | `6.12.38-android16` (2025-09) | 🧪 built in CI — new, nobody has booted it yet |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 built in CI — check that it boots on yours |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: do not flash this ZIP.** OnePlus 12: boot not confirmed. |

### 🧩 What is inside

| | Feature | 6.12.69 · 6.12.38 | 6.6 | 6.1 |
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
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 15R / Ace 6T (firmware on 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Kernel for Ace 6 |
| `6.1.157-…-KRILIKD-AnyKernel3.zip` | Kernel for OnePlus 12. ⚠️ **Ace 5 / OnePlus 13R: do not flash this ZIP.** OnePlus 12: boot not confirmed. |
| `KernelSU_Next_v3.4.2-403-…_33758-release.apk` | KernelSU-Next manager, the same version code as the kernels |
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

[Build run 6.12.69](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47559542253) · [Build run 6.12.38](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47561563044) · [Build run 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47559544394) · [Build run 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47559542120) · [Features](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/KRILIKD)

---

## 🇷🇺 Русский

### 🆕 Что изменилось с [krilikd-2026.12.04](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.04)

- 🆕 Новое семейство ядер: 6.12 · 2025-09

| | Компонент | Было | Стало | Изменения | Ядра |
|:-:|---|---|---|---|---|
| 🔑 | **KernelSU-Next** · root в ядре | `a0915d2` | [`bcece1a`](https://github.com/pershoot/KernelSU-Next/compare/a0915d206d41e3bb6ea1dd1fb2ccd7191e7edb48...bcece1a0da3cdc634633983c6662afb6e374a512) | 9 коммитов | 6.12 · 6.6 · 6.1 |
| 🛡 | **SUSFS** · скрытие root | `6fad341` | [`eb82180`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/6fad341f99050199f34c523ab0605e0a6395f0e6...eb82180cc3dac1c7496c0b277ab0df4cfc1d779d) | 1 коммит | 6.12 |
| 🛡 | **SUSFS** · скрытие root | `4f03042` | [`58c8f25`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/4f030429ac86e832948578010e163ff07914a321...58c8f2585cb6c7d790d254cb72cf939c23ef978e) | 1 коммит | 6.6 |
| 🛡 | **SUSFS** · скрытие root | `662d50f` | [`6d4da32`](https://gitlab.com/simonpunk/susfs4ksu/-/compare/662d50f09ab71ff570279ee8869460b703b74ed3...6d4da32f5c429585e237b7bcbaca3086681488af) | 1 коммит | 6.1 |
| 🧱 | **Baseband Guard** · защита разделов | `48d9fde` | [`028ff7f`](https://github.com/vc-teahouse/Baseband-guard/compare/48d9fdea643bcb41d204541400e9d8656b97a54f...028ff7fd509e2104596da7cc1ef8e6ce2a0c9082) | см. сравнение | 6.12 |
| 📦 | **DroidSpaces** · контейнеры | `624c9c5` | [`e2d58ff`](https://github.com/ravindu644/Droidspaces-OSS/compare/624c9c55c59a7187f84ec8bb6d01865d46506024...e2d58ff86338f84baf5e5ece80bb740642354c80) | 16 коммитов | 6.12 · 6.6 · 6.1 |

<details>
<summary>🔑 <b>KernelSU-Next</b> — 9 коммитов</summary>

- `bcece1a` kernel: susfs: Implement coexistence with LKM variant
- `38aa1d1` kernel: setup: Update owner/repo
- `2695e09` kernel: setup: Add support for AOSP
- `5a17c3b` kernel/userspace/manager: kbuild/build/gradle: Omit this repo's changes
- `e977e20` kernel: kbuild: Use strip for CONFIG conditional checks
- `3af7134` kernel: apk_sign: Allow for more signature pairs
- `0a95bec` kernel: throne_tracker: offload to kthread (https://github.com/tiann/KernelSU/pull/2632)
- `44bb313` kernel: susfs: Optimize path flagging, syscalls and Zygote detection
- `e30209a` kernel: susfs (v2.4.0): Introduce SuSFS

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 1 коммит</summary>

- `eb82180` kernel & KernelSU: Refactor KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 1 коммит</summary>

- `58c8f25` kernel & KernelSU: Refactor KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS

</details>

<details>
<summary>🛡 <b>SUSFS</b> — 1 коммит</summary>

- `6d4da32` kernel & KernelSU: Refactor KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS

</details>

<details>
<summary>📦 <b>DroidSpaces</b> — 16 коммитов</summary>

- `e2d58ff` fix: let other containers reach an IPv6 port forward
- `9565dd1` fix: tell the uplink MASQUERADE apart from a port forward's in the probe
- `7a270f0` docs: add Xiaomi Mi 9 Pro 5G (crux) to Non-GKI devices (#412)
- `204ef97` fix: bound the retries of a failed IPv6 port forward
- `8fcc5bc` fix: stop the route monitor reinstalling port forwards on iptables-nft
- `5152e8b` feat: add IPv6 port forwarding (tcp6/udp6) (#404)
- `0a9e83f` fix: show the app a pinned container's CPU usage against its own cores
- `4466d97` tests: wait for the rebooted container to take a command
- `7f7895a` fix: a reboot from inside a container keeps the config it booted with
- `72c8f14` app: ask before leaving the edit screen with unsaved changes
- `1ff3a64` app: pin a container to cores
- `ca87377` cgroup: pin a container to CPUs with --cpuset-cpus
- … и ещё 4 — [весь список](https://github.com/ravindu644/Droidspaces-OSS/compare/624c9c55c59a7187f84ec8bb6d01865d46506024...e2d58ff86338f84baf5e5ece80bb740642354c80)

</details>

Без изменений: AnyKernel3, Kernel source, NoMount, Re-Kernel, USB Arsenal, VPN Hide, kernel_patches.


### ⚡ KRILIKD — теперь и OnePlus 15R / Ace 6T на 6.12.38

GKI-ядра для **OnePlus** с **KernelSU-Next**, **SUSFS** и **KRILIKD exec gate**, сделанные для совместной работы с [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) и [KriZygisk](https://github.com/krilikd-factory/KriZygisk). Это те же файлы, что опубликованы в [Telegram-группе ASB](https://t.me/KRILIKD).

**Новое:** четвёртая сборка `6.12.38-android16` (2025-09) для прошивок **OnePlus 15R / Ace 6T** на этом ядре. В ней полный набор функций 6.12: BORE и ASB wakeup blocker портированы на эту подверсию.

### 📱 Сборки

| Устройство | Ядро | Статус |
|---|---|---|
| **OnePlus 15 / 15R** | `6.12.69-android16` (2026-03) | 🧪 собрано в CI — прошлая сборка 6.12 работает у автора, эту он ещё не прошивал |
| **OnePlus 15R / Ace 6T** 🆕 | `6.12.38-android16` (2025-09) | 🧪 собрано в CI — новая, её ещё никто не загружал |
| **Ace 6** | `6.6.118-android15` (2026-01) | 🧪 собрано в CI — загрузку проверьте у себя |
| **OnePlus 12** | `6.1.157-android14` (2025-12) | ⚠️ **Ace 5 / OnePlus 13R: не прошивать этот ZIP.** OnePlus 12: загрузка не подтверждена. |

### 🧩 Что внутри

| | Функция | 6.12.69 · 6.12.38 | 6.6 | 6.1 |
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
| `6.12.38-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 15R / Ace 6T (прошивка на 6.12.38) |
| `6.6.118-…-KRILIKD-AnyKernel3.zip` | Ядро для Ace 6 |
| `6.1.157-…-KRILIKD-AnyKernel3.zip` | Ядро для OnePlus 12. ⚠️ **Ace 5 / OnePlus 13R: не прошивать этот ZIP.** OnePlus 12: загрузка не подтверждена. |
| `KernelSU_Next_v3.4.2-403-…_33758-release.apk` | Менеджер KernelSU-Next, тот же version code, что у ядер |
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

[Сборка 6.12.69](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47559542253) · [Сборка 6.12.38](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47561563044) · [Сборка 6.6](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47559544394) · [Сборка 6.1](https://github.com/krilikd-factory/KRILIKD-kernel/actions/runs/47559542120) · [Функции](https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/docs/features.md) · [Telegram](https://t.me/KRILIKD)

---

<sub>Built on the work of Android Common Kernel / GKI, Wild Kernels, KernelSU, KernelSU-Next, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE, ADIOS and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>



---
Build attestations of these files (made in the original repository): `attestations.jsonl`.
Check a file with `gh attestation verify <file> --bundle attestations.jsonl --owner krilikd-factory`.

