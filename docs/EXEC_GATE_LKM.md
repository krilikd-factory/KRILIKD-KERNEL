# Шлюз exec как загружаемый модуль ядра (K6)

Исследование и сборка 07.12.2026. Встроенный шлюз (`docs/krilikd-exec-gate.md`) есть только в
ядре KRILIKD. Здесь — можно ли дать то же самое на стоковом ядре GKI отдельным модулем
`krilikd_exec_gate.ko`, что для этого собрано и что ещё не доказано.

**Итог.** По коду и спискам KMI — да, для всех четырёх поколений. Модуль собран и проверен
локально для android14-6.1, android15-6.6 и android16-6.12; android13-5.15 собирается только в CI
(локальный clang 18 не понимает флаг из конфигурации 5.15). **Ни на одном телефоне модуль не
загружался**, поэтому в KriZygisk его загрузка выключена, пока пользователь сам не положит файл
(см. «Загрузка в KriZygisk»). Статус всех сборок — `not_tested_on_device`.

## 1. Что нужно шлюзу от ядра

Встроенный шлюз использует две вещи, которых нет в обычном API модулей:

| Что | Зачем | Как во встроенном шлюзе |
|---|---|---|
| точка трассировки `sched_process_exec` | узнать, что только что выполнен `app_process64` | `register_trace_sched_process_exec()` — нужен экспорт `__tracepoint_sched_process_exec` |
| `task_work_add(…, TWA_RESUME)` | придержать задачу до первой инструкции пользователя, в контексте, где можно спать | прямой вызов |

Остальное (`misc_register`, ожидание с тайм-аутом, спинлоки, копирование из/в пользователя) —
обычные экспортируемые функции.

## 2. Что доступно модулю на стоковом GKI

Стоковое ядро GKI экспортирует только символы из своего KMI (обрезка по спискам
`android/abi_gki_aarch64*`, в 6.12 — `gki/aarch64/symbols/*`). Я скачал все списки четырёх веток
с android.googlesource.com (07.12.2026) и сверил нужные символы (✓ — есть хотя бы в одном
списке, значит экспортируется в каждом GKI этого поколения):

| Символ | android13-5.15 | android14-6.1 | android15-6.6 | android16-6.12 |
|---|---|---|---|---|
| `__tracepoint_sched_process_exec` | — | — | — | — |
| `for_each_kernel_tracepoint` | ✓ | ✓ | ✓ | ✓ |
| `tracepoint_probe_register` / `_unregister` | ✓ | ✓ | ✓ | ✓ |
| `task_work_add` | — (в исходнике не экспортирован) | — (не экспортирован) | — (не экспортирован) | ✓ (`EXPORT_SYMBOL_GPL`, список xiaomi) |
| `register_kprobe` / `unregister_kprobe` | ✓ | ✓ | ✓ | ✓ |
| `kallsyms_lookup_name` | — | — | — | — |
| `sprint_symbol_no_offset` | ✓ | ✓ | ✓ | ✓ |
| `misc_register` / `misc_deregister` | ✓ | ✓ | ✓ | ✓ |
| `wait_for_completion_killable_timeout` | ✓ | ✓ | ✓ | ✓ |

Выводы:

- **Точка трассировки — да, на всех четырёх.** Её символ не экспортирован, но саму точку можно
  найти по имени через `for_each_kernel_tracepoint()` и подключить зонд через
  `tracepoint_probe_register()`. Так делают и вендорские модули, и YukiZygisk
  (`kernel/feature/process_exit.c`, `lifecycle.c`). Прототип `sched_process_exec`
  (`task_struct *, pid_t, linux_binprm *`) одинаков в 5.15, 6.1, 6.6 и 6.12.
- **`task_work_add` — напрямую только на android16-6.12.** На 5.15/6.1/6.6 он не экспортирован
  вообще. Модуль один раз при загрузке узнаёт его адрес через kprobe (`register_kprobe` с
  `symbol_name`, адрес из `kp.addr`, kprobe сразу снимается) и вызывает через указатель.
  Прототип и `TWA_RESUME = 1` одинаковы в 5.15, 6.1 и 6.6 (проверено по `kernel/task_work.c` и
  `include/linux/task_work.h` каждой ветки). Так же поступает YukiZygisk
  (`kernel/host/runtime.c`: kprobe → `kallsyms_lookup_name` → `task_work_add`).

