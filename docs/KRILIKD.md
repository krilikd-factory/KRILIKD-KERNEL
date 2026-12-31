# KRILIKD — ядро для OnePlus 15 (ColorOS 17, GKI 6.12.69)

## 30.12.2026: SukiSU Nova, родной драйвер 3.0.1 (`c776d8ab`)

- Авторы перенесли работу на свой сервер, ветка `builtin` на GitHub остановилась на `4bec532`. Новее
  её коммит `c776d8ab` от 17.12.2026: официальный репозиторий отдаёт его по SHA, подпись автора верна
  (`.github/keys/shirkneko1.asc`). Он сам говорит на интерфейсе 7, перенос из `main` ему не нужен.
- Версия: апстрим считает коммиты `main` и для ветки `builtin`. У менеджера 3.0.1 это 35207, столько
  же сообщает ядро. Число закреплено: иначе сборка спрашивала бы его по сети у сервера авторов.
- Seccomp: старая ветка выключала фильтр у менеджера и у приложений с root. Теперь, как в `main`,
  фильтр остаётся, а в его кэше разрешён один вызов, по которому менеджер находит драйвер.
  Сам `su` фильтр по-прежнему снимает.
- На ядрах 6.8+ драйвер ставил ещё и второй хук `setresuid` (`hook/lsm/static.c`), и тот снимал фильтр
  сразу после первого: менеджер показывал Seccomp `Disabled`. С SUSFS второй хук теперь не ставится,
  как это уже сделано у авторов для старых ядер (`list.c`, `manual.c`).
- Менеджером признаётся только приложение с ключом SukiSU. В новом дереве ключей пять, среди них
  общеизвестный отладочный. KPM в новом дереве включён по умолчанию, здесь он выключен.
- Правки: `.github/patches/sukisu/builtin_3.0.1.patch`. Возврат: прежний коммит в `PIN_SUKISU_ULTRA`,
  скрипты знают оба дерева.
- `sukisu-watch.yml` раз в 3 часа ищет новый драйвер, код менеджера и APK в официальном репозитории и
  его открытом зеркале и один раз пишет о находке владельцу в личку.

## 30.12.2026: SukiSU Nova, драйвер с интерфейсом 7 для менеджера 3.0.1

- Ветка с SUSFS (`builtin`) остановилась 16.11.2026 на интерфейсе 6. Ветка `main` ушла дальше, и
  менеджеры 3.0.1 требуют интерфейс 7. Правки драйвера перенесены из `main` (`4d2be92`) в
  `.github/patches/sukisu/driver_uapi7.patch`; что вошло и что нет, написано в начале файла.
- Интерфейс выбирает `.github/sukisu.json`. При 7 ядро сообщает версию 35198 (3.0.1).
- **Ядро и менеджер менять вместе:** ядру с интерфейсом 7 нужен менеджер 3.0.1, менеджер 3.0.0 к
  нему не подходит. На GitHub у SukiSU пока только 3.0.0, поэтому APK к таким сборкам не прилагается.
- Скрытие SELinux: приложение видело номер политики 1 в `status` и 6 в `access`. Теперь оба ответа
  дают номер из `status` (`susfs_access_seqno.py`). Найдено по отчёту Honeypot.
- Проверено компиляцией драйвера и `security/selinux` на 6.12 с SUSFS. На телефоне не проверено.

## 30.12.2026: SukiSU Nova, версия драйвера и безопасный режим

- Ветка `builtin` (последний коммит `4bec532`, 16.11.2026) считала версию по старой шкале, поэтому
  ядро показывало 30201 рядом с менеджером 35000. `sukisu_builtin_fixes.py` ставит 35000 для
  интерфейса 6 (выпуск 3.0.0).
- Безопасный режим: счётчик клавиш считал автоповтор, и удержание громкости при загрузке давало три
  «нажатия». Теперь считаются только отдельные нажатия, а первый ответ ядра окончательный: менеджер
  не покажет безопасный режим, которого `ksud` при загрузке не включал. На телефоне не проверено.

## 30.12.2026: автосборка следует за менеджером на телефоне

- `.github/device.json`, поле `auto_root`: менеджер root на телефоне владельца, сейчас
  `SukiSU-Ultra` (SukiSU Nova); можно `FinaSU` или `KernelSU-Next`. **Update Check** по расписанию следит за его веткой, собирает ядро с ним и
  отправляет владельцу в личку. Обновления другого менеджера сборку не запускают; SUSFS, NoMount,
  исходники ядра и остальные компоненты запускают, как раньше.
- `known-good.json` не меняется: набор функций берётся из последнего загруженного ядра, ревизия
  менеджера берётся из последней успешной сборки с ним.

## 23.12.2026: сборка #101 не загрузилась; проверка CRC смотрит весь ABI

- Сборка #101 (stack `k-5b3c30f8bbce`) остановилась на логотипе, #100 загружается. Сравнение таблиц
  экспорта двух Image: из 9999 символов отличается один, `alarmtimer_get_rtcdev`
  (`0xa81ea880` → `0xa76a13bc`). Его вызывает код зарядки в исходниках OnePlus для sm8850
  (`oplus_mms_wired.c`, `oplus_usbtemp.c`). Модуль с чужой CRC ядро не загружает. Журнала с телефона
  нет, поэтому сам отказ модуля не наблюдался.
- Причина: первая версия `alarm_early_abort.py` добавляла в `alarmtimer.c` строку
  `#include <linux/suspend.h>`. Она раскрыла тип, до которого доходит `struct rtc_device`, а CRC
  считается по всем видимым типам. Теперь патч не добавляет ни одного `#include`: вызовы, которым
  нужны другие заголовки, перенесены в `suspend.c`. При компиляции под arm64 CRC всех 17 символов
  двух файлов совпали с чистым деревом, у прежней версии отличалась ровно эта одна.
- `kmi_crc_guard.py` сверял только списки `qcom` и `oplus`, а этого символа в них нет. Теперь он
  сверяет и остальные символы `abi.stg`. Расхождения загружающейся сборки #100 (девять штук)
  записаны в `.github/kmi-known-drift.txt`; любое другое останавливает сборку `android16-6.12`. Для
  остальных веток это пока только сообщение. На таблицах двух сборок: #100 проходит, #101 нет.
- Сборка #102 (stack `k-daf51523542c`) из тех же исходников ядра, что #101, но с исправленным
  патчем, загружается на CPH2745. Все 9999 CRC совпадают с #100.

## 23.12.2026: засыпание не доходит до заморозки, если будильник уже рядом

- `alarmtimer_suspend()` отказывает в сне, когда до ближайшего будильника меньше двух секунд. Но это
  обработчик устройства: к этому моменту ядро уже записало данные на диск, заморозило все процессы и
  усыпило часть устройств, и всё это приходится отменять. Теперь `enter_state()` спрашивает очередь
  будильников первой и отказывает сразу — с тем же `-EBUSY`, тем же событием пробуждения и той же
  строкой в `last_resume_reason`. Поздняя проверка осталась для будильников, заведённых по дороге.
- **Исправлена ошибка `minimise_wakeup_time`.** Патч удерживает телефон `ktime_to_ms(min) + 1` мс. Если
  будильник просрочен на 2 мс и больше, число отрицательное, а `msecs_to_jiffies()` понимает его как
  «бесконечно»: источник `alarmtimer` остаётся активным, и телефон не засыпает до перезагрузки. Теперь
  удержание всегда от 1 мс до 2 с. На телефоне такой случай не наблюдался, ошибка найдена по коду и
  воспроизведена в QEMU искусственной просрочкой.
