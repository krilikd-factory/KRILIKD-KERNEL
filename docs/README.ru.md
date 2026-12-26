<p align="center">
  <a href="../README.md"><img src="https://img.shields.io/badge/🇬🇧%20English-1f2937?style=flat-square" alt="English"></a>
  <a href="README.ru.md"><img src="https://img.shields.io/badge/🇷🇺%20Русский-16a34a?style=flat-square" alt="Русский"></a>
</p>

<div align="center">

<p align="center">
  <img src="assets/readme-banner.svg" alt="KRILIKD Kernel — кастомные GKI-ядра для OnePlus: KernelSU-Next, SUSFS, BORE + ADIOS, exec gate. Одна система с KriSUFS, KriZygisk, KRINTEGRITY и AutoSystemBoost" width="100%" align="top"><br><a href="https://github.com/krilikd-factory/KRILIKD-KERNEL/blob/main/docs/README.ru.md"><img src="assets/readme-stack-1.svg" alt="KRILIKD Kernel" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriSUFS"><img src="assets/readme-stack-2.svg" alt="KriSUFS" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KriZygisk/blob/main/docs/README.ru.md"><img src="assets/readme-stack-3.svg" alt="KriZygisk" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="assets/readme-stack-4.svg" alt="KRINTEGRITY" width="20%" align="top"></a><a href="https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/README.ru.md"><img src="assets/readme-stack-5.svg" alt="AutoSystemBoost" width="20%" align="top"></a>
</p>

**Кастомное GKI-ядро для устройств OnePlus**<br>
KernelSU · SUSFS · современные планировщики · интеграция с AutoSystemBoost

