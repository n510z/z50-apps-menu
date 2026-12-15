# wo-a1/ — сборка и проверка кандидата WO-A1

[English version](README.md)

WO-A1 — минимальный кандидат исправления «белого поля» строки Apps: ровно одна команда BL
перенаправлена на дописанную процедуру ранних подписей (+144 Б). Документ с полным разбором —
[docs/wo-a1-early-label.ru.md](../docs/wo-a1-early-label.ru.md); правила выпуска —
[release/README.ru.md](../release/README.ru.md). Сам образ `EG1630WO-A1.BIN` в дереве не
хранится — он собирается сборщиком и не опубликован в Releases.

## Файлы

| Файл | Что |
|---|---|
| [`build_apps_early_label.py`](build_apps_early_label.py) | сборщик: проверяет ожидаемые байты, дописывает `labels3`, пересчитывает CRC-16, запрещает перезапись |
| [`test_apps_early_label.py`](test_apps_early_label.py) | стенд Unicorn: 9 проверок исполняемого хука образа |
| [`EG1630WO-A1.json`](EG1630WO-A1.json) | метаданные сборки: sha256, правки, прогон QEMU |
| [`stand.log`](stand.log) | журнал стенда 9/9 |
| [`ram-probe.json`](ram-probe.json) / [`ram-probe.log`](ram-probe.log) | чтение ОЗУ WO (контроль) |
| [`ram-probe-a1.json`](ram-probe-a1.json) / [`ram-probe-a1.log`](ram-probe-a1.log) | чтение ОЗУ WO-A1 (слот `0x3f` = «Apps: SNAKE.NKA») |

## Использование

```bash
# сборка (базовый образ EG1630WO.BIN передаётся аргументом):
python -I -B -X utf8 build_apps_early_label.py <EG1630WO.BIN> <выходная папка>

# стенд:
python -I -B test_apps_early_label.py

# оформление релиза (сверка SHA-256 + SHA256SUMS.txt):
python -I -B ../release/make_release.py --asset <выходная папка>/EG1630WO-A1.BIN
```

## Зависимости

- Сборщик — модули рабочей среды (в репозиторий не входят): `video_profiles_lab` и
  `z30_extensions.patch`; папки задаются переменными окружения `Z50_WORKSPACE_TOOLS` и
  `Z50_WORKSPACE_UPSTREAM`.
- Стенд — `unicorn`, `capstone`.
- QEMU-проба — инструменты [`tools/ram_probe.py`](../tools/ram_probe.py) и репозиторий **z50-qemu-emulator**.

## Статус

Стенд 9/9, QEMU — чистая загрузка, слот `0x3f` заполнен до открытия страницы. **На камере не
проверено; образ никогда не прошивался; решение о прошивке ещё не принято.**

## Первоисточники

- workspace: [`isledovania/2026-12-04-menu-ext/w1-apps-early-label`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/COORD-NOTES-RU.md) — все файлы
  этой папки (2026-12-04), включая собранный образ.
