# KRILIKD capability file (contract C1)

Every KRILIKD image built after this change has one read-only file:

```
/sys/kernel/krilikd/caps        (0444, root and apps with sysfs read access)
```

```
contract=1
tokens=BORE ADIOS AWL RK EXECGATE SUSFS NOMOUNT
stack_id=k-0123456789ab
```

| Line | Meaning |
|---|---|
| `contract` | Version of this format. |
| `tokens` | KRILIKD components present in the final `.config`, in this fixed order, one space apart. A component that is not built is simply absent; the value can be empty. |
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

## Rules for readers (ASB, KriZygisk)

- A missing file is not an error: the kernel is stock, another kernel, or a KRILIKD build from
  before this file. Fall back to the reader's own detection.
- Read lines as `key=value`; ignore unknown keys and unknown tokens.
- Accept `contract` 1. A later contract keeps the previous one readable for one version: a new
  line or token is added without a version change; removing one or changing its meaning raises
  `contract`, and readers understand the current and the previous value.
- A token says the component was built in, not that it is active right now. Runtime state stays
  in each component's own interface (`/sys/kernel/asb_wakeup/...`, the exec gate status line).

## How the build fills it

`.github/scripts/krilikd_caps_apply.py` copies `.github/kernel-src/krilikd_caps/krilikd_caps.c`
into `drivers/misc/` and appends the always-built object and its `CFLAGS` (the stack_id) to
`drivers/misc/Makefile`, before the tree is committed for a clean version string. No Kconfig
entry, no exported symbol, no module parameter: the GKI KMI does not change.

The stack_id is computed before compilation from the same inputs as `build-identity.json`, with
the LTO the build command produces (Kleaf `--config=fast`: `NONE`; `build.sh LTO=thin`:
`CLANG_THIN`). After the build, the identity step recomputes it from the final `.config`; a
difference is an error annotation, and `build-identity.json` records both (`stack_id`,
`device_stack_id`). The step also checks that the id is present in the built `Image`.

Build evidence is not boot evidence: the file is confirmed on a device by reading it after
flashing.
