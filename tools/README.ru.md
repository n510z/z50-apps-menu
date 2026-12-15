# tools/ — инструменты разбора меню и чтения ОЗУ

[English version](README.md)

Инструменты серии исследований «меню из карты» от 2026-12-04: статический разбор образа
прошивки (страницы, корни меню, обработчики), чтение структур меню из ОЗУ в QEMU.
Подробное описание с примерами — [docs/tools.ru.md](../docs/tools.ru.md).

## Подпапки

| Папка | Что |
|---|---|
| [apps/](apps/README.ru.md) | сборщики и Unicorn-стенды NKA-приложений серии 2026-11 (S140–S156) и исходники приложений: BTSCAN, ENCTEST, LINUXAPP, PANELTEST, REGSNAP, USB-консоль, VTEST |
| [nka/](nka/README.ru.md) | исходники компонентов NKA: звук [`z50_audio.h`](nka/z50_audio.h), Bluetooth HID-хост ARM926 ([`bt/`](nka/bt/)), ядро NES с host-тестами ([`nes/`](nka/nes/)), комплект S146 ([`nes146/nes/`](nka/nes146/nes/)) |
| [research/](research/README.ru.md) | стенды под-исследований M4 и W1 серии 2026-12-04 ([`m4-ext-loader/`](research/m4-ext-loader/), [`w1-apps-early-label/`](research/w1-apps-early-label/)) |

## Файлы

| Файл | Что делает |
|---|---|
| [`page.py`](page.py) | дамп страницы меню по id из образа: дескриптор `0x11d87f74 + id*24`, строки, записи OK/◀ |
| [`roots.py`](roots.py) | корни меню: страницы, открывающие ≥6 подстраниц через общий обработчик `0x1041ce21` |
| [`openers.py`](openers.py) | кто и каким обработчиком открывает заданную страницу |
| [`menu_pages.py`](menu_pages.py) | полный скан образа: 405 дескрипторов, 930 узлов реестра, гистограммы (`pages.json`) |
| [`ram_probe.py`](ram_probe.py) | чтение ОЗУ меню в QEMU (WO/WO-A1): дескрипторы, слоты, объекты, таблицы → JSON |

## Использование

```bash
# статика (образ прошивки передаётся аргументом):
python -I -B page.py <образ> 0xd5 0xd6 --brief
python -I -B roots.py <образ>
python -I -B openers.py <образ> 0xd5
python -I -B -X utf8 menu_pages.py <образ>

# QEMU-проба ОЗУ:
python -I -B -X utf8 ram_probe.py --emulator-dir <эмулятор> --firmware <EG1630WO.BIN> \
    --sd-image <sd-lab.img> --settle 40 --out ram-probe.json
```

## Зависимости

- `page.py`, `roots.py`, `openers.py`, `menu_pages.py` — только стандартная библиотека Python 3.
- `ram_probe.py` — зависит от модулей эмулятора `z50_input`, `boot_health`, `session_z50`
  (репозиторий **z50-qemu-emulator**); зависимость из рабочей среды (в этот репозиторий не
  входит): папка модулей передаётся через `--emulator-dir`. Нужен установленный QEMU
  (Windows: `tasklist` используется для проверки параллельных прогонов).

## Первоисточники

- workspace: [`coord`](./) — папка, с которой сняты копии `page.py`, `roots.py`,
  `openers.py`, `ram_probe.py` (2026-12-04).
- Стенд под-исследования M2 (`m2_stand.py`) в репозиторий не копировался —
  workspace: [`m2-apps-row-glitch`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/REPORT-RU.md).