### Другие способы остановить процесс после exec (рассмотрены, не выбраны)

| Способ | Почему нет |
|---|---|
| `SIGSTOP` из зонда (`send_sig_info` в KMI) + таймер, `SIGCONT` по тайм-ауту | Меняет протокол: задача в групповой остановке, init получает `CLD_STOPPED`, монитору нужна другая логика `PTRACE_SEIZE`; если таймер или `SIGCONT` не сработает, Zygote висит остановленным — риск зависания загрузки. |
| Ожидание прямо в зонде | Зонды точек трассировки работают с выключенной вытесняющей многозадачностью — спать нельзя. |
| Vendor hook `android_rvh_set_task_comm` | Вызывается под `task_lock` (спать нельзя), «restricted» хук нельзя снять, его может уже занять вендор. |
| Перехват LSM `bprm_committed_creds` правкой кода ядра (YukiZygisk: `host/lsm.c`, `patch_text.c`) | Запись в текст ядра и таблицы LSM, разное устройство в 6.12 (`static_calls_table`) и старше — намного больше риска, чем kprobe на одно чтение адреса. |
| Загрузчик с подменой символов через `/proc/kallsyms` (lkmloader у YukiZygisk, ksuinit у KernelSU LKM) | Обходит и KMI, и CRC — модуль загрузится даже туда, где структуры другие. Нам не нужен: всё, кроме `task_work_add`, есть в KMI. |

Риски выбранного способа: (1) вызов неэкспортированной функции по адресу — если на каком-то
ядре 5.15/6.1/6.6 её прототип другой, это сбой в пути exec; прототип одинаков во всех ветках
GKI, вендор менять ядро GKI не может, но самосборные ядра могут; (2) CFI: вызов по указателю
помечен `__nocfi` (5.15 — CFI с таблицами переходов, 6.1+ — kCFI); в сборках 6.1/6.6/6.12
проверено дизассемблером, что перед этим `blr` нет проверки kCFI; (3) BTI: `task_work_add` —
глобальная функция, у неё есть посадочная площадка; (4) kprobe ставится на долю секунды и
снимается до первого вызова.

## 3. Сам модуль

`.github/kernel-src/krilikd_exec_gate_lkm/krilikd_exec_gate_lkm.c` не копирует шлюз: он
компилирует **тот же файл** `../krilikd_exec_gate/krilikd_exec_gate.c` и подменяет только два
вызова (`register_trace_sched_process_exec` → поиск точки по имени, `task_work_add` → прямой
вызов на 6.12 или найденный адрес на остальных). Поэтому `/dev/krilikd_exec_gate`, команды,
`version 1`, лимит 3000 мс, безопасный режим и освобождение при закрытии — байт в байт те же,
и клиент KriZygisk не меняется.

До создания устройства модуль отказывается загружаться:

- нет точки `sched_process_exec` → `-ENOENT`;
- в ядре уже есть встроенный шлюз (на точке висит зонд `kxg_probe` из vmlinux) → `-EEXIST`;
- `task_work_add` не найден → ошибка kprobe.

Выгрузки нет (нет `module_exit`): ожидающий `task_work` указывает в код модуля, поэтому модуль,
как и встроенный драйвер, живёт до перезагрузки.

### CRC, vermagic, подпись

- **CRC.** Образы DDK (`ghcr.io/ylarod/ddk-min`, которыми собирают KernelSU LKM и YukiZygisk)
  содержат modpost с двумя закомментированными строками (`check_exports(mod);`,
  `s->module = exp->module;`): модули выходят с пустым `__versions` и грузятся мимо всех
  проверок CRC (ядро только пишет «no symbol version»). Мы этого не хотим: на ядре с другими
  структурами (самосборное ядро с изменённым `task_struct`) такой модуль упадёт в пути exec.
  CI собирает modpost обратно в исходный вид (`exec_gate_lkm.py restore-modpost`), поэтому у
  каждого импорта есть CRC, и ядро с другим KMI откажет при загрузке («disagrees about version
  of symbol») — обычный путь ptrace. CRC символов KMI внутри поколения стабильны: на этом
  держится загрузка вендорских модулей на обновлённых образах GKI.
