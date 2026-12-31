# Sultan sched/fair and PELT optimizations

Source: `WildKernels/kernel_patches`, tree `9200df190a872d735d2c8ea41c691926bb094539`,
file `common/fair_6.12.patch`.
Upstream: Sultan Alsawaf, `kerneltoast/android_kernel_google_tensynos`
(commits `60d154f`, `bf7443e`, `5dca47b`, `9fdc36b`, `95cae7f`).
Vendored patch SHA-256:
`e55979b42f0bac7e4481c24183ff5319e044aaf97a63be02ea6a085e92238e2a`.

| Kernel | Upstream file | Patch here | SHA-256 |
|---|---|---|---|
| `android16-6.12` sublevel 69 | `common/fair_6.12.patch`, rebased | `0001-linux6.12-fair-sultan.patch` | `05576e1b304836be3f50ab908394787e7e2c6bc3cf8925deeadef738feed7880` |
| `android16-6.12` sublevel 38 | `common/fair_6.12.patch` | `0001-linux6.12.38-fair-sultan.patch` | `26e32645c94cb9d2ec1e7a7020f9a765c1f8e3ebc1ddbe49492a22eb93c24546` |
| `android15-6.6` sublevel 118 | `common/fair_6.6.patch` | `0001-linux6.6-fair-sultan.patch` | `4e0876bd5bf7a815faad03c1ce8ed3794a7ceaf10ba6bb0f3d9d41daa1d22508` |
| `android14-6.1` sublevel 157 | `common/fair_6.1.patch` | `0001-linux6.1-fair-sultan.patch` | `af68a70f3e881c486b14f99e31966b6513f69bab54809f2d0b4971f84c119acb` |

The 6.12.38, 6.6 and 6.1 files come from commit `faf1241` of the same repository. One change is ours: the
`sched_domain` variable that the removed check leaves unused in `need_active_balance()` is dropped,
as in the 6.12.69 patch. They go on top of the BORE ports.

Edits `kernel/sched/fair.c` and `kernel/sched/sched-pelt.h`:
- set `sysctl_sched_migration_cost` to 0 (cores share the DSU cache, so cross-core migration
  is cheap — migrate sooner for responsiveness);
- iterate idle CPUs in plain ascending order during idle load balance;
- drop the throughput-only rule that pins tasks onto big CPUs and ignores power;
- do not needlessly migrate a lone task to a higher-capacity CPU, and drop the matching
  nohz-balancer kick;
- reduce the PELT half-life from 32ms to 16ms (`LOAD_AVG_PERIOD` 32->16,
  `LOAD_AVG_MAX` 47742->24130) so utilisation tracks load about twice as fast — quicker ramp
  to the right frequency/CPU for the owner's "more responsive" goal, and quicker decay back
  down when idle.

**Always active** (not governor-gated): these are the CFS/EAS load-balance paths and the PELT
table, in effect whenever the kernel runs this build. No exported symbol, struct layout or KMI
change (a `const_debug` scalar, static functions, and a generated header table), so signed
vendor modules keep loading. On a WALT-governed OPLUS build some of these fair.c paths may be
bypassed by vendor hooks, which only reduces both the effect and the risk.

The PELT half-life is changed at compile time here (the reversible runtime alternative,
`kernel.sched_pelt_multiplier`, is not guaranteed to exist on the OPLUS android16-6.12 source). Where it exists (6.6 and 6.1 have
it), it multiplies this: a multiplier of 2 gives 8ms, not 16ms.
Gated by the `FAIR` feature token (also applied on `feature_set == 'All'` for 6.12): 6.12 with patch level
2026-03 or 2025-09, 6.6 with 2026-01, 6.1 with 2025-12. Applied
with `git apply --check` then `git apply` (fail-closed). Host CI compilation is not physical
OnePlus 15 validation.
