# 🔒 Security policy · Безопасность

[🇬🇧 English](#-english) · [🇷🇺 Русский](#-русский)

## 🇬🇧 English

The KRILIKD Kernel is the lowest layer of the phone. A flaw that lets an app, a file or a setting
reach root or kernel privileges through something this project adds (its sysfs nodes, the exec
gate, the bundled root manager or modules, the build and install scripts), or that leaks private
data from the phone, is a vulnerability.

**How to report.** Privately, on this repository's **Security** tab → **Report a vulnerability**
([direct link](https://github.com/krilikd-factory/KRILIKD-KERNEL/security/advisories/new)). Only the
maintainer sees the report. Describe what can be done, on which kernel build (tag or
`cat /proc/version`) and phone, and the steps to reproduce it.

- Do not open a public issue and do not post details in the Telegram group.
- Do not attach logs to the report unless they are needed; if they are, send them to
  [@KRILIKD_AI](https://t.me/KRILIKD_AI) privately and give the log number in the report
  ([what a log contains](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md)).
- If the **Report a vulnerability** button is missing, open a public issue titled
  "Security contact request" **without any details**; the maintainer will answer with a private
  way to talk.

**Supported versions.** The latest release and the current builds of the
[kernel topic](https://t.me/KRILIKD/3042). Fixes go into the next build and the next release;
older releases are not patched. A flaw in an upstream component (the GKI kernel, KernelSU Next,
SUSFS and the others in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md)) is welcome here
too; it also belongs to that project.

**What happens next.** You get an answer as soon as the report is read. A confirmed problem is
fixed first, then described in the release notes, with credit if you want it.

The other KRILIKD projects have their own Security tabs:
[KriSUFS](https://github.com/krilikd-factory/KriSUFS/security) ·
[KriZygisk](https://github.com/krilikd-factory/KriZygisk/security) ·
[KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/security) ·
[AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost/security).

## 🇷🇺 Русский

Ядро KRILIKD — самый нижний слой телефона. Уязвимость — это ошибка, через которую приложение,
файл или настройка получает права root или ядра через то, что добавляет этот проект (его узлы
sysfs, шлюз exec, встроенный root-менеджер и модули, скрипты сборки и установки), или через
которую утекают личные данные с телефона.

**Как сообщить.** Приватно: вкладка **Security** этого репозитория → **Report a vulnerability**
([прямая ссылка](https://github.com/krilikd-factory/KRILIKD-KERNEL/security/advisories/new)). Отчёт
видит только разработчик. Опишите, что можно сделать, на какой сборке ядра (тег или
`cat /proc/version`) и каком телефоне, и шаги для повторения.

- Не открывайте публичную задачу и не пишите подробности в группе Telegram.
- Логи прикладывайте, только если без них никак; тогда отправьте их боту
  [@KRILIKD_AI](https://t.me/KRILIKD_AI) в личку и укажите в отчёте номер лога
  ([что содержит лог](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md#-русский)).
- Если кнопки **Report a vulnerability** нет, откройте публичную задачу с заголовком
  «Security contact request» **без подробностей** — разработчик ответит и предложит приватный канал.

**Поддерживаемые версии.** Последний релиз и текущие сборки из [темы ядра](https://t.me/KRILIKD/3042).
Исправление выходит в следующей сборке и следующем релизе; старые релизы не правятся. Об ошибке в
стороннем компоненте (ядро GKI, KernelSU Next, SUSFS и другие из
[THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md)) тоже можно сообщить здесь; она относится и к
тому проекту.

**Что дальше.** Ответ придёт, как только отчёт прочитан. Подтверждённая проблема сначала
исправляется, потом описывается в заметках к выпуску — с упоминанием автора, если он этого хочет.

У остальных проектов KRILIKD свои вкладки Security:
[KriSUFS](https://github.com/krilikd-factory/KriSUFS/security) ·
[KriZygisk](https://github.com/krilikd-factory/KriZygisk/security) ·
[KRINTEGRITY](https://github.com/krilikd-factory/KRINTEGRITY/security) ·
[AutoSystemBoost](https://github.com/krilikd-factory/AutoSystemBoost/security).
