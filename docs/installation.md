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
bootloops at the ColorOS logo on those phones (report 07.12.2026). Use the device build from OnePlus
source there, see [OnePlus 13R and Ace 5](#oneplus-13r-and-ace-5).

On a stop the installer prints `[STOP]` with the reason and ends with "Nothing was flashed".
If you know better (for example a model the list does not have yet), rename the ZIP so its
name contains the word `force`, or create an empty file `/sdcard/krilikd-force`: every stop
then becomes a warning and the install continues.

The model list of a device build comes from the phone it was built for:

| Device build | Models the guard accepts |
|--------------|--------------------------|
| OnePlus 15 (6.12) | CPH2745 |
| OnePlus 13R (6.1, OnePlus source) | CPH2691, CPH2645, CPH2647 |
| OnePlus Ace 5 (6.1, 13R source) | PKG110 |

The guard reads `ro.product.model` (and the vendor/odm model). Flash from the running system
(for example a kernel flasher app or the root manager): some recoveries report a generic name
such as `ossi` instead of the model and the guard then stops.

### OnePlus 13R and Ace 5

The generic `6.1.157` GKI build (AOSP source) does **not** boot on the OnePlus 13R or Ace 5: their
stock kernel is built by OnePlus from its own tree (scheduler and KMI changes). Use the device
build from OnePlus source (`kernel_source=oneplus`): its file name ends with the phone, for
example `6.1.157-android14-2025-12-OnePlus13R` or `...-Ace5`, and BuildInfo shows `oem_device`.
A 6.1.157 file without that tag is the generic GKI build. Its install guard stops on any other phone, and on firmware whose
vendor modules are built for a newer 6.1 sublevel than the build.

### Custom recovery and fastbootd

The AnyKernel3 ZIP replaces the kernel inside `boot` and writes no other partition. On phones with
the recovery ramdisk in `vendor_boot` (or in `recovery`) that ramdisk stays as it was, stock or custom.

Recovery and fastbootd start with the kernel from `boot`, so this kernel has to load the modules that
the firmware keeps in `vendor_boot`. Every build compares the symbol checksums of the kernel with
Google's reference for that branch; the 6.6.118 build has no difference in 9317 symbols. The OnePlus 13
source (`sm8750_b_16.0.0_oneplus_13`) has 9197 symbols, all with the same checksums as the AOSP 6.6.118 one.
A OnePlus 13 (CPH2649) owner reported that the 6.6.118 build boots and that recovery and fastbootd work.

Baseband Guard stops only root shells and root apps from writing to firmware partitions. The fastbootd
and recovery services are not affected, and `boot`, `init_boot`, `vendor_boot` and `recovery` are open to root too.

After a firmware update `boot` is stock again: flash the ZIP once more. Keep `boot`, `init_boot` and
`vendor_boot` from the same firmware; a `vendor_boot` of another version can bring modules that do not fit.

### With Magisk instead of KernelSU

Use a **No Root** build (root flavor `No Root`). It carries no KernelSU, so Magisk is not fighting
a second root, and SUSFS (a KernelSU-only feature) is left out of it.

1. Flash the No Root AnyKernel3 ZIP like any other build (kernel flasher app, recovery, or the
   `magiskboot` method). It replaces only the kernel in `boot`.
2. Install or patch Magisk as usual. On phones with an `init_boot` partition (OnePlus 13R / Ace 5)
   Magisk patches `init_boot`, which the kernel ZIP does not touch, so an existing Magisk stays
   installed after a kernel update; on older phones Magisk patches `boot` and you patch again after
   flashing a new kernel.

Baseband Guard in these builds does not protect `boot`, so Magisk's direct install still works.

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