- Правка: `.github/scripts/alarm_early_abort.py`, шаг Performance, все ветки от `android12-5.10` до
  `android17-6.18`. Если якоря изменились, файлы не трогаются: `android16-6.12` останавливает сборку,
  остальные ветки пишут предупреждение.
  Символы, структуры, config и список `#include` не меняются. Патч записан в `patch-inventory.json`,
  поэтому `stack_id` отличается от сборок без него.
- Как увидеть на телефоне: в `/sys/power/suspend_stats` растёт `fail` при `last_failed_dev` =
  `alarmtimer…`, а `failed_freeze` и `failed_suspend` не растут. Оценка сверху: без этапа записывается
  и отказ, когда пробуждение прервало запись на диск.
- Проверено: компиляция под arm64 с `gki_defconfig`; QEMU x86_64 на исходниках 98688c68 со 150
  процессами и lockdep. Отказ при будильнике через 0,7–1,5 с: 30–34 мс до правки, 1,2–1,4 мс после.
  Самый первый отказ после загрузки идёт старым путём: из него берётся устройство `alarmtimer`. Сон
  при будильнике через 4 с работает. После просроченного будильника ядро без правки больше не
  засыпает (`wakeup_count` не отвечает), с правкой засыпает. На телефоне ядро с правкой загружается
  (#102); её действие во сне и выигрыш в заряде не измерены.

## 01.12.2026: KRILIKD exec gate для KriZygisk (opt-in, по умолчанию выключен)

- Новая встроенная функция `CONFIG_KRILIKD_EXEC_GATE` (токен `EXECGATE`) для
  `android14-6.1`, `android15-6.6` и `android16-6.12`: монитор KriZygisk может
  поймать Zygote сразу после `execve()`, не трассируя `init` всю загрузку.
  Протокол и гарантии — [krilikd-exec-gate.md](krilikd-exec-gate.md).
- Включается только явно: в **Build Kernels** — `compatibility_patches` с
  суффиксом `+exec-gate` (свободных inputs нет, лимит 25), в групповой сборке
  ASB — `krilikd_exec_gate: true`. `All`, scheduled-сборки и существующие
  known-good наборы её не получают.

## 23.11.2026: сравнение файлов перед отправкой в Telegram

- Бот сравнивает SHA-256 содержимого артефактов с последней успешной доставкой
  каждого артефакта по имени в этой ветке. При совпадении бот сообщает об этом в
  сводке и пропускает вложение. Для обновлённого файла с прежним именем сводка
  показывает старый и новый SHA-256 в сокращённом виде.
- У каждого вложения есть кнопка скачивания конкретного артефакта GitHub Actions.
  Если Telegram отклоняет вложение или оно превышает лимит, бот отправляет ссылку.
- При первом запуске или после истечения срока хранения предыдущего журнала
  бот отправляет все подходящие файлы. Журнал пополняется после подтверждения
  доставки вложения или ссылки Telegram. Повторные запуски используют тот же журнал.

## 23.11.2026: результат каждого завершённого запуска в личке

- Сводка для CI, Modules, Release, Pre-Release и Nightly приходит и при сбое
  подготовки исходников или сборки без файлов. Если доступны отдельные артефакты,
  бот прикрепляет их и отмечает сбой в сводке.
- Сводка показывает результат публикации релиза, когда этот этап выполнялся.
  Отменённые запуски и тесты заметок к релизу исключены.

## 23.11.2026: оформление сборок в личке Telegram

- `notify-owner` отправляет короткую сводку с номером запуска, типом сборки, числом файлов,
  статусами этапов и кнопкой «Открыть сборку на GitHub».
- ZIP и APK приходят вложениями с короткими подписями. Полное имя видно в карточке файла.
  Telegram больше не превращает повтор имени ZIP в подписи в адрес сайта.
- Для файла сверх лимита или при отказе Telegram принять вложение бот даёт кнопку к
  артефактам этого запуска. В журнале отдельно учитывается доставка вложений и ссылок.

## 23.11.2026 (вечер): проверка каждый час, архивы владельцу в Telegram, меньше workflow

- **KRILIKD Update Check** запускается каждый час (раньше раз в сутки). Если любой компонент
  известного рабочего набора стал новее (KernelSU-Next, SUSFS, NoMount, Baseband-guard,
  DroidSpaces, kernel_patches, AnyKernel3, USB-Arsenal, VPN Hide, исходники ядра) или OnePlus
  опубликовал исходники, сам стартует Build Kernels с `commit_mode=latest` — один раз на набор
  обновлений. Если изменились только модули-компаньоны, собираются только модули.
- **Архивы владельцу:** новая задача `notify-owner` в Build Kernels отправляет в личные сообщения
  ядро (AnyKernel3), модули NoMount и VPN Hide и APK менеджеров — файлы до 50 МБ, для больших
  ссылка на запуск. Нужен секрет `KRILIKD_TG_TOKEN` (токен бота; подойдёт и уже существующий
  `TELEGRAM_BOT_TOKEN`) и нажатый Start в личном чате с этим ботом. Id владельца берётся из
  секрета `KRILIKD_TG_OWNER`, а без него — создатель группы AutoSystemBoost (бот должен быть её
  администратором). Ошибка отправки сборку не валит.
  После сводки бот присылает «Что изменилось с прошлой отправки»: пины компонентов (KernelSU-Next,
  SUSFS, NoMount, Baseband Guard, DroidSpaces, kernel_patches, AnyKernel3, USB Arsenal, Re-Kernel,
  VPN Hide, исходники) с темами коммитов апстрима, версию ядра, уровень патчей, version code root,
  функции, добавленные/обновлённые/убранные патчи, версии APK менеджеров и модулей
  (`release_changes.py --owner-art`). Снимок отправленного хранится в артефакте
  `telegram-owner-delivery` (`owner-pins.json`) рядом с `delivery.json`; пока его нет, сравнение
  идёт с последним GitHub-релизом.
- **Удалены workflow:** `opencode.yml` (ИИ-ответы на issues/PR без ключа, запускался на каждой
  задаче), `commit-status.yml` (ручной отчёт, который дублирует Update Check), `sync-matrix.yml`
  (добавлял ветки других ядер в матрицу апстрима, у форка был выключен), `clear-cache.yml`
  (удалял релизы «General Cache», которых в этом репозитории нет).

## 23.11.2026: новая версия компонента больше не теряется молча, OnePlus-исходники

- **Удержанные компоненты.** Если защитная проверка подменяет новый upstream-коммит более старым (как было с KernelSU-Next, когда проверка SUSFS API ошибочно браковала новый dev-susfs), это записывается в `held_back` (компонент, нужный коммит, взятый коммит, причина). Отдельная задача *Held-back components* в каждой `latest`-сборке открывает или обновляет issue с меткой `held-back` (GitHub присылает уведомление), а сборка, взявшая всё с вершины, закрывает его. Ожидание исходников OnePlus (ветки нет или она старше ядра телефона) удержанием не считается; любой другой отказ от OnePlus-дерева — считается.
- **Очередь на проверку.** Ежедневный Update Check ведёт один issue с меткой `review-queue`: компоненты новее known-good, недоступные upstream, наблюдаемые и кандидатные патчи kernel_patches, состояние исходников OnePlus. Новый комментарий появляется только когда список меняется; когда ждать нечего — issue закрывается.
- **OnePlus 15.** Update Check видит все ветки `OnePlusOSS/android_kernel_common_oneplus_sm8850` (включая не подходящие под шаблон `device.json`, на случай смены схемы имён) и манифесты OnePlus 15 в `OnePlusOSS/kernel_manifest` (ветка `oneplus/sm8850`, тот же источник, что у WildKernels/OnePlus_KernelSU_SUSFS). Как только ветка с ядром не старше ядра телефона появляется, запускается один кандидат `kernel_source=oneplus` на каждый новый коммит OnePlus с тем же набором функций. Сейчас опубликована `oneplus/sm8850_b_16.0.0_oneplus_15` (6.12.58, прошивка 16.0.10) — старше ядра телефона 6.12.69, поэтому сборка из неё пока не запускается.

## 22.11.2026: macvlan для DroidSpaces 7

- `CONFIG_MACVLAN=y` уже запрашивался действием DroidSpaces и есть в итоговом `.config` known-good сборки (run 44927495170). Теперь это проверяется: при `DS` в feature set сборка требует capability `container.macvlan` в финальном конфиге и падает, если опция пропала. Режим `--net=macvlan` DroidSpaces 7 работает только с проводным сетевым интерфейсом (USB-Ethernet).
- `POSIX_MQUEUE` и `DEVTMPFS` для OnePlus 15 по-прежнему выключены политикой устройства; функции DroidSpaces, которым они нужны, недоступны.

## 21.11.2026: версии и брендинг видны правильно, Re-Kernel в Update Check

- **Дата сборки ядра.** В образе было `#1 SMP PREEMPT Thu Jan 1 00:00:00 UTC 1970` (run 44889845649). Kleaf без `--config=stamp` сам экспортирует `SOURCE_DATE_EPOCH=0` и выводит из него `KBUILD_BUILD_TIMESTAMP` уже после чтения build config, поэтому ни окружение job, ни способ из апстрима (экспорт из `build.config.gki.aarch64`, PR #354) дату не меняют — проверено сборкой run 44924584180. Дата теперь записывается в строку `build-timestamp` в `init/Makefile`; она попадает только в UTS_VERSION, символы, CRC и config не меняются. Дата воспроизводимая: 5-е число месяца patch level, 04:20 UTC.
- **Release notes.** Модули NoMount и VPN Hide скачиваются в отдельные каталоги (один артефакт распаковывается прямо в path, и второй перезаписывал `module.prop`).
- **Release notes (содержание).** Заголовок по `brand_name` (KRILIKD) вместо «Wild Kernels»; таблица сборок с реальной строкой `uname -r` из образа; KernelSU-Next с версией и version code (тот же 33555, что показывает менеджер); NoMount и VPN Hide с версиями модулей; добавлены VPN Hide, USB Arsenal, Re-Kernel, AWL и SDP 900 mA. Блок «Build availability» со ссылкой на issues WildKernels показывается только для сборки `All` и ведёт в этот репозиторий.
- **BuildInfo.** «Version string» больше не «not extracted»: строка читается из `AnyKernel3/Image`.
- **Pins / known-good.** Новые поля `kernel_version_string` и `root_version_code`.
- **Артефакты.** `NoMount-Metamodule-<версия>-<code>-<sha7>` и `VPNHide-Builtin-Module-<версия>-<sha7>`. Релизные шаги, build-metadata и проверка zip ищут по префиксу.
- **Update Check.** Re-Kernel (ветка main) теперь отслеживается, если в known-good есть `RK`: сборка берёт его tip, а новый commit раньше не запускал кандидата. Итог запуска называет фактически отправленный `use_perf` (было всегда «bore», отправлялось `bore_adios`).
- **Чистка.** Удалены устаревшие копии скриптов в корне `.github/` (workflows используют только `.github/scripts/`). `build-userspace.sh` снова исполняемый, из-за этого падал Validate. Тест Update Check переведён на фикстуру, т. к. живой known-good уже содержит BORE+ADIOS.
- Физическая загрузка этой ревизией не заявляется: изменены упаковка, отчёты и метка времени, а не код ядра.

## NoMount Update Check использует ветку Build

В журналах run 43905804756 фактический `nomount_commit` загруженного и отмеченного known-good
ядра сохранён корректно. Последующий Update Check ошибочно сравнивал этот pin с `refs/heads/dev`,
тогда как Build разрешает NoMount из `refs/heads/master`. Поэтому список из 21 commit описывал
разницу между разными ветками, а не потерю known-good.

Update Check теперь сравнивает NoMount с `master`, той же веткой, которую использует Build.
Существующий fail-closed changed-path gate не ослаблен: kernel/mixed/unknown изменения по-прежнему
требуют полной сборки. Mark known-good по-прежнему фиксирует pins конкретного booted run и не
переписывает состав уже собранного бинарника. Host regression подтверждает parity веток; новый
физический boot этим изменением не заявляется.

## Один режим: TOP

Профилей safe / balanced / lab больше нет. Включена **Performance** — значит применяется всё, что подходит дереву:

- каждый патч `kernel_patches/common` сначала проверяется `--dry-run`; если не подходит — пропускается с предупреждением, сборка не падает;
- после сборки работают три защиты, и если хоть одна сработала — zip не собирается:
  1. **KMI CRC guard** — CRC символов ядра совпадают со стоком (иначе вендорные модули не загрузятся → висит лого); Если в репозитории есть `.github/device-vendor-symbols.txt` (план N7: `asbdiag` один раз на прошивку выписывает из `__versions` всех вендорных модулей телефона, какие символы и с какими CRC они импортируют), образ сверяется ещё и с ним — это то, что реально загружает прошивка, а не только описание в дереве. Расхождение валит сборку для устройства (`KERNEL_SOURCE=oneplus`) и выводится предупреждением в общей GKI-сборке; список, снятый на другом семействе ядра, пропускается с пояснением;
  2. **Stock config guard** — ни одна опция стокового `gki_defconfig` (`=y`/`=m`) не пропала из итогового `.config`, кроме трёх явно заданных исключений политики OnePlus 15 (`POSIX_MQUEUE`, `DEVTMPFS`, `DEVTMPFS_MOUNT`), каждое из которых отдельно проверяется в final `.config`;
  3. **проверка VPN Hide** — `CONFIG_VPNHIDE=y` реально в ядре.

**Новые патчи апстрима обнаруживаются автоматически, но не применяются без review.** Каждый новый `kernel_patches/common/*.patch` получает digest и состояние `observed`; `candidate` и `enabled` задаются только через `.github/patch-policy.json`. Точное совпадение контекста и `-F0` остаются обязательными для разрешённых патчей.

- `.github/patch-denylist.txt` — безусловный запрет с причиной;
- правило заголовков: патч, который меняет `.h` не только макросами/комментариями, требует отдельного `.github/patch-allowlist.txt`;
- target/provenance policy отсекает неподходящие семейства, устройства и SoC.

В режиме `known-good` коммит `kernel_patches` закреплён; для новых записей также сверяется digest проверенной patch policy.

**Настройки энергосбережения в ядре** (не трогают KMI):

- `CONFIG_WQ_POWER_EFFICIENT_DEFAULT=y` — «энергоэффективные» очереди работ выполняются на уже проснувшемся ядре CPU вместо того, чтобы будить то, которое поставило задачу;
- `CONFIG_KFENCE_SAMPLE_INTERVAL=0` — отладочный детектор ошибок памяти KFENCE остаётся в ядре, но выключен, пока не задан `kfence.sample_interval=N` в cmdline (нет таймера каждые 500 мс).

**LTO не используется намеренно.** На android16‑6.12 любой LTO (thin или full) при `DEBUG_INFO_BTF=y` выключает `CONFIG_RUST`, а с ним встроенный Rust‑ashmem и Rust‑binder — такое ядро соберётся, но Android на нём не стартует. Google собирает эту ветку тоже без LTO.

### Фиксированная политика OnePlus 15

Для `android16-6.12` после всех feature-действий запрашиваются `CONFIG_POSIX_MQUEUE=n`, `CONFIG_DEVTMPFS=n`, `CONFIG_DEVTMPFS_MOUNT=n`, `CONFIG_DEBUG_FS=y` и `CONFIG_SCHED_DEBUG=y`. Отдельный `op15_config_guard.py` затем проверяет именно финальный resolved `.config`: отсутствие файла, неявное возвращение отключённого символа или потеря debugfs/scheduler prerequisites останавливает сборку. Результат попадает в `op15-config-report.txt` в BuildInfo.

DroidSpaces по-прежнему может быть выбран, но его собственные запросы `POSIX_MQUEUE=y` и `DEVTMPFS=y` на этом устройстве намеренно проигрывают более поздней политике OnePlus 15; функции DroidSpaces, которым нужны эти символы, не заявляются работающими. `CONFIG_SCHED_AUTOGROUP` принудительно не включается. Уже отключённые в текущем Termux-readout опции не считаются новой экономией энергии.

## Что в ядре по умолчанию

KernelSU‑Next + SUSFS 2.4.0, NoMount, Baseband‑guard, сеть (BBR/BBRv3, CAKE, IP sets, NAT, …), DroidSpaces, NTSync, Ptrace‑fix, Unicode‑fix, BTF/eBPF/FUSE‑BPF, Performance (TOP), **VPN Hide**, **USB Arsenal**. Для `android16-6.12`, `android15-6.6` и `android14-6.1` также доступны отключаемые **Re-Kernel (`RK`)** и **ASB wakeup blocker (`AWL`)**; в `All` они включены, а соответствующие inputs основного workflow по умолчанию включены.

### VPN Hide (встроенный)

Драйвер [okhsunrog/vpnhide](https://github.com/okhsunrog/vpnhide) вшит в ядро (`CONFIG_VPNHIDE=y`) его собственным интегратором с точными якорями. Без `.ko`, без kprobes, работает с первого запуска.

- Если якоря в `fs/` заняты SUSFS — VPN Hide встраивается **без** скрытия в файловой системе (`CONFIG_VPNHIDE_FS_HIDING=n`); сетевое скрытие (то, по чему приложения видят VPN) остаётся полным. В итоге шага видно: `full` или `net-only`.
- Запрошенный VPN Hide работает fail-closed: ошибка fetch, недоступный Python ≥ 3.12, несовпадение pinned commit, сбой интегратора или неизвестный mode останавливают сборку. Сборка без запрошенного VPN Hide больше не выдаётся за успешную.
- Ставить: **VPN Hide app** той же версии + модуль‑компаньон **`VPNHide-Builtin-Module`** из артефактов запуска (собирается из того же коммита vpnhide).
- **Не ставь** модуль `vpnhide-kmod` на это ядро — драйвер уже внутри.

### USB Arsenal

Для 6.12 нужен один патч — режим DVD/CD‑ROM у USB mass storage (монтировать ISO и грузить ПК с телефона). HID‑клавиатура/мышь и NCM‑раздача в стоковом GKI уже есть. Приложение — [ravindu644/USB-Arsenal](https://github.com/ravindu644/USB-Arsenal).

### Re-Kernel и wakeup blocker

`RK` скачивает только точный полный commit официального [Sakion-Team/Re-Kernel](https://github.com/Sakion-Team/Re-Kernel), встраивает `LKM-Source` как `drivers/rekernel` и включает Generic Netlink/network events. Commit и digest исходников попадают в Pins/BuildInfo; known-good сохраняет Re-Kernel pin. Это канал binder/signal/network events для совместимых сторонних «заморозчиков», а не собственный freezer ASB и не доказательство, что конкретное приложение уже умеет с ним работать.

`AWL` применяет отдельный reviewed patch к `android16-6.12`, `android15-6.6` (6.6.118) и `android14-6.1` (6.1.157). Он добавляет root-only `/sys/kernel/asb_wakeup/blocklist` (`add NAME`, `del NAME`, `clear`) и read-only `/sys/kernel/asb_wakeup/blocked_events`. Разрешены максимум 16 точных printable-ASCII имён длиной 1–63 байта, без пробелов, путей, glob/regex и правил по умолчанию. Пустой список не добавляет работы в hot path благодаря static key; уже удерживаемые блокировки принудительно не снимаются. ASB применяет только явный список пользователя, сверяет readback и очищает частично применённый список при ошибке, Safe mode и удалении.

Выбранные `NET`, `RK` и `AWL` проходят fail-closed проверку **финального resolved `.config`**: если CAKE, любой обязательный IP set/`NETFILTER_XT_SET`, Re-Kernel или blocker исчезли после Kconfig resolution, сборка останавливается. Requested config lines сами по себе доказательством не считаются.

### SDP 900 mA

`SDP900` применяет вендоренный `.github/patches/android16-6.12/oplus-sdp-900ma.patch` (WildKernels/kernel_patches `a9ccf6e`, `oneplus/0001-misc-oplus-sdp-900ma.patch`). На раннем boot он правит live device tree: лимит входного тока для обычного USB-порта данных (SDP) поднимается с 500 до 900 mA, включая таблицу мощности charger V2. Вендорные модули зарядки остаются стоковыми, DCP/CDP/PD не трогаются, все температурные ограничения работают как раньше. Состояние на устройстве: `cat /proc/sdp900ma`. Отключить без пересборки: параметр загрузки `oplus_sdp_900ma=0`, либо выбрать `both`. Для портов USB 2.0 это выше спецификации (500 mA); сборка не доказывает фактический ток зарядки.

### KRILIKD exec gate (opt-in)

`EXECGATE` копирует `.github/kernel-src/krilikd_exec_gate/krilikd_exec_gate.c` в `drivers/misc/` и программно добавляет `config KRILIKD_EXEC_GATE` (bool, default n) перед последним `endmenu` и строку объекта в конец Makefile — одинаково для 6.1, 6.6 и 6.12, без патчей под конкретный sublevel. До изменений скрипт проверяет версию дерева, прототип tracepoint `sched_process_exec`, `task_work_add`/`TWA_RESUME` и anchors; повторный запуск ничего не меняет, частичная интеграция отклоняется. Драйвер не экспортирует символы и не меняет общие типы, поэтому KMI и KMI CRC guard не затрагиваются.

`/dev/krilikd_exec_gate` (0600, `CAP_SYS_ADMIN`, один открывший): монитор задаёт до 8 точных путей, `arm`, получает `exec <pid> <index>` и отпускает процесс `release <pid>`. Гарантии: без подключённого и взведённого монитора ничего не задерживается; задержка не дольше 3000 мс; закрытие устройства или смерть монитора отпускают всех; больше 5 задержанных exec за 60 с — safe mode до перезагрузки; любая ошибка выделения памяти или task_work означает «не задерживать». Финальный `.config` проверяется fail-closed (`app.krilikd_exec_gate`), provenance — в BuildInfo. SELinux: политика не меняется, узел получает стандартную метку `device`, монитор работает в домене root-менеджера (`su`).

### Исправления v13

- Run 117316696254 падал на компиляции `asb_wakeup_blocker.c`: `list_for_each_entry_rcu`, `list_add_rcu`, `list_del_rcu` объявлены в `<linux/rculist.h>`, а не в `<linux/list.h>`. Патч теперь включает `<linux/rculist.h>` и собственный `<linux/asb_wakeup_blocker.h>`; тест проверяет соответствие includes используемым API.
- Fail-closed `--require` никогда не срабатывал: `feature_set` разделён `+`, а проверка искала `,RK,`. Теперь сравнение идёт по `+TOKEN+`.
- Makefile Re-Kernel получает `ccflags-y += -I$(srctree)/drivers/rekernel`, чтобы `#include <../android/binder_internal.h>` находился и при in-tree сборке.

## Ручной запуск: лимит GitHub inputs

В v10 форма **Build Kernels** содержит ровно **25 inputs** — верхний предел GitHub для `workflow_dispatch`. Прежние 27 inputs вызывали startup failure ещё до запуска jobs. Четыре независимых выбора сохранены в двух grouped choices:

- `compatibility_patches`: `both`, `ptrace`, `unicode`, `none`; варианты с суффиксом `+exec-gate` (`both+exec-gate` и т. д.) дополнительно включают opt-in KRILIKD exec gate;
- `power_app_features`: `all` (Re-Kernel + wakeup blocker + SDP 900 mA, по умолчанию), `both` (первые два), `rekernel`, `wakeup-blocker`, `sdp-900ma`, `none`.

Resolver раскрывает choices в прежние feature flags; release-notes preview использует те же значения и не ссылается на удалённые inputs. Scheduled builds по-прежнему включают обе группы полностью. Regression разбирает YAML, проверяет лимит и все mappings, включая отсутствие устаревших ссылок.

## Цикл обновлений и каналы патчей

0. Каждый день **KRILIKD Update Check** обрабатывает новый набор один раз. Если changed-path evidence доказывает обновление только companion modules, запускается `release_type=Modules` и создаются только изменённые module artifacts. Kernel/SUSFS/mixed/unknown/unreachable изменения запускают полный `latest`-кандидат с явным `use_perf=bore_adios`; known-good `feature_set` при этом не переписывается. Свежие неизвестные патчи только попадают в отчёт: **apply-by-default удалён**.
1. У каждого ранее не обработанного `kernel_patches/common/*.patch` есть состояние:
   - `observed` — обнаружен, посчитан SHA-256, но не применяется;
   - `candidate` — человек указал provenance, лицензию и target в `.github/patch-policy.json`; применяется только при явном `patch_channel=candidate`;
   - `enabled` — проверенный кандидат разрешён для стабильных сборок.
2. Denylist и проверка рискованных header-изменений остаются дополнительными барьерами. Allowlist сам по себе не включает патч. Для candidate/enabled обязательны `families`, `devices`, `soc`, `provenance.source` и `provenance.license`; несовпадение с OnePlus 15/SM8850/android16-6.12 блокирует применение.
3. **Build Kernels**: `stable` применяет только `enabled`; `candidate` дополнительно проверяет `candidate`. Оба канала используют dry-run и `-F0`, затем действуют прежние stock-config и KMI guards.
4. `patch-inventory.json` в BuildInfo содержит digest, размер, состояние, target, решение и причину по каждому новому патчу. Так свежие патчи появляются регулярно, но не становятся незаметной частью production.
5. Загрузилось стабильное ядро → открой **Mark build as known-good** и вставь только ссылку на его successful runner. Пустой checklist означает `boot_attested_only` — твоё ручное подтверждение именно boot. Для более широкой аттестации можно опционально вставить заполненный `device-validation-template.json` из Pins. Candidate-сборки по-прежнему отклоняются: сначала переведи проверенные патчи в `enabled` и пересобери `stable`.
   Сборку канала `candidate` тоже можно отметить, если в ней не применился ни один candidate-патч (поле `candidate_patches_applied: 0` в Pins): её исходники те же, что у `stable`. Сборка, где candidate-патчи применились, known-good стать не может.
6. Не загрузилось → прошить сохранённое рабочее ядро, прислать `/sys/fs/pstore/console-ramoops*`. Для known-good с новой схемой evidence также фиксируется SHA-256 patch policy: её последующее изменение требует новой валидации, а не молчаливого reuse старого verdict.

## Сборка из исходников OnePlus

`kernel_source = oneplus` берёт исходники OnePlusOSS для выбранного семейства и телефона. Инструменты сборки берутся из AOSP‑манифеста той GKI‑версии, на которой основан код OnePlus; подменяется только `common/`. Все фичи и защиты работают так же.

| Kernel Version | Репозиторий | Телефон по умолчанию | Телефоны (`oneplus_branch`) |
|---|---|---|---|
| `6.12.x-android16` | `OnePlusOSS/android_kernel_common_oneplus_sm8850` | OnePlus 15 (`.github/device.json`) | `oneplus_15` |
| `6.1.x-android14` | `OnePlusOSS/android_kernel_common_oneplus_sm8650` | нет — телефон надо назвать | `oneplus_13r`, `ace_5`, `oneplus_12` |

Телефон задаётся в `oneplus_branch` (у формы запуска уже 25 полей — лимит GitHub, новое поле добавить нельзя):

- пусто — телефон семейства по умолчанию (для 6.12 это OnePlus 15, поведение прежнее; для 6.1 сборка отказывается: `oneplus_device_required`);
- `oneplus_13r` / `ace_5` / `oneplus_12` — самая новая ветка этого телефона: сначала по версии Android в имени (`b_16` > `v_15` > `u_14`), затем по букве;
- `<телефон>:<ветка>` — явная ветка. Допустима своя ветка телефона или ветка телефона с той же платой (`same_board_branch_match`, сейчас только Ace 5 → ветки 13R);
- `oneplus/...` — явная ветка, телефон определяется по имени ветки (прежняя форма).

Каталог телефонов — `.github/oneplus-devices.json`: шаблоны веток, коды моделей для install guard, стоковое ядро (sublevel и patch level), источник этих данных. OnePlus 15 по-прежнему описан только в `.github/device.json`. Выбор делает `.github/scripts/oneplus_device.py`; всё, что не сходится, — отказ с кодом причины, без подстановок.

Состояние на 07.12.2026 (Makefile веток):

| Телефон | Модели | Стоковое ядро | Ветка | Исходники | Итог |
|---|---|---|---|---|---|
| OnePlus 13R | CPH2691, CPH2645, CPH2647 | 6.1.157 (`6.1.157-android14-11-o-g…`, Android 17) | `oneplus/sm8650_b_16.0.0_oneplus_13r` | 6.1.157 | собирается |
| OnePlus Ace 5 | PKG110 | 6.1.157 | своя `oneplus/sm8650_b_16.0.0_ace_5` | 6.1.141 | отказ (старше стока); собирать как `ace_5:oneplus/sm8650_b_16.0.0_oneplus_13r` — та же плата giulia |
| OnePlus 12 | CPH2581, CPH2573, CPH2583, PJD110 | 6.1.157 (не подтверждено логом) | `oneplus/sm8650_b_16.0.0_oneplus12` | 6.1.141 | отказ, ждём новый source |

Почему AOSP GKI не грузится на 13R: стоковое ядро собрано самим OnePlus (в версии нет `-ab<номер>`, в `scripts/setlocalversion` OnePlus этот суффикс выключил), а дерево OnePlus отличается от AOSP 6.1.157 в планировщике (`CONFIG_SCHED_CLASS_EXT`, `CONFIG_SLIM_SCHED`, поля в `task_struct` через `ANDROID_KABI_USE(2..4)`), в `fs/` и `net/`. Вендорные модули ждут именно такое ядро.

`kernel_source=auto` для 6.1 берёт OnePlus только если в `oneplus_branch` назван телефон; без телефона — прежний AOSP с причиной `family_not_oneplus15_stock`. Если телефон назван, а OnePlus‑исходники не подходят, `auto` **не** откатывается на AOSP (на этих телефонах AOSP GKI не загружается) и завершает запуск ошибкой.

**Защиты в сборке.** Шаг `Select target device` пишет `target-device.json` (запись телефона; для AOSP и OnePlus 15 — копия `.github/device.json`) и экспортирует `KRILIKD_DEVICE_JSON`. Его читают install guard (коды моделей), `source_provenance.py` (репозиторий, шаблон ветки, семейство, минимальные sublevel и patch level), `kmi_compatibility.py` (сборка OnePlus‑исходников разрешена только в стоковом семействе этого телефона) и сводка сборки. Тот же шаг требует, чтобы sublevel дерева OnePlus совпадал с sublevel ветки матрицы, поэтому проверка `vermagic` в install guard сравнивает прошивку с настоящим sublevel исходников. В Pins/BuildInfo записываются `oem_repo`, `oem_branch`, `kernel_source_commit`, `oem_device`, `source_sublevel` (из Makefile) и `target_model`; `source-provenance.json` дополнительно хранит телефон, модель и sublevel. Имя файла сборки для телефона из каталога заканчивается его `file_tag` (например, `6.1.157-android14-2025-12-OnePlus13R`, `...-Ace5`), чтобы её нельзя было спутать с общей GKI той же версии; имена OnePlus 15 и AOSP не меняются.

**Файлы OnePlus вне `kernel/common` (SM8650).** OnePlus собирает ядро внутри дерева своего repo‑манифеста (`OnePlusOSS/kernel_manifest`, ветка `oneplus/sm8650`, файл на телефон и Android, например `oneplus_13r_b.xml`): `common` лежит в `kernel_platform/common`, а `android_kernel_modules_and_devicetree_oneplus_sm8650` — в корне (`./`). В `common/` есть ссылки наружу: `kernel/oplus_cpu` → `vendor/oplus/kernel/cpu`, `kernel/locking/oplus_locking.c` и `locking_main.h` → `vendor/oplus/kernel/synchronize`, `kernel/locking/sa_common_struct.h`, `drivers/soc/oplus/storage` и `oplus_resctrl`. Это часть GKI Image (`init/Kconfig` подключает `kernel/oplus_cpu/sched/Kconfig`, `oplus_locking.o` и `drivers/soc/oplus/*` собираются в ядро), поэтому они не заглушаются. Первая сборка 13R упала именно здесь (`init/Kconfig:877: can't open file "kernel/oplus_cpu/sched/Kconfig"`). Resolver закрепляет коммит манифеста, файл манифеста (тот, что выкачивает выбранную ветку `common`) и коммиты всех его проектов OnePlusOSS (`oem_manifest_*`, `oem_common_path`, `oem_vendor_pins` в `extra_pins`, Pins и known-good). Шаг `Place the OnePlus files kernel/common links to` (`.github/scripts/oneplus_vendor_tree.py materialize`) скачивает ровно те пути, на которые указывают ссылки, по закреплённому коммиту и кладёт их туда, куда их кладёт манифест (корень манифеста = workspace, т. е. `vendor/oplus/kernel/...` рядом с `kernel/`); сам `kernel/common` не меняется. Если ссылка осталась висячей, путь отсутствует в коммите или для ссылок нет пинов — отказ. Отчёт — `oneplus-vendor-tree.json` в BuildInfo (ссылки, проекты, совпадение релиза в сообщениях коммитов `common` и vendor‑проекта; несовпадение — предупреждение). У OnePlus 15 (SM8850) таких ссылок нет и записи `manifest` в каталоге нет: шаг только проверяет это.

**Двойная защита:** resolver отклоняет source старше стокового ядра. `source_provenance.py` затем проверяет уже фактически скачанное `kernel/common`: полный Git commit, чистое дерево до feature-патчей, версию/sublevel, семейство, точный OnePlus repository и branch pattern, patch level относительно записи телефона. В `source-provenance.json` сохраняются SHA-256 Makefile, defconfig, BUILD.bazel и build.config.*. Это preflight source identity, а не доказательство загрузки.

Для OnePlus 15 при несовпадении опубликованного source и стокового 6.12.69/2026-03 сборка обязана отказаться (ветка sm8850 сейчас 6.12.58). После OTA, сменившего стоковое ядро, обнови `device.json` (OnePlus 15) или `stock_*` телефона в `.github/oneplus-devices.json`.

### Фичи на дереве OnePlus 13R (6.1.157)

Проверено 07.12.2026: файлы, которые трогает каждая фича, скачаны из ветки `oneplus/sm8650_b_16.0.0_oneplus_13r` и сравнены с AOSP `android14-6.1-2025-12`; патчи прогнаны `patch --dry-run` на обоих деревьях.

| Фича | На дереве 13R | Примечание |
|---|---|---|
| SUSFS `gki-android14-6.1` | применяется | 5 из 28 файлов отличаются от AOSP (`fs/exec.c`, `fs/proc/task_mmu.c`, `kernel/sys.c`, `mm/memory.c`, `fs/Makefile`); два хунка со сдвигом и fuzz 2 — в пределах обычного `patch` |
| KernelSU-Next | применяется | добавляет только `drivers/kernelsu` и строки в `drivers/Makefile`/`Kconfig` (совпадают с AOSP) |
| NoMount | применяется | `fs/Makefile` отличается только строкой PGO, `fs/Kconfig` совпадает |
| BBG | применяется | `security/` совпадает с AOSP; защита boot выключена по умолчанию (`BBG_BLOCK_BOOT=n`) |
| exec gate (6.1) | применяется | `krilikd_exec_gate_apply.py` на файлах 13R: `status: applied` |
| KRILIKD caps | применяется | `krilikd_caps_apply.py`: `status: applied` |
| BORE / ADIOS | применяются | BORE 7.0.6 и ADIOS 4.0.0-rc1 (порты Bouteillepleine); `git apply --check` чистый и на AOSP, и на 13R |
| Re-Kernel / wakeup blocker | применяются | `wakeup.c` и `Makefile` совпадают с AOSP 6.1.157; пять vendor hooks Re-Kernel экспортированы в обоих деревьях |
| SDP 900 mA | не для 6.1 | шаг идёт только на 6.12 |
| ntsync | применяется | файлы совпадают с AOSP |
| vpnhide | применяется | все 13 файлов `android14-6.1` из правил vpnhide v1.3.1 совпадают с AOSP |
| USB Arsenal | как на AOSP, не проверено патчами | `f_mass_storage.*` и `storage_common.*` совпадают, `drivers/usb/gadget/composite.c` у OnePlus другой; неподходящий патч шаг сам пропускает с предупреждением |
| DroidSpaces | применяется | `include/linux/sched.h` у OnePlus другой, хунк с fuzz 2; слоты `ANDROID_KABI_RESERVE(6..8)` у OnePlus свободны |
| BPF (BTF, eBPF, FUSE-BPF) | применяется | патчи BTF только для 5.10; `tools/testing/selftests/filesystems/fuse` совпадает |
| BBRv3, unicode fix, perf‑патчи | применяются | perf‑патчи и так пропускаются по одному, если не подходят |
| ptrace | не для 6.1 | шаг сам пропускает ядра ≥ 5.16 |

Отказов нет, поэтому ни одна фича не уходит в «записать и пропустить». Механизм пропуска остаётся прежним: perf‑патчи и USB Arsenal пропускают неподходящий патч сами, BBRv3 на 6.12 — тоже; остальные шаги падают на неприменимом патче, а не применяют его силой. Компиляция и загрузка этим не проверены.

### No Root и Magisk

`root_flavor = No Root` работает и с `kernel_source=oneplus`. Что зависит от KernelSU:

- SUSFS: его Kconfig (`CONFIG_KSU_SUSFS*`) живёт в дереве KernelSU, управляется только supercall'ами KernelSU. Без KernelSU он компилируется в пустоту, поэтому `main.yml` убирает SUSFS из No Root‑сборки с `::notice::` (метка сборки не обещает SUSFS);
- `KernelSU selinux_hide timing parity`, проверка `CONFIG_KSU` в итоговом `.config`, метаданные менеджера — уже пропускаются при `none`;
- exec gate от KernelSU не зависит: драйвер не делает ничего, пока его не включит монитор (KriZygisk);
- NoMount, VPN Hide, BBG, BPF, DroidSpaces, USB Arsenal от KernelSU не зависят. BBG не блокирует запись в `boot`, так что прямую установку Magisk он не ломает.

Magisk ставится как обычно поверх No Root‑ядра (см. `docs/installation.md`).

## Граница с ASB

KRILIKD даёт безопасные примитивы ядра, телеметрию только на чтение и ограниченные подсказки. ASB остаётся владельцем классификации нагрузки, теплового бюджета, политики по приложениям, LTPO, Smart‑экспериментов и отката.

После сборки `kernel_capability_report.py` читает **финальный resolved `.config`** и создаёт `kernel-capabilities.json`: PSI, MGLRU, zram/zsmalloc, BBR, CAKE, IP sets, Re-Kernel, wakeup blocker, BPF/BTF, UFS и power-efficient workqueues. Для каждой группы отдельно записаны `build_state` и `runtime_state=unknown`, пути для discovery и назначение для ASB. Наличие CONFIG не выдаётся за работающий runtime interface; BBRv3 не выводится из одного `CONFIG_TCP_CONG_BBR`, а реальные `tc`/`ipset` операции требуют отдельной проверки.

Схема 2 дополнительно публикует шесть **control candidates**, а не доказательство доступности: `mglru_mode`, `kernel_timer_migration`, `kernel_sched_nr_migrate`, `kernel_sched_stats`, `kernel_sched_autogroup` и `kernel_sched_child_runs_first`. Это только закрытый список штатных Linux proc/sysfs/debugfs-интерфейсов и разрешённых значений. Migration batch использует `/sys/kernel/debug/sched/nr_migrate` и требует в config одновременно `CONFIG_DEBUG_FS` и `CONFIG_SCHED_DEBUG`, scheduler stats — `/proc/sys/kernel/sched_schedstats`. Для каждого зафиксированы `runtime_state=unknown`, `writable=unknown`, обязательные baseline/readback и exact restore. ASB обязан повторно проверить путь, права и значение на устройстве; отчёт из BuildInfo не является разрешением писать и не заменяет собственный allowlist ASB. Smart MGLRU и ручной режим используют одного владельца, а profile/reinforce не обходят настройку прямыми записями. `CONFIG_SCHED_AUTOGROUP` специально не включается только ради доступности карточки: итоговый config и фактический runtime interface остаются раздельными доказательствами.

Android на user-сборках не монтирует debugfs, поэтому `/sys/kernel/debug/sched/nr_migrate` отсутствует даже в ядре с `CONFIG_DEBUG_FS=y` и `CONFIG_SCHED_DEBUG=y`. ASB (с dev49) монтирует debugfs в приватный каталог только root на время одного чтения или записи и сразу размонтирует; значение остаётся в ядре, debugfs не остаётся смонтированным. В контракте это поле `runtime_access=asb_private_debugfs_mount_per_access`. Для autogroup контракт пишет `build_policy=not_enabled_kmi_signal_struct`: `CONFIG_SCHED_AUTOGROUP` добавляет поле в `struct signal_struct`, под которую собраны модули вендора, поэтому в GKI его не включаем, а ASB объясняет это в карточке.

## KernelSU-Next и SUSFS API

`pershoot/KernelSU-Next` ветка `dev-susfs` перебазируется отдельно от релизов SUSFS. В run 118021691889 её tip `892cf632` вызывал `susfs_parse_sus_path_app_strings()`, которого нет в SUSFS v2.4.0 (`395a8c0`), и сборка падала через ~10 минут в `throne_tracker.h`. Теперь шаг resolve (`.github/scripts/next_susfs_api_guard.sh` + `.py`) за несколько секунд сверяет вызовы `susfs_*` в `kernel/` выбранного коммита KernelSU-Next с тем SUSFS, который возьмёт сборка android16-6.12 (новейший коммит v2.4.0 + два cherry-pick из susfs-setup; при known-good — его SUSFS pin). Несовпадение → берётся новейший boot-attested known-good root (`ec4dc968` для `android16-6.12-2026-03/KernelSU-Next`), если он проходит ту же проверку, с `::warning::` и строкой в summary. Если подходящего нет — `::error::` сразу, со списком отсутствующих функций. Сеть недоступна → предупреждение, сборка не блокируется. Исходники KernelSU-Next и SUSFS не патчатся; вызов, который уже убирает `ksu_susfs_api_compat.py`, считается обработанным. Отката по истории ветки нет: `dev-susfs` перебазируется, а коммиты ниже её интеграции SUSFS собираются без SUSFS и прошли бы проверку символов, будучи неправильными.

Единственный новый custom ABI в этой ревизии — узкий `/sys/kernel/asb_wakeup/*` при выбранном `AWL`, описанный выше. В `/sys/kernel/krilikd/` только два файла на чтение: `caps` и `energy` (токен `ENERGY`), см. `docs/krilikd-caps.md`. Произвольный path/value channel, другие kernel writers, lease/TTL и vendor QoS не добавляются. VPN Hide управляется только собственными app/companion: ASB не создаёт второй канал и не подменяет их состояние. Существующий network runtime ASB также остаётся единственным владельцем BBR/qdisc/route policy. Camera/audio/modem/thermal остаются у vendor stack; checklist проверяет отсутствие регрессий, а не обещает улучшение. Подтверждённого OPlus SDP-интерфейса для 900 мА с readback не найдено, поэтому writer зарядного тока не добавлен.

## Device evidence

Простой режим требует только URL successful stable runner после личной проверки загрузки. Workflow сам скачивает Pins, проверяет evidence hashes и commits, а в known-good записывает `boot_attested_only`: это подтверждение boot, не утверждение о проверке остальных функций. При повторном использовании таких pins resolver показывает предупреждение об этом ограниченном scope.

Для полной аттестации Pins artifact по-прежнему содержит `device-validation-template.json`. Его необязательный checklist охватывает boot, vendor modules, display/touch, Wi-Fi, cellular, camera, audio, storage, thermal и ASB; при заполнении все пункты должны быть `passed`. В known-good сохраняются digest, время, run/build binding и статус ручной аттестации; `uname -r` сохраняется для полного checklist. Serial, IMEI, account и network identifiers в отчёт не входят и поля с ними отклоняются. Оба режима — явная ручная аттестация, а не независимое автоматическое доказательство.

**Автоматическое свидетельство ASB (N1).** На ядре KRILIKD `asbdiag` сам проходит те же 10 пунктов (раздел «10b. KRILIKD DEVICE EVIDENCE»): загрузка, все модули из `modules.load` вендора загружены и в dmesg нет ошибок символов, экран и мультитач, интерфейс Wi-Fi, сеть в обслуживании, камеры, выходы AudioFlinger, запись в `/data`, датчики температуры, сам ASB. Пункт без условия (нет SIM, режим полёта) получает `not_run`, а не `passed`. Строку `evidence_json: {...}` из отчёта вставь в поле `device_validation` workflow **Mark build as known-good** вместе со ссылкой на run: отчёт (schema 2) сопоставляется со сборкой по `stack_id` из `/sys/kernel/krilikd/caps` и её Pins, и в known-good записывается `auto_passed`. В отчёте нет имён сетей, оператора, серийных номеров и идентификаторов оборудования — только состояния и числа.

## Файлы

| Файл | Что |
|---|---|
| `.github/known-good.json` | наборы коммитов и evidence с явным scope: boot-only или полный checklist |
| `.github/device.json` | телефон и его стоковое ядро |
| `.github/oneplus-devices.json` + `.github/scripts/oneplus_device.py` | `kernel_source=oneplus` для других телефонов (13R, Ace 5, OnePlus 12): репозиторий по семейству, ветка по телефону, модели, стоковое ядро; запись `target-device.json` для сборки |
| `tests/test_oneplus_device.py` | выбор ветки и телефона, resolver на фейковом SM8650‑репозитории, модели в install guard, KMI scope, wiring |
| `.github/scripts/oneplus_vendor_tree.py` + `tests/test_oneplus_vendor_tree.py` | файлы OnePlus, на которые ссылается `kernel/common` (SM8650): выбор файла манифеста, ссылка → проект, скачивание по пину, проверка, `oneplus-vendor-tree.json` |
| `.github/patch-policy.json` | observed/candidate/enabled, target и provenance |
| `.github/patch-reviewed.json` | уже просмотренные патчи по SHA-256: очередь на просмотр показывает только новые и изменившиеся патчи для 6.1, 6.6 и 6.12; на сборку не влияет |
| `.github/patch-denylist.txt`, `.github/patch-allowlist.txt` | дополнительные запреты и header review |
| `.github/scripts/new_patches.py` | lifecycle classifier и patch inventory |
| `.github/scripts/source_provenance.py` | preflight фактического AOSP/OnePlus source |
| `.github/scripts/kernel_capability_report.py` | build-time capability report и fail-closed `--require` для выбранных final-config features |
| `.github/scripts/op15_config_guard.py` | обязательная проверка пяти символов политики OnePlus 15 в final `.config` |
| `.github/actions/rekernel/action.yml` | exact-commit интеграция Re-Kernel и provenance |
| `.github/actions/asb-wakeup-blocker/action.yml` + `.github/patches/<family>/asb-wakeup-blocker-<version>.patch` | reviewed blocker integration и пустой по умолчанию sysfs policy |
| `.github/actions/oplus-sdp-900ma/action.yml` + `.github/patches/android16-6.12/oplus-sdp-900ma.patch` | вендоренный SDP 900 mA и проверка anchors |
| `.github/actions/krilikd-exec-gate/action.yml` + `.github/scripts/krilikd_exec_gate_apply.py` + `.github/kernel-src/krilikd_exec_gate/` | opt-in exec gate для KriZygisk: preflight, идемпотентная интеграция, provenance |
| `.github/scripts/device_evidence.py` | URL-only boot attestation, template и проверка полного device checklist |
| `.github/workflows/update-check.yml` + `scripts/update_check.py` | проверка обновлений без auto-apply |
| `.github/workflows/mark-known-good.yml` | ручное promotion только stable + явный evidence scope |
| `.github/stock-gki-symvers.txt` | CRC всех 9964 экспортов заводской сборки Google `ab16966461` (OnePlus 15, 6.12.69). `kmi_crc_guard.py` сверяет с ними сборку 6.12.69: новое расхождение C-символа останавливает её, Rust-символа — только сообщение. После OTA с новым ядром список нужно обновить |
| `scripts/kmi_crc_guard.py`, `scripts/stock_config_guard.py` | прежние защиты загрузки |
| `tests/test_build_evidence.py` | regression новых contracts |
| `tests/test_krilikd_exec_gate.py` | apply-скрипт на фейковом дереве, opt-in wiring, свойства безопасности C-кода |

## Что сознательно не реализовано / не утверждается

- Никакие значения частот, voltage, thermal limits, IRQ affinity, camera/ISP, audio, modem или UFS QoS не hardcode'ятся.
- Не заявляются проценты прироста FPS, снижения нагрева или расхода: для этого нужны A/B-замеры на OnePlus 15.
- Не добавлены непроверенные SoC-specific writers, произвольный sysfs path/value ABI, persistent polling или app-specific политики; новые ABI ограничены exact-name wakeup rules и opt-in `/dev/krilikd_exec_gate` (только root-монитор, жёсткие лимиты, fail-safe).
- Для SDP 900 mA реализован только early-boot device-tree patch и read-only `/proc/sdp900ma`; runtime-writer тока/напряжения в ASB не добавлен. Узел сообщает configured result, а не измеренный физический ток.
- Не заданы wakeup-имена по умолчанию и не доказана безопасность блокировки любого конкретного источника. Suspend, modem, Wi‑Fi, alarms, calls и charging требуют полевой проверки.
- Не утверждается совместимость конкретного freezer с Re-Kernel или фактическое unfreeze-by-event до on-device теста.
- Клиент KriZygisk сам взводит exec gate, но загрузка Zygote с gate на устройстве ещё не доказана.
- KMI guard, stock-config guard, `allow_version_mismatch` и вендорный thermal ownership не ослаблены.
- Host tests, source-anchor apply check и успешная CI-сборка не равны boot/runtime validation на физическом устройстве.