- **vermagic.** При наличии `__versions` ядро сравнивает vermagic без строки версии ядра
  (`same_magic`), так что «6.1.166-dirty» из DDK не мешает. Остаток
  `SMP preempt mod_unload modversions aarch64` совпадает с GKI.
- **Подпись.** В GKI `CONFIG_MODULE_SIG=y` без `MODULE_SIG_FORCE`: неподписанный модуль
  грузится, ядро помечается taint `E`/`O`. `MODULE_SIG_PROTECT` (5.15–6.6) запрещает
  неподписанным модулям только символы, экспортируемые модулями GKI; мы используем только
  символы vmlinux.
- **GPL.** `tracepoint_probe_register` и `for_each_kernel_tracepoint` — `EXPORT_SYMBOL_GPL`,
  модуль `MODULE_LICENSE("GPL")`, как и встроенный шлюз (GPL-2.0-only).

### Проверка (локально, 07.12.2026)

Собрано против kdir из `ddk-min:<kmi>-20261202` системным clang 18 с `W=1` и
`CONFIG_WERROR=y` — без предупреждений; modpost восстановлен:

| KMI | Импортов | CRC | Вне KMI | vermagic |
|---|---:|---:|---|---|
| android14-6.1 | 53 | 54 (с `module_layout`) | нет | `6.1.166-dirty SMP preempt mod_unload modversions aarch64` |
| android15-6.6 | 52 | 53 | нет | `6.6.127-4k-g46a034eca005-dirty …` |
| android16-6.12 | 50 (включая `task_work_add`) | 51 | нет | `6.12.76-4k …` |
| android13-5.15 | — | — | — | не собран локально: конфиг 5.15 требует флаг старого clang; соберёт CI тулчейном образа |

`task_work_add` импортирует только сборка 6.12. Списки допустимых импортов —
`.github/kernel-src/krilikd_exec_gate_lkm/kmi-imports.json`; новый импорт валит проверку, пока
его не сверят со списками KMI.

## 4. Сборка в CI

`.github/workflows/exec-gate-lkm.yml`, только ручной запуск. Матрица из четырёх KMI, образы
`ddk-min` закреплены по digest. Шаги: восстановить modpost → `make … MODPOST=… modules` →
`exec_gate_lkm.py verify` (AArch64, имя `krilikd_exec_gate`, лицензия GPL, vermagic серии KMI с
modversions, CRC у каждого импорта и у `module_layout`, импорты из списка KMI, `task_work_add`
только на 6.12) → артефакт `exec-gate-lkm-<kmi>`. Задача `bundle` собирает один артефакт
`krilikd-exec-gate-lkm`: `krilikd_exec_gate-<kmi>.ko`, `SHA256SUMS`, `manifest.json`, отчёты
проверки, `build-info-<kmi>.txt` и этот файл как `README.md`. Ничего не публикуется в релизы и
**не попадает в ZIP KriZygisk**.

## 5. Кто и когда может загрузить модуль

| Менеджер root | Кто вызывает `insmod` | Когда | SELinux |
|---|---|---|---|
| KernelSU / KernelSU Next / SukiSU | скрипт `post-fs-data.sh` модуля (ksud) | post-fs-data, до старта Zygote (ksud ждёт скрипт до ~10 с) | домен root KernelSU: `ksu_allow(db, domain, ALL, ALL, ALL)` и permissive (проверено в исходнике форка YukiSU) — `module_load` разрешён |
| APatch | так же, `post-fs-data.sh` | так же | домен root KernelPatch; на устройстве не проверено |
| Magisk | `post-fs-data.sh` | так же | домен `magisk` с полными правами (по коду Magisk; здесь не перепроверено) |

Общие условия: нужен `CAP_SYS_MODULE`; если на прошивке `/proc/sys/kernel/modules_disabled=1`,
`insmod` вернёт ошибку — KriZygisk запишет её в статус. Файл лежит в `/data/adb` (только root),
поэтому чужое приложение не может подложить свой `.ko`.

## 6. Загрузка в KriZygisk (ветка `k6-lkm`)

