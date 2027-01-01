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
  <img src="https://img.shields.io/badge/BORE-7.1.0_·_7.0.6-15803d?style=for-the-badge" alt="BORE 7.1.0 on 6.12, 7.0.6 on 6.6 and 6.1">
  <img src="https://img.shields.io/badge/FAIR-6.12_·_6.6_·_6.1-e11d48?style=for-the-badge" alt="FAIR scheduler on 6.12, 6.6 and 6.1">
  <img src="https://img.shields.io/badge/BORE_%2B_ADIOS-all_kernels-dc2626?style=for-the-badge" alt="BORE and ADIOS in every kernel">
  <img src="https://img.shields.io/badge/EXEC_GATE-KriZygisk-0ea5e9?style=for-the-badge" alt="Exec gate">
  <img src="https://img.shields.io/badge/PAGE_SIZE-4K-f59e0b?style=for-the-badge" alt="4K">
</p>

---

## 🇬🇧 English

### ⚡ KRILIKD — anti-rollback guard, and 900 mA from a computer on every phone

GKI kernels for **OnePlus**, built with **SukiSU Nova** instead of KernelSU-Next, **SUSFS** and the **KRILIKD exec gate**. SukiSU Nova is the new name of SukiSU Ultra, so the kernel files still carry `SukiSU-Ultra` in their names.

