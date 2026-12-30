# Post-Install — Verify & Finish Setup

After flashing a KRILIKD kernel, do these checks in order.

## 1. Download matching manager — KernelSU / KernelSU-Next / BakaSU / FinaSU / SukiSU Nova / KowSU

- [ ] Download the `manager-apk-*` from the same [Releases](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases) page you got the kernel from.
- [ ] Install / update it over any existing manager.
- [ ] Open the manager — it should report "Working". The kernel version it shows comes from `uname -r`, which SUSFS can spoof, so it may not show the `-KRILIKD` suffix.
- [ ] Check that KRILIKD runs: in a root shell (a terminal app with `su`, or `adb shell su -c`) run `cat /sys/kernel/krilikd/caps`. If the file exists, KRILIKD is running and `stack_id=k-…` names the build ([format](krilikd-caps.md)). No file but `uname -r` ends in `-KRILIKD`: an older KRILIKD build (before 04.12.2026). Neither: not KRILIKD, though a spoofed `uname -r` can hide an older KRILIKD build.

## 2. SUSFS

- [ ] In the manager, install the [sidex15/susfs4ksu-module](https://github.com/sidex15/susfs4ksu-module).
- [ ] Reboot.

> [!NOTE]
> One SUSFS module is enough. With the whole KRILIKD stack that module is [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS): it disables susfs4ksu-module when it is installed.

## 3. Meta Module (if mounting modules)

If you need to mount modules, install one:

- [ ] [NoMount](https://github.com/maxsteeel/nomount) (Recommended) — `NoMount-Metamodule-*.zip` from [Releases](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases)
- [ ] [Mountify](https://github.com/backslashxx/mountify) — latest compatible module

> [!NOTE]
> Only one is required. Compatibility with SUSFS shifts with updates.

## 4. DroidSpaces

- [ ] Download the app: [ravindu644/Droidspaces-OSS](https://github.com/ravindu644/Droidspaces-OSS)

## 5. Troubleshooting

<details>
<summary><b> Common issues</b></summary>

- **General issues** — try restarting your device.
- **Bootloop** — restore a stock boot.img via fastboot/recovery.
- **Manager and kernel version do not match (e.g. 31000 != 32000)** — install the latest kernel and manager from the release and reboot.
- **Root not working** — ensure the manager matches the flashed flavor (SukiSU Nova / KernelSU-Next / KernelSU / FinaSU).

</details>

<details>
<summary><b> Nuclear option</b></summary>

Uninstall all modules and reboot, then delete all files and folders in `/data/adb`. Reboot again.

> [!CAUTION]
> This wipes all KernelSU/Magisk module data — only use if nothing else works.

</details>