![GKI 6.1, 6.6, 6.12](https://img.shields.io/badge/GKI-6.1_%C2%B7_6.6_%C2%B7_6.12-16a34a?style=for-the-badge)
![Root: KernelSU Next](https://img.shields.io/badge/Root-KernelSU_Next-0f766e?style=for-the-badge)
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
<a href="https://github.com/krilikd-factory/KriSUFS"><img src="https://img.shields.io/badge/KriSUFS-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEUG7KUAAwIr0KIQmnRV2bHZrFbz2pQZs4gIJR8Ta1KdnFwA%2FwBv5sQGcmAE%2Bn7xx3Fpl2MGoXCc05tnZTUA%2FOgrVzhYc0yRp22H6c1QrIzQlDkBoo8ATy51iEoaVClYbzalmE7h15STejiuiDpN3ZqeyI7S1JPz8OVVqXeShjy1yY%2BSsmsAaYsAGaxyfUNTvoOJfziHfkOEuoKhtoWUq42swnnFtmbSuGXOvILRwnIAP18AVf9bYTZ8eTdqdk1%2FgD5oVyWnAAAAQHRSTlMJA%2F7%2B%2Fvz8%2Fv%2F%2B%2FAH%2FEgP8%2FhH%2B%2FwP%2F%2F1n%2F%2Fv0OIlxIY5%2BT%2F%2FIKLmz%2FIKBOMAsEaieH%2FytQ%2F%2F1xoP%2BeCAMqkyv%2Bk58zcAAABRlJREFUeNqNlwl7nCoUhlFBBxwFx2VGZ5rZkjRNut%2Fetnf%2F%2F%2F%2FqngOIuCTNeZ42jPi9fIdNIIEfaZpmOSE5qYiO2yoIqltTrgjWZFWajiRkrAd5ToYI7s7nu8B7ANXZmEBG%2BrwifeMQh4dzDHF%2ByNwjrM9HJognr%2FzGCSnuYxv3xahiRCCe%2FSIf2iHZIyg3NI7pBgqPe3xszeV7Lw0y2Hct3N2T4u6McrqL4zVFxPnrvto%2BufRyRyBzPTnH95g8Dde7nZS73ToEI%2FK8ZScvjZ5A5nryCfPeoHwHDvB%2FREjGHqo5gcz0BSQvGdXyHW1bagldJ%2BV2PyOQid4mzzZav1Y%2FmVpD7NbfrnQj5R9P%2BwlBA9w4F59c8ihbtyqOVauL0Jch%2FR0QQx6ZBaSVnX2FHnmQr3dWE8FvFlG6tr9DKqX8vq%2FsrKxSBOAE0k%2FMyIe0l2sDQoAFJFAIICCCbTXCTEkA5P20x%2BTDtQuKBppGWxgiDCGPH09%2F2W4ISHrABIKvNnlfn4ABzsFCQscIIdmPhwCTyFKiDdjk6UivDbQtWOB0QmiZZN8LbYFkwLmzyXtiag1sNnMLiFCMsSe0AP9ug0fP%2FfAWRwOUto2cWkBCItg2MLvHbfAbTtyR2BloW7AgVURnCMW2H3K9uA1g9oYxkCS05WBhVo8O%2FoSh1EOwXQBE2gAUBguhHwjIiJmCS4AQDPAWBoZaC0kYLgH07rMEMAa0KjEW5oA3md1BDxMA1nOJBgxgyUJiAWZVOYCrj4QzgISJhQRjBhjxPQPGAhssJEkPKHzAKLQBGMIEjKHAWEiSQa4B%2B%2BcACebcbjb9d2GzUdrCKF4CREoyFP4UMOOFwDIUGj4FPJdCwlEtmlWJACZKKMBOxHj0OgewCGAWr1Yr0acg4EcDK1hFrwEkG62oudPDb14DQkoR%2FRqA%2BmbFOW%2Bs%2BO1bNFRzvqqZT1DLgEQ3z8EzkxJR3wAA%2BcMDcCFYT4ieAUD7mDBEzZiM0bgDYCAhegng9KuSMVPm0JmMlfbxF%2BhJHcuAxHS%2FBUgLg03YAUq0oGMZACNYDwBrnHkAxqIXAbANyLp%2FlUltBzZVxpy%2B%2BQWgFrE0rV2QIMoSE2CX3tWl5i8CuBAwa0VvAYZSop71%2BvJSeoB%2BSzt4ACZqBTmX5v0%2B9E8Ywqa%2BXOsB8N5uaYEDwLJvuIp6xMXIL0bOFFe87C7cBxC3retlrPcBU4ursCwv1%2BsF%2FoBaKJjekaqvnbWguo%2FZHo%2Bu8GHpAXrfgY9R20ZKCOaFUDB%2FFH6mnAXVHd%2BTynzaLEAb6EeJ43pSwFFNg2VbwZ0FAGT605a7FMCAaFzUz0RvQXTkQ57r73P2r4wlxZ3QBptH50etO%2Bn6d4byNC%2BKIDiBDDpZjOIL%2BCiXAl7sus9BUBRwwIAzXpEdghtACP7K%2BK%2Fr3t0Eh6wghxQPWUWRZUFwxLGKXhHq2l2PIM%2FQgD3m7TXiI%2BQK%2B%2BZr5Xt7zAMCTAft4uaEW%2B%2Bwby7IYT7%2Fc6NbB1GauqOuPqoVBiGeR0CW70BeFKOjrjts7xGhu2IZgDVHlBeTw%2FZwXIf%2BPBzeMIcYuTfyrJgf9%2F0DP5g4QB4Mu2Ii991PLhyjK4PtClg%2Fid93Y%2Fn0yjO5dGBXnLxZAfLT0ZfPL13ja98e5%2BaRWYROHuddvwXm%2BcK1b3LxxK4IdFdg8p8Po%2BarxYunvnl7V187sXTfBa7vX7r6Ti%2FfJo%2FTyayaV12%2BdRrm%2Bu9MQLjmF6%2F%2F%2FwMTsIeak7EX0AAAAABJRU5ErkJggg%3D%3D" alt="KriSUFS — модуль, который управляет SUSFS ядра из пользовательского пространства"></a>
<a href="https://github.com/krilikd-factory/KriZygisk/blob/main/docs/README.ru.md"><img src="https://img.shields.io/badge/KriZygisk-0b3b30?style=for-the-badge&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2NCA2NCI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJnIiB4MT0iMCIgeTE9IjAiIHgyPSIxIiB5Mj0iMSI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjMDBGMEI0Ii8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjMDA3QzYzIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjY0IiBoZWlnaHQ9IjY0IiByeD0iMTYiIGZpbGw9IiMwMDAiLz48cmVjdCB4PSI0IiB5PSI0IiB3aWR0aD0iNTYiIGhlaWdodD0iNTYiIHJ4PSIxMyIgZmlsbD0idXJsKCNnKSIvPjxnIGZpbGw9Im5vbmUiIHN0cm9rZT0iIzAwMCIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiPjxwYXRoIGQ9Ik0yMSAxMGMwIDE0IDIyIDExIDIyIDIycy0yMiA4LTIyIDIyIi8+PHBhdGggZD0iTTQzIDEwYzAgMTQtMjIgMTEtMjIgMjJzMjIgOCAyMiAyMiIvPjxwYXRoIGQ9Ik0yNiAxOS41aDEyIi8+PHBhdGggZD0iTTI2IDQ0LjVoMTIiLz48L2c+PC9zdmc+Cg==" alt="KriZygisk — Zygisk для ASB"></a>
<a href="https://github.com/krilikd-factory/KRINTEGRITY"><img src="https://img.shields.io/badge/KRINTEGRITY-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEURkG0G7KUABAMMclUnzJxa0q0jsYns2ZbXrFgA%2FwAGcmCf69OjoFgE%2B35Us5QDoW5tnGHsxXSc1JwA%2FeeQp28EVDIBn49bdUd1iEusiTwIJRoeUCTRlz3E8%2BJv5MLf1pRbbTRN3Zqjl1FSpXQKUT12dTWWu5HO0ZKMrW2ixIq0yJEANhkAaYtkZTmLezqSgjqFuYTPuWgAGaxqekGPfjehtoWjwXzFtWbOwXYAP18AVf9bYTZqdk17g0Jbt4JvwH%2FZvhdMAAAAQHRSTlP%2BCQT%2B%2Fv7%2B%2B%2FwBEv%2F7A%2F4Q%2Fvv9A1giDv5c7v9R%2FP%2F%2FmGwKoyH%2Flf9rMihQQgv%2B66cxmwRblVD9cZwIAyorlSf%2FEDLR5gAABLBJREFUeNqll2l72joQhWV5k42MLQy4GAJJyNo06Xrb3v3%2F%2F6s7M5K1GKe0z50PicGcV3MkeTxi3I%2BiKMoqiqqojSiuWs7bK33dRninbIsikLBQD%2FIqcsEfD4dH7n0Bt8uQwAJ91UbD4BCr4yGHOBxL%2BxXer4IkmCdv%2FcGjqLwH9SKFP%2FdlcCMgMC%2F92ges3pIcYgEXSx9RrT0bzKUfjP7hQPL9bLYnxOFhHSRhCWxKX5P5NElnFHCR5%2Br7cT1FYKf6ur4f5CkFZJKkSqllvT4lsBN9SeYT0rlIkgUiTglspDfmEy2b6zCIr0p996ZCEwhgp7j%2Bx5gf1Hd5fmcZSSqV%2Bni0G6U0gKI1u8%2Bat4PnFDaNJEmFUt%2FWrdmVbYEA3EBtYH6Q4wa4uIAFkPPMIhqlxJIQeksCoBq2vTNvsgc5Rq4ChFTi48MfZho4K1ZogH84nGY%2Fm2nAbJYr0WTZMBWEOHI0URaMEvDNgz5D%2BcXMi4USsnGEuVDiW00psBI4j9r8fq8B2R0NH8ZCCJm5JW2EEA%2BYAquiK%2F6Wht%2FbBKwcpzFfmA9CsAx8GEImxZJDeWBQdvhvMP7e6dkAWAglwa8hCMmQkJmt2YjlJ7DPqlYDUqcHwF5LVNf3nRL0YS9kTIAsgUgxg99hKRkuwdIDZA4AtnsIoVMggCMgAHYwWvABoM9YDFNiHOgMPIAmZBYQsdYHJKgnAIUEAuil%2BUQAQ8gA8AYALWawGgCo9wGpEM%2FPQqQBgAWACAElAcgY6j1AKvtepiMAmwYYvQFoHnzT95m%2BShMLYAOgngDg%2FVjliYm479lwDYA4BKxHgGwACAu46fubUwAhpgFsBBhWnQAbBwDEhAULcBb8OAW8mgFUncVY3ux23XmAvhfHMVTPfwO52MEMBIDmdQASOigZcyuXWn4GkFkAEuIGK4hZMNGN9Yz9EECEGIRQUb4K0cTxrwI0ooNyBG%2B0bkJ%2BHoCEuxy3jJKDPICcBcDP84WerUEYpPFTgFT%2F0o7%2Fy4CFB4jPApJTwNwC4ngCMJS01RmAjKcIAHhnShr%2FH4DIlvWpdZwCOAu7z%2BUayjq%2BWF4FNAbQsIlV2F2%2BwxcLvtpcSZsECHxDKrefLKCkV1sV8VFNHANIDm%2FjcDvLHftUVRW%2B3su%2FVK7SSQAKoLygPATAs7r5s8TXe1HVNefX8KM0BMQaQM81Ref0jRS7L5zXNTQY0OPV5Ypvr6kRCp9oRc9xs7kZrQHI32%2F5qqyjVYFNVl2XJeefoYOTPwOA8ra5BHmJCZg2b02INwJ7KQ8gDMDXQ%2FZGvjZtHhCg16EstteIcAQN6AS2iloP1XFzu%2BU4OoiKwra61KrVhMBOJgTAGgn9RGrzqPZbXdtsr3E2L%2BWAcBnoTWDNG71rtl27Xg8IvXclLf3mRUrZxR2aX1m53%2B77DT%2F5%2BFtCW4kpwH8wTYvwsgHzTh4eOEYEOxWQftNRTX7W8lP91KGLfGxxKobV6zably33hj89dAXHPkyCpkLqSUTzT97wVTVx7AsPnpTE0y0iYOPI26dg%2BHby4Eknb3v0rbWP9%2FgQfdHZ1%2BeOvqPDNxFgNq%2B33Bv%2Bx4dvsqGP%2F5qBCJIP6onj%2F39yvXNP98ZXIQAAAABJRU5ErkJggg%3D%3D" alt="KRINTEGRITY — Play Integrity и аттестация keystore для стека"></a>
<a href="https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/README.ru.md"><img src="https://img.shields.io/badge/AutoSystemBoost-0b3b30?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEVip52d5%2BEXa1gnnJISlHJo4NdSZGCUqaVg07Uy0bIKExDW3%2BhhhnyMxrfRoPXp2KD9cZcrQz0AVVX%2B12mopdLkiKE%2Fw8CDh28AAAALKiQONCz2%2BPcJKyTk6%2BkKIx3O2dVu18oAVQC4x8IJGRRSysMNMyswuLiouLNMWFSL5NUVQTgnpqgIJB6JlpLT4dzX5%2BQIZkw0WFKu6%2BUqOTN4iYWxwrvHycgzhXBRtK1ndnGx19AzSERWaGNHxLiYp6OS2M8%2B2Tc%2FAAAAQHRSTlP%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F8D%2F%2F%2F%2F%2F%2F8A%2Fv7%2Fu%2F%2F%2B%2F%2F8D%2F%2F%2F%2Fu%2F%2F%2F%2F%2F%2F%2B%2F7v%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FjDxDrwAABBZJREFUeNrtl%2Bl2ozgQhUusXrCTdJKZBgZBQxKWBGPM4gUM7%2F9WXQLbGBvndM%2FyZ07uObFkVPdTSciSAt%2F%2FoeAL8L8E%2FPj%2B41wX3%2F6LDD7%2B%2Bkyvr6%2Bftn98gNqTdqHhR%2Be6AJyzVEpVLWiLm1HDgKYnqnFA6romEKu07Vv7NUCbKeXIVNdXvu8TRNCh7IcBh4FqQHS9AViWJRJQtRuIW5MI2L0RtX7rxToRtE8B3Uyz%2Fo3Q92vmt%2FyV3xG024DOL5FI1yU4%2BFcoQmJ18E3C0BooVphAyJHGzgawIuKLOLwWYGAJ4QBW%2BtSz%2FNbPtH97s0AdIsDAEoxX%2FlSXofPvx28oMRjKAQaWMBBfN475M%2F%2Be%2BfkXRR0gDAC42ie6cdn%2F2%2FsbDP0m4NIfaBLxV7p%2B5X%2FnxfjXAEAsnEO2ADv%2FO4rfgHY9DXDlD4hv%2BZF%2FBPxxAPA8%2F94HaCfAuT%2FQYt8X69oS9%2FvNpu266Z4JiiAIPgOwRpWtn3rTCphaM4rbxMeojnAOwMpDXMpTEkWRofdkGNHOftqBFAdN3BUAP4oydc2jbwc7VsyAh4UesUxmh5bIrlIpUKnaAXDT0mKwe33yAs%2F8wsjiBZ0I%2FGgvbM6aIzeN1XanQwB9SM1%2BwvpOmAn4DARDN3b6QsB0eP4ixt5qtAWkUTvKTjrwugCMIwhgNoWAkF4IypQoA7i48xh9RYIgCwJGLYAXhMVOwDkQYHEZZeghVSE1TKaFuYjwb8Hqhsxhj1xmgIyZcrMdZ%2BN8LLNTJIY1gabhOVCZefstn5tHrTn84NbmeqkAt7Sz5RqUJWcfm6fzaUuyo60DsSl7SpWZ%2BfT53rQbZWvI7RwU2waOW8umu0Ypbt622tPpfG7mbrX1bFuj4MRZ6kycRL6%2Fv88zZnftqem6bma7rp3neYYFK8kuyxo8%2BufyxJlQ2U1wDlRHU6qwnEjP988PD95WCau7u8c7txXx62NtJZIwVUov8Z7mT0kihZWk0nYdOFoZVmFVeaqDuUwKBig8TypLmRBRlkrJkySsiROUQ5OtLMsVYHS3Hzi4FrdpKIfpViqKu8fHPycOagKiKJZN1cEqJJ6EUVWYSrFG6cWujA%2BSogmQw8zdbkuP5VCLM09ita3iymGIHZRekahHd39bbyhUnSRJgSRFHqFm9YwVgJAiSZI24hB8fS6ccqE4Lfx4PBIJYUMfj8drzaFdtwPb%2BunwPYYt12gTGUEcMQBHD%2BNU%2B%2Bc0vTpY2FtxqBMsOX4%2FarQHnltiBvhYvTofKdDrg0FtXi23XHKNWKk69OL4Ow4X6I37FV6PGjO6A027cdOibCXeInym07vv5uC3CGceNoSzVfF7dmb9Wxn0rzgfrXq329s6v%2BS2%2Bpev%2B%2Be3%2B2%2FfhqpXd%2F6v%2F5m%2BAEw%2FAWtlqKSwIQCZAAAAAElFTkSuQmCC" alt="AutoSystemBoost — модуль, для которого созданы KriZygisk и ядро KRILIKD"></a>

[Возможности](#-возможности) · [Совместимость](#-совместимость) · [Скачать и установить](#-скачать-и-установить) · [Собрать своё](#-собрать-своё) · [Документация](#-документация)

</div>

> **KRILIKD** — самостоятельный проект ядер для OnePlus на базе Android Common Kernel (GKI). Он объединяет root-интеграции, патчи совместимости и инструменты для настройки устройства; чью работу он использует — в разделе [Благодарности](#-благодарности). Состав зависит от семейства ядра и выбранных параметров сборки.

> [!CAUTION]
> Неподходящее ядро может привести к невозможности загрузки. До установки проверьте семейство **стокового ядра**, совместимость прошивки и размер страницы памяти; сохраните резервные копии затрагиваемых разделов и подготовьте способ восстановления именно для своей модели. Успешная сборка не означает проверенную загрузку или совместимость устройства.

## ✨ Возможности

| Возможность | Что даёт | Особенности сборки и устройства |
|---|---|---|
| 👑 **Root** | KernelSU-Next, KernelSU, BakaSU, SukiSU Ultra, KowSU, FinaSU или сборка без root | Используйте менеджер, соответствующий выбранному root. Совместимость с SUSFS зависит от варианта. |
| 🛡️ **SUSFS** | Интеграция приватности на стороне ядра для совместимых конфигураций KernelSU | Требует совместимой пользовательской части: в этом стеке SUSFS управляет модуль [KriSUFS](https://github.com/krilikd-factory/KriSUFS). Не гарантирует прохождение проверок всех приложений; Play Integrity и аттестация keystore — задача [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY). |
| 🧩 **NoMount** | Поддержка NoMount в ядре для работы с монтированием модулей | Встроен по умолчанию; метамодуль для пользовательской части — отдельный файл релиза. |
| 🔐 **Baseband Guard** | Защита критических разделов и узлов устройств от несанкционированной записи | Работает в сборках, где выбран BBG. |
| 🌐 **Сеть** | WireGuard, BBR/BBRv3, CUBIC, CAKE, IPSet, IPv4/IPv6 NAT, conntrack, CIFS, TTL/HL и запрашиваемая поддержка xtables TPROXY/socket | Зависит от Kconfig и пользовательских инструментов. |
| 🕵️ **VPN Hide** | Интеграция VPN Hide в ядро | Используйте соответствующий companion-модуль; не устанавливайте поверх `vpnhide-kmod`. |
| 🔌 **USB Arsenal** | Функции USB gadget и режимы ISO/DVD/CD-ROM, где они поддерживаются | Набор режимов зависит от ядра, устройства и прошивки. |
| 🎮 **NTSync** | Примитивы синхронизации, совместимые с API Windows NT | Доступны при выборе функции для поддерживаемого семейства ядра. |
| 📦 **DroidSpaces** | Поддержка контейнеров, включая macvlan при соответствующей конфигурации | Зависит от итогового конфига и пользовательской части. |
| 🔎 **BPF и Perf** | BTF, eBPF, FUSE-BPF и возможности профилирования и трассировки | Конкретная программа BPF может всё равно не загрузиться. |
| 🧠 **BORE · ADIOS** | BORE — расширение планировщика CPU поверх EEVDF; ADIOS — адаптивный deadline-планировщик ввода-вывода | Только `android16-6.12`; переключаются во время работы, ADIOS не назначается принудительно. |
| 😴 **Спокойный сон** | Если до будильника меньше двух секунд, ядро отказывается засыпать сразу, не записывая данные на диск и не замораживая процессы; просроченный будильник больше не может держать телефон без сна | Во всех ядрах групповой сборки, в том числе без root. Влияние на расход батареи не измерено. |
| 🔋 **Re-Kernel · AWL · SDP 900 mA** | Передача событий приложений и сети совместимым инструментам; блокировщик пробуждений ASB по точным именам; настройка лимита входного тока USB data-порта | Только `android16-6.12`; правила AWL изначально пусты и доступны root; поведение зарядки зависит от прошивки. |
| 🚀 **Оптимизации** | Отобранные патчи планировщика, памяти, пробуждений, файловых систем и логирования; сборки 6.12 используют профиль AutoFDO от Google для GKI, если он есть в дереве | Решения отражаются в BuildInfo; фиксированный прирост скорости не обещается. |
| 🔧 **Ptrace · Unicode** | Исправления совместимости для подходящих деревьев ядра | Доступность зависит от семейства и исходников. |
| 🚪 **KRILIKD exec gate · EXECGATE** | Удержание процесса после exec для монитора KriZygisk (`/dev/krilikd_exec_gate`) | Параметр сборки для `6.1`/`6.6`/`6.12`: в Build Kernels включён по умолчанию, в групповой сборке — по выбору, в ядрах релиза есть. Ничего не делает, пока KriZygisk его не взведёт; не дольше 3000 мс, всё отпускается при закрытии. Для стокового GKI есть загружаемый `krilikd_exec_gate.ko`, на устройстве не проверен. См. [exec gate](krilikd-exec-gate.md). |
| 🫥 **Поддержка KriZygisk** | Приложения не видят сокеты KriZygisk в `/proc/net/unix`; root, система и shell видят их как раньше | Только `android16-6.12`; настраивать ничего не нужно. |
| 📊 **KRILIKD caps · energy** | Файлы только для чтения: `/sys/kernel/krilikd/caps` (идентификатор сборки и компоненты) и `/sys/kernel/krilikd/energy` (расход батареи отдельно в глубоком сне и в бодрствовании, токен `ENERGY`) | Только в KRILIKD; их читает ASB. См. [caps и energy](krilikd-caps.md). |
| 🧪 **Проверка загрузки при сборке** | Каждая сборка сверяет с эталонным ядром Google все символы, которыми могут пользоваться модули производителя: расхождение, от которого телефон может зависнуть на логотипе, видно до прошивки | Для `android16-6.12` новое расхождение останавливает сборку; результат для каждого семейства — в BuildInfo. |
| 🧠 **Память и нагрузка** | MGLRU, PSI и возможности, связанные с zram | ASB определяет интерфейсы во время работы. |

Возможности можно включать и отключать при сборке; подробности — в [справочнике функций](features.md). [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost) проверяет каждый интерфейс на устройстве, прежде чем им пользоваться (например, `kernel_sched_nr_migrate` — через приватное монтирование debugfs), см. [интеграцию с ASB](asb-integration.md).

## 📱 Совместимость

Групповая сборка выпускает семь ядер с root (по умолчанию KernelSU-Next) и ещё одно ядро OnePlus 15R без root, все со страницей памяти 4 KB. Страница 16 KB доступна в Build Kernels при сборке одного семейства 6.1, 6.6 или 6.12.

| Устройство | Семейство ядра | Метка файла | Статус |
|---|---|---|---|
| **OnePlus 15 / 15R** | `android16-6.12` | — | Загружается на OnePlus 15, быстрая зарядка работает (телефон автора) |
| **OnePlus 15R / Ace 6T** (прошивка на 6.12.38) | `android16-6.12` | `6.12.38` | Собрано в CI, загрузку проверьте у себя |
| **OnePlus 15R — без root** (для Magisk, без менеджера) | `android16-6.12` | `NoRoot` | Собрано в CI |
| **OnePlus Ace 6** | `android15-6.6` | — | Собрано в CI; прошлые сборки загружались на Ace 6 |
| **OnePlus 13R** (исходники OnePlus) | `android14-6.1` | `OnePlus13R` | Собрано в CI; прошлая сборка загружается на OnePlus 13R (отчёт пользователя) |
| **OnePlus Ace 5** (исходники OnePlus, ветка 13R) | `android14-6.1` | `Ace5` | Собрано в CI, на телефоне не подтверждено |
| **OnePlus 12** (общий GKI, AOSP common) | `android14-6.1` | — | Собрано в CI, на устройстве не подтверждено |
| **OnePlus 12** (исходники OnePlus, ветка 13R) | `android14-6.1` | `OnePlus12` | Собрано в CI, на OnePlus 12 не проверялось |

- Оба файла для OnePlus 12 — **только для OnePlus 12**: общий GKI на 13R / Ace 5 **не загружается** (бутлуп на логотипе ColorOS), и установщик там останавливается. На OnePlus 12 начните с общего GKI, файл `OnePlus12` — второй вариант. На 13R берите файл `OnePlus13R`, на Ace 5 — файл `Ace5`.
- Ядра для 13R, Ace 5 и `OnePlus12` собраны из исходников OnePlusOSS SM8650 с исправлением загрузки (убран дублирующий экспорт `test_task_ux`, слоты KABI в `task_struct` в стоковом порядке). Они работают **без HMBird**: OnePlus не опубликовала исходники HMBird для SM8650.
- Точная версия ядра указана в имени файла и в заметках к релизу. Две сборки 6.12 различаются подверсией: выбирайте ту, что совпадает с ядром телефона. Число после `android` — ветка GKI, а не версия Android.

<details>
<summary><b>🔎 Какое ядро у меня сейчас?</b></summary>

На стоковом ядре — `adb shell uname -r`. На ядре с SUSFS `uname -r` и версия в настройках могут быть подменены; настоящую версию показывает `cat /proc/version`. В root-оболочке файл `cat /sys/kernel/krilikd/caps` есть только у KRILIKD: в нём идентификатор сборки (`stack_id`) и её компоненты (`tokens`), см. [krilikd-caps.md](krilikd-caps.md). Семейство, patch level, размер страницы и состав функций проверяйте в **BuildInfo** выбранного файла. Успешная сборка — ещё не проверенная загрузка; проверьте на своём устройстве.

</details>

## 📥 Скачать и установить

1. Скачайте ZIP для своей модели и метки файла из [последнего релиза](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases/latest) (прежние — [все релизы](https://github.com/krilikd-factory/KRILIKD-KERNEL/releases)); к нему приложены `SHA256SUMS.txt` и подтверждение сборки GitHub (attestation), вход в GitHub не нужен. Те же файлы — в [разделе ядра группы KRILIKD FACTORY](https://t.me/KRILIKD/3042); артефакты [запуска сборки](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml) требуют входа и хранятся ограниченное время.
2. Сохраните стоковый `boot` / `init_boot` и держите способ восстановления (см. инструкцию по установке).
3. Прошейте **AnyKernel3 ZIP** из работающей системы (приложение для прошивки ядра или root-менеджер). Его проверка перед установкой пишет `[STOP]` и ничего не прошивает при чужом семействе ядра, а у сборок под конкретный OnePlus — и при чужой модели телефона или более новой подверсии вендорных модулей; чтобы обойти её, добавьте `force` в имя ZIP. После перезагрузки поставьте из того же релиза **менеджер KernelSU-Next**, метамодуль **NoMount** и companion-модуль **VPN Hide** (не `vpnhide-kmod`). Для ядра **без root** вместо этого установите или пропатчите Magisk, менеджер не нужен. [KriZygisk](https://github.com/krilikd-factory/KriZygisk) сам взводит exec gate.
4. Проверьте, что работает KRILIKD (`cat /sys/kernel/krilikd/caps` в root-оболочке, см. [Совместимость](#-совместимость)), root, связь, звук, камеру и остальные нужные функции. При проблеме сохраните журнал диагностики и, если доступен, `console-ramoops`, отправьте их боту [@KRILIKD_AI](https://t.me/KRILIKD_AI) в личку или в тему [Bugs](https://t.me/KRILIKD/3), затем откройте [отчёт об ошибке](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) с номером лога, который вернёт бот. Логи к открытой задаче не прикладывайте; см. [Поддержка](#-поддержка).

Ставите весь стек? Порядок: KRILIKD Kernel (один раз загрузиться), [KriZygisk](https://github.com/krilikd-factory/KriZygisk/blob/main/docs/README.ru.md), [AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/README.ru.md), [KriSUFS](https://github.com/krilikd-factory/KriSUFS) и последним — [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY), затем перезагрузка: владелец свойств аттестации встаёт на уже готовую основу.

[Инструкция по установке](installation.md) · [Kernel Flasher](kernelflasher.md) · [После установки](post-install.md)

## 🏗️ Собрать своё

Откройте **Actions → [Build Kernels](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/main.yml) → Run workflow** и выберите конкретные семейство, patch level, root-вариант и функции. Для начала не выбирайте `All`: это запускает множество сборок. Workflow **[KRILIKD · ASB group build](https://github.com/krilikd-factory/KRILIKD-KERNEL/actions/workflows/asb-kernel-topic.yml)** собирает восемь ядер из таблицы выше: выбор root (или `All root managers`), отключение функций, exec gate по выбору (`krilikd_exec_gate`), только страница 4 KB и `extra_noroot_15r` для ядра без root. Публикация в Telegram требует настройки секретов.

| Артефакт | Что внутри |
|---|---|
| 📦 **AnyKernel3** | ZIP ядра для установки, с проверкой перед установкой |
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
| 🐞 **Ошибка** | Соберите лог в WebUI ASB (**Логи → Отправить логи**) или приложите его в личке бота или в теме [Bugs](https://t.me/KRILIKD/3); бот ответит номером лога. Затем опишите ошибку в GitHub Issues нужного проекта ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) · [KriSUFS](https://github.com/krilikd-factory/KriSUFS/issues/new/choose) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/issues/new/choose) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/issues/new/choose) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/issues/new/choose)) и укажите этот номер. Логи к открытой задаче не прикладывайте. |
| 💡 **Идея** | Тема [Offers/Предложения](https://t.me/KRILIKD/51) в группе. |
| 🔒 **Уязвимость** | Приватно, как сказано в [SECURITY.md](../.github/SECURITY.md#-русский): **Report a vulnerability** во вкладке Security нужного репозитория ([KRILIKD Kernel](https://github.com/krilikd-factory/KRILIKD-KERNEL/security) · [KriSUFS](https://github.com/krilikd-factory/KriSUFS/security) · [KriZygisk](https://github.com/krilikd-factory/KriZygisk/security) · [KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/security) · [ASB](https://github.com/krilikd-factory/AutoSystemBoost/security)). Никогда не публично. |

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
