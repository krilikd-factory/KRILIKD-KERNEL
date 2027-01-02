<p align="center">
  <a href="../README.md"><img src="https://img.shields.io/badge/🇬🇧%20English-1f2937?style=flat-square" alt="English"></a>
  <a href="README.ru.md"><img src="https://img.shields.io/badge/🇷🇺%20Русский-16a34a?style=flat-square" alt="Русский"></a>
</p>

<div align="center">

<p align="center">
  <img src="assets/readme-banner.svg" alt="KRILIKD Kernel — кастомные GKI-ядра для OnePlus: SukiSU Nova или KernelSU-Next, SUSFS, BORE + ADIOS, exec gate. Одна система с KriSUSFS, KriZygisk, KRINTEGRITY и AutoSystemBoost" width="100%" align="top"><br><a href="https://github.com/krilikd-factory/KRILIKD-KERNEL/blob/main/docs/README.ru.md"><img src="assets/readme-stack-1.svg" alt="KRILIKD Kernel" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriSUSFS"><img src="assets/readme-stack-2.svg" alt="KriSUSFS" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriZygisk/blob/main/docs/README.ru.md"><img src="assets/readme-stack-3.svg" alt="KriZygisk" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="assets/readme-stack-4.svg" alt="KRINTEGRITY" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/README.ru.md"><img src="assets/readme-stack-5.svg" alt="AutoSystemBoost" width="20%" align="top"></a>
</p>

**Кастомное GKI-ядро для устройств OnePlus**<br>
SukiSU Nova / KernelSU-Next · SUSFS · современные планировщики · интеграция с AutoSystemBoost

