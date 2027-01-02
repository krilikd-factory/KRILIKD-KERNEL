<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/🇬🇧%20English-16a34a?style=flat-square" alt="English"></a>
  <a href="docs/README.ru.md"><img src="https://img.shields.io/badge/🇷🇺%20Русский-1f2937?style=flat-square" alt="Русский"></a>
</p>

<div align="center">

<p align="center">
  <img src="docs/assets/readme-banner.svg" alt="KRILIKD Kernel — custom GKI kernels for OnePlus: SukiSU Nova or KernelSU-Next, SUSFS, BORE + ADIOS, the exec gate. One system with KriSUSFS, KriZygisk, KRINTEGRITY and AutoSystemBoost" width="100%" align="top"><br><a href="https://github.com/krilikd-factory/KRILIKD-KERNEL"><img src="docs/assets/readme-stack-1.svg" alt="KRILIKD Kernel" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriSUSFS"><img src="docs/assets/readme-stack-2.svg" alt="KriSUSFS" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriZygisk"><img src="docs/assets/readme-stack-3.svg" alt="KriZygisk" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="docs/assets/readme-stack-4.svg" alt="KRINTEGRITY" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/AutoSystemBoost"><img src="docs/assets/readme-stack-5.svg" alt="AutoSystemBoost" width="20%" align="top"></a>
</p>

**Custom GKI kernels for OnePlus devices**<br>
SukiSU Nova / KernelSU-Next · SUSFS · modern schedulers · AutoSystemBoost integration

