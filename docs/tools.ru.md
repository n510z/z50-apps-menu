# Инструменты: разбор меню, чтение ОЗУ, стенды

[English version](tools.md)

Копии инструментов серии исследований от 2026-12-04 — в `tools/`
этого репозитория (первоисточники — см. «Первоисточники» в конце страницы). USB-инструменты
(сам `z50_console.py`, транспорт FEE0–FEE7, WPD/MTP) — репозиторий **z50-firmware-re**; здесь —
применение в контексте меню.

## 1. Статический разбор образа (ПК, без исполнения)

| Инструмент | Запуск | Что делает |
|---|---|---|
| [`tools/page.py`](../tools/page.py) | `python -I -B page.py <образ> 0xd5 0xd6 [--brief]` | дамп страницы по id: дескриптор `0x11d87f74 + id*24`, строки (слот/флаги/значок/id), записи OK/◀ из таблиц событий |
| [`tools/roots.py`](../tools/roots.py) | `python -I -B roots.py <образ>` | корни меню: страницы, открывающие ≥6 подстраниц общим обработчиком `0x1041ce21` (id в параметре события) |
| [`tools/openers.py`](../tools/openers.py) | `python -I -B openers.py <образ> [id...]` | кто и каким обработчиком открывает страницу X |
| [`tools/menu_pages.py`](../tools/menu_pages.py) | `python -I -B -X utf8 menu_pages.py <образ>` | полный скан: 405 дескрипторов, 930 узлов реестра, гистограммы типов/флагов (результат серии — `pages.json`) |

Пример вывода `page.py` для страницы размера (сток): строки с флагами `0x1001` и значками
`0x8xx`, у строки 4 (Разм. кадра) запись OK `0x270` с обработчиком `0x1041ce21` и параметром —
нашей строке Apps соответствуют слот `0x3f`, флаги `0x1200`, id `0x2352` (в WO).

## 2. Чтение ОЗУ меню на живой камере (USB, без прошивки)

Консоль: [`mv10/apps/usb/z50_console.py`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/apps/usb/z50_console.py) (документирована в **z50-firmware-re**). Чтения FEE0/FEE1/FEE2
работают на прошивке S70R-линейки уже стоящей на камере; запись FEE3/вызов FEE4 требуют
S148-USBW.

```bash
# дескриптор страницы размера (6 слов) — те же значения, что QEMU читает на 0xc187bd58:
python -B apps/usb/z50_console.py words C187BD58 6

# запись текстового слота 0x3f (длина, указатель, стиль) — диагностика «белого поля»:
python -B apps/usb/z50_console.py words C201DCBC 3

# сам текст по указателю из записи слота:
python -B apps/usb/z50_console.py read C201AA91 40

# базовые указатели 7 таблиц узлов страниц (PAGE_GETTER 0x1041468a):
python -B apps/usb/z50_console.py words C2011538 7
```

Каждый `send/write` возвращает (response_code, params); статус обработчика — `params[0]`
(`0x2001` — успех). Снимки экрана: `z50_remote.py screenshot` (с WL+).

## 3. Чтение ОЗУ меню в QEMU (`tools/ram_probe.py`)

```bash
python -I -B -X utf8 ram_probe.py --settle 40 --out ram-probe.json
# флаг --allow-concurrent — только для чтения-контроля (тайминги непоказательны)
```

Рецепт как у M3 (см. [qemu-menus.ru.md](qemu-menus.ru.md)): WO + копия карты, контрольная
точка `0x10035708`, затем `--settle` секунд работы, после — только чтения памяти:
дескрипторы (`0xc187bd40..0xc187faa8`), слоты `0x36..0x42, 0x353, 0x354, 0x3e0`, объекты
`MENU_OBJECT 0xc1833138` / `QUALITY_OBJECT 0xc1839ba8` (+контекст по +0x28), 7 таблиц узлов
`0xc2011538`, flash-контроль (`0x11d471a0`, `0x11d8936c`). Результаты серии: `wo-a1/ram-probe.json`
(WO) и `wo-a1/ram-probe-a1.json` (WO-A1: слот `0x3f` = «Apps: SNAKE.NKA»).

## 4. Стенды Unicorn

| Стенд | Что исполняет | Результат |
|---|---|---|
| [`wo-a1/test_apps_early_label.py`](../wo-a1/test_apps_early_label.py) | настоящий ранний хук образа WO-A1 + родное продолжение S13; SET_TEXT — рекордер | 9/9 ([`wo-a1/stand.log`](../wo-a1/stand.log)) |
| [`ext-loader/test_ext_loader.py`](../ext-loader/test_ext_loader.py) | код [`ext_loader.c`](../ext-loader/ext_loader.c) (кросс-gcc) в Unicorn Cortex-A15, все службы прошивки — подставки | 20/20, 147 проверок ([`ext-loader/COORD-rerun-stand.log`](../ext-loader/COORD-rerun-stand.log)) |
| [Стенд M2](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/m2_stand.py) | S138-обёртка инициализации страницы, случаи A–D | см. [apps-row-white-field.ru.md](apps-row-white-field.ru.md), § 3 |

Паттерн стендов: код исполняется нативно, службы прошивки заменяются записывающими заглушками,
фикстуры проверяют баланс malloc/free и побочные эффекты. Без стокового образа (кроме случаев,
когда тестируется сам хук образа).

## 5. Сборка образа (правки поверх WO)

- `wo-a1/build_apps_early_label.py` — сборщик WO-A1: проверяет ожидаемые байты перед каждой
  правкой, пересчитывает CRC-16 модуля, запрещает перезапись результата. Импортирует модули
  рабочей среды `video_profiles_lab` и `z30_extensions.patch` (зависимость из рабочей среды,
  в репозиторий не входит; см. «Первоисточники»).
- Полная цепочка сборок S135–S139 (`build_open_gate_s13x.py`) и сборщик NKA (`build_nka.py`) —
  описаны в **z50-open-gate** / **z50-firmware-re**.
- Правила любой правки: сборщик поверх точного WO, проверка ожидаемых байт, CRC-16, стенд
  Unicorn, прогон загрузки в QEMU, и только потом камера.

## 6. Репозитории-смежники

| Репозиторий | Что там |
|---|---|
| **z50-firmware-re** | USB-транспорт, [`z50_console.py`](../tools/apps/usb/z50_console.py), [`z50_remote.py`](../tools/apps/usb/z50_remote.py), разбор FEE0–FEE7 |
| **z50-qemu-emulator** | сам эмулятор, `z50_input.py`, `boot_health.py`, `session_z50.py` (ими пользуется `ram_probe.py`) |
| **z50-linux** | `menu_render_linux.go` (рендер меню замены ОС), NKA-диагностика [`линукс/nka/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka) |
| **z50-open-gate** | сборщики S135–S139, LUTLAB, live |
| **z50-cpu-perf** | счётчики производительности (та же серия исследований) |

## Первоисточники

- workspace: [`emulator/tools`](https://github.com/n510z/z50-qemu-emulator/tree/main/workspace-2026-12-16/tools) — сборщики серии (`build_safe.py`,
  `build_open_gate_s13x.py`, `build_nka.py`) и модули `video_profiles_lab`,
  `z30_extensions.patch`.
- workspace: [`coord`](../tools/) — копии, с которых сняты файлы `tools/` этого
  репозитория.
- workspace: [`m2_stand.py`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/m2_stand.py) — стенд M2 в общем архиве.