**This release stands beside the KernelSU-Next one and does not replace it.** The kernels with KernelSU-Next, and the No Root kernel for Magisk, are in [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**New** compared with [krilikd-2027.01.01.3](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2027.01.01.3):

- **Anti-rollback guard in all seven kernels.** OnePlus added a call that lets the running system burn a one-time mark into the chip, and after that older firmware no longer boots. The kernel now answers this one call itself and does not pass it on. The firmware's own modules stay stock.
  - It is for the running system only. It does not bring back a mark that is already burned, and it does not cover a mark that the boot loader burns.
  - OnePlus's published sources have this call for OnePlus 13 and 13R. The published source for OnePlus 15 does not have it; the guard is in its kernels all the same.
  - State: lines `arb=on` and `arb_blocked=N` in `/sys/kernel/krilikd/caps`. To turn it off: boot parameter `krilikd_arb=0`.
- **Charging from a computer's USB port at up to 900 mA now on 6.6 and 6.1 too**, it was on 6.12 only. OnePlus 13 has its own stock limit (2250 mW instead of 2500), and the original driver silently skipped such phones. Ours raises any lower limit and never lowers one. State: `/proc/sdp900ma`; to turn it off: boot parameter `oplus_sdp_900ma=0`.

**Who needs it:** first of all OnePlus 13, 13T, Ace 6, 12, 13R and Ace 5, which get both changes. On OnePlus 15, 15R and Ace 6T only the guard is new.

Already in the earlier releases and kept here:

- The `bpf` security module works on 6.12.69 and 6.12.38, and Baseband Guard has its own place beside it.
- The newest SukiSU Nova driver (`6ab9d653`, 1 January 2027), eight commits by its authors. They are not on the project's GitHub yet, so the kernel carries them as a patch; the newest commit has the author's valid signature. What they bring:
  - **SELinux rules from modules are read back in full.** After a module added rules, the kernel kept the old size of the policy, and reading it could fail.
  - **SELinux hiding is steadier.** If a hook cannot be set at the first try, the original function is no longer lost, and the status file opens with all of the kernel's own locks.
  - **The root log tells more.** Real time instead of time since boot, and each `su` call with its result.
- CVE-2026-146208 closed in all seven kernels. A new network socket could inherit a lock that was already taken. The next request for the owner of that socket then held a CPU core forever, and the phone froze.
- BORE 7.1.0 on 6.12, a testing version (it was 7.0.6). An app that Android froze in the background no longer gets a clean record: after a heavy load it does not push ahead of the app on the screen. The 6.6 and 6.1 kernels already do this in their 7.0.6. The author's monitoring file `/proc/bore` is left out, because every app could see it.
- ADIOS 4.0.0-rc1 on 6.12, a testing version (it was 3.3.0). Storage is now shared fairly between apps, so one app that writes a lot does not hold back the reads of the others. The 6.6 and 6.1 kernels already had it. ADIOS is still built in but not forced.

**What is stable and what is testing**

| Component | 6.12.69 · 6.12.38 | 6.6 · 6.1 | State |
|---|---|---|---|
| Anti-rollback guard | ✅ 🆕 | ✅ 🆕 | 🧪 Testing: our own code, first release |
| USB charging up to 900 mA | ✅ | ✅ 🆕 | 🟢 6.12 · 🧪 first release on 6.6 and 6.1 |
| `bpf` security module | ✅ | 6.6: ✅ · 6.1: not part of this kernel | 🟢 Stable |
| SukiSU Nova driver | 35207, `6ab9d653` | 35207, `6ab9d653` | 🟡 Fresh: the authors' commits after 3.0.1, not in a numbered release yet |
| SukiSU Nova manager | 3.0.1 | 3.0.1 | 🟢 Stable |
| CVE-2026-146208 fix | ✅ | ✅ | 🟢 Stable: accepted into Linux |
| BORE | 7.1.0 | 7.0.6 | 🧪 7.1.0 is testing · 🟢 7.0.6 is stable |
| ADIOS | 4.0.0-rc1 | 4.0.0-rc1 | 🧪 Testing, a release candidate |
| NoMount | 2.4.1, build 923 | 2.4.1, build 923 | 🟡 Fresh: the development branch |

🟢 stable · 🟡 newer than the last numbered release · 🧪 the author calls it testing. 🆕 is new in this release.

To switch a testing part off without flashing, in a root shell until the next reboot: `echo 0 > /proc/sys/kernel/sched_bore` turns BORE off, `cat /sys/block/sda/queue/scheduler` shows the storage schedulers and `echo none > /sys/block/sda/queue/scheduler` leaves ADIOS.

| Kernel | Vulnerabilities closed | Other fixes |
|---|:-:|:-:|
| `6.12.69` OnePlus 15 / 15R | 23 | 8 |
| `6.12.38` OnePlus 15R / Ace 6T | 27 | 10 |
| `6.6.118` OnePlus 13 / 13T / Ace 6 | 22 | 8 |
| `6.1.157` OnePlus 12, AOSP GKI | 18 | 8 |
| `6.1.157` OnePlus 12 / 13R / Ace 5, OnePlus source | 29 | 11 |

The full list of fixes is in [security-fixes](https://github.com/krilikd-factory/KRILIKD-kernel/tree/main/.github/actions/security-fixes). Everything from the previous release stays, including the closed vulnerabilities. All seven kernels are new builds.

The manager and the modules have not changed. If you already use SukiSU Nova 3.0.1, flash the kernel only. The 3.0.0 manager does not work with these kernels.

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
| 🔑 | **SukiSU Nova** v3.0.1, driver 35207 (`6ab9d653`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (build 923) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (built-in) · **Ptrace** and **Unicode** leak fixes | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — blocks unauthorized writes to critical partitions | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · **DroidSpaces** containers | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — USB gadget and ISO/CD-ROM modes | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| 🩹 | **Security fixes** from Linux stable and Android | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | **BORE** scheduler | 🧪 7.1.0 | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 |
| 🗄 | **ADIOS** I/O scheduler | 🧪 4.0.0-rc1 | 🧪 4.0.0-rc1 | 🧪 4.0.0-rc1 | 🧪 4.0.0-rc1 |
| 🏁 | **FAIR** (Sultan sched/fair + 16 ms PELT) | ✅ | ✅ | ✅ | ✅ |
| 🧮 | Small **kernfs** writes without allocation · unbound **RCU** workers | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (empty by default) | ✅ | ✅ | ✅ | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — USB data-port charging limit 500 → 900 mA | ✅ | ✅ 🆕 | ✅ 🆕 | ✅ 🆕 |
| 🛡️ | **Anti-rollback guard** — the running system cannot burn the rollback mark | ✅ 🆕 | ✅ 🆕 | ✅ 🆕 | ✅ 🆕 |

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

### ⚡ KRILIKD — защита от запрета отката и 900 мА от компьютера на всех телефонах

GKI-ядра для **OnePlus** с **SukiSU Nova** вместо KernelSU-Next, с **SUSFS** и **KRILIKD exec gate**. SukiSU Nova — новое имя SukiSU Ultra, поэтому в именах файлов ядер осталось `SukiSU-Ultra`.

**Этот релиз стоит рядом с релизом на KernelSU-Next и не заменяет его.** Ядра с KernelSU-Next и ядро без root для Magisk — в [krilikd-2026.12.30](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2026.12.30).

**Новое** по сравнению с [krilikd-2027.01.01.3](https://github.com/krilikd-factory/KRILIKD-kernel/releases/tag/krilikd-2027.01.01.3):

- **Защита от запрета отката во всех семи ядрах.** OnePlus добавил вызов, которым работающая система может навсегда прожечь метку в чипе, и после этого более старая прошивка не загрузится. Теперь на этот единственный вызов отвечает само ядро и дальше его не передаёт. Модули прошивки остаются стоковыми.
  - Защита действует только в работающей системе. Уже прожжённую метку она не вернёт, и метку, которую прожигает загрузчик, не остановит.
  - В опубликованных исходниках OnePlus этот вызов есть для OnePlus 13 и 13R. В опубликованных исходниках OnePlus 15 его нет, но защита стоит и в этих ядрах.
  - Состояние: строки `arb=on` и `arb_blocked=N` в `/sys/kernel/krilikd/caps`. Отключить: параметр загрузки `krilikd_arb=0`.
- **Зарядка от USB-порта компьютера до 900 мА теперь и на 6.6, и на 6.1**, раньше была только на 6.12. У OnePlus 13 свой стоковый предел (2250 мВт вместо 2500), и исходный драйвер такие телефоны молча пропускал. Наш поднимает любой более низкий предел и никогда не снижает. Состояние: `/proc/sdp900ma`; отключить: параметр загрузки `oplus_sdp_900ma=0`.

**Кому нужно:** в первую очередь OnePlus 13, 13T, Ace 6, 12, 13R и Ace 5, они получают оба изменения. На OnePlus 15, 15R и Ace 6T новая только защита.

Уже было в прошлых релизах и остаётся здесь:

- Модуль безопасности `bpf` работает на 6.12.69 и 6.12.38, у Baseband Guard рядом с ним своё место.
- Самый свежий драйвер SukiSU Nova (`6ab9d653` от 1 января 2027), восемь коммитов авторов. На GitHub проекта их пока нет, поэтому ядро несёт их отдельным патчем; подпись автора на последнем коммите верна. Что они дают:
  - **Правила SELinux от модулей читаются целиком.** После добавления правил ядро помнило старый размер политики, и её чтение могло закончиться ошибкой.
  - **Скрытие SELinux работает надёжнее.** Если хук не встал с первого раза, исходная функция больше не теряется, а файл состояния открывается со всеми блокировками самого ядра.
  - **Журнал root подробнее.** Настоящее время вместо времени от загрузки, и каждый вызов `su` вместе с результатом.
- Закрыта CVE-2026-146208 во всех семи ядрах. Новый сетевой сокет мог унаследовать уже захваченную блокировку. Следующий запрос о владельце такого сокета навсегда занимал ядро процессора, и телефон зависал.
- BORE 7.1.0 на 6.12, тестовая версия (был 7.0.6). Приложение, которое Android заморозил в фоне, больше не начинает с чистого листа: после тяжёлой нагрузки оно не лезет вперёд приложения на экране. В ядрах 6.6 и 6.1 это уже есть в их 7.0.6. Файл `/proc/bore` для монитора автора убран, потому что его видело бы каждое приложение.
- ADIOS 4.0.0-rc1 на 6.12, тестовая версия (был 3.3.0). Накопитель теперь делится между приложениями честно: одно приложение с большой записью не задерживает чтение остальных. В ядрах 6.6 и 6.1 эта версия уже была. ADIOS по-прежнему встроен, но не навязан.

**Что стабильное, а что тестовое**

| Компонент | 6.12.69 · 6.12.38 | 6.6 · 6.1 | Состояние |
|---|---|---|---|
| Защита от запрета отката | ✅ 🆕 | ✅ 🆕 | 🧪 Тестовое: наш собственный код, первый выпуск |
| Зарядка от USB до 900 мА | ✅ | ✅ 🆕 | 🟢 6.12 · 🧪 первый выпуск на 6.6 и 6.1 |
| Модуль безопасности `bpf` | ✅ | 6.6: ✅ · 6.1: в это ядро не входит | 🟢 Стабильное |
| Драйвер SukiSU Nova | 35207, `6ab9d653` | 35207, `6ab9d653` | 🟡 Свежее: коммиты авторов после 3.0.1, номерной версии ещё нет |
| Менеджер SukiSU Nova | 3.0.1 | 3.0.1 | 🟢 Стабильное |
| Исправление CVE-2026-146208 | ✅ | ✅ | 🟢 Стабильное: принято в Linux |
| BORE | 7.1.0 | 7.0.6 | 🧪 7.1.0 тестовая · 🟢 7.0.6 стабильная |
| ADIOS | 4.0.0-rc1 | 4.0.0-rc1 | 🧪 Тестовое, кандидат в релиз |
| NoMount | 2.4.1, сборка 923 | 2.4.1, сборка 923 | 🟡 Свежее: ветка разработки |

🟢 стабильное · 🟡 новее последней номерной версии · 🧪 сам автор называет версию тестовой. 🆕 — новое в этом релизе.

Тестовое можно выключить без прошивки, в root-оболочке до перезагрузки: `echo 0 > /proc/sys/kernel/sched_bore` выключает BORE, `cat /sys/block/sda/queue/scheduler` показывает планировщики накопителя, `echo none > /sys/block/sda/queue/scheduler` уводит с ADIOS.

| Ядро | Закрыто уязвимостей | Другие исправления |
|---|:-:|:-:|
| `6.12.69` OnePlus 15 / 15R | 23 | 8 |
| `6.12.38` OnePlus 15R / Ace 6T | 27 | 10 |
| `6.6.118` OnePlus 13 / 13T / Ace 6 | 22 | 8 |
| `6.1.157` OnePlus 12, AOSP GKI | 18 | 8 |
| `6.1.157` OnePlus 12 / 13R / Ace 5, исходники OnePlus | 29 | 11 |

Полный список исправлений — в [security-fixes](https://github.com/krilikd-factory/KRILIKD-kernel/tree/main/.github/actions/security-fixes). Всё из прошлого релиза на месте, включая закрытые уязвимости. Все семь ядер собраны заново.

Менеджер и модули не изменились. Если у вас уже стоит SukiSU Nova 3.0.1, прошейте только ядро. Менеджер 3.0.0 с этими ядрами не работает.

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
| 🔑 | **SukiSU Nova** v3.0.1, driver 35207 (`6ab9d653`) | ✅ | ✅ | ✅ | ✅ |
| 🛡 | **SUSFS** v2.4.0 | ✅ | ✅ | ✅ | ✅ |
| 📂 | **NoMount** v2.4.1 (сборка 923) | ✅ | ✅ | ✅ | ✅ |
| 🕵️ | **VPN Hide** (встроенный) · исправления утечек **Ptrace** и **Unicode** | ✅ | ✅ | ✅ | ✅ |
| 🧱 | **Baseband Guard** — запрет несанкционированной записи в критичные разделы | ✅ | ✅ | ✅ | ✅ |
| 🌐 | **NET** — BBR, CAKE, IP sets, NAT, conntrack, WireGuard | ✅ | ✅ | ✅ | ✅ |
| 🧬 | **BTF / eBPF / FUSE-BPF** · **NTSync** · контейнеры **DroidSpaces** | ✅ | ✅ | ✅ | ✅ |
| 🔌 | **USB Arsenal** — режимы USB-гаджета и ISO/CD-ROM | ✅ | ✅ | ✅ | ✅ |
| 🚪 | **KRILIKD exec gate** | ✅ | ✅ | ✅ | ✅ |
| 🩹 | **Исправления безопасности** из Linux stable и Android | ✅ | ✅ | ✅ | ✅ |
| ⚙️ | Планировщик **BORE** | 🧪 7.1.0 | ✅ 7.0.6 | ✅ 7.0.6 | ✅ 7.0.6 |
| 🗄 | I/O-планировщик **ADIOS** | 🧪 4.0.0-rc1 | 🧪 4.0.0-rc1 | 🧪 4.0.0-rc1 | 🧪 4.0.0-rc1 |
| 🏁 | **FAIR** (Sultan sched/fair + PELT 16 мс) | ✅ | ✅ | ✅ | ✅ |
| 🧮 | Мелкие записи **kernfs** без выделения памяти · потоки **RCU** без привязки к ядру | ✅ | ✅ | ✅ | ✅ |
| 🔋 | **Re-Kernel** · **ASB wakeup blocker** (по умолчанию пустой) | ✅ | ✅ | ✅ | ✅ |
| ⚡ | **OPLUS SDP 900 mA** — лимит зарядки от USB-порта данных 500 → 900 мА | ✅ | ✅ 🆕 | ✅ 🆕 | ✅ 🆕 |
| 🛡️ | **Защита от запрета отката** — работающая система не может прожечь метку | ✅ 🆕 | ✅ 🆕 | ✅ 🆕 | ✅ 🆕 |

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

<sub>Built on the work of Android Common Kernel / GKI, OnePlusOSS kernel sources, Wild Kernels, KernelSU, SukiSU Nova, SUSFS, NoMount, Baseband Guard, DroidSpaces, Re-Kernel, VPN Hide, USB Arsenal, BORE and ADIOS (6.6 and 6.1 ports by Bouteillepleine), the vulnerability backports collected by Bouteillepleine, Sultan's sched/fair, PELT, kernfs and RCU work, fixes from Linux and the Android Common Kernel, and AnyKernel3 — see <a href="https://github.com/krilikd-factory/KRILIKD-kernel/blob/main/THIRD_PARTY_NOTICES.md">THIRD_PARTY_NOTICES.md</a>.</sub>
