# KRILIKD-KERNEL — инструкции для ассистента

Сборки GKI-ядер для OnePlus (CI в `.github/workflows`, тесты на Python в `tests`).
Отвечай владельцу по-русски. Основная ветка — `main`.

## Проверки
- Все тесты: `python3 tests/run.py` (как в CI `validate.yml`).
- Контракт с ASB: `docs/asb-kernel-contract.json`; меняешь его — проверь и AutoSystemBoost
  (`tests/asb_features.sh krilikd_contract_fixtures`).
- Контракт стека: `docs/stack/STACK.md`. Здесь эталон `krilikd_stack.sh` и `krilikd_stack.js`, в модулях —
  побайтные копии: меняешь эталон — обнови копии в KriSUSFS, KRINTEGRITY, AutoSystemBoost и KriZygisk.
- Закреплённые версии и манифесты (`RELEASE_MANIFEST.json`, пины в workflow) не менять без причины,
  записанной в `CHANGELOG.md`.

## Авторство: один контрибьютор — krilikd
- Каждый коммит — от `krilikd <240499721+krilikd@users.noreply.github.com>`, и автор, и коммиттер:
  `git -c user.name=krilikd -c user.email=240499721+krilikd@users.noreply.github.com commit …`.
- Никаких строк `Co-Authored-By`, `Claude-Session`, `Signed-off-by` от других; никаких упоминаний ассистента
  и идентификаторов моделей в коммитах, коде и документации.
- Перед пушем: `git log -1 --format='%an <%ae> | %cn <%ce>'` и
  `bash .github/scripts/check_authorship.sh "$(git branch --show-current)"` (то же проверяет CI `authorship.yml`).
- Pull request ботов (dependabot и др.) не сливать кнопкой: перенести изменение своим коммитом krilikd.
- PR не создавать, пока владелец не попросит; force-push только с его отдельного разрешения.

## Большие задачи: многоагентный workflow
Workflow (инструмент Workflow) запускает много агентов по сценарию. Он дорогой,
поэтому только по явной просьбе: слово «ultracode» или «используй workflow».
- Когда стоит: аудит или ревью всего репозитория; проверка контрактов между репозиториями
  (ASB ↔ KRILIKD-KERNEL ↔ KriZygisk); однотипная правка многих файлов; разбор пачки логов из ASB-logs.
- Когда не нужен: одна правка в известном месте, вопрос, мелкий фикс — делать самому.
- Схема: сначала самому составить список целей (файлы, модули, логи), потом конвейер:
  найти → отдельный агент пытается опровергнуть каждую находку → сводка.
  Агенты, которые параллельно правят файлы, работают в отдельных worktree.
- Находка без подтверждения (строка кода, тест, лог) помечается «не проверено»; если охват урезан
  (топ-N, выборка), это пишется в отчёте.
- В задачах бота `/claude` (ASB-logs, `claude-task.yml`) workflow недоступен: там 80 ходов и 60 минут.
  Большие задачи давать в обычной интерактивной сессии.
