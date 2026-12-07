# Installation

> [!CAUTION]
> A custom kernel can leave a device unbootable. Back up the partitions affected by your installation and prepare a recovery method for your exact device and firmware before flashing.

## Choose your method

| Method | When to use | Requires root | Guide |
|--------|-------------|---------------|-------|
| **Kernel Flasher** | Upgrading with root already available, no PC needed | Yes | [kernelflasher.md](kernelflasher.md) |
| **magiskboot** | When you want to flash a pre-patched `boot.img` directly (no pre-rooted setup required) | No | [magiskboot.md](magiskboot.md) |

## Prerequisites

- [ ] GKI 2.0 device with an unlocked bootloader
- [ ] Full backup (at minimal the `boot` partition or have a stock unmodified `boot.img`)
- [ ] Correct AnyKernel3 ZIP for your kernel version from [kernel build runs](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml)

### Supported versions

Only GKI 2.0 is supported — check marks show builds provided by this project:

| Pre-GKI | GKI 1.0 | GKI 2.0 |
|---------|---------|---------|
| 3.10.x | 5.4.x | 5.10.x-android12 ✓ |
| 3.18.x | | 5.10.x-android13 ✓ |
| 4.4.x | | 5.15.x-android13 ✓ |
| 4.9.x | | 5.15.x-android14 ✓ |
| 4.14.x | | 6.1.x-android14 ✓ |
| 4.19.x | | 6.6.x-android15 ✓ |
| | | 6.12.x-android16 ✓ |

Pre-GKI and GKI 1.0 devices are outside the supported build matrix.

> [!IMPORTANT]
> Match by the full kernel version (e.g., `6.1.x-androidXX`) — your device's Android version and the `androidXX` in the kernel version are not necessarily the same. For example, as of writing, a Google Pixel 8 is on `6.1.157-android14` while the system Android is 17.

### Install guard

The AnyKernel3 ZIP checks the phone before anything is written:

| Check | Device build (OnePlus) | Generic GKI build |
|-------|------------------------|-------------------|
| Kernel family (6.12, 6.6, ...) differs from the running kernel | stop | stop |
| Running version (`/proc/version`) disagrees with the firmware's vendor modules (`vermagic`) | warning | warning |
| Firmware vendor modules are built for a newer sublevel than this kernel (their `vermagic`) | stop | warning |
| Phone model is not the one the build is for | stop | — |
| Phone model is on the target's "known not to boot" list (`gki_boot_blocked` in `.github/config/<target>.json`) | — | stop |

The running version comes from `/proc/version`. SUSFS uname spoofing changes only what `uname`
returns, not `/proc/version`, so it cannot make the guard block or allow a ZIP. If `/proc/version`
itself is faked (by a module), the firmware decides: when it names another family than the vendor
modules, the guard trusts the vendor modules and prints a `[WARN]` that the reported version may be
faked instead of stopping. Without readable vendor modules the family check uses `/proc/version` alone.

The 6.1 GKI build (AOSP common) lists OnePlus Ace 5 / 13R (`PKG110`, `CPH2645`, `CPH2691`): it
bootloops at the ColorOS logo on those phones (report 07.12.2026). For root there, use KernelSU-Next
in LKM mode on the stock kernel.

On a stop the installer prints `[STOP]` with the reason and ends with "Nothing was flashed".
If you know better (for example a model the list does not have yet), rename the ZIP so its
name contains the word `force`, or create an empty file `/sdcard/krilikd-force`: every stop
then becomes a warning and the install continues.

### Verify a downloaded release

Every file a release publishes carries a GitHub build-provenance attestation that ties it to
the workflow run, commit and repository that built it. With the GitHub CLI:

```sh
gh attestation verify KRILIKD-*.zip --repo krilikd-factory/KRILIKD-KERNEL
```

A file that was changed after the build, or built elsewhere, fails this check.

## After flashing

See [Post-Install — Verify & Finish Setup](post-install.md) for manager install, SUSFS module, and verification steps.

---

## Other methods

<details>
<summary>Alternative flashing tools</summary>

- [PixelFlasher](https://github.com/badabing2005/PixelFlasher)
- [Franco Kernel Manager](https://play.google.com/store/apps/details?id=com.franco.kernel&hl=en_CA&pli=1)

</details>

---

> [!NOTE]
> Portions of this documentation are adapted from the official [KernelSU documentation](https://kernelsu.org/).

See also: [Kernel Features Documentation](features.md)
