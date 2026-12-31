# ADIOS integration

| Kernel | ADIOS | Patch |
|---|---|---|
| `android16-6.12` | 3.3.0 | `patches/0001-linux6.12-ADIOS-3.3.0.patch` |
| `android15-6.6` | 4.0.0-rc1 | `patches/adios-4.0.0-rc1-android15-6.6.patch` |
| `android14-6.1` | 4.0.0-rc1 | `patches/adios-4.0.0-rc1-android14-6.1.patch` |

## 6.6 and 6.1

Source: `Bouteillepleine/kernel_patches`, commit `c866d17ebeece35b105dd415252e05a7b6796e15`,
`experimental/adios_ioscheduler_6.6.patch` (SHA-256
`7e1ebb1010d132ee1f3a597ccbc38fe6e6a09c238047f04f87c959a77569a3ab`) and
`experimental/adios_ioscheduler_6.1.patch` (SHA-256
`08f24b91ef1d9dea6b6d3c5481834f97a80a7f368cba02f8c2226fbdd4a68cd1`). ADIOS itself is by firelzrd.

The 6.1 file is vendored as it is. In the 6.6 file only the `block/elevator.c` part was regenerated:
`elevator_get_default()` of 6.6.118 has no `q->tag_set &&` check, so the original context did not
match. The added lines are the same, `block/adios.c` is untouched. Vendored SHA-256:
`5141699d594097598fff5632aa9a3ae57917ae5fc9edf5f903d0989f8a923a52`.

## 6.12

Source: `firelzrd/adios`, `main` snapshot commit `8117e935197fd45259ef77407b1c274d3386cd53`.
Upstream file: `patches/stable/0001-linux6.12.44-ADIOS-3.3.0.patch`.
Upstream SHA-256: `ecfa33c53e09ea9ef7cd4d2df3dc7f5a49e467f1b8da74e945367f01ed95c315`.

The vendored patch removes only the desktop-oriented `all:` / `clean:` host-module targets
from `block/Makefile`; those call `/lib/modules/$(uname -r)/build` and do not belong in an
Android GKI/Kleaf in-tree build. The ADIOS block source, Kconfig symbols and elevator hook
are otherwise retained. Vendored patch SHA-256:
`ebcd195e0715165f4cc27fcbf690f325150b47d75fcdf29719fc8a5158815af8`.

`CONFIG_MQ_IOSCHED_ADIOS=y` builds the scheduler in. `CONFIG_MQ_IOSCHED_DEFAULT_ADIOS=n`
keeps the ordinary kernel default unchanged. ASB may choose `adios` only when every targeted
non-rotational block queue exposes it, and verifies live readback. No arbitrary ADIOS sysfs
tunables are written.

Host patch application and CI compilation are not physical device validation. Battery,
latency and throughput effects require same-device A/B captures against `mq-deadline`,
`kyber`, `bfq` and `none`; none are claimed here.
