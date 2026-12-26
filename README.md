<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/🇬🇧%20English-16a34a?style=flat-square" alt="English"></a>
  <a href="docs/README.ru.md"><img src="https://img.shields.io/badge/🇷🇺%20Русский-1f2937?style=flat-square" alt="Русский"></a>
</p>

<div align="center">

<p align="center">
  <img src="docs/assets/readme-banner.svg" alt="KRILIKD Kernel — custom GKI kernels for OnePlus: KernelSU-Next, SUSFS, BORE + ADIOS, the exec gate. One system with KriSUFS, KriZygisk, KRINTEGRITY and AutoSystemBoost" width="100%" align="top"><br><a href="https://github.com/krilikd-factory/KRILIKD-KERNEL"><img src="docs/assets/readme-stack-1.svg" alt="KRILIKD Kernel" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriSUFS"><img src="docs/assets/readme-stack-2.svg" alt="KriSUFS" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriZygisk"><img src="docs/assets/readme-stack-3.svg" alt="KriZygisk" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="docs/assets/readme-stack-4.svg" alt="KRINTEGRITY" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/AutoSystemBoost"><img src="docs/assets/readme-stack-5.svg" alt="AutoSystemBoost" width="20%" align="top"></a>
</p>

**Custom GKI kernels for OnePlus devices**<br>
KernelSU · SUSFS · modern schedulers · AutoSystemBoost integration