![GKI 6.1, 6.6, 6.12](https://img.shields.io/badge/GKI-6.1_%C2%B7_6.6_%C2%B7_6.12-16a34a?style=for-the-badge)
![Root: SukiSU Nova or KernelSU-Next](https://img.shields.io/badge/Root-SukiSU_Nova_%C2%B7_KernelSU--Next-0f766e?style=for-the-badge)
![SUSFS built in](https://img.shields.io/badge/SUSFS-Built--in-0ea5e9?style=for-the-badge)
![Scheduler: BORE + ADIOS](https://img.shields.io/badge/Scheduler-BORE_%2B_ADIOS-dc2626?style=for-the-badge)
![VPN Hide built in](https://img.shields.io/badge/VPN_Hide-Built--in-f59e0b?style=for-the-badge)

[![Latest release](https://img.shields.io/github/v/release/krilikd-factory/KRILIKD-KERNEL?style=for-the-badge&logo=github&label=Release&color=16a34a)](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest)
[![Last update](https://img.shields.io/github/last-commit/krilikd-factory/KRILIKD-KERNEL/main?style=for-the-badge&logo=github&label=Updated)](https://github.com/krilikd-factory/KRILIKD-KERNEL/commits/main)
[![GitHub stars](https://img.shields.io/github/stars/krilikd-factory/KRILIKD-KERNEL?style=for-the-badge&logo=github&label=Stars)](https://github.com/krilikd-factory/KRILIKD-KERNEL/stargazers)

[![Download](https://img.shields.io/badge/%E2%AC%87%EF%B8%8F_Download-16a34a?style=for-the-badge&logo=github&logoColor=white)](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest)
[![Docs](https://img.shields.io/badge/%F0%9F%93%9A_Docs-0f766e?style=for-the-badge&logo=github&logoColor=white)](docs/KRILIKD.md)
[![Changelog](https://img.shields.io/badge/%F0%9F%93%9D_Changelog-334155?style=for-the-badge&logo=github&logoColor=white)](CHANGELOG.md)
[![Telegram](https://img.shields.io/badge/Telegram-229ED9?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/KRILIKD/3042)<br>
<a href="https://github.com/krilikd-factory/KriSUSFS"><img src="https://img.shields.io/badge/KriSUSFS-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAzFBMVEVc0qyjm1wisIjl0ZMYKRkXalFYVS3Wrltcl2jc8OVWsJEGHwMQTjZocEy0hzcslHDixXim0aKPaCgoz6Ci4MzBkTxhXiWtll9GMxh24cPMu4fr05MXLQipjUuptpPRrmGUeDWJeEPRsmnfyY42RBVYTjFsXyqNeVGdgj2cwXzOuoXkw3jjyoiAbTeJfj3ErH3Vv4MAAAAPmHIGJRgPd1fQplPw1pIQo3sQh2XHmkYCGxO3lk0MOComyZouh2v3467Tt2w1RScv1qameC5WeMjoAAAARHRSTlP%2F%2Ff%2Fz%2F%2F%2F%2F7v%2F%2F%2Fyb%2F%2F%2Fj%2F9%2F%2F9%2F%2F%2F8XyH%2F%2F%2F%2BfRK3%2FpqL%2FYWlJDY8Tnv80pDwOeStIAv%2F%2F%2F%2F79%2F%2F%2F%2B%2F%2F7%2F%2F%2F%2F%2B%2Fv%2F%2F%2F1sRRXkAAAXFSURBVHjanZcJd9o6EIUtZMmKbXklhNCs3dvXtxQvxDYxJvz%2F%2F%2FTuyJCS4NAmwzksxvPpztVq6%2Bfx%2BPHjNzdYR%2F89e1eW787eDPiCdM6B%2BPImgPcB6dZDagHx3ns94D%2FkxQ%2FWeGw9xCC9fyXgX6iPLet8jDi3rJjzv85eASDvuEmPESTCiqNoGGG9WLxFbbtauwCd4yePoiErDgEf%2BuLPodxyxcwRrmXi3oqA%2BC3gOzfq%2B3AFW3VsR0ityHGuz44Czox3ZB8Z57pitSob4bqRIcSdxQ4Q%2B4BPpvjUiks07rocAk7KEhJU51J0sTsiFe8%2FDQO2xSPK2Nyv9GrVdbzxVafwmwFjpanVATEA%2BM5Xq7iv3CX1bsskBGhddo1k7QhA5pIb9%2FffHMc5ewY4e7dL79VfqbZVcsW7LIMEqdu2ZUyNDAGIPSusXTpZf77NDxVXrfBnq1Iul5J3jS9alBGOQCAE6iDE348Aaj7te97iV24Yojkh9Kp0Mt%2FPWNRIIRhr2zBkxVZEqjrn%2BhHAV9Zj18P8sKX2fL4q10vfX8qIJCAflws1Gm3H1chx9gApejk2%2BaEboX6h0AUls5cImyRoJQTlowwUwhgAxXNAydF7o5Bab4WQRoCJNSSshRCKAQ2CKio1egrgqSkfhJD0s9Y40AuAhMa40DZK9D6gPxD7gJIA7siNSD4RBBzg23wQnKJZChbm4u5ONY0Kw0EAroUsIrNEawRkO0DGHJKQ53nIGnXX5x8C7gGAQHIgX3LOsrVmFEqvs4Yk5LlqVHs3CHh4eEgJQP4zlfuMa9Z1TGsptdZNc6uZ9nOFKlDGfD4IsL4xFYIPt%2FI15xrt2plt21m2tNdSNmxpisjzO3ikDgH3Fos6RgpzEhBJSiYb6cPOZMES3wAUCwIWDgBQgFIMjFysS8yiJdrOsrqmd2hpCoaxoBU8UeHdfDEEmM%2FRfKsEBHSyrmtb9y5qadfZuiEJuu%2BLFwALAPC%2FWHNm23q2%2BhXlTNu1TGg4EgA2DgDuDYAc0H02p9YTmSS3t7OSlxAlex%2FvCLAYABhCLjBukD1jtkw2FcUmsccnWO8aOyMfRQ9YDADIBFHLcsWv4pNpErCqKBx%2BMtvI6ckJEFFSE%2BEoQNRYSTluv5oGTdXITON7xaZXJ4SImsw%2FCrjLM2qfbtZyU3UYATW%2BsyAhDggOEQYB9z3AtvnK3IoKNlVjBpHdFJtk2l%2FF%2BpgJ6oX5MMC3Oedjc6udBAXrAaxoEttcHPOikMstoHpWQgrAkmFvGRuCTIKq6AFFhd40%2BWOnqqQ%2FCEi3CjosS4agZVIVmvJlcboxHozjoqrsbQnzZ4BdCTWLIoOI0Y0Nn2EaFmRBjOavqirIplsF8%2FmBghSARmXS6RGQEBQYCChgI%2FU4ZhhSGIxJshwA8F5BrmdM1tktts9udjWlkRhUyE8kZVcSc1MGiRQHgIinBFj4HS9oBteywf5JjVP0HwnSaWIHwcbfAk73APdUQc44v63NIlBn8rboo6qagLL7hSGTp5uthCrYB6RpOvIj2o37qCnMorT9%2BhiPEvYBEeWTAI1bH1%2B7yJ68ZLCRhnAA8Dl35JrCPhZTSFgT4HQfEFkQUOL8Q9E5u%2BJ3ARNPtxFQwAXV7AG86yhiIc4MDduFuW8zHAD47PT0xvt1xPEm1x1b%2B%2FIgUA%2Fe6PU0guDmo%2FfkkOVNaPnFgif2w3%2BM%2FasSw3HiPT%2BleRefGXZOM0TmtP%2FlL4QOguTzhTdwTvQuLgts%2FVhrtpChCOHOzYX3wlHX%2B3iJHRXb1mJHeRYh5sST9OdnZc%2BboBcZ7b2LxSFFYT5PPO%2Foad3z%2FgFC%2FUIs9tOb5%2BlDzwued9kjFk8ICqPpxvP%2B6JEHVjgOrNgjhEj%2FeuH98UMXrECHPOaTd2ziveapDW5iNqg%2BH%2BdCNvG8Vz43et5XMyrmihWDxf%2F%2B0bcfWKwoLi%2B8Nz58exMgLife25%2FegTie%2FvPn%2F0JBPW8UfNeqAAAAAElFTkSuQmCC" alt="KriSUSFS — the user-space module that drives the kernel's SUSFS"></a>
<a href="https://github.com/krilikd-factory/KriZygisk"><img src="https://img.shields.io/badge/KriZygisk-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAtFBMVEVY1K7Qq1whsomlllcilXLt15YbZk4s0qNWr5MXUzjmxXhij2QEIALl8dcLOCldXS9bcEtr5cKRcS%2BuhzuX0KSr4dBiXyWHe0SslV6ZspDq0pKnjUrTsGLDlD7Ts2omOg6SdzTiy5BOOA5SSzCegTqgw3w5RBWGc03OuoXOu4Hkw3jjyohNMxp%2BbCiAbTeJfj3ErH3Vv4MAAAAPl3EPh2YMZ0sNSDTy15INd1crx5rQp1X0%2FPj%2Btnz%2BAAAAPHRSTlP%2F%2BP%2F9%2F%2FX%2F%2F%2F%2F%2F%2Bv8o%2F%2F%2F%2F%2F%2F%2F%2F8f%2F%2FXv8h%2F5%2BopfdgRJxp%2Fwyn%2F0wUNP%2BkPAqADnkrSAL%2F%2F%2F%2F%2F%2Fv%2F%2F%2Ff8rrXRlAAAFtklEQVR42p2Xa3ubOBCFEYMEQsKiYMdJ2zTpvd371iAw%2Bf%2F%2Fa89I2LG9dtpEn5InOa9mjkYzIvnx9Pr995%2F8Q%2FLkX69fD8Pr6xcDvkIuJRBfXwSw7yFPiiKRUr6zzwf8i62XBQlBZsmIZwL%2BQfTLpPg%2ByLKkYgvEb9fPALB3MsmTGykWi2ky%2BHFZlucRZwAf30d5UpCkxYImUyT4FbG8%2B%2BNXAO85%2BTx5BYCBA%2BuJGJAk26QE4qeAbyxPklfQJ4WiSUzkVAAk%2BRZ5vL1%2BEhCTT3h76AtlaO3IqKKYEcnn%2FyGSM8nP8sIoQd6T0GZH4DyEePfxPADJS07%2BUQ8TAZBGMWGXRyKAOAP4hmoJye%2F1mZJDrVQtS5VlewIQn4G4PgFcv97Jd%2FosU%2FUgvVJeAHNISLZbFOjOimQnD95FedRnigajFIdACoTskZDnCSP%2B2gN4%2B3y%2F%2FU6vOABTqIUoNQOydE8AAjXydg%2Fg7V%2Ft9QCk0Pc0kKahvCmcMCoS0mS%2FtqkQB4Cd%2BUGf8j8rL6UbqgcplkVNPhDSNN0%2BAqZjwH6F%2FRFALSZZVVIKxK1cvyfkef40IA165amUD%2FBWECp5aXw%2FZjOBEXl%2BDBjyA30EOGw%2FyEGQXqhiuVSqV10AgBDWBcA26ntdVrhWYqqpXhOWUf14REjPAvKoz0Yt0E3lREVVoexwJU3W92PXbXaE9BSQx9PdBeCGAbemHkdDzmltklURQths0v06AeSzNQB0Y99C3zrvtUYpeq%2BqagXsPoSLgKjvRtVA3yB2ulnyJSgeHlaFPgnhEmCDALSjtmHvqKq4NCoG4CSPQjgDYG82DPDUNM3aLfwirJsHAGofc9gTLgGQQV%2BTaxqFoszq2nskwAA323gZwKeTMcAL4RZO89XBMa6CviAKOQCQXQbMFigMFO0%2FOOdquMD6arVAb1TRhFjS2Qkg7dIdgDsJH%2BDiQ9Nw%2Bqz33qGqZxNw0CjKY0BqpOnSCNASnaTve%2BUX1axXWnsx8Y0CYDPWou6OAdvsRgYCAL0ZkC6WDu6F%2FRlAwqkA6OuyNN1GHAHSEVfXjBnwuAe1ZkA165eNQ0Fq5OA5B9ZTvzkFZP2SCcigloIDULO8wmhUjVaabUQOQc%2FHeQxgAmfRd2whAjBRv1qhIaVaIIZg46gN6xHpMSAUMRNIa1miA6oqym8IVn5oqcWd9NPk%2FV5%2FCggEQgzBQl8F8258WAuBqxVtDPGHozgBxDLmVl5KpVXN8hVG4vIm3CkxwUitJ0Fip98ct%2FVtrOPeEFehXkKfFLGUp2lqZAkXYOO0rtUY9YeAMgBQjdkGwxhFr9HKCjSSxbwatMfG%2B%2FVatH6n34jbA0DQ50hClWUNExT6CNU178pLyGFqYEEthH4EtIeAeJ%2FTDgGgkskXtQgrNJQJHVZozFPdCNefA5RzR0r7slS6Lr%2FTQtUIwDmiLiNZoUU6MTmvp1BDlwBpZqRQo8LuIPDbqkBTEtAPE1Bao1VNLpsBt4eAMgmAkWQ9ZqNSTPB4XC0LDNiKB1TQ972b2piDoQOAfRsRKSxU3BSVFjzTgKA4YKc168dxhBOaWwLd3t7bxyeOvQLiM2dA4ya0Va4ZnAD6UdS3Qd9lygk3ZiRuP32xR48seyVKYXrTc8cKMTChHio%2BAKpRBLifHfqldsq0or2yp680a9%2Fw0557LlzKIsGVEjVI1HgdRyMPnbZt%2F7T2zDsRiAlTNPa1MBwg5cEa9GMsoIza9t7aC09d%2B4WjCITNTODZ3uxGCuSC7u%2Fs5beyhRVABBsCgVfr5268wcsMydsnX%2BvW%2Fj0JYbJdDBMuUZyJOHlBp%2FJz3wtsBdycCeu1jwMNcnFv7S998tg7dpMJXJTo5B0nLz7d2V%2F%2B6LJXBAQIHT8XOk6eruxzvtrgJhqRYcRmlttnfjda%2B4mr4nLyP%2F%2F0jVYglzd39oUf3%2FYKiDdX9uVf70A8Lf%2Fx4z%2BV9%2BOue11KGAAAAABJRU5ErkJggg%3D%3D" alt="KriZygisk — the Zygisk made for ASB"></a>
<a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="https://img.shields.io/badge/KRINTEGRITY-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAA8FBMVEXUrl7j1Zuimltm0KpgVCmLbjIdMhwfZkthlWgwknBZspU106aO7M1cc1Th%2BueuiDqf2J8IDgVp5sGsr5JgXSTaxXk1SzJEPBuul2EqqoXJu4jr0pLDlD4gNAykiknUsmTTs2qSeDSLeULhy49SSzCOeUyggjyfwnt8ZyvOuoXjyog8RxJNMxqAbTeFejrVv4PkxHsAAAAINicCKBwQl3EBLCLQplUpxpjx1pMu1qYquI4QpHrHmkgOh2X346lP1q8LdlfpxXYQRTQMZ0sYtIkbyJdQ47hLyqYAJwACGxG1lUvSxpHszIMRUzoMg10WrIJRh2FEAAAAUHRSTlPx7%2F7%2F%2F%2F7%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2Fr%2FyL%2F%2F1%2Fq%2F%2F8i%2F%2F%2Bf%2Bkepo2Ca%2F2gMFLD%2FkzQ8SAoOe0i1Av%2F%2F%2F%2F%2F%2B%2F%2F7%2F%2F%2F%2F%2B%2F%2F7%2F%2F%2F7%2F%2F%2F%2F%2F%2F%2F8s%2F%2Fz%2F%2Fv%2F%2F%2Fz08r0YAAAWGSURBVHjanZcLQ6JMFIaHYbippKRZue5u7fXb%2Fa47gCBqCGYCYv3%2Ff%2FOdM6DhJa19yyLofeacMxdmyK%2Fj%2BvnzxD%2BQo0%2Bv3vn%2Bu6vfBnwFuyQB4utvAazPYJeHQxkQN9bbAf%2BCrzUMG41w2Mpz6eaNAEy%2BFYbnDdA5IqL%2Frt4AQLsUDmVZroHg11BuRdHHr68EfCmSD2VZbwvpshx68kUU3fz1GsDnInls3ZTuQJKJUSwQcXFzEvBDEsmD3dB0SiIQobpmAMLzMI%2Bro4AieWHXl3d3vWwAyojvUxMQC8%2F7vocgB5Ovof3OpwoFKTT3%2FZyatYXIg5CbL4cBkPxdqw52WdfBTjXOmcLgm%2FMu9fNIN2qLsD6XCSAOAH5AwVoPD%2BfgNyi0bvI4jm2VUtWGC24SP6JICOved0Bc7QCu3hV28C%2FQv4zRZUM3%2BLlpIysmeUkIPY8Ssi4FWdslufTXIH4KFu52wQ7KierymPMsj8yCMJzLiPh7A8Dm62AXfhOqzzlX7TYk4rdaPvQktW24RXNiXtcWiKjPdSBsANIdtg7%2BMFwY0Cy0nmIdfKlx1jhv4VhgKURBooEWCMBi4d0TUgFg%2Bw8PD6FIwISyQ0nRfnYGs6nVgqplKnRKREwDCCjvfrANQMEQggAgARvHMNrPGjJOyBb0PrWxDHQaBPX6HkAqASKArgAUzXsgnNMhHSCgS6AKgVcHbQP8%2BjoAerfkBcCTGwsvqOmyJ8tBUAA4wRwCxB4AQGkCrQddiABJ8jz4Rz1VNbjYACjJpteCEOwBcIRcz5aSiYBlAQhSUFABMJJpEALe2gYM69i5Qa29XLZNBPhLEUGcpnEZQRMAZrvXa%2BtI2AOgvGuK05dVAEEcBxXAJ3xOneuXAIHGKL3kVYBtl4AxAvilonQ15%2BkedSgCR%2FNhGApAywsm194kTSd4AQAFAdANq0dn9HQQUN8CLI3pdDpxHMdwJpOJsQMAwtMBQLAB9PLoQgfC1DHAPtGzcV%2BxXQQMCgBoD%2BAVAGxH7eJySkUQonnwqyKCgQCMXgDcbwCuzWACEapBFmAfN5ntqm8AuEAQiIGuD8DPbPC77jNgdBjwtAYAwXZTW3T7GMqXunbhB0AsAKOn0VEAdyENN1VhZDXV1HVt7hb3N4DRHsDz5vfPAJGG%2BqnLmMrUMvwNwDkIGFYALn5hIZjJsHzib3G%2FAhi%2FFIG7kc1omyqX9vOd4wDohdk2QP3UVpi6DVidBoDBhn6DT8rOxiwtrsWnBCDB2QHUtyKwSylnA2ZX9AxwtgD50KtjDUYzP%2BcVvwCkxWVaAMYCgKoALnJsfw4ALc93I7hsS0KmAIwBMCkB%2FQpA%2BJ8Ba3%2BKEawB6S6gWQXM5wIw2wdcZrjPMVl3E4GzD4jmG0BUTUEAKE4qtSziSUC0D8ApNWaquluDfhVwIQuAoxFSDKQKQMmERHdySmOx0Dl6VgFYHyNE3BtLVK%2B7JqQCwBTcKSkAUHviuQELZdbv31rPWxyrA4jvgT4WC0A3FhscXBsLAHgvFViQusVzDda4%2Frc%2Fra1NVtKBUunQEDSlTWcgbbWKVQTgfObwY7XqFs9Zs9%2FsJLu7NCv5QAZUn82m08fHaYngrA2TkeOOicczcU%2FTlGbzj8Q6sE9M3n%2BgGTWwQpPJFBkrlUhjRY1XKw3NgJ4K%2B%2Fvkha0uIODVZ4xKxGwGETDGV4VbwwW%2B2byt2nf3yhaWokBMJo9IMBnX0I12eL9kkLx1dLduWf8MYDHfBKEV9vL1lHUs6%2BR5IUkwD31didIt7LdJ8qojT1kKgSiFb7dv75NXH7qSDsWNxEY6vNw6yVtObZbVgVGnb%2BwHkj91bkyS26IUkPz4UPKnj75FKejgheRfc%2FhOOoD40El%2B%2F%2FQOiOP2X7%2F%2BB3zK0M8bUXmtAAAAAElFTkSuQmCC" alt="KRINTEGRITY — Play Integrity and keystore attestation for the stack"></a>
<a href="https://github.com/krilikd-factory/AutoSystemBoost"><img src="https://img.shields.io/badge/AutoSystemBoost-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEVip52d5%2BEXa1gnnJISlHJo4NdSZGCUqaVg07Uy0bIKExDW3%2BhhhnyMxrfRoPXp2KD9cZcrQz0AVVX%2B12mopdLkiKE%2Fw8CDh28AAAALKiQONCz2%2BPcJKyTk6%2BkKIx3O2dVu18oAVQC4x8IJGRRSysMNMyswuLiouLNMWFSL5NUVQTgnpqgIJB6JlpLT4dzX5%2BQIZkw0WFKu6%2BUqOTN4iYWxwrvHycgzhXBRtK1ndnGx19AzSERWaGNHxLiYp6OS2M8%2B2Tc%2FAAAAQHRSTlP%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F8D%2F%2F%2F%2F%2F%2F8A%2Fv7%2Fu%2F%2F%2B%2F%2F8D%2F%2F%2F%2Fu%2F%2F%2F%2F%2F%2F%2B%2F7v%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FjDxDrwAABBZJREFUeNrtl%2Bl2ozgQhUusXrCTdJKZBgZBQxKWBGPM4gUM7%2F9WXQLbGBvndM%2FyZ07uObFkVPdTSciSAt%2F%2FoeAL8L8E%2FPj%2B41wX3%2F6LDD7%2B%2Bkyvr6%2Bftn98gNqTdqHhR%2Be6AJyzVEpVLWiLm1HDgKYnqnFA6romEKu07Vv7NUCbKeXIVNdXvu8TRNCh7IcBh4FqQHS9AViWJRJQtRuIW5MI2L0RtX7rxToRtE8B3Uyz%2Fo3Q92vmt%2FyV3xG024DOL5FI1yU4%2BFcoQmJ18E3C0BooVphAyJHGzgawIuKLOLwWYGAJ4QBW%2BtSz%2FNbPtH97s0AdIsDAEoxX%2FlSXofPvx28oMRjKAQaWMBBfN475M%2F%2Be%2BfkXRR0gDAC42ie6cdn%2F2%2FsbDP0m4NIfaBLxV7p%2B5X%2FnxfjXAEAsnEO2ADv%2FO4rfgHY9DXDlD4hv%2BZF%2FBPxxAPA8%2F94HaCfAuT%2FQYt8X69oS9%2FvNpu266Z4JiiAIPgOwRpWtn3rTCphaM4rbxMeojnAOwMpDXMpTEkWRofdkGNHOftqBFAdN3BUAP4oydc2jbwc7VsyAh4UesUxmh5bIrlIpUKnaAXDT0mKwe33yAs%2F8wsjiBZ0I%2FGgvbM6aIzeN1XanQwB9SM1%2BwvpOmAn4DARDN3b6QsB0eP4ixt5qtAWkUTvKTjrwugCMIwhgNoWAkF4IypQoA7i48xh9RYIgCwJGLYAXhMVOwDkQYHEZZeghVSE1TKaFuYjwb8Hqhsxhj1xmgIyZcrMdZ%2BN8LLNTJIY1gabhOVCZefstn5tHrTn84NbmeqkAt7Sz5RqUJWcfm6fzaUuyo60DsSl7SpWZ%2BfT53rQbZWvI7RwU2waOW8umu0Ypbt622tPpfG7mbrX1bFuj4MRZ6kycRL6%2Fv88zZnftqem6bma7rp3neYYFK8kuyxo8%2BufyxJlQ2U1wDlRHU6qwnEjP988PD95WCau7u8c7txXx62NtJZIwVUov8Z7mT0kihZWk0nYdOFoZVmFVeaqDuUwKBig8TypLmRBRlkrJkySsiROUQ5OtLMsVYHS3Hzi4FrdpKIfpViqKu8fHPycOagKiKJZN1cEqJJ6EUVWYSrFG6cWujA%2BSogmQw8zdbkuP5VCLM09ita3iymGIHZRekahHd39bbyhUnSRJgSRFHqFm9YwVgJAiSZI24hB8fS6ccqE4Lfx4PBIJYUMfj8drzaFdtwPb%2BunwPYYt12gTGUEcMQBHD%2BNU%2B%2Bc0vTpY2FtxqBMsOX4%2FarQHnltiBvhYvTofKdDrg0FtXi23XHKNWKk69OL4Ow4X6I37FV6PGjO6A027cdOibCXeInym07vv5uC3CGceNoSzVfF7dmb9Wxn0rzgfrXq329s6v%2BS2%2Bpev%2B%2Be3%2B2%2FfhqpXd%2F6v%2F5m%2BAEw%2FAWtlqKSwIQCZAAAAAElFTkSuQmCC" alt="AutoSystemBoost — the module KriZygisk and KRILIKD Kernel are built for"></a>

[Features](#-features) · [Compatibility](#-compatibility) · [Download and install](#-download-and-install) · [Themes](#-sukisu-nova-themes) · [Build your own](#-build-your-own) · [Documentation](#-documentation)

</div>

> **KRILIKD** is an independent kernel project for OnePlus, built on the Android Common Kernel (GKI). It brings together root integrations, compatibility patches and device-tuning tools, with the upstream work it uses credited in [Credits](#-credits). The available features depend on the kernel family and build options.

> [!CAUTION]
> An incompatible kernel can leave your device unable to boot. Before installation, check the **stock kernel family**, firmware compatibility and memory page size; back up the affected partitions and prepare a recovery method for your specific device. A successful build does not prove that a kernel will boot or work correctly on your phone.

## ✨ Features

| Feature | What it brings | Build and device notes |
|---|---|---|
| 👑 **Root** | Releases come with SukiSU Nova (`SukiSU-Nova` in the file name; `SukiSU-Ultra` up to 01.01.2027) or KernelSU-Next; the build system also makes KernelSU, BakaSU, KowSU, FinaSU and no-root kernels | Use the manager that matches the selected root. SUSFS compatibility depends on the variant. |
| 🛡️ **SUSFS** | Kernel-side privacy integration for compatible KernelSU setups | Requires a compatible userspace setup: in this stack [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS) is the user-space module that drives it. Availability does not guarantee that every app will accept the device; Play Integrity and keystore attestation are the job of [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY). |
| 🧩 **NoMount** | Kernel-side NoMount support for the module mounting setup | Built in by default; the userspace metamodule ships as a separate release file. |
| 🔐 **Baseband Guard** | Protects critical partitions and device nodes from unauthorized writes | Applies when BBG is selected for the build. |
| 🩹 **Security fixes** | Backports from Linux stable and the Android Common Kernel that the phone sources lack: network stack, AF_UNIX, epoll, aio, binder, pipes; f2fs data loss on fsync and FUSE-BPF use-after-free | Always on in `6.12`, `6.6` and `6.1`. 17 to 28 vulnerabilities per kernel, the list is in [security-fixes](.github/actions/security-fixes/README.md). |
| 🌐 **Networking** | WireGuard, BBR/BBRv3, CUBIC, CAKE, IPSet, IPv4/IPv6 NAT, conntrack, CIFS, TTL/HL targets and requested xtables TPROXY/socket matching | Depends on Kconfig and userspace tools. |
| 🕵️ **VPN Hide** | Kernel-side VPN Hide integration | Use the matching built-in companion; do not install `vpnhide-kmod` on top. |
| 🔌 **USB Arsenal** | USB gadget features and ISO/DVD/CD-ROM support where applicable | Available modes depend on the kernel, device and firmware. |
| 🎮 **NTSync** | Windows NT-style synchronization primitives for compatible software | Available when selected for a compatible kernel family. |
| 📦 **DroidSpaces** | Container runtime support, including macvlan where configured | Depends on the final config and userspace. |
| 🔎 **BPF & Perf** | BTF, eBPF, FUSE-BPF and performance/tracing capabilities | A given program may still fail to load. |
| 🧠 **BORE · ADIOS** | BORE CPU scheduler extension on top of the fair scheduler; ADIOS adaptive deadline I/O scheduler | BORE is on by default on 6.12, 6.6 and 6.1 (runtime switch `/proc/sys/kernel/sched_bore`); ADIOS is built into the same kernels and selected through `/sys/block/<dev>/queue/scheduler`, not forced as the default. |
| 🏃 **FAIR · PELT** | Sultan's reviewed `sched/fair` placement patch with a 16 ms PELT half-life; the fair-class migration cost is pinned to 0, so a waking task is allowed onto an idle CPU sooner | `6.12.69`, `6.12.38`, `6.6.118`, `6.1.157`; always active, not governor-gated, KMI-neutral. AutoSystemBoost's Smart engine can manage the migration cost at runtime (stock / auto / off / on). No fixed speed gain is promised. |
| 😴 **Calmer sleep** | With an alarm due in under two seconds the kernel refuses to suspend right away, before it writes data to disk and freezes every process; an overdue alarm can no longer keep the phone awake | In every kernel of the group build, also without root. The effect on battery life has not been measured. |
| 🔋 **Re-Kernel · AWL · SDP 900 mA** | App and network event delivery for compatible tools; ASB wakeup blocker with exact-name rules; USB data-port input-limit adjustment | 6.12, 6.6 and 6.1; AWL starts with an empty root-only policy; charging behavior depends on the firmware. |
| 🚀 **Performance tuning** | Reviewed scheduler, memory, wakeup, filesystem and logging patches; 6.12 builds use Google's GKI AutoFDO profile where the tree ships it | Decisions are recorded in BuildInfo; no fixed speed gain is promised. |
| 🔧 **Ptrace · Unicode** | Compatibility fixes selected for matching kernel trees | Availability is family- and source-dependent. |
| 🚪 **KRILIKD exec gate · EXECGATE** | Post-exec hold for the KriZygisk monitor (`/dev/krilikd_exec_gate`) | Build option on `6.1`/`6.6`/`6.12`: on by default in Build Kernels, opt-in in the group build, included in the release kernels. Inactive until KriZygisk arms it, 3000 ms cap, released on close. For stock GKI there is a loadable `krilikd_exec_gate.ko`, not tested on a device. See [exec gate](docs/krilikd-exec-gate.md). |
| 🫥 **KriZygisk support** | Apps do not see the KriZygisk sockets in `/proc/net/unix`; root, system and shell see them as before | 6.12, 6.6 and 6.1; nothing to set up. |
| 🛡️ **Anti-rollback guard** | The running system cannot burn the anti-rollback fuses through OnePlus's `qcom-scm` call; vendor modules stay stock | 6.12, 6.6 and 6.1; does not undo a blown fuse or cover the boot loader. Status in `caps` (`arb`, `arb_blocked`), off with `krilikd_arb=0`. |
| 📊 **KRILIKD caps · energy** | Read-only `/sys/kernel/krilikd/caps` (build id and components) and `/sys/kernel/krilikd/energy` (battery drain split into deep sleep and awake time, token `ENERGY`) | KRILIKD only; ASB reads them. See [caps & energy](docs/krilikd-caps.md). |
| 🧪 **Boot-safety check** | Every build compares each symbol a vendor module can use with Google's reference kernel, so a mismatch that can hang the phone on the boot logo is seen before anyone flashes it | For `android16-6.12` a new difference stops the build; BuildInfo keeps the result for every family. |
| 🧠 **Memory & pressure** | MGLRU, PSI and zram-related capabilities | ASB discovers available interfaces at runtime. |

Features can be switched on or off at build time; see the [feature reference](docs/features.md). [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) checks each interface on the device before it uses it (`kernel_sched_nr_migrate`, for example, through a private debugfs mount), see [ASB integration](docs/asb-integration.md).

## 📱 Compatibility

The group build makes seven rooted kernels (SukiSU Nova or KernelSU-Next) plus one OnePlus 15R kernel without root, all with 4 KB pages. 16 KB pages are available in Build Kernels for a single 6.1, 6.6 or 6.12 family.

| Device | Kernel family | File tag | Status |
|---|---|---|---|
| **OnePlus 15 / 15R** | `android16-6.12` | — | Boots on a OnePlus 15, fast charging works (the author's phone) |
| **OnePlus 15R / Ace 6T** (firmware on 6.12.38) | `android16-6.12` | `6.12.38` | CI-built, check that it boots |
| **OnePlus 15R — No Root** (for Magisk, no manager) | `android16-6.12` | `NoRoot` | CI-built |
| **OnePlus 13 / 13T / Ace 6** | `android15-6.6` | — | CI-built; earlier builds boot on an Ace 6 (also on firmware 17.0.2.300) and a 13T (user logs). Same platform and module interface on the OnePlus 13, no log from a 13 with it yet |
| **OnePlus 13R** (OnePlus source) | `android14-6.1` | `OnePlus13R` | CI-built; an earlier build boots on a OnePlus 13R (user report) |
| **OnePlus Ace 5** (OnePlus source, 13R branch) | `android14-6.1` | `Ace5` | CI-built, not confirmed on a phone |
| **OnePlus 12** (generic GKI, AOSP common) | `android14-6.1` | — | CI-built, not confirmed on a device |
| **OnePlus 12** (OnePlus source, 13R branch) | `android14-6.1` | `OnePlus12` | CI-built, not tried on a OnePlus 12 |

- Both OnePlus 12 files are for the **OnePlus 12 only**: the generic GKI one does **not** boot on the 13R / Ace 5 (bootloop at the ColorOS logo), and its installer stops there. On a OnePlus 12 start with the generic GKI file; the `OnePlus12` one is the second option. On a 13R take the `OnePlus13R` file, on an Ace 5 the `Ace5` file.
- The 13R, Ace 5 and `OnePlus12` kernels are built from OnePlusOSS SM8650 source with the boot fix (duplicate `test_task_ux` export removed, `task_struct` KABI slots in stock order). They run **without HMBird**: OnePlus has not published HMBird's source for SM8650.
- The ZIP writes only `boot`. `vendor_boot`, `init_boot` and `recovery` are not touched, so a custom recovery and fastbootd stay in place, see [recovery and fastbootd](docs/installation.md#custom-recovery-and-fastbootd).
- The exact kernel version is in the file name and in the release notes. The two 6.12 builds differ by sublevel: pick the one that matches your phone. The number after `android` is the GKI branch, not your Android version.

<details>
<summary><b>🔎 Which kernel am I on?</b></summary>

`adb shell uname -r` on the stock kernel. On a SUSFS kernel `uname -r` and Settings can be spoofed; `cat /proc/version` shows the real version. In a root shell, `cat /sys/kernel/krilikd/caps` exists only on KRILIKD and names the build (`stack_id`) and its components (`tokens`), see [krilikd-caps.md](docs/krilikd-caps.md). Check family, patch level, page size and features in the chosen file's **BuildInfo**. Build-verified does not mean boot-verified; test on your device.

</details>

## 📥 Download and install

1. Download the ZIP for your device and file tag from the [latest release](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest) (older ones: [all releases](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases)), with `SHA256SUMS.txt` and a GitHub build attestation; no sign-in needed. The same files are in the [kernel topic of the KRILIKD FACTORY group](https://t.me/KRILIKD/3042); [build run](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml) artifacts need sign-in and expire.
2. Back up stock `boot` / `init_boot` and keep a way to restore it (see the installation guide).
3. Flash the **AnyKernel3 ZIP** from the running system (a kernel flasher app or the root manager). Its install guard prints `[STOP]` and flashes nothing on a wrong kernel family and, for OnePlus device builds, a wrong phone model or newer vendor sublevel; put `force` in the ZIP name to override. Reboot, then install from the same release the **manager of that root** (SukiSU Nova or KernelSU-Next), the **NoMount** metamodule and the **VPN Hide** companion (never `vpnhide-kmod`). For the **No Root** kernel install or patch Magisk instead, without the manager. [KriZygisk](https://github.com/krilikd-factory/KriZygisk) arms the exec gate by itself.
4. Check that KRILIKD runs (`cat /sys/kernel/krilikd/caps` in a root shell, see [Compatibility](#-compatibility)), root, connectivity, audio, camera and other functions you need. If a problem occurs, save a diagnostic report and, if available, `console-ramoops`, send them privately to [@KRILIKD_AI](https://t.me/KRILIKD_AI) or to the [Bugs topic](https://t.me/KRILIKD/3), then open a [bug report](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) with the log number the bot returns. Do not attach logs to a public issue; see [Support](#-support).

Installing the whole stack? Go from the bottom layer up: KRILIKD Kernel (boot once), [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS), [KriZygisk](https://github.com/krilikd-factory/KriZygisk), [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY) and [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost), then a reboot. Only the kernel has to come first; the modules find each other at boot, so their order is not critical.

[Installation guide](docs/installation.md) · [Kernel Flasher](docs/kernelflasher.md) · [After installation](docs/post-install.md)

## 🎨 SukiSU Nova themes

Black background with thin gold lines, emerald accent, light and dark mode in one file. One theme for each interface style of the manager:

| Material | Miuix |
|:---:|:---:|
| <img src="docs/themes/material.jpg" width="400" alt="Material: Home and Modules"> | <img src="docs/themes/miuix.jpg" width="400" alt="Miuix: Home and Modules"> |
| Emerald cards, liquid glass bottom bar (Android 13+) | Near-black cards in the look of the ASB WebUI |
| **[⬇️ Material](https://github.com/krilikd-factory/KRILIKD-KERNEL/raw/main/docs/themes/KRILIKD-FACTORY-Material.sukisu)** | **[⬇️ Miuix](https://github.com/krilikd-factory/KRILIKD-KERNEL/raw/main/docs/themes/KRILIKD-FACTORY-Miuix.sukisu)** |

Install: download the `.sukisu` file, then in SukiSU Nova open **Settings → Theme → Theme → Import theme package**. Made on SukiSU Nova 3.0.1 (35207). The theme replaces your current colours, backgrounds and interface style: to keep them, use **Export theme package** first.

## 🏗️ Build your own

Open **Actions → [Build Kernels](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/main.yml) → Run workflow** and choose a specific family, patch level, root implementation and feature set. Avoid `All` for a first build: it starts many jobs. The **[KRILIKD · ASB group build](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml)** makes the eight kernels above: root flavor (or `All root managers`), feature exclusions, opt-in exec gate (`krilikd_exec_gate`), 4 KB pages only, and `extra_noroot_15r` for the No Root kernel. Telegram publishing needs configured secrets.

| Artifact | What you can inspect |
|---|---|
| 📦 **AnyKernel3** | Flashable kernel ZIP with the install guard. The name carries the build date and time, Moscow: `…-SukiSU-Nova-20270102-0354-KRILIKD-AnyKernel3.zip` |
| 📋 **BuildInfo** | Final `.config`, Source provenance, Patch lifecycle decisions, capabilities and safety checks |
| 📌 **Pins** | Exact component revisions and a device-validation template |
| 🧩 **Companion modules** | Matching VPN Hide and NoMount files when selected |
| 🛠️ **Rejects** | Patch rejects, when produced by the build |

See the [build guide](docs/build-from-fork.md) for the full procedure.

## 📚 Documentation

- [Features](docs/features.md) · [Exec gate](docs/krilikd-exec-gate.md) · [Caps & energy](docs/krilikd-caps.md) · [ASB integration](docs/asb-integration.md)
- [Installation](docs/installation.md) · [After installation](docs/post-install.md) · [Kernel Flasher](docs/kernelflasher.md) · [magiskboot](docs/magiskboot.md)
- [Build in your own fork](docs/build-from-fork.md) · [Design notes and change history (Russian)](docs/KRILIKD.md) · [Implementation status](docs/KRILIKD_IMPLEMENTATION_STATUS.md) · [Changelog](CHANGELOG.md)
- [License: GPL-3.0-or-later](LICENSE) · [Notice](NOTICE) · [Third-party notices and licenses](THIRD_PARTY_NOTICES.md)

## 💬 Support

| | Where to go |
|:---|:---|
| ❓ **Question** | Mention [@KRILIKD_AI](https://t.me/KRILIKD_AI) in the [KRILIKD FACTORY group](https://t.me/KRILIKD) or write to it in a private chat. |
| 🐞 **Bug** | Collect the log in the ASB WebUI (**Logs → Send logs**), or attach it in the bot's private chat or the [Bugs topic](https://t.me/KRILIKD/3); the bot answers with a log number. Then describe the bug in the GitHub Issues of the right project ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) · [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS/issues/new/choose) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/issues/new/choose) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/issues/new/choose) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/issues/new/choose)) and give that number. Never attach logs to a public issue. |
| 💡 **Idea** | The [Offers topic](https://t.me/KRILIKD/51) of the group. |
| 🔒 **Vulnerability** | Privately, as [SECURITY.md](.github/SECURITY.md) says: **Report a vulnerability** on the Security tab of the affected repository ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/security) · [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS/security) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/security) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/security) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/security)). Never in public. |

What a log contains, who can read it and how to delete it sooner: [log privacy](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md). The bot answers members of the group.

## ⭐ Support the project

KRILIKD Kernel is built and tested in my free time. If it is useful to you, you can support its development:

<p align="center">
  <a href="https://paypal.me/lugaru46"><img src="https://img.shields.io/badge/PayPal-Support-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="PayPal"></a>
  <a href="https://revolut.me/dmytroa6f7"><img src="https://img.shields.io/badge/Revolut-Support-191C1F?style=for-the-badge&logo=revolut&logoColor=white" alt="Revolut"></a>
</p>

<details>
<summary><b>🪙 Crypto</b> — BTC · ETH · USDT · USDC · SOL · GRAM</summary>

| Asset | Network | Address |
|:--|:--|:--|
| <img src="https://img.shields.io/badge/BTC-F7931A?style=flat-square&logo=bitcoin&logoColor=white" alt="BTC"> | Bitcoin | `3FFogzCGvtJJN4dpxE9QVh1LXJmfFW76ij` |
| <img src="https://img.shields.io/badge/ETH-627EEA?style=flat-square&logo=ethereum&logoColor=white" alt="ETH"> | Ethereum | `0x7ecB66B9F29919D05f602Ba849AB7fAacbe8787e` |
| <img src="https://img.shields.io/badge/USDT-26A17B?style=flat-square&logo=tether&logoColor=white" alt="USDT"> | TRON · TRC-20 | `TWfAxWvU5MRjm87Qsy8uXep7Z3AFAiATuo` |
| <img src="https://img.shields.io/badge/USDC-2775CA?style=flat-square&logo=circle&logoColor=white" alt="USDC"> | Solana | `Epvu3PZR3AVqKYpJeHzQm1WUnn22uM2bEkgmqePMX6tN` |
| <img src="https://img.shields.io/badge/SOL-9945FF?style=flat-square&logo=solana&logoColor=white" alt="SOL"> | Solana | `Epvu3PZR3AVqKYpJeHzQm1WUnn22uM2bEkgmqePMX6tN` |
| <img src="https://img.shields.io/badge/GRAM-0098EA?style=flat-square&logo=ton&logoColor=white" alt="GRAM"> | TON | `UQBj9WmZLqZA7kVU3prBM9gxrbr8d569RrrFD7qLe6FblONc` |

<sub>Send only the listed asset on the listed network — a transfer on another network will not arrive.</sub>
</details>

## 🙏 Credits

This project builds on the work of [Android Common Kernel / GKI](https://android.googlesource.com/kernel/common/), [Wild Kernels](https://github.com/WildKernels/GKI_KernelSU_SUSFS), [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches) and the developer community. Thanks to the authors of [KernelSU](https://github.com/tiann/KernelSU), [KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next), [SUSFS](https://gitlab.com/simonpunk/susfs4ksu), [NoMount](https://github.com/maxsteeel/nomount), [Baseband Guard](https://github.com/vc-teahouse/Baseband-guard), [DroidSpaces](https://github.com/ravindu644/Droidspaces-OSS), [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel), [VPN Hide](https://github.com/okhsunrog/vpnhide), [USB Arsenal](https://github.com/ravindu644/USB-Arsenal), [BORE](https://github.com/firelzrd/bore-scheduler), [ADIOS](https://github.com/firelzrd/adios) and [AnyKernel3](https://github.com/osm0sis/AnyKernel3). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for full attribution and license details.
