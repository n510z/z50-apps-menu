# ext-loader/ — прототип загрузчика-расширения

[English version](README.md)

Прототип «меню из карты»: загрузчик находит на карте приложения NKA (`A:\APPS\*.NKA`) и
запускает выбранное; резидентное приложение получает новые аргументы через «почтовый ящик»
без перезапуска. Полный разбор — [docs/ext-loader.ru.md](../docs/ext-loader.ru.md).

**Статус: стенд 20/20 (147 проверок); на камере ничего не проверено.**

## Файлы

| Файл | Что |
|---|---|
| [`ext_loader.c`](ext_loader.c) | загрузчик: `ext_scan`/`ext_spawn`/`ext_send`/`ext_stop`/`ext_run`, блок состояния 16 слов |
| [`ext_mail.h`](ext_mail.h) | контракты EXT1 и блока состояния (`EXT_W_*`, `EXT_FLAG_*`) |
| [`ext_manifest.c`](ext_manifest.c) | парсер `A:\EXT\MENU.TXT` (собирается и под ARM, и на ПК) |
| [`test_ext_manifest_host.c`](test_ext_manifest_host.c) | хост-тест парсера, 30 проверок |
| [`app_a.c`](app_a.c) | подставное приложение-журналист (`A:\AA_LOG.TXT`, режим `!loop`) |
| [`app_b.c`](app_b.c) | резидентный «движок LUT»: ящик, `!quit` |
| [`build_ext.py`](build_ext.py) | сборка приложений с заголовком 128 Б (EXT1) и самого загрузчика |
| [`test_ext_loader.py`](test_ext_loader.py) | стенд Unicorn: 20 тестов / 147 проверок |
| [`MENU.TXT`](MENU.TXT) | образец дескриптора строк |
| [`COORD-rerun-stand.log`](COORD-rerun-stand.log) | журнал перепрогона стенда 20/20 |
| [`out/`](out/) | собранные примеры: `HELLO.NKA`, `AA.NKA`, `BB.NKA`, `VDLAB.NKA` (≤ 200 КБ) |

## Проверка и сборка

Из корня z50-apps-menu выполните `py -3.12 reproduce.py` для простого теста с GCC для ПК. Для полного стенда добавьте в PATH также Arm GNU Toolchain и выполните команды ниже. Все заголовки, [сборщик](../tools/build_nka.py) и [стенд Unicorn](arm_fixture.py) входят в этот репозиторий.

```powershell
py -3.12 -m pip install unicorn==2.1.4 capstone==5.0.7
py -3.12 -I -B ext-loader/test_ext_loader.py
py -3.12 -I -B ext-loader/build_ext.py --out-dir out-ext --with-vdlab
```

Ожидайте 20 тестов и OK. Сборка создаёт HELLO.NKA, AA.NKA, BB.NKA и VDLAB.NKA с расширенными заголовками. В качестве папки вывода выберите новую папку на ПК.

## Первоисточники

- workspace: [`isledovania/2026-12-04-menu-ext/m4-ext-loader`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/REPORT-RU.md) — все файлы этой
  папки (2026-12-04), отчёт `REPORT-RU.md`.