![GKI 6.1, 6.6, 6.12](https://img.shields.io/badge/GKI-6.1_%C2%B7_6.6_%C2%B7_6.12-16a34a?style=for-the-badge)
![Root: KernelSU Next](https://img.shields.io/badge/Root-KernelSU_Next-0f766e?style=for-the-badge)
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
<a href="https://github.com/krilikd-factory/KriSUFS"><img src="https://img.shields.io/badge/KriSUFS-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEUG7KUAAwIr0KIQmnRV2bHZrFbz2pQZs4gIJR8Ta1KdnFwA%2FwBv5sQGcmAE%2Bn7xx3Fpl2MGoXCc05tnZTUA%2FOgrVzhYc0yRp22H6c1QrIzQlDkBoo8ATy51iEoaVClYbzalmE7h15STejiuiDpN3ZqeyI7S1JPz8OVVqXeShjy1yY%2BSsmsAaYsAGaxyfUNTvoOJfziHfkOEuoKhtoWUq42swnnFtmbSuGXOvILRwnIAP18AVf9bYTZ8eTdqdk1%2FgD5oVyWnAAAAQHRSTlMJA%2F7%2B%2Fvz8%2Fv%2F%2B%2FAH%2FEgP8%2FhH%2B%2FwP%2F%2F1n%2F%2Fv0OIlxIY5%2BT%2F%2FIKLmz%2FIKBOMAsEaieH%2FytQ%2F%2F1xoP%2BeCAMqkyv%2Bk58zcAAABRlJREFUeNqNlwl7nCoUhlFBBxwFx2VGZ5rZkjRNut%2Fetnf%2F%2F%2F%2FqngOIuCTNeZ42jPi9fIdNIIEfaZpmOSE5qYiO2yoIqltTrgjWZFWajiRkrAd5ToYI7s7nu8B7ANXZmEBG%2BrwifeMQh4dzDHF%2ByNwjrM9HJognr%2FzGCSnuYxv3xahiRCCe%2FSIf2iHZIyg3NI7pBgqPe3xszeV7Lw0y2Hct3N2T4u6McrqL4zVFxPnrvto%2BufRyRyBzPTnH95g8Dde7nZS73ToEI%2FK8ZScvjZ5A5nryCfPeoHwHDvB%2FREjGHqo5gcz0BSQvGdXyHW1bagldJ%2BV2PyOQid4mzzZav1Y%2FmVpD7NbfrnQj5R9P%2BwlBA9w4F59c8ihbtyqOVauL0Jch%2FR0QQx6ZBaSVnX2FHnmQr3dWE8FvFlG6tr9DKqX8vq%2FsrKxSBOAE0k%2FMyIe0l2sDQoAFJFAIICCCbTXCTEkA5P20x%2BTDtQuKBppGWxgiDCGPH09%2F2W4ISHrABIKvNnlfn4ABzsFCQscIIdmPhwCTyFKiDdjk6UivDbQtWOB0QmiZZN8LbYFkwLmzyXtiag1sNnMLiFCMsSe0AP9ug0fP%2FfAWRwOUto2cWkBCItg2MLvHbfAbTtyR2BloW7AgVURnCMW2H3K9uA1g9oYxkCS05WBhVo8O%2FoSh1EOwXQBE2gAUBguhHwjIiJmCS4AQDPAWBoZaC0kYLgH07rMEMAa0KjEW5oA3md1BDxMA1nOJBgxgyUJiAWZVOYCrj4QzgISJhQRjBhjxPQPGAhssJEkPKHzAKLQBGMIEjKHAWEiSQa4B%2B%2BcACebcbjb9d2GzUdrCKF4CREoyFP4UMOOFwDIUGj4FPJdCwlEtmlWJACZKKMBOxHj0OgewCGAWr1Yr0acg4EcDK1hFrwEkG62oudPDb14DQkoR%2FRqA%2BmbFOW%2Bs%2BO1bNFRzvqqZT1DLgEQ3z8EzkxJR3wAA%2BcMDcCFYT4ieAUD7mDBEzZiM0bgDYCAhegng9KuSMVPm0JmMlfbxF%2BhJHcuAxHS%2FBUgLg03YAUq0oGMZACNYDwBrnHkAxqIXAbANyLp%2FlUltBzZVxpy%2B%2BQWgFrE0rV2QIMoSE2CX3tWl5i8CuBAwa0VvAYZSop71%2BvJSeoB%2BSzt4ACZqBTmX5v0%2B9E8Ywqa%2BXOsB8N5uaYEDwLJvuIp6xMXIL0bOFFe87C7cBxC3retlrPcBU4ursCwv1%2BsF%2FoBaKJjekaqvnbWguo%2FZHo%2Bu8GHpAXrfgY9R20ZKCOaFUDB%2FFH6mnAXVHd%2BTynzaLEAb6EeJ43pSwFFNg2VbwZ0FAGT605a7FMCAaFzUz0RvQXTkQ57r73P2r4wlxZ3QBptH50etO%2Bn6d4byNC%2BKIDiBDDpZjOIL%2BCiXAl7sus9BUBRwwIAzXpEdghtACP7K%2BK%2Fr3t0Eh6wghxQPWUWRZUFwxLGKXhHq2l2PIM%2FQgD3m7TXiI%2BQK%2B%2BZr5Xt7zAMCTAft4uaEW%2B%2Bwby7IYT7%2Fc6NbB1GauqOuPqoVBiGeR0CW70BeFKOjrjts7xGhu2IZgDVHlBeTw%2FZwXIf%2BPBzeMIcYuTfyrJgf9%2F0DP5g4QB4Mu2Ii991PLhyjK4PtClg%2Fid93Y%2Fn0yjO5dGBXnLxZAfLT0ZfPL13ja98e5%2BaRWYROHuddvwXm%2BcK1b3LxxK4IdFdg8p8Po%2BarxYunvnl7V187sXTfBa7vX7r6Ti%2FfJo%2FTyayaV12%2BdRrm%2Bu9MQLjmF6%2F%2F%2FwMTsIeak7EX0AAAAABJRU5ErkJggg%3D%3D" alt="KriSUFS — the user-space module that drives the kernel's SUSFS"></a>
<a href="https://github.com/krilikd-factory/KriZygisk"><img src="https://img.shields.io/badge/KriZygisk-0b3b30?style=for-the-badge&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2NCA2NCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnIiB4MT0iMCIgeTE9IjAiIHgyPSIxIiB5Mj0iMSI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjMDBGMEI0Ii8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjMDA3QzYzIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjY0IiBoZWlnaHQ9IjY0IiByeD0iMTYiIGZpbGw9IiMwMDAiLz48cmVjdCB4PSI0IiB5PSI0IiB3aWR0aD0iNTYiIGhlaWdodD0iNTYiIHJ4PSIxMyIgZmlsbD0idXJsKCNnKSIvPjxnIGZpbGw9Im5vbmUiIHN0cm9rZT0iIzAwMCIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiPjxwYXRoIGQ9Ik0yMSAxMGMwIDE0IDIyIDExIDIyIDIycy0yMiA4LTIyIDIyIi8+PHBhdGggZD0iTTQzIDEwYzAgMTQtMjIgMTEtMjIgMjJzMjIgOCAyMiAyMiIvPjxwYXRoIGQ9Ik0yNiAxOS41aDEyIi8+PHBhdGggZD0iTTI2IDQ0LjVoMTIiLz48L2c+PC9zdmc+Cg==" alt="KriZygisk — the Zygisk made for ASB"></a>
<a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="https://img.shields.io/badge/KRINTEGRITY-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEURkG0G7KUABAMMclUnzJxa0q0jsYns2ZbXrFgA%2FwAGcmCf69OjoFgE%2B35Us5QDoW5tnGHsxXSc1JwA%2FeeQp28EVDIBn49bdUd1iEusiTwIJRoeUCTRlz3E8%2BJv5MLf1pRbbTRN3Zqjl1FSpXQKUT12dTWWu5HO0ZKMrW2ixIq0yJEANhkAaYtkZTmLezqSgjqFuYTPuWgAGaxqekGPfjehtoWjwXzFtWbOwXYAP18AVf9bYTZqdk17g0Jbt4JvwH%2FZvhdMAAAAQHRSTlP%2BCQT%2B%2Fv7%2B%2B%2FwBEv%2F7A%2F4Q%2Fvv9A1giDv5c7v9R%2FP%2F%2FmGwKoyH%2Flf9rMihQQgv%2B66cxmwRblVD9cZwIAyorlSf%2FEDLR5gAABLBJREFUeNqll2l72joQhWV5k42MLQy4GAJJyNo06Xrb3v3%2F%2F6s7M5K1GKe0z50PicGcV3MkeTxi3I%2BiKMoqiqqojSiuWs7bK33dRninbIsikLBQD%2FIqcsEfD4dH7n0Bt8uQwAJ91UbD4BCr4yGHOBxL%2BxXer4IkmCdv%2FcGjqLwH9SKFP%2FdlcCMgMC%2F92ges3pIcYgEXSx9RrT0bzKUfjP7hQPL9bLYnxOFhHSRhCWxKX5P5NElnFHCR5%2Br7cT1FYKf6ur4f5CkFZJKkSqllvT4lsBN9SeYT0rlIkgUiTglspDfmEy2b6zCIr0p996ZCEwhgp7j%2Bx5gf1Hd5fmcZSSqV%2Bni0G6U0gKI1u8%2Bat4PnFDaNJEmFUt%2FWrdmVbYEA3EBtYH6Q4wa4uIAFkPPMIhqlxJIQeksCoBq2vTNvsgc5Rq4ChFTi48MfZho4K1ZogH84nGY%2Fm2nAbJYr0WTZMBWEOHI0URaMEvDNgz5D%2BcXMi4USsnGEuVDiW00psBI4j9r8fq8B2R0NH8ZCCJm5JW2EEA%2BYAquiK%2F6Wht%2FbBKwcpzFfmA9CsAx8GEImxZJDeWBQdvhvMP7e6dkAWAglwa8hCMmQkJmt2YjlJ7DPqlYDUqcHwF5LVNf3nRL0YS9kTIAsgUgxg99hKRkuwdIDZA4AtnsIoVMggCMgAHYwWvABoM9YDFNiHOgMPIAmZBYQsdYHJKgnAIUEAuil%2BUQAQ8gA8AYALWawGgCo9wGpEM%2FPQqQBgAWACAElAcgY6j1AKvtepiMAmwYYvQFoHnzT95m%2BShMLYAOgngDg%2FVjliYm479lwDYA4BKxHgGwACAu46fubUwAhpgFsBBhWnQAbBwDEhAULcBb8OAW8mgFUncVY3ux23XmAvhfHMVTPfwO52MEMBIDmdQASOigZcyuXWn4GkFkAEuIGK4hZMNGN9Yz9EECEGIRQUb4K0cTxrwI0ooNyBG%2B0bkJ%2BHoCEuxy3jJKDPICcBcDP84WerUEYpPFTgFT%2F0o7%2Fy4CFB4jPApJTwNwC4ngCMJS01RmAjKcIAHhnShr%2FH4DIlvWpdZwCOAu7z%2BUayjq%2BWF4FNAbQsIlV2F2%2BwxcLvtpcSZsECHxDKrefLKCkV1sV8VFNHANIDm%2FjcDvLHftUVRW%2B3su%2FVK7SSQAKoLygPATAs7r5s8TXe1HVNefX8KM0BMQaQM81Ref0jRS7L5zXNTQY0OPV5Ypvr6kRCp9oRc9xs7kZrQHI32%2F5qqyjVYFNVl2XJeefoYOTPwOA8ra5BHmJCZg2b02INwJ7KQ8gDMDXQ%2FZGvjZtHhCg16EstteIcAQN6AS2iloP1XFzu%2BU4OoiKwra61KrVhMBOJgTAGgn9RGrzqPZbXdtsr3E2L%2BWAcBnoTWDNG71rtl27Xg8IvXclLf3mRUrZxR2aX1m53%2B77DT%2F5%2BFtCW4kpwH8wTYvwsgHzTh4eOEYEOxWQftNRTX7W8lP91KGLfGxxKobV6zably33hj89dAXHPkyCpkLqSUTzT97wVTVx7AsPnpTE0y0iYOPI26dg%2BHby4Eknb3v0rbWP9%2FgQfdHZ1%2BeOvqPDNxFgNq%2B33Bv%2Bx4dvsqGP%2F5qBCJIP6onj%2F39yvXNP98ZXIQAAAABJRU5ErkJggg%3D%3D" alt="KRINTEGRITY — Play Integrity and keystore attestation for the stack"></a>
<a href="https://github.com/krilikd-factory/AutoSystemBoost"><img src="https://img.shields.io/badge/AutoSystemBoost-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEVip52d5%2BEXa1gnnJISlHJo4NdSZGCUqaVg07Uy0bIKExDW3%2BhhhnyMxrfRoPXp2KD9cZcrQz0AVVX%2B12mopdLkiKE%2Fw8CDh28AAAALKiQONCz2%2BPcJKyTk6%2BkKIx3O2dVu18oAVQC4x8IJGRRSysMNMyswuLiouLNMWFSL5NUVQTgnpqgIJB6JlpLT4dzX5%2BQIZkw0WFKu6%2BUqOTN4iYWxwrvHycgzhXBRtK1ndnGx19AzSERWaGNHxLiYp6OS2M8%2B2Tc%2FAAAAQHRSTlP%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F8D%2F%2F%2F%2F%2F%2F8A%2Fv7%2Fu%2F%2F%2B%2F%2F8D%2F%2F%2F%2Fu%2F%2F%2F%2F%2F%2F%2B%2F7v%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FjDxDrwAABBZJREFUeNrtl%2Bl2ozgQhUusXrCTdJKZBgZBQxKWBGPM4gUM7%2F9WXQLbGBvndM%2FyZ07uObFkVPdTSciSAt%2F%2FoeAL8L8E%2FPj%2B41wX3%2F6LDD7%2B%2Bkyvr6%2Bftn98gNqTdqHhR%2Be6AJyzVEpVLWiLm1HDgKYnqnFA6romEKu07Vv7NUCbKeXIVNdXvu8TRNCh7IcBh4FqQHS9AViWJRJQtRuIW5MI2L0RtX7rxToRtE8B3Uyz%2Fo3Q92vmt%2FyV3xG024DOL5FI1yU4%2BFcoQmJ18E3C0BooVphAyJHGzgawIuKLOLwWYGAJ4QBW%2BtSz%2FNbPtH97s0AdIsDAEoxX%2FlSXofPvx28oMRjKAQaWMBBfN475M%2F%2Be%2BfkXRR0gDAC42ie6cdn%2F2%2FsbDP0m4NIfaBLxV7p%2B5X%2FnxfjXAEAsnEO2ADv%2FO4rfgHY9DXDlD4hv%2BZF%2FBPxxAPA8%2F94HaCfAuT%2FQYt8X69oS9%2FvNpu266Z4JiiAIPgOwRpWtn3rTCphaM4rbxMeojnAOwMpDXMpTEkWRofdkGNHOftqBFAdN3BUAP4oydc2jbwc7VsyAh4UesUxmh5bIrlIpUKnaAXDT0mKwe33yAs%2F8wsjiBZ0I%2FGgvbM6aIzeN1XanQwB9SM1%2BwvpOmAn4DARDN3b6QsB0eP4ixt5qtAWkUTvKTjrwugCMIwhgNoWAkF4IypQoA7i48xh9RYIgCwJGLYAXhMVOwDkQYHEZZeghVSE1TKaFuYjwb8Hqhsxhj1xmgIyZcrMdZ%2BN8LLNTJIY1gabhOVCZefstn5tHrTn84NbmeqkAt7Sz5RqUJWcfm6fzaUuyo60DsSl7SpWZ%2BfT53rQbZWvI7RwU2waOW8umu0Ypbt622tPpfG7mbrX1bFuj4MRZ6kycRL6%2Fv88zZnftqem6bma7rp3neYYFK8kuyxo8%2BufyxJlQ2U1wDlRHU6qwnEjP988PD95WCau7u8c7txXx62NtJZIwVUov8Z7mT0kihZWk0nYdOFoZVmFVeaqDuUwKBig8TypLmRBRlkrJkySsiROUQ5OtLMsVYHS3Hzi4FrdpKIfpViqKu8fHPycOagKiKJZN1cEqJJ6EUVWYSrFG6cWujA%2BSogmQw8zdbkuP5VCLM09ita3iymGIHZRekahHd39bbyhUnSRJgSRFHqFm9YwVgJAiSZI24hB8fS6ccqE4Lfx4PBIJYUMfj8drzaFdtwPb%2BunwPYYt12gTGUEcMQBHD%2BNU%2B%2Bc0vTpY2FtxqBMsOX4%2FarQHnltiBvhYvTofKdDrg0FtXi23XHKNWKk69OL4Ow4X6I37FV6PGjO6A027cdOibCXeInym07vv5uC3CGceNoSzVfF7dmb9Wxn0rzgfrXq329s6v%2BS2%2Bpev%2B%2Be3%2B2%2FfhqpXd%2F6v%2F5m%2BAEw%2FAWtlqKSwIQCZAAAAAElFTkSuQmCC" alt="AutoSystemBoost — the module KriZygisk and KRILIKD Kernel are built for"></a>

[Features](#-features) · [Compatibility](#-compatibility) · [Download and install](#-download-and-install) · [Build your own](#-build-your-own) · [Documentation](#-documentation)

</div>

> **KRILIKD** is an independent kernel project for OnePlus, built on the Android Common Kernel (GKI). It brings together root integrations, compatibility patches and device-tuning tools, with the upstream work it uses credited in [Credits](#-credits). The available features depend on the kernel family and build options.

> [!CAUTION]
> An incompatible kernel can leave your device unable to boot. Before installation, check the **stock kernel family**, firmware compatibility and memory page size; back up the affected partitions and prepare a recovery method for your specific device. A successful build does not prove that a kernel will boot or work correctly on your phone.

## ✨ Features

| Feature | What it brings | Build and device notes |
|---|---|---|
| 👑 **Root** | KernelSU-Next, KernelSU, BakaSU, SukiSU Ultra, KowSU, FinaSU or a no-root build | Use the manager that matches the selected root. SUSFS compatibility depends on the variant. |
| 🛡️ **SUSFS** | Kernel-side privacy integration for compatible KernelSU setups | Requires a compatible userspace setup: in this stack [KriSUFS](https://github.com/krilikd-factory/KriSUFS) is the user-space module that drives it. Availability does not guarantee that every app will accept the device; Play Integrity and keystore attestation are the job of [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY). |
| 🧩 **NoMount** | Kernel-side NoMount support for the module mounting setup | Built in by default; the userspace metamodule ships as a separate release file. |
| 🔐 **Baseband Guard** | Protects critical partitions and device nodes from unauthorized writes | Applies when BBG is selected for the build. |
| 🌐 **Networking** | WireGuard, BBR/BBRv3, CUBIC, CAKE, IPSet, IPv4/IPv6 NAT, conntrack, CIFS, TTL/HL targets and requested xtables TPROXY/socket matching | Depends on Kconfig and userspace tools. |
| 🕵️ **VPN Hide** | Kernel-side VPN Hide integration | Use the matching built-in companion; do not install `vpnhide-kmod` on top. |
| 🔌 **USB Arsenal** | USB gadget features and ISO/DVD/CD-ROM support where applicable | Available modes depend on the kernel, device and firmware. |
| 🎮 **NTSync** | Windows NT-style synchronization primitives for compatible software | Available when selected for a compatible kernel family. |
| 📦 **DroidSpaces** | Container runtime support, including macvlan where configured | Depends on the final config and userspace. |
| 🔎 **BPF & Perf** | BTF, eBPF, FUSE-BPF and performance/tracing capabilities | A given program may still fail to load. |
| 🧠 **BORE · ADIOS** | BORE CPU scheduler extension on top of EEVDF; ADIOS adaptive deadline I/O scheduler | `android16-6.12` only; runtime switch, ADIOS is not forced as the default. |
| 😴 **Calmer sleep** | With an alarm due in under two seconds the kernel refuses to suspend right away, before it writes data to disk and freezes every process; an overdue alarm can no longer keep the phone awake | In every kernel of the group build, also without root. The effect on battery life has not been measured. |
| 🔋 **Re-Kernel · AWL · SDP 900 mA** | App and network event delivery for compatible tools; ASB wakeup blocker with exact-name rules; USB data-port input-limit adjustment | `android16-6.12` only; AWL starts with an empty root-only policy; charging behavior depends on the firmware. |
| 🚀 **Performance tuning** | Reviewed scheduler, memory, wakeup, filesystem and logging patches; 6.12 builds use Google's GKI AutoFDO profile where the tree ships it | Decisions are recorded in BuildInfo; no fixed speed gain is promised. |
| 🔧 **Ptrace · Unicode** | Compatibility fixes selected for matching kernel trees | Availability is family- and source-dependent. |
| 🚪 **KRILIKD exec gate · EXECGATE** | Post-exec hold for the KriZygisk monitor (`/dev/krilikd_exec_gate`) | Build option on `6.1`/`6.6`/`6.12`: on by default in Build Kernels, opt-in in the group build, included in the release kernels. Inactive until KriZygisk arms it, 3000 ms cap, released on close. For stock GKI there is a loadable `krilikd_exec_gate.ko`, not tested on a device. See [exec gate](docs/krilikd-exec-gate.md). |
| 🫥 **KriZygisk support** | Apps do not see the KriZygisk sockets in `/proc/net/unix`; root, system and shell see them as before | `android16-6.12` only; nothing to set up. |
| 📊 **KRILIKD caps · energy** | Read-only `/sys/kernel/krilikd/caps` (build id and components) and `/sys/kernel/krilikd/energy` (battery drain split into deep sleep and awake time, token `ENERGY`) | KRILIKD only; ASB reads them. See [caps & energy](docs/krilikd-caps.md). |
| 🧪 **Boot-safety check** | Every build compares each symbol a vendor module can use with Google's reference kernel, so a mismatch that can hang the phone on the boot logo is seen before anyone flashes it | For `android16-6.12` a new difference stops the build; BuildInfo keeps the result for every family. |
| 🧠 **Memory & pressure** | MGLRU, PSI and zram-related capabilities | ASB discovers available interfaces at runtime. |

Features can be switched on or off at build time; see the [feature reference](docs/features.md). [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) checks each interface on the device before it uses it (`kernel_sched_nr_migrate`, for example, through a private debugfs mount), see [ASB integration](docs/asb-integration.md).

## 📱 Compatibility

The group build makes seven rooted kernels (KernelSU-Next by default) plus one OnePlus 15R kernel without root, all with 4 KB pages. 16 KB pages are available in Build Kernels for a single 6.1, 6.6 or 6.12 family.

| Device | Kernel family | File tag | Status |
|---|---|---|---|
| **OnePlus 15 / 15R** | `android16-6.12` | — | Boots on a OnePlus 15, fast charging works (the author's phone) |
| **OnePlus 15R / Ace 6T** (firmware on 6.12.38) | `android16-6.12` | `6.12.38` | CI-built, check that it boots |
| **OnePlus 15R — No Root** (for Magisk, no manager) | `android16-6.12` | `NoRoot` | CI-built |
| **OnePlus Ace 6** | `android15-6.6` | — | CI-built; earlier builds booted on an Ace 6 |
| **OnePlus 13R** (OnePlus source) | `android14-6.1` | `OnePlus13R` | CI-built; an earlier build boots on a OnePlus 13R (user report) |
| **OnePlus Ace 5** (OnePlus source, 13R branch) | `android14-6.1` | `Ace5` | CI-built, not confirmed on a phone |
| **OnePlus 12** (generic GKI, AOSP common) | `android14-6.1` | — | CI-built, not confirmed on a device |
| **OnePlus 12** (OnePlus source, 13R branch) | `android14-6.1` | `OnePlus12` | CI-built, not tried on a OnePlus 12 |

- Both OnePlus 12 files are for the **OnePlus 12 only**: the generic GKI one does **not** boot on the 13R / Ace 5 (bootloop at the ColorOS logo), and its installer stops there. On a OnePlus 12 start with the generic GKI file; the `OnePlus12` one is the second option. On a 13R take the `OnePlus13R` file, on an Ace 5 the `Ace5` file.
- The 13R, Ace 5 and `OnePlus12` kernels are built from OnePlusOSS SM8650 source with the boot fix (duplicate `test_task_ux` export removed, `task_struct` KABI slots in stock order). They run **without HMBird**: OnePlus has not published HMBird's source for SM8650.
- The exact kernel version is in the file name and in the release notes. The two 6.12 builds differ by sublevel: pick the one that matches your phone. The number after `android` is the GKI branch, not your Android version.

<details>
<summary><b>🔎 Which kernel am I on?</b></summary>

`adb shell uname -r` on the stock kernel. On a SUSFS kernel `uname -r` and Settings can be spoofed; `cat /proc/version` shows the real version. In a root shell, `cat /sys/kernel/krilikd/caps` exists only on KRILIKD and names the build (`stack_id`) and its components (`tokens`), see [krilikd-caps.md](docs/krilikd-caps.md). Check family, patch level, page size and features in the chosen file's **BuildInfo**. Build-verified does not mean boot-verified; test on your device.

</details>

## 📥 Download and install

1. Download the ZIP for your device and file tag from the [latest release](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest) (older ones: [all releases](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases)), with `SHA256SUMS.txt` and a GitHub build attestation; no sign-in needed. The same files are in the [kernel topic of the KRILIKD FACTORY group](https://t.me/KRILIKD/3042); [build run](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml) artifacts need sign-in and expire.
2. Back up stock `boot` / `init_boot` and keep a way to restore it (see the installation guide).
3. Flash the **AnyKernel3 ZIP** from the running system (a kernel flasher app or the root manager). Its install guard prints `[STOP]` and flashes nothing on a wrong kernel family and, for OnePlus device builds, a wrong phone model or newer vendor sublevel; put `force` in the ZIP name to override. Reboot, then install from the same release the **KernelSU-Next manager**, the **NoMount** metamodule and the **VPN Hide** companion (never `vpnhide-kmod`). For the **No Root** kernel install or patch Magisk instead, without the manager. [KriZygisk](https://github.com/krilikd-factory/KriZygisk) arms the exec gate by itself.
4. Check that KRILIKD runs (`cat /sys/kernel/krilikd/caps` in a root shell, see [Compatibility](#-compatibility)), root, connectivity, audio, camera and other functions you need. If a problem occurs, save a diagnostic report and, if available, `console-ramoops`, send them privately to [@KRILIKD_AI](https://t.me/KRILIKD_AI) or to the [Bugs topic](https://t.me/KRILIKD/3), then open a [bug report](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) with the log number the bot returns. Do not attach logs to a public issue; see [Support](#-support).

Installing the whole stack? The order is KRILIKD Kernel (boot once), [KriZygisk](https://github.com/krilikd-factory/KriZygisk), [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost), [KriSUFS](https://github.com/krilikd-factory/KriSUFS) and [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY) last, then a reboot: the owner of the attestation properties settles over a finished base.

[Installation guide](docs/installation.md) · [Kernel Flasher](docs/kernelflasher.md) · [After installation](docs/post-install.md)

## 🏗️ Build your own

Open **Actions → [Build Kernels](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/main.yml) → Run workflow** and choose a specific family, patch level, root implementation and feature set. Avoid `All` for a first build: it starts many jobs. The **[KRILIKD · ASB group build](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml)** makes the eight kernels above: root flavor (or `All root managers`), feature exclusions, opt-in exec gate (`krilikd_exec_gate`), 4 KB pages only, and `extra_noroot_15r` for the No Root kernel. Telegram publishing needs configured secrets.

| Artifact | What you can inspect |
|---|---|
| 📦 **AnyKernel3** | Flashable kernel ZIP with the install guard |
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
| 🐞 **Bug** | Collect the log in the ASB WebUI (**Logs → Send logs**), or attach it in the bot's private chat or the [Bugs topic](https://t.me/KRILIKD/3); the bot answers with a log number. Then describe the bug in the GitHub Issues of the right project ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) · [KriSUFS](https://github.com/krilikd-factory/KriSUFS/issues/new/choose) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/issues/new/choose) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/issues/new/choose) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/issues/new/choose)) and give that number. Never attach logs to a public issue. |
| 💡 **Idea** | The [Offers topic](https://t.me/KRILIKD/51) of the group. |
| 🔒 **Vulnerability** | Privately, as [SECURITY.md](.github/SECURITY.md) says: **Report a vulnerability** on the Security tab of the affected repository ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/security) · [KriSUFS](https://github.com/krilikd-factory/KriSUFS/security) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/security) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/security) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/security)). Never in public. |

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
