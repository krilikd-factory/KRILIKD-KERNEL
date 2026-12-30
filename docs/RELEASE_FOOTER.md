# Release footer · Подвал релиза

Plan C5: every release of AutoSystemBoost, KriZygisk and the KRILIKD Kernel ends with the same
"Works with" block, because a release is often opened by a direct link, past the README. For the
kernel, **Release · group build** (`release-group.yml`) adds the block below to the notes by
itself (`.github/scripts/release_footer.py`), unless the notes already have one. Its two optional
inputs, `tested_asb` and `tested_krizygisk`, fill in the versions that were tested together with
this release; left empty, the row shows a dash. The release title stays
"KRILIKD Kernel SukiSU Nova <version>" or "KRILIKD Kernel KSUN <version code>".

План C5: каждый релиз AutoSystemBoost, KriZygisk и KRILIKD Kernel заканчивается одним и тем же блоком «Работает вместе с» —
релиз часто открывают по прямой ссылке, минуя README. Для ядра блок ниже сам добавляет в заметки
**Release · group build** (`release-group.yml`, скрипт `.github/scripts/release_footer.py`), если в
заметках его ещё нет. Два необязательных поля, `tested_asb` и `tested_krizygisk`, — версии,
проверенные вместе с этим релизом; если поле пустое, в строке стоит прочерк.
Название релиза остаётся «KRILIKD Kernel SukiSU Nova <версия>» или «KRILIKD Kernel KSUN <код>».

```markdown
---

### 🧩 Works with · Работает вместе с

| | Latest · Последний | Tested with this release · Проверено с этим релизом |
|:---|:---|:---|
| ⚡ **AutoSystemBoost** | [releases/latest](https://github.com/krilikd-factory/AutoSystemBoost/releases/latest) | {asb} |
| 🧬 **KriZygisk** | [releases/latest](https://github.com/krilikd-factory/KriZygisk/releases/latest) | {krizygisk} |

💬 [Kernel topic · Тема ядра](https://t.me/KRILIKD/3042): the same files and test builds · те же файлы и тестовые сборки

🐞 **Bug · Ошибка:** ASB WebUI → Logs → Send logs · Логи → Отправить логи (or a diagnostic report and `console-ramoops` · или журнал диагностики и `console-ramoops`) → [@KRILIKD_AI](https://t.me/KRILIKD_AI) privately · в личку; then an [issue](https://github.com/krilikd-factory/KRILIKD-KERNEL/issues/new/choose) with the log number · затем задача с номером лога. Never attach logs to an issue · логи в задачу не прикладывайте ([log privacy](https://github.com/krilikd-factory/AutoSystemBoost/blob/main/docs/LOG_PRIVACY.md)).
```
