# KRILIKD capability file (contract C1) and sleep-energy counter

Every KRILIKD image built after this change has two read-only files:

```
/sys/kernel/krilikd/caps        (0444, root and apps with sysfs read access)
/sys/kernel/krilikd/energy      (0444, token ENERGY; see "Sleep-energy counter" below)
```

```
contract=1
tokens=BORE ADIOS AWL RK EXECGATE SUSFS NOMOUNT ENERGY FAIR ARB
stack_id=k-0123456789ab
arb=on
arb_blocked=0
```

| Line | Meaning |
|---|---|
| `contract` | Version of this format. |
| `tokens` | KRILIKD components present in the final `.config`, in this fixed order, one space apart. A component that is not built is simply absent; the value can be empty. |
| `arb` | `on` or `off`: the anti-rollback fuse guard; `off` after the boot parameter `krilikd_arb=0`. Only with the token `ARB`. |
| `arb_blocked` | How many requests to burn the anti-rollback fuses this boot has answered without passing them on. Only with the token `ARB`. |
| `stack_id` | The build's component-stack id, the same value as `stack_id` in the BuildInfo `build-identity.json`. `unknown` when the build could not compute it. |

| Token | Config |
|---|---|
| `BORE` | `CONFIG_SCHED_BORE` |
| `ADIOS` | `CONFIG_MQ_IOSCHED_ADIOS` |
| `AWL` | `CONFIG_ASB_WAKEUP_BLOCKER` (`/sys/kernel/asb_wakeup`, see `asb-kernel-contract.json`) |
| `RK` | `CONFIG_REKERNEL` |
| `EXECGATE` | `CONFIG_KRILIKD_EXEC_GATE` (`/dev/krilikd_exec_gate`, see `krilikd-exec-gate.md`) |
| `SUSFS` | `CONFIG_KSU_SUSFS` |
| `NOMOUNT` | `CONFIG_NOMOUNT` |
| `ENERGY` | `CONFIG_PM_SLEEP` (`/sys/kernel/krilikd/energy`). Always set in GKI, so in practice every image with the caps file carries it; it was added without a contract change |
| `FAIR` | The FAIR scheduler patch is in the sources: 16 ms PELT half-life and migration cost 0. It has no config option; `krilikd_caps_apply.py` checks the tree. ASB Smart uses the token to recognise a FAIR kernel |
| `ARB` | The anti-rollback fuse guard is in the sources (`krilikd_arb_apply.py`, 6.1, 6.6, 6.12). No config option either |

## Rules for readers (ASB, KriZygisk)

- A missing file is not an error: the kernel is stock, another kernel, or a KRILIKD build from
  before this file. Fall back to the reader's own detection.
- Read lines as `key=value`; ignore unknown keys and unknown tokens.
- Accept `contract` 1. A later contract keeps the previous one readable for one version: a new
  line or token is added without a version change; removing one or changing its meaning raises
  `contract`, and readers understand the current and the previous value.
- A token says the component was built in, not that it is active right now. Runtime state stays
  in each component's own interface (`/sys/kernel/asb_wakeup/...`, the exec gate status line).

## Sleep-energy counter (`/sys/kernel/krilikd/energy`, token `ENERGY`)

The same built-in driver splits battery drain into sleep and awake time, so ASB can tell drain
during deep sleep from drain while the device is awake without polling and without waking it.

Source: a PM notifier. At `PM_SUSPEND_PREPARE` and at `PM_POST_SUSPEND` it reads boottime
(`ktime_get_boottime`) and the charge counter of the `battery` power supply
(`POWER_SUPPLY_PROP_CHARGE_COUNTER`, µAh). `PREPARE → POST` is one sleep segment; `POST → next
PREPARE` is one awake segment, and the first awake segment starts when the driver initialises
(late initcall). Each completed segment adds its time to its kind. Its charge is added only when
both ends have a reading and the counter did not rise:

- counter rose (charging): the time counts, the charge does not, `skipped_charging` + 1;
- a reading is missing (no `battery` supply yet, read error, negative value): the time counts,
  the charge does not, `no_reading` + 1. On Qualcomm the battery driver is a vendor module that
  loads after the initcall, so the first awake segment is normally `no_reading`.

Aborted suspend attempts (`PREPARE` followed by `POST` without reaching sleep) are counted as
short sleep segments. Out-of-order events are ignored. The power supply is read only in process
context (the notifier and the sysfs read), never under the driver's lock; the sysfs read copies a
snapshot under a mutex.

```
contract=1
source=battery
suspends=412
sleep_ms=20154321
awake_ms=3021456
sleep_uah=301200
awake_uah=812400
sleep_valid=405
awake_valid=398
skipped_charging=6
no_reading=3
now_uah=3612000
boot_ms=23175777
sleep_valid_ms=19950000
awake_valid_ms=2700000
awake_since_ms=23170001
awake_since_uah=3612300
```

