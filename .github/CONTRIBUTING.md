# 🛠️ Contributing · Как прислать правку

[🇬🇧 English](#-english) · [🇷🇺 Русский](#-русский)

## 🇬🇧 English

**Before you start.** For anything larger than a typo, open an
[issue](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) or write in the
[Offers topic](https://t.me/KRILIKD/51) first, so the change fits the project's plan. Bugs follow
[SUPPORT.md](SUPPORT.md): the log goes to the bot privately, the issue cites its number.

**A pull request.**

- One topic per pull request; target `main`.
- Describe what changes for the user and how you checked it: built in CI (which workflow run), and
  booted on a phone (model, firmware, GKI branch, root implementation), or say that it was not
  booted on a phone. Built is not booted.
- A kernel change must not break the vendor modules of the stock firmware: no change to a type or
  an exported symbol they use. A new upstream patch goes through the patch policy
  ([patch-policy.json](patch-policy.json), [patch-allowlist.txt](patch-allowlist.txt),
  [patch-denylist.txt](patch-denylist.txt)); a new interface is opt-in and documented.
- When you change a feature, update its counterparts: the English and Russian READMEs, the
  [feature reference](../docs/features.md), the ASB contract
  ([asb-integration.md](../docs/asb-integration.md), `docs/asb-kernel-contract.json`) when a node ASB
  reads changes, and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) for a new component.
- Never add serial numbers, IMEI, account data, network identifiers, signing keys or logs to the
  repository.

**Tests.** Run the host tests from the repository root:

```sh
python3 tests/run.py
```

The Validate workflow runs the same suite; a pull request that fails it is not merged. Building a
kernel in your own fork: [build-from-fork.md](../docs/build-from-fork.md).

**Language.** Code, comments and commit messages in English; user texts in English and Russian.

**License.** Contributions to this repository's own files are accepted under its license,
GPL-3.0-or-later ([LICENSE](../LICENSE)); code that goes into the kernel keeps the license of the
kernel (GPL-2.0), see [NOTICE](../NOTICE).

## 🇷🇺 Русский

**Прежде чем начать.** Для всего, что больше опечатки, сначала откройте
[задачу](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) или напишите в тему
[Offers/Предложения](https://t.me/KRILIKD/51), чтобы правка совпала с планом проекта. Ошибки — по
[SUPPORT.md](SUPPORT.md): лог боту в личку, в задаче — его номер.

**Pull request.**

- Одна тема на один pull request, в ветку `main`.
- Опишите, что меняется для пользователя и как вы это проверили: собрано в CI (какой запуск
  workflow) и загружено на телефоне (модель, прошивка, ветка GKI, root), или честно напишите, что
  на телефоне не загружали. Собрано — ещё не значит загружается.
- Правка ядра не должна ломать вендорные модули стоковой прошивки: никаких изменений типов и
  экспортируемых символов, которыми они пользуются. Новый патч из upstream проходит политику
  патчей ([patch-policy.json](patch-policy.json), [patch-allowlist.txt](patch-allowlist.txt),
  [patch-denylist.txt](patch-denylist.txt)); новый интерфейс включается по желанию и описан в
  документации.
- Меняя функцию, обновите её двойников: английский и русский README,
  [справочник функций](../docs/features.md), контракт с ASB
  ([asb-integration.md](../docs/asb-integration.md), `docs/asb-kernel-contract.json`), если меняется
  узел, который читает ASB, и [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) для нового
  компонента.
- Не добавляйте в репозиторий серийные номера, IMEI, данные аккаунтов, сетевые идентификаторы,
  ключи подписи и логи.

**Тесты.** Запустите тесты из корня репозитория:

```sh
python3 tests/run.py
```

Workflow Validate гоняет тот же набор; pull request, который его не проходит, не вливается.
Сборка ядра в своём форке: [build-from-fork.md](../docs/build-from-fork.md).

**Язык.** Код, комментарии и сообщения коммитов — по-английски; тексты для пользователя —
по-английски и по-русски.

**Лицензия.** Правки собственных файлов репозитория принимаются под его лицензией
GPL-3.0-or-later ([LICENSE](../LICENSE)); код, который попадает в ядро, остаётся под лицензией
ядра (GPL-2.0), см. [NOTICE](../NOTICE).