Включение — только руками пользователя: положить файл своего KMI в
`/data/adb/krizygisk/exec_gate/krilikd_exec_gate-<kmi>.ko` (KMI — из `uname -r`, например
`6.1.99-android14-11-…` → `android14-6.1`). Без этого каталога ничего не происходит.

В post-fs-data `diagnostics.sh guard` (защита от бутлупа) в загрузке, где KriZygisk запускается
(не безопасный режим и не другой Zygisk), до старта монитора вызывает `lkm`:

1. `exec_gate=off` в config.prop → не грузит (`off`);
2. модуль уже загружен в этой загрузке (`/sys/module/krilikd_exec_gate`) → `loaded`;
3. `/dev/krilikd_exec_gate` уже есть (встроенный шлюз KRILIKD) → `builtin`, не грузит;
4. есть метка `blocked` → не грузит, пока пользователь её не удалит;
5. метка `pending` осталась от **другой** загрузки (та загрузила модуль и не дошла до
   конца) → метка становится `blocked`, не грузит;
6. KMI не распознан → `unknown_kmi`; файла для этого KMI нет → `missing <kmi>`;
7. иначе пишет `pending`, вызывает `insmod`; ошибка → `failed <kmi>: <текст>` и снимает
   `pending`; успех → ждёт до 1 с узел устройства → `loaded <kmi>` или `no_device <kmi>`.

`boot-completed` снимает `pending`. Итог — одна строка в `exec_gate_lkm` рабочего каталога
(новая загрузка сначала удаляет строку прошлой); её показывают «Действие» (`…, LKM: <итог>` в
строке «Перехват Zygote») и отчёт диагностики. При любом исходе, кроме `loaded`, монитор не
находит шлюз (или отказывается от него по `version 1` → `monitor_gate_fallback=protocol`) и
трассирует init, как на любом другом ядре. Выключить: удалить файл `.ko` (или весь каталог) и
перезагрузиться — выгрузить уже загруженный модуль нельзя.

## 7. Чего не хватает до включения по умолчанию

- Хотя бы одна успешная загрузка на стоковом GKI каждого поколения: `insmod` без ошибок, в
  dmesg «ready: /dev/krilikd_exec_gate», `monitor_mode=exec_gate`, Zygote внедрён, 10
  перезагрузок подряд без сбоев.
- Отказ на чужом ядре: модуль 6.1 на ядре 6.6, модуль на самосборном ядре с изменённым
  `task_struct` — ожидается «disagrees about version», загрузка идёт через ptrace.
- Проверка на ядре KRILIKD со встроенным шлюзом: `-EEXIST` (на деле `diagnostics.sh lkm`
  отказывает раньше, по узлу устройства).
- Отдельно 5.15: сборка в CI и устройство (старая CFI с таблицами переходов).

---

## English summary

- **Feasible on all four GKI generations by KMI lists.** `sched_process_exec` is not exported,
  but `for_each_kernel_tracepoint` + `tracepoint_probe_register` (in every KMI) attach the same
  probe. `task_work_add` is exported only on android16-6.12; on android13-5.15, android14-6.1
  and android15-6.6 its address is looked up once through a kprobe and called through a
  `__nocfi` pointer (same prototype in all branches) — the way YukiZygisk does it.
- The module compiles the built-in gate source unchanged, so device, protocol, `version 1`,
  hold limit and safe mode are identical. It refuses to load when the gate is built in
  (`kxg_probe` from vmlinux on the tracepoint) and cannot be unloaded.
- CI (`exec-gate-lkm.yml`, manual) builds it in pinned `ylarod/ddk-min` images with the
  upstream modpost restored, so every import carries a CRC and a kernel with another KMI refuses
  it. `exec_gate_lkm.py verify` checks CRCs, vermagic, name, license and the reviewed KMI
  allowlist. The result is a separate artifact `krilikd-exec-gate-lkm`, never in the KriZygisk ZIP.
- Built locally for 6.1, 6.6, 6.12 (W=1, no warnings, all imports in the KMI); 5.15 only in CI.
- KriZygisk loads it only when the user put `krilikd_exec_gate-<kmi>.ko` into
  `/data/adb/krizygisk/exec_gate`, once per boot, never next to a gate that exists, never again
  after a boot that loaded it and did not complete. Status: `not_tested_on_device` — no phone
  has loaded it yet.