| Key | Meaning |
|---|---|
| `contract` | Version of this format (separate from the caps contract, same rules). |
| `source` | `battery` when the charge counter could be read at the moment of this read, otherwise `none`. |
| `suspends` | Completed sleep segments (`PREPARE → POST`), including aborted attempts. |
| `sleep_ms` | Total time of completed sleep segments. |
| `awake_ms` | Total time of completed awake segments **plus** the current open awake segment up to this read. |
| `sleep_uah` | Discharge (µAh, ≥ 0) summed over sleep segments counted in `sleep_valid`. |
| `awake_uah` | Same for awake segments; completed segments only (the open one is described by `awake_since_*`). |
| `sleep_valid`, `awake_valid` | Segments whose charge was counted (both readings, no rise). |
| `skipped_charging` | Segments, either kind, whose counter rose; their charge is not counted. |
| `no_reading` | Segments, either kind, without both readings. |
| `now_uah` | Charge counter read for this snapshot, `-1` when unavailable. |
| `boot_ms` | Boottime of this snapshot (includes sleep). |
| `sleep_valid_ms`, `awake_valid_ms` | Time of the segments counted in `*_valid`: the divisor for a drain rate (`sleep_uah / sleep_valid_ms`), since skipped segments add time but not charge. |
| `awake_since_ms`, `awake_since_uah` | Boottime and charge counter at the start of the open awake segment; `-1` while the device is between `PREPARE` and `POST`, and `awake_since_uah` is `-1` when that start had no reading. |

The first 13 keys come in the order above; the last four were added after them. All counters
only grow until reboot (u64); nothing is reset by reading.

### Rules for readers of `energy`

- A missing file is not an error (stock or older KRILIKD kernel, `ENERGY` absent from `tokens`,
  or the file could not be created). Fall back to the reader's own estimate.
- Parse `key=value` lines, ignore unknown keys, accept `contract` 1 (same versioning rules as
  caps).
- Use the difference of two snapshots of the same boot (`boot_ms` grows; a smaller `boot_ms`
  means a reboot, discard the pair). A rate is `Δsleep_uah / Δsleep_valid_ms`, not
  `Δsleep_uah / Δsleep_ms`. To include the open awake segment, add `awake_since_uah - now_uah`
  when both are ≥ 0 and the result is ≥ 0, with time `boot_ms - awake_since_ms`.
- Precision is that of the battery's charge counter. On Qualcomm the value comes from the fuel
  gauge through the battery driver and can update with a delay (seconds, sometimes longer) or in
  coarse steps, so a short segment can read 0 µAh and its drain shows up in the next segment.
  Use sums over many segments or hours, not single segments.
- This is a counter, not a measurement validated on a device: no device bench, power meter or
  reference comparison has been done for it.

## How the build fills it

`.github/scripts/krilikd_caps_apply.py` copies `.github/kernel-src/krilikd_caps/krilikd_caps.c`
into `drivers/misc/` and appends the always-built object and its `CFLAGS` (the stack_id) to
`drivers/misc/Makefile`, before the tree is committed for a clean version string. No Kconfig
entry, no exported symbol, no module parameter: the GKI KMI does not change. The energy part only
calls functions the kernel already exports (`register_pm_notifier`, `power_supply_get_by_name`,
`power_supply_get_property`, `power_supply_put`); before writing anything the script checks that
these declarations and `POWER_SUPPLY_PROP_CHARGE_COUNTER` exist in the tree's headers, and a tree
without them gets neither file (warning, the kernel still builds).

The stack_id is computed before compilation from the same inputs as `build-identity.json`, with
the LTO the build command produces (Kleaf `--config=fast`: `NONE`; `build.sh LTO=thin`:
`CLANG_THIN`). After the build, the identity step recomputes it from the final `.config`; a
difference is an error annotation, and `build-identity.json` records both (`stack_id`,
`device_stack_id`). The step also checks that the id is present in the built `Image`.

Build evidence is not boot evidence: the files are confirmed on a device by reading them after
flashing.

## Shared samples for readers (plan S4)

`docs/fixtures/krilikd/` holds sample files a reader must handle: the current output, an older
build's, an empty token list, unknown keys and tokens, and broken files. `index.json` lists each
with the result a reader following the rules above must reach. `caps/current.txt` and
`energy/current.txt` are checked against the driver's format strings by
`tests/test_contract_fixtures.py`, so a change to the files' format fails this repository's
tests until the samples change with it; ASB and KriZygisk run their parsers over the same files
in their own CI.
