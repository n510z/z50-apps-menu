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

## Использование

```bash
# сборка (нужны cross-gcc и модули рабочей среды):
python -I -B build_ext.py --out-dir out

# стенд:
python -I -B test_ext_loader.py
```

## Зависимости

- `build_ext.py` — `arm-none-eabi-gcc` и модуль `build_nka` из рабочей среды (в репозиторий
  не входит): переменная окружения `Z50_WORKSPACE_TOOLS`; для `--with-vdlab` ещё и
  `Z50_MV10_APPS`.
- `test_ext_loader.py` — `unicorn`, `capstone`, тот же `Z50_WORKSPACE_TOOLS`.
- Хост-тест манифеста — любой gcc; переменная `Z50_FW_INCLUDE` указывает на папку заголовков
  прошивки (зависимость из рабочей среды).

## Первоисточники

- workspace: [`isledovania/2026-12-04-menu-ext/m4-ext-loader`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/REPORT-RU.md) — все файлы этой
  папки (2026-12-04), отчёт `REPORT-RU.md`.