![GKI 6.1, 6.6, 6.12](https://img.shields.io/badge/GKI-6.1_%C2%B7_6.6_%C2%B7_6.12-16a34a?style=for-the-badge)
![Root: SukiSU Nova или KernelSU-Next](https://img.shields.io/badge/Root-SukiSU_Nova_%C2%B7_KernelSU--Next-0f766e?style=for-the-badge)
![SUSFS встроен](https://img.shields.io/badge/SUSFS-Встроен-0ea5e9?style=for-the-badge)
![Планировщик: BORE + ADIOS](https://img.shields.io/badge/Планировщик-BORE_%2B_ADIOS-dc2626?style=for-the-badge)
![VPN Hide встроен](https://img.shields.io/badge/VPN_Hide-Встроен-f59e0b?style=for-the-badge)

[![Последний релиз](https://img.shields.io/github/v/release/krilikd-factory/KRILIKD-KERNEL?style=for-the-badge&logo=github&label=%D0%A0%D0%B5%D0%BB%D0%B8%D0%B7&color=16a34a)](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest)
[![Последнее обновление](https://img.shields.io/github/last-commit/krilikd-factory/KRILIKD-KERNEL/main?style=for-the-badge&logo=github&label=Обновлено)](https://github.com/krilikd-factory/KRILIKD-KERNEL/commits/main)
[![Звёзды GitHub](https://img.shields.io/github/stars/krilikd-factory/KRILIKD-KERNEL?style=for-the-badge&logo=github&label=%D0%97%D0%B2%D1%91%D0%B7%D0%B4%D1%8B)](https://github.com/krilikd-factory/KRILIKD-KERNEL/stargazers)

[![Скачать](https://img.shields.io/badge/%E2%AC%87%EF%B8%8F_%D0%A1%D0%BA%D0%B0%D1%87%D0%B0%D1%82%D1%8C-16a34a?style=for-the-badge&logo=github&logoColor=white)](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest)
[![Документация](https://img.shields.io/badge/%F0%9F%93%9A_%D0%94%D0%BE%D0%BA%D1%83%D0%BC%D0%B5%D0%BD%D1%82%D0%B0%D1%86%D0%B8%D1%8F-0f766e?style=for-the-badge&logo=github&logoColor=white)](KRILIKD.md)
[![Изменения](https://img.shields.io/badge/%F0%9F%93%9D_%D0%98%D0%B7%D0%BC%D0%B5%D0%BD%D0%B5%D0%BD%D0%B8%D1%8F-334155?style=for-the-badge&logo=github&logoColor=white)](../CHANGELOG.md)
[![Telegram](https://img.shields.io/badge/Telegram-229ED9?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/KRILIKD/3042)<br>
<a href="https://github.com/krilikd-factory/KriSUSFS"><img src="https://img.shields.io/badge/KriSUSFS-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAzFBMVEVc0qyjm1wisIjl0ZMYKRkXalFYVS3Wrltcl2jc8OVWsJEGHwMQTjZocEy0hzcslHDixXim0aKPaCgoz6Ci4MzBkTxhXiWtll9GMxh24cPMu4fr05MXLQipjUuptpPRrmGUeDWJeEPRsmnfyY42RBVYTjFsXyqNeVGdgj2cwXzOuoXkw3jjyoiAbTeJfj3ErH3Vv4MAAAAPmHIGJRgPd1fQplPw1pIQo3sQh2XHmkYCGxO3lk0MOComyZouh2v3467Tt2w1RScv1qameC5WeMjoAAAARHRSTlP%2F%2Ff%2Fz%2F%2F%2F%2F7v%2F%2F%2Fyb%2F%2F%2Fj%2F9%2F%2F9%2F%2F%2F8XyH%2F%2F%2F%2BfRK3%2FpqL%2FYWlJDY8Tnv80pDwOeStIAv%2F%2F%2F%2F79%2F%2F%2F%2B%2F%2F7%2F%2F%2F%2F%2B%2Fv%2F%2F%2F1sRRXkAAAXFSURBVHjanZcJd9o6EIUtZMmKbXklhNCs3dvXtxQvxDYxJvz%2F%2F%2FTuyJCS4NAmwzksxvPpztVq6%2Bfx%2BPHjNzdYR%2F89e1eW787eDPiCdM6B%2BPImgPcB6dZDagHx3ns94D%2FkxQ%2FWeGw9xCC9fyXgX6iPLet8jDi3rJjzv85eASDvuEmPESTCiqNoGGG9WLxFbbtauwCd4yePoiErDgEf%2BuLPodxyxcwRrmXi3oqA%2BC3gOzfq%2B3AFW3VsR0ityHGuz44Czox3ZB8Z57pitSob4bqRIcSdxQ4Q%2B4BPpvjUiks07rocAk7KEhJU51J0sTsiFe8%2FDQO2xSPK2Nyv9GrVdbzxVafwmwFjpanVATEA%2BM5Xq7iv3CX1bsskBGhddo1k7QhA5pIb9%2FffHMc5ewY4e7dL79VfqbZVcsW7LIMEqdu2ZUyNDAGIPSusXTpZf77NDxVXrfBnq1Iul5J3jS9alBGOQCAE6iDE348Aaj7te97iV24Yojkh9Kp0Mt%2FPWNRIIRhr2zBkxVZEqjrn%2BhHAV9Zj18P8sKX2fL4q10vfX8qIJCAflws1Gm3H1chx9gApejk2%2BaEboX6h0AUls5cImyRoJQTlowwUwhgAxXNAydF7o5Bab4WQRoCJNSSshRCKAQ2CKio1egrgqSkfhJD0s9Y40AuAhMa40DZK9D6gPxD7gJIA7siNSD4RBBzg23wQnKJZChbm4u5ONY0Kw0EAroUsIrNEawRkO0DGHJKQ53nIGnXX5x8C7gGAQHIgX3LOsrVmFEqvs4Yk5LlqVHs3CHh4eEgJQP4zlfuMa9Z1TGsptdZNc6uZ9nOFKlDGfD4IsL4xFYIPt%2FI15xrt2plt21m2tNdSNmxpisjzO3ikDgH3Fos6RgpzEhBJSiYb6cPOZMES3wAUCwIWDgBQgFIMjFysS8yiJdrOsrqmd2hpCoaxoBU8UeHdfDEEmM%2FRfKsEBHSyrmtb9y5qadfZuiEJuu%2BLFwALAPC%2FWHNm23q2%2BhXlTNu1TGg4EgA2DgDuDYAc0H02p9YTmSS3t7OSlxAlex%2FvCLAYABhCLjBukD1jtkw2FcUmsccnWO8aOyMfRQ9YDADIBFHLcsWv4pNpErCqKBx%2BMtvI6ckJEFFSE%2BEoQNRYSTluv5oGTdXITON7xaZXJ4SImsw%2FCrjLM2qfbtZyU3UYATW%2BsyAhDggOEQYB9z3AtvnK3IoKNlVjBpHdFJtk2l%2FF%2BpgJ6oX5MMC3Oedjc6udBAXrAaxoEttcHPOikMstoHpWQgrAkmFvGRuCTIKq6AFFhd40%2BWOnqqQ%2FCEi3CjosS4agZVIVmvJlcboxHozjoqrsbQnzZ4BdCTWLIoOI0Y0Nn2EaFmRBjOavqirIplsF8%2FmBghSARmXS6RGQEBQYCChgI%2FU4ZhhSGIxJshwA8F5BrmdM1tktts9udjWlkRhUyE8kZVcSc1MGiRQHgIinBFj4HS9oBteywf5JjVP0HwnSaWIHwcbfAk73APdUQc44v63NIlBn8rboo6qagLL7hSGTp5uthCrYB6RpOvIj2o37qCnMorT9%2BhiPEvYBEeWTAI1bH1%2B7yJ68ZLCRhnAA8Dl35JrCPhZTSFgT4HQfEFkQUOL8Q9E5u%2BJ3ARNPtxFQwAXV7AG86yhiIc4MDduFuW8zHAD47PT0xvt1xPEm1x1b%2B%2FIgUA%2Fe6PU0guDmo%2FfkkOVNaPnFgif2w3%2BM%2FasSw3HiPT%2BleRefGXZOM0TmtP%2FlL4QOguTzhTdwTvQuLgts%2FVhrtpChCOHOzYX3wlHX%2B3iJHRXb1mJHeRYh5sST9OdnZc%2BboBcZ7b2LxSFFYT5PPO%2Foad3z%2FgFC%2FUIs9tOb5%2BlDzwued9kjFk8ICqPpxvP%2B6JEHVjgOrNgjhEj%2FeuH98UMXrECHPOaTd2ziveapDW5iNqg%2BH%2BdCNvG8Vz43et5XMyrmihWDxf%2F%2B0bcfWKwoLi%2B8Nz58exMgLife25%2FegTie%2FvPn%2F0JBPW8UfNeqAAAAAElFTkSuQmCC" alt="KriSUSFS — модуль, который управляет SUSFS ядра из пользовательского пространства"></a>
<a href="https://github.com/krilikd-factory/KriZygisk/blob/main/docs/README.ru.md"><img src="https://img.shields.io/badge/KriZygisk-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAtFBMVEVY1K7Qq1whsomlllcilXLt15YbZk4s0qNWr5MXUzjmxXhij2QEIALl8dcLOCldXS9bcEtr5cKRcS%2BuhzuX0KSr4dBiXyWHe0SslV6ZspDq0pKnjUrTsGLDlD7Ts2omOg6SdzTiy5BOOA5SSzCegTqgw3w5RBWGc03OuoXOu4Hkw3jjyohNMxp%2BbCiAbTeJfj3ErH3Vv4MAAAAPl3EPh2YMZ0sNSDTy15INd1crx5rQp1X0%2FPj%2Btnz%2BAAAAPHRSTlP%2F%2BP%2F9%2F%2FX%2F%2F%2F%2F%2F%2Bv8o%2F%2F%2F%2F%2F%2F%2F%2F8f%2F%2FXv8h%2F5%2BopfdgRJxp%2Fwyn%2F0wUNP%2BkPAqADnkrSAL%2F%2F%2F%2F%2F%2Fv%2F%2F%2Ff8rrXRlAAAFtklEQVR42p2Xa3ubOBCFEYMEQsKiYMdJ2zTpvd371iAw%2Bf%2F%2Fa89I2LG9dtpEn5InOa9mjkYzIvnx9Pr995%2F8Q%2FLkX69fD8Pr6xcDvkIuJRBfXwSw7yFPiiKRUr6zzwf8i62XBQlBZsmIZwL%2BQfTLpPg%2ByLKkYgvEb9fPALB3MsmTGykWi2ky%2BHFZlucRZwAf30d5UpCkxYImUyT4FbG8%2B%2BNXAO85%2BTx5BYCBA%2BuJGJAk26QE4qeAbyxPklfQJ4WiSUzkVAAk%2BRZ5vL1%2BEhCTT3h76AtlaO3IqKKYEcnn%2FyGSM8nP8sIoQd6T0GZH4DyEePfxPADJS07%2BUQ8TAZBGMWGXRyKAOAP4hmoJye%2F1mZJDrVQtS5VlewIQn4G4PgFcv97Jd%2FosU%2FUgvVJeAHNISLZbFOjOimQnD95FedRnigajFIdACoTskZDnCSP%2B2gN4%2B3y%2F%2FU6vOABTqIUoNQOydE8AAjXydg%2Fg7V%2Ft9QCk0Pc0kKahvCmcMCoS0mS%2FtqkQB4Cd%2BUGf8j8rL6UbqgcplkVNPhDSNN0%2BAqZjwH6F%2FRFALSZZVVIKxK1cvyfkef40IA165amUD%2FBWECp5aXw%2FZjOBEXl%2BDBjyA30EOGw%2FyEGQXqhiuVSqV10AgBDWBcA26ntdVrhWYqqpXhOWUf14REjPAvKoz0Yt0E3lREVVoexwJU3W92PXbXaE9BSQx9PdBeCGAbemHkdDzmltklURQths0v06AeSzNQB0Y99C3zrvtUYpeq%2BqagXsPoSLgKjvRtVA3yB2ulnyJSgeHlaFPgnhEmCDALSjtmHvqKq4NCoG4CSPQjgDYG82DPDUNM3aLfwirJsHAGofc9gTLgGQQV%2BTaxqFoszq2nskwAA323gZwKeTMcAL4RZO89XBMa6CviAKOQCQXQbMFigMFO0%2FOOdquMD6arVAb1TRhFjS2Qkg7dIdgDsJH%2BDiQ9Nw%2Bqz33qGqZxNw0CjKY0BqpOnSCNASnaTve%2BUX1axXWnsx8Y0CYDPWou6OAdvsRgYCAL0ZkC6WDu6F%2FRlAwqkA6OuyNN1GHAHSEVfXjBnwuAe1ZkA165eNQ0Fq5OA5B9ZTvzkFZP2SCcigloIDULO8wmhUjVaabUQOQc%2FHeQxgAmfRd2whAjBRv1qhIaVaIIZg46gN6xHpMSAUMRNIa1miA6oqym8IVn5oqcWd9NPk%2FV5%2FCggEQgzBQl8F8258WAuBqxVtDPGHozgBxDLmVl5KpVXN8hVG4vIm3CkxwUitJ0Fip98ct%2FVtrOPeEFehXkKfFLGUp2lqZAkXYOO0rtUY9YeAMgBQjdkGwxhFr9HKCjSSxbwatMfG%2B%2FVatH6n34jbA0DQ50hClWUNExT6CNU178pLyGFqYEEthH4EtIeAeJ%2FTDgGgkskXtQgrNJQJHVZozFPdCNefA5RzR0r7slS6Lr%2FTQtUIwDmiLiNZoUU6MTmvp1BDlwBpZqRQo8LuIPDbqkBTEtAPE1Bao1VNLpsBt4eAMgmAkWQ9ZqNSTPB4XC0LDNiKB1TQ972b2piDoQOAfRsRKSxU3BSVFjzTgKA4YKc168dxhBOaWwLd3t7bxyeOvQLiM2dA4ya0Va4ZnAD6UdS3Qd9lygk3ZiRuP32xR48seyVKYXrTc8cKMTChHio%2BAKpRBLifHfqldsq0or2yp680a9%2Fw0557LlzKIsGVEjVI1HgdRyMPnbZt%2F7T2zDsRiAlTNPa1MBwg5cEa9GMsoIza9t7aC09d%2B4WjCITNTODZ3uxGCuSC7u%2Fs5beyhRVABBsCgVfr5268wcsMydsnX%2BvW%2Fj0JYbJdDBMuUZyJOHlBp%2FJz3wtsBdycCeu1jwMNcnFv7S998tg7dpMJXJTo5B0nLz7d2V%2F%2B6LJXBAQIHT8XOk6eruxzvtrgJhqRYcRmlttnfjda%2B4mr4nLyP%2F%2F0jVYglzd39oUf3%2FYKiDdX9uVf70A8Lf%2Fx4z%2BV9%2BOue11KGAAAAABJRU5ErkJggg%3D%3D" alt="KriZygisk — Zygisk для ASB"></a>
<a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="https://img.shields.io/badge/KRINTEGRITY-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAA8FBMVEXUrl7j1Zuimltm0KpgVCmLbjIdMhwfZkthlWgwknBZspU106aO7M1cc1Th%2BueuiDqf2J8IDgVp5sGsr5JgXSTaxXk1SzJEPBuul2EqqoXJu4jr0pLDlD4gNAykiknUsmTTs2qSeDSLeULhy49SSzCOeUyggjyfwnt8ZyvOuoXjyog8RxJNMxqAbTeFejrVv4PkxHsAAAAINicCKBwQl3EBLCLQplUpxpjx1pMu1qYquI4QpHrHmkgOh2X346lP1q8LdlfpxXYQRTQMZ0sYtIkbyJdQ47hLyqYAJwACGxG1lUvSxpHszIMRUzoMg10WrIJRh2FEAAAAUHRSTlPx7%2F7%2F%2F%2F7%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2Fr%2FyL%2F%2F1%2Fq%2F%2F8i%2F%2F%2Bf%2Bkepo2Ca%2F2gMFLD%2FkzQ8SAoOe0i1Av%2F%2F%2F%2F%2F%2B%2F%2F7%2F%2F%2F%2F%2B%2F%2F7%2F%2F%2F7%2F%2F%2F%2F%2F%2F%2F8s%2F%2Fz%2F%2Fv%2F%2F%2Fz08r0YAAAWGSURBVHjanZcLQ6JMFIaHYbippKRZue5u7fXb%2Fa47gCBqCGYCYv3%2Ff%2FOdM6DhJa19yyLofeacMxdmyK%2Fj%2BvnzxD%2BQo0%2Bv3vn%2Bu6vfBnwFuyQB4utvAazPYJeHQxkQN9bbAf%2BCrzUMG41w2Mpz6eaNAEy%2BFYbnDdA5IqL%2Frt4AQLsUDmVZroHg11BuRdHHr68EfCmSD2VZbwvpshx68kUU3fz1GsDnInls3ZTuQJKJUSwQcXFzEvBDEsmD3dB0SiIQobpmAMLzMI%2Bro4AieWHXl3d3vWwAyojvUxMQC8%2F7vocgB5Ovof3OpwoFKTT3%2FZyatYXIg5CbL4cBkPxdqw52WdfBTjXOmcLgm%2FMu9fNIN2qLsD6XCSAOAH5AwVoPD%2BfgNyi0bvI4jm2VUtWGC24SP6JICOved0Bc7QCu3hV28C%2FQv4zRZUM3%2BLlpIysmeUkIPY8Ssi4FWdslufTXIH4KFu52wQ7KierymPMsj8yCMJzLiPh7A8Dm62AXfhOqzzlX7TYk4rdaPvQktW24RXNiXtcWiKjPdSBsANIdtg7%2BMFwY0Cy0nmIdfKlx1jhv4VhgKURBooEWCMBi4d0TUgFg%2Bw8PD6FIwISyQ0nRfnYGs6nVgqplKnRKREwDCCjvfrANQMEQggAgARvHMNrPGjJOyBb0PrWxDHQaBPX6HkAqASKArgAUzXsgnNMhHSCgS6AKgVcHbQP8%2BjoAerfkBcCTGwsvqOmyJ8tBUAA4wRwCxB4AQGkCrQddiABJ8jz4Rz1VNbjYACjJpteCEOwBcIRcz5aSiYBlAQhSUFABMJJpEALe2gYM69i5Qa29XLZNBPhLEUGcpnEZQRMAZrvXa%2BtI2AOgvGuK05dVAEEcBxXAJ3xOneuXAIHGKL3kVYBtl4AxAvilonQ15%2BkedSgCR%2FNhGApAywsm194kTSd4AQAFAdANq0dn9HQQUN8CLI3pdDpxHMdwJpOJsQMAwtMBQLAB9PLoQgfC1DHAPtGzcV%2BxXQQMCgBoD%2BAVAGxH7eJySkUQonnwqyKCgQCMXgDcbwCuzWACEapBFmAfN5ntqm8AuEAQiIGuD8DPbPC77jNgdBjwtAYAwXZTW3T7GMqXunbhB0AsAKOn0VEAdyENN1VhZDXV1HVt7hb3N4DRHsDz5vfPAJGG%2BqnLmMrUMvwNwDkIGFYALn5hIZjJsHzib3G%2FAhi%2FFIG7kc1omyqX9vOd4wDohdk2QP3UVpi6DVidBoDBhn6DT8rOxiwtrsWnBCDB2QHUtyKwSylnA2ZX9AxwtgD50KtjDUYzP%2BcVvwCkxWVaAMYCgKoALnJsfw4ALc93I7hsS0KmAIwBMCkB%2FQpA%2BJ8Ba3%2BKEawB6S6gWQXM5wIw2wdcZrjPMVl3E4GzD4jmG0BUTUEAKE4qtSziSUC0D8ApNWaquluDfhVwIQuAoxFSDKQKQMmERHdySmOx0Dl6VgFYHyNE3BtLVK%2B7JqQCwBTcKSkAUHviuQELZdbv31rPWxyrA4jvgT4WC0A3FhscXBsLAHgvFViQusVzDda4%2Frc%2Fra1NVtKBUunQEDSlTWcgbbWKVQTgfObwY7XqFs9Zs9%2FsJLu7NCv5QAZUn82m08fHaYngrA2TkeOOicczcU%2FTlGbzj8Q6sE9M3n%2BgGTWwQpPJFBkrlUhjRY1XKw3NgJ4K%2B%2Fvkha0uIODVZ4xKxGwGETDGV4VbwwW%2B2byt2nf3yhaWokBMJo9IMBnX0I12eL9kkLx1dLduWf8MYDHfBKEV9vL1lHUs6%2BR5IUkwD31didIt7LdJ8qojT1kKgSiFb7dv75NXH7qSDsWNxEY6vNw6yVtObZbVgVGnb%2BwHkj91bkyS26IUkPz4UPKnj75FKejgheRfc%2FhOOoD40El%2B%2F%2FQOiOP2X7%2F%2BB3zK0M8bUXmtAAAAAElFTkSuQmCC" alt="KRINTEGRITY — Play Integrity и аттестация keystore для стека"></a>
<a href="https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/README.ru.md"><img src="https://img.shields.io/badge/AutoSystemBoost-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEVip52d5%2BEXa1gnnJISlHJo4NdSZGCUqaVg07Uy0bIKExDW3%2BhhhnyMxrfRoPXp2KD9cZcrQz0AVVX%2B12mopdLkiKE%2Fw8CDh28AAAALKiQONCz2%2BPcJKyTk6%2BkKIx3O2dVu18oAVQC4x8IJGRRSysMNMyswuLiouLNMWFSL5NUVQTgnpqgIJB6JlpLT4dzX5%2BQIZkw0WFKu6%2BUqOTN4iYWxwrvHycgzhXBRtK1ndnGx19AzSERWaGNHxLiYp6OS2M8%2B2Tc%2FAAAAQHRSTlP%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F8D%2F%2F%2F%2F%2F%2F8A%2Fv7%2Fu%2F%2F%2B%2F%2F8D%2F%2F%2F%2Fu%2F%2F%2F%2F%2F%2F%2B%2F7v%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FjDxDrwAABBZJREFUeNrtl%2Bl2ozgQhUusXrCTdJKZBgZBQxKWBGPM4gUM7%2F9WXQLbGBvndM%2FyZ07uObFkVPdTSciSAt%2F%2FoeAL8L8E%2FPj%2B41wX3%2F6LDD7%2B%2Bkyvr6%2Bftn98gNqTdqHhR%2Be6AJyzVEpVLWiLm1HDgKYnqnFA6romEKu07Vv7NUCbKeXIVNdXvu8TRNCh7IcBh4FqQHS9AViWJRJQtRuIW5MI2L0RtX7rxToRtE8B3Uyz%2Fo3Q92vmt%2FyV3xG024DOL5FI1yU4%2BFcoQmJ18E3C0BooVphAyJHGzgawIuKLOLwWYGAJ4QBW%2BtSz%2FNbPtH97s0AdIsDAEoxX%2FlSXofPvx28oMRjKAQaWMBBfN475M%2F%2Be%2BfkXRR0gDAC42ie6cdn%2F2%2FsbDP0m4NIfaBLxV7p%2B5X%2FnxfjXAEAsnEO2ADv%2FO4rfgHY9DXDlD4hv%2BZF%2FBPxxAPA8%2F94HaCfAuT%2FQYt8X69oS9%2FvNpu266Z4JiiAIPgOwRpWtn3rTCphaM4rbxMeojnAOwMpDXMpTEkWRofdkGNHOftqBFAdN3BUAP4oydc2jbwc7VsyAh4UesUxmh5bIrlIpUKnaAXDT0mKwe33yAs%2F8wsjiBZ0I%2FGgvbM6aIzeN1XanQwB9SM1%2BwvpOmAn4DARDN3b6QsB0eP4ixt5qtAWkUTvKTjrwugCMIwhgNoWAkF4IypQoA7i48xh9RYIgCwJGLYAXhMVOwDkQYHEZZeghVSE1TKaFuYjwb8Hqhsxhj1xmgIyZcrMdZ%2BN8LLNTJIY1gabhOVCZefstn5tHrTn84NbmeqkAt7Sz5RqUJWcfm6fzaUuyo60DsSl7SpWZ%2BfT53rQbZWvI7RwU2waOW8umu0Ypbt622tPpfG7mbrX1bFuj4MRZ6kycRL6%2Fv88zZnftqem6bma7rp3neYYFK8kuyxo8%2BufyxJlQ2U1wDlRHU6qwnEjP988PD95WCau7u8c7txXx62NtJZIwVUov8Z7mT0kihZWk0nYdOFoZVmFVeaqDuUwKBig8TypLmRBRlkrJkySsiROUQ5OtLMsVYHS3Hzi4FrdpKIfpViqKu8fHPycOagKiKJZN1cEqJJ6EUVWYSrFG6cWujA%2BSogmQw8zdbkuP5VCLM09ita3iymGIHZRekahHd39bbyhUnSRJgSRFHqFm9YwVgJAiSZI24hB8fS6ccqE4Lfx4PBIJYUMfj8drzaFdtwPb%2BunwPYYt12gTGUEcMQBHD%2BNU%2B%2Bc0vTpY2FtxqBMsOX4%2FarQHnltiBvhYvTofKdDrg0FtXi23XHKNWKk69OL4Ow4X6I37FV6PGjO6A027cdOibCXeInym07vv5uC3CGceNoSzVfF7dmb9Wxn0rzgfrXq329s6v%2BS2%2Bpev%2B%2Be3%2B2%2FfhqpXd%2F6v%2F5m%2BAEw%2FAWtlqKSwIQCZAAAAAElFTkSuQmCC" alt="AutoSystemBoost — модуль, для которого созданы KriZygisk и ядро KRILIKD"></a>

[Возможности](#-возможности) · [Совместимость](#-совместимость) · [Скачать и установить](#-скачать-и-установить) · [Темы](#-темы-sukisu-nova) · [Собрать своё](#-собрать-своё) · [Документация](#-документация)

</div>

> **KRILIKD** — самостоятельный проект ядер для OnePlus на базе Android Common Kernel (GKI). Он объединяет root-интеграции, патчи совместимости и инструменты для настройки устройства; чью работу он использует — в разделе [Благодарности](#-благодарности). Состав зависит от семейства ядра и выбранных параметров сборки.

> [!CAUTION]
> Неподходящее ядро может привести к невозможности загрузки. До установки проверьте семейство **стокового ядра**, совместимость прошивки и размер страницы памяти; сохраните резервные копии затрагиваемых разделов и подготовьте способ восстановления именно для своей модели. Успешная сборка не означает проверенную загрузку или совместимость устройства.

## ✨ Возможности

| Возможность | Что даёт | Особенности сборки и устройства |
|---|---|---|
| 👑 **Root** | Релизы выходят с SukiSU Nova (в имени файла `SukiSU-Nova`, до 01.01.2027 включительно — `SukiSU-Ultra`) или KernelSU-Next; система сборки умеет также KernelSU, BakaSU, KowSU, FinaSU и ядро без root | Используйте менеджер, соответствующий выбранному root. Совместимость с SUSFS зависит от варианта. |
| 🛡️ **SUSFS** | Интеграция приватности на стороне ядра для совместимых конфигураций KernelSU | Требует совместимой пользовательской части: в этом стеке SUSFS управляет модуль [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS). Не гарантирует прохождение проверок всех приложений; Play Integrity и аттестация keystore — задача [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY). |
| 🧩 **NoMount** | Поддержка NoMount в ядре для работы с монтированием модулей | Встроен по умолчанию; метамодуль для пользовательской части — отдельный файл релиза. |
| 🔐 **Baseband Guard** | Защита критических разделов и узлов устройств от несанкционированной записи | Работает в сборках, где выбран BBG. |
| 🩹 **Исправления безопасности** | Правки из Linux stable и Android Common Kernel, которых нет в исходниках телефонов: сеть, AF_UNIX, epoll, aio, binder, pipe; потеря данных f2fs при fsync и обращение FUSE-BPF к освобождённой памяти | Всегда включены в `6.12`, `6.6` и `6.1`. От 17 до 28 уязвимостей на ядро, список — в [security-fixes](../.github/actions/security-fixes/README.md). |
| 🌐 **Сеть** | WireGuard, BBR/BBRv3, CUBIC, CAKE, IPSet, IPv4/IPv6 NAT, conntrack, CIFS, TTL/HL и запрашиваемая поддержка xtables TPROXY/socket | Зависит от Kconfig и пользовательских инструментов. |
| 🕵️ **VPN Hide** | Интеграция VPN Hide в ядро | Используйте соответствующий companion-модуль; не устанавливайте поверх `vpnhide-kmod`. |
| 🔌 **USB Arsenal** | Функции USB gadget и режимы ISO/DVD/CD-ROM, где они поддерживаются | Набор режимов зависит от ядра, устройства и прошивки. |
| 🎮 **NTSync** | Примитивы синхронизации, совместимые с API Windows NT | Доступны при выборе функции для поддерживаемого семейства ядра. |
| 📦 **DroidSpaces** | Поддержка контейнеров, включая macvlan при соответствующей конфигурации | Зависит от итогового конфига и пользовательской части. |
| 🔎 **BPF и Perf** | BTF, eBPF, FUSE-BPF и возможности профилирования и трассировки | Конкретная программа BPF может всё равно не загрузиться. |
| 🧠 **BORE · ADIOS** | BORE — расширение планировщика CPU поверх EEVDF; ADIOS — адаптивный deadline-планировщик ввода-вывода | BORE включён по умолчанию на 6.12, 6.6 и 6.1 (переключатель `/proc/sys/kernel/sched_bore`); ADIOS встроен в те же ядра и выбирается через `/sys/block/<dev>/queue/scheduler`, принудительно не назначается. |
| 🏃 **FAIR · PELT** | Отобранный патч Sultan для `sched/fair` с периодом полураспада PELT 16 мс; стоимость миграции fair-класса закреплена в 0, поэтому просыпающаяся задача раньше попадает на свободное ядро | `6.12.69`, `6.12.38`, `6.6.118`, `6.1.157`; всегда активно, не зависит от governor, не меняет KMI. Движок «Смарт» в AutoSystemBoost может управлять стоимостью миграции во время работы (stock / auto / off / on). Фиксированный прирост скорости не обещается. |
| 😴 **Спокойный сон** | Если до будильника меньше двух секунд, ядро отказывается засыпать сразу, не записывая данные на диск и не замораживая процессы; просроченный будильник больше не может держать телефон без сна | Во всех ядрах групповой сборки, в том числе без root. Влияние на расход батареи не измерено. |
| 🔋 **Re-Kernel · AWL · SDP 900 mA** | Передача событий приложений и сети совместимым инструментам; блокировщик пробуждений ASB по точным именам; настройка лимита входного тока USB data-порта | 6.12, 6.6 и 6.1; правила AWL изначально пусты и доступны root; поведение зарядки зависит от прошивки. |
| 🚀 **Оптимизации** | Отобранные патчи планировщика, памяти, пробуждений, файловых систем и логирования; сборки 6.12 используют профиль AutoFDO от Google для GKI, если он есть в дереве | Решения отражаются в BuildInfo; фиксированный прирост скорости не обещается. |
| 🔧 **Ptrace · Unicode** | Исправления совместимости для подходящих деревьев ядра | Доступность зависит от семейства и исходников. |
| 🚪 **KRILIKD exec gate · EXECGATE** | Удержание процесса после exec для монитора KriZygisk (`/dev/krilikd_exec_gate`) | Параметр сборки для `6.1`/`6.6`/`6.12`: в Build Kernels включён по умолчанию, в групповой сборке — по выбору, в ядрах релиза есть. Ничего не делает, пока KriZygisk его не взведёт; не дольше 3000 мс, всё отпускается при закрытии. Для стокового GKI есть загружаемый `krilikd_exec_gate.ko`, на устройстве не проверен. См. [exec gate](krilikd-exec-gate.md). |
| 🫥 **Поддержка KriZygisk** | Приложения не видят сокеты KriZygisk в `/proc/net/unix`; root, система и shell видят их как раньше | 6.12, 6.6 и 6.1; настраивать ничего не нужно. |
| 🛡️ **Защита от запрета отката** | Работающая система не может прожечь метку запрета отката через вызов OnePlus в `qcom-scm`; модули прошивки остаются стоковыми | 6.12, 6.6 и 6.1; уже прожжённую метку не возвращает, загрузчик не охватывает. Состояние в `caps` (`arb`, `arb_blocked`), отключение — `krilikd_arb=0`. |
| 📊 **KRILIKD caps · energy** | Файлы только для чтения: `/sys/kernel/krilikd/caps` (идентификатор сборки и компоненты) и `/sys/kernel/krilikd/energy` (расход батареи отдельно в глубоком сне и в бодрствовании, токен `ENERGY`) | Только в KRILIKD; их читает ASB. См. [caps и energy](krilikd-caps.md). |
| 🧪 **Проверка загрузки при сборке** | Каждая сборка сверяет с эталонным ядром Google все символы, которыми могут пользоваться модули производителя: расхождение, от которого телефон может зависнуть на логотипе, видно до прошивки | Для `android16-6.12` новое расхождение останавливает сборку; результат для каждого семейства — в BuildInfo. |
| 🧠 **Память и нагрузка** | MGLRU, PSI и возможности, связанные с zram | ASB определяет интерфейсы во время работы. |

Возможности можно включать и отключать при сборке; подробности — в [справочнике функций](features.md). [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) проверяет каждый интерфейс на устройстве, прежде чем им пользоваться (например, `kernel_sched_nr_migrate` — через приватное монтирование debugfs), см. [интеграцию с ASB](asb-integration.md).

## 📱 Совместимость

Групповая сборка выпускает семь ядер с root (SukiSU Nova или KernelSU-Next) и ещё одно ядро OnePlus 15R без root, все со страницей памяти 4 KB. Страница 16 KB доступна в Build Kernels при сборке одного семейства 6.1, 6.6 или 6.12.

| Устройство | Семейство ядра | Метка файла | Статус |
|---|---|---|---|
| **OnePlus 15 / 15R** | `android16-6.12` | — | Загружается на OnePlus 15, быстрая зарядка работает (телефон автора) |
| **OnePlus 15R / Ace 6T** (прошивка на 6.12.38) | `android16-6.12` | `6.12.38` | Собрано в CI, загрузку проверьте у себя |
| **OnePlus 15R — без root** (для Magisk, без менеджера) | `android16-6.12` | `NoRoot` | Собрано в CI |
| **OnePlus 13 / 13T / Ace 6** | `android15-6.6` | — | Собрано в CI; прошлые сборки загружаются на Ace 6 (в том числе на прошивке 17.0.2.300) и на 13T (логи пользователей). У OnePlus 13 та же платформа и тот же интерфейс модулей, лога с самого 13 пока нет |
| **OnePlus 13R** (исходники OnePlus) | `android14-6.1` | `OnePlus13R` | Собрано в CI; прошлая сборка загружается на OnePlus 13R (отчёт пользователя) |
| **OnePlus Ace 5** (исходники OnePlus, ветка 13R) | `android14-6.1` | `Ace5` | Собрано в CI, на телефоне не подтверждено |
| **OnePlus 12** (общий GKI, AOSP common) | `android14-6.1` | — | Собрано в CI, на устройстве не подтверждено |
| **OnePlus 12** (исходники OnePlus, ветка 13R) | `android14-6.1` | `OnePlus12` | Собрано в CI, на OnePlus 12 не проверялось |

- Оба файла для OnePlus 12 — **только для OnePlus 12**: общий GKI на 13R / Ace 5 **не загружается** (бутлуп на логотипе ColorOS), и установщик там останавливается. На OnePlus 12 начните с общего GKI, файл `OnePlus12` — второй вариант. На 13R берите файл `OnePlus13R`, на Ace 5 — файл `Ace5`.
- Ядра для 13R, Ace 5 и `OnePlus12` собраны из исходников OnePlusOSS SM8650 с исправлением загрузки (убран дублирующий экспорт `test_task_ux`, слоты KABI в `task_struct` в стоковом порядке). Они работают **без HMBird**: OnePlus не опубликовала исходники HMBird для SM8650.
- ZIP пишет только `boot`. Разделы `vendor_boot`, `init_boot` и `recovery` не меняются, кастомное рекавери и fastbootd остаются на месте, см. [рекавери и fastbootd](installation.md#custom-recovery-and-fastbootd).
- Точная версия ядра указана в имени файла и в заметках к релизу. Две сборки 6.12 различаются подверсией: выбирайте ту, что совпадает с ядром телефона. Число после `android` — ветка GKI, а не версия Android.

<details>
<summary><b>🔎 Какое ядро у меня сейчас?</b></summary>

На стоковом ядре — `adb shell uname -r`. На ядре с SUSFS `uname -r` и версия в настройках могут быть подменены; настоящую версию показывает `cat /proc/version`. В root-оболочке файл `cat /sys/kernel/krilikd/caps` есть только у KRILIKD: в нём идентификатор сборки (`stack_id`) и её компоненты (`tokens`), см. [krilikd-caps.md](krilikd-caps.md). Семейство, patch level, размер страницы и состав функций проверяйте в **BuildInfo** выбранного файла. Успешная сборка — ещё не проверенная загрузка; проверьте на своём устройстве.

</details>

## 📥 Скачать и установить

1. Скачайте ZIP для своей модели и метки файла из [последнего релиза](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest) (прежние — [все релизы](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases)); к нему приложены `SHA256SUMS.txt` и подтверждение сборки GitHub (attestation), вход в GitHub не нужен. Те же файлы — в [разделе ядра группы KRILIKD FACTORY](https://t.me/KRILIKD/3042); артефакты [запуска сборки](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml) требуют входа и хранятся ограниченное время.
2. Сохраните стоковый `boot` / `init_boot` и держите способ восстановления (см. инструкцию по установке).
3. Прошейте **AnyKernel3 ZIP** из работающей системы (приложение для прошивки ядра или root-менеджер). Его проверка перед установкой пишет `[STOP]` и ничего не прошивает при чужом семействе ядра, а у сборок под конкретный OnePlus — и при чужой модели телефона или более новой подверсии вендорных модулей; чтобы обойти её, добавьте `force` в имя ZIP. После перезагрузки поставьте из того же релиза **менеджер этого root** (SukiSU Nova или KernelSU-Next), метамодуль **NoMount** и companion-модуль **VPN Hide** (не `vpnhide-kmod`). Для ядра **без root** вместо этого установите или пропатчите Magisk, менеджер не нужен. [KriZygisk](https://github.com/krilikd-factory/KriZygisk) сам взводит exec gate.
4. Проверьте, что работает KRILIKD (`cat /sys/kernel/krilikd/caps` в root-оболочке, см. [Совместимость](#-совместимость)), root, связь, звук, камеру и остальные нужные функции. При проблеме сохраните журнал диагностики и, если доступен, `console-ramoops`, отправьте их боту [@KRILIKD_AI](https://t.me/KRILIKD_AI) в личку или в тему [Bugs](https://t.me/KRILIKD/3), затем откройте [отчёт об ошибке](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) с номером лога, который вернёт бот. Логи к открытой задаче не прикладывайте; см. [Поддержка](#-поддержка).

Ставите весь стек? Порядок снизу вверх, по слоям: KRILIKD Kernel (один раз загрузиться), [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS), [KriZygisk](https://github.com/krilikd-factory/KriZygisk/blob/main/docs/README.ru.md), [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY) и [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/README.ru.md), затем перезагрузка. Первым важно поставить только ядро, порядок модулей между собой не критичен: они находят друг друга при загрузке.

[Инструкция по установке](installation.md) · [Kernel Flasher](kernelflasher.md) · [После установки](post-install.md)

## 🎨 Темы SukiSU Nova

Чёрный фон с тонкими золотыми линиями, изумрудный акцент, светлый и тёмный режим в одном файле. Своя тема для каждого стиля интерфейса менеджера:

| Material | Miuix |
|:---:|:---:|
| <img src="themes/material.jpg" width="400" alt="Material: Home and Modules"> | <img src="themes/miuix.jpg" width="400" alt="Miuix: Home and Modules"> |
| Изумрудные карточки, нижняя панель «жидкое стекло» (Android 13+) | Почти чёрные карточки в духе WebUI ASB |
| **[⬇️ Material](https://github.com/krilikd-factory/KRILIKD-KERNEL/raw/main/docs/themes/KRILIKD-FACTORY-Material.sukisu)** | **[⬇️ Miuix](https://github.com/krilikd-factory/KRILIKD-KERNEL/raw/main/docs/themes/KRILIKD-FACTORY-Miuix.sukisu)** |

Установка: скачайте файл `.sukisu`, затем в SukiSU Nova откройте **Настройки → Тема → Theme → Import theme package**. Сделано на SukiSU Nova 3.0.1 (35207). Тема заменит ваши цвета, фон и стиль интерфейса: чтобы сохранить их, сначала нажмите **Export theme package**.

## 🏗️ Собрать своё

Откройте **Actions → [Build Kernels](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/main.yml) → Run workflow** и выберите конкретные семейство, patch level, root-вариант и функции. Для начала не выбирайте `All`: это запускает множество сборок. Workflow **[KRILIKD · ASB group build](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml)** собирает восемь ядер из таблицы выше: выбор root (или `All root managers`), отключение функций, exec gate по выбору (`krilikd_exec_gate`), только страница 4 KB и `extra_noroot_15r` для ядра без root. Публикация в Telegram требует настройки секретов.

| Артефакт | Что внутри |
|---|---|
| 📦 **AnyKernel3** | ZIP ядра для установки, с проверкой перед установкой. В имени дата и время сборки по Москве: `…-SukiSU-Nova-20270102-0354-KRILIKD-AnyKernel3.zip` |
| 📋 **BuildInfo** | Итоговый `.config`, происхождение исходников, решения по патчам, возможности и проверки |
| 📌 **Pins** | Точные ревизии компонентов и шаблон проверки на устройстве |
| 🧩 **Companion-модули** | Соответствующие VPN Hide и NoMount, когда они выбраны |
| 🛠️ **Rejects** | Не применившиеся части патчей, если они появились при сборке |

Подробный порядок — в [руководстве по сборке](build-from-fork.md).

## 📚 Документация

- [Возможности](features.md) · [Exec gate](krilikd-exec-gate.md) · [Caps и energy](krilikd-caps.md) · [Интеграция с ASB](asb-integration.md)
- [Установка](installation.md) · [После установки](post-install.md) · [Kernel Flasher](kernelflasher.md) · [magiskboot](magiskboot.md)
- [Сборка в своём форке](build-from-fork.md) · [Устройство проекта и история изменений](KRILIKD.md) · [Статус реализации](KRILIKD_IMPLEMENTATION_STATUS.md) · [Изменения](../CHANGELOG.md)
- [Лицензия: GPL-3.0-or-later](../LICENSE) · [Уведомление об авторстве](../NOTICE) · [Уведомления и лицензии сторонних проектов](../THIRD_PARTY_NOTICES.md)

## 💬 Поддержка

| | Куда писать |
|:---|:---|
| ❓ **Вопрос** | Отметьте [@KRILIKD_AI](https://t.me/KRILIKD_AI) в [группе KRILIKD FACTORY](https://t.me/KRILIKD) или напишите ему в личку. |
| 🐞 **Ошибка** | Соберите лог в WebUI ASB (**Логи → Отправить логи**) или приложите его в личке бота или в теме [Bugs](https://t.me/KRILIKD/3); бот ответит номером лога. Затем опишите ошибку в GitHub Issues нужного проекта ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) · [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS/issues/new/choose) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/issues/new/choose) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/issues/new/choose) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/issues/new/choose)) и укажите этот номер. Логи к открытой задаче не прикладывайте. |
| 💡 **Идея** | Тема [Offers/Предложения](https://t.me/KRILIKD/51) в группе. |
| 🔒 **Уязвимость** | Приватно, как сказано в [SECURITY.md](../.github/SECURITY.md#-русский): **Report a vulnerability** во вкладке Security нужного репозитория ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/security) · [KriSUSFS](https://github.com/krilikd-factory/KriSUSFS/security) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/security) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/security) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/security)). Никогда не публично. |

Что внутри лога, кто его видит и как удалить его раньше срока: [приватность логов](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md#-русский). Бот отвечает участникам группы.

## ⭐ Поддержка проекта

KRILIKD Kernel развивается и тестируется в свободное время. Если он вам полезен, можно поддержать разработку:

<p align="center">
  <a href="https://paypal.me/lugaru46"><img src="https://img.shields.io/badge/PayPal-Поддержать-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="PayPal"></a>
  <a href="https://revolut.me/dmytroa6f7"><img src="https://img.shields.io/badge/Revolut-Поддержать-191C1F?style=for-the-badge&logo=revolut&logoColor=white" alt="Revolut"></a>
</p>

<details>
<summary><b>🪙 Криптовалюта</b> — BTC · ETH · USDT · USDC · SOL · GRAM</summary>

| Монета | Сеть | Адрес |
|:--|:--|:--|
| <img src="https://img.shields.io/badge/BTC-F7931A?style=flat-square&logo=bitcoin&logoColor=white" alt="BTC"> | Bitcoin | `3FFogzCGvtJJN4dpxE9QVh1LXJmfFW76ij` |
| <img src="https://img.shields.io/badge/ETH-627EEA?style=flat-square&logo=ethereum&logoColor=white" alt="ETH"> | Ethereum | `0x7ecB66B9F29919D05f602Ba849AB7fAacbe8787e` |
| <img src="https://img.shields.io/badge/USDT-26A17B?style=flat-square&logo=tether&logoColor=white" alt="USDT"> | TRON · TRC-20 | `TWfAxWvU5MRjm87Qsy8uXep7Z3AFAiATuo` |
| <img src="https://img.shields.io/badge/USDC-2775CA?style=flat-square&logo=circle&logoColor=white" alt="USDC"> | Solana | `Epvu3PZR3AVqKYpJeHzQm1WUnn22uM2bEkgmqePMX6tN` |
| <img src="https://img.shields.io/badge/SOL-9945FF?style=flat-square&logo=solana&logoColor=white" alt="SOL"> | Solana | `Epvu3PZR3AVqKYpJeHzQm1WUnn22uM2bEkgmqePMX6tN` |
| <img src="https://img.shields.io/badge/GRAM-0098EA?style=flat-square&logo=ton&logoColor=white" alt="GRAM"> | TON | `UQBj9WmZLqZA7kVU3prBM9gxrbr8d569RrrFD7qLe6FblONc` |

<sub>Отправляйте только указанную монету в указанной сети — перевод в другой сети не дойдёт.</sub>
</details>

## 🙏 Благодарности

Проект основан на работе [Android Common Kernel / GKI](https://android.googlesource.com/kernel/common/), [Wild Kernels](https://github.com/WildKernels/GKI_KernelSU_SUSFS), [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches) и сообщества разработчиков. Отдельная благодарность авторам [KernelSU](https://github.com/tiann/KernelSU), [KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next), [SUSFS](https://gitlab.com/simonpunk/susfs4ksu), [NoMount](https://github.com/maxsteeel/nomount), [Baseband Guard](https://github.com/vc-teahouse/Baseband-guard), [DroidSpaces](https://github.com/ravindu644/Droidspaces-OSS), [Re-Kernel](https://github.com/Sakion-Team/Re-Kernel), [VPN Hide](https://github.com/okhsunrog/vpnhide), [USB Arsenal](https://github.com/ravindu644/USB-Arsenal), [BORE](https://github.com/firelzrd/bore-scheduler), [ADIOS](https://github.com/firelzrd/adios) и [AnyKernel3](https://github.com/osm0sis/AnyKernel3). Полные сведения об авторах и лицензиях — в [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
