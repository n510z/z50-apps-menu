# Галерея приложений NKA, запускаемых с карты

[English version](running-apps.md)

[Сборка семи приложений из этого репозитория](../README.ru.md). Описание ниже относится к раннему загрузчику S138. Для XZ используйте [инструкцию MODS](https://github.com/n510z/z50-sd-mods/blob/main/GUIDE.ru.md).

Приложения — файлы `.NKA` на SD-карте; загрузчик S138 запускает
`A:\SNAKE.NKA` из строки «Apps» (см. [apps-platform.ru.md](apps-platform.ru.md)). Загрузчик
ждёт именно имя `SNAKE.NKA`, поэтому собранное приложение переименовывается в `SNAKE.NKA`
перед записью на карту. Здесь — малые исходники (папка `apps/`); большие проекты не
дублируются, на них стоят ссылки.

## Приложения

| Приложение | Что делает | Исходник | На камере |
|---|---|---|---|
| **SNAKE** | Змейка: рисует в оверлей GUI поверх интерфейса, стрелки/OK/MENU; режим «без камеры» (suspend UI) | [`apps/snake_main.c`](../apps/snake_main.c) (вход), [`apps/snake_x.c`](../apps/snake_x.c); ядро host-тестится отдельно | работает (S138/S140) |
| **hello** | Минимальное приложение: проверка контура «собрал → загрузчик запустил» | [`apps/hello.c`](../apps/hello.c) | контур проверен |
| **VDLAB 2** | Видео-лаборатория: таблица режимов (битрейт/GOP), LADDER, экран RUN с собственным загрузчиком NKA (запуск любого `.NKA` с карты), RAM peek/dump/poke, USB-мост к ПК-консоли | [`apps/vdlab.c`](../apps/vdlab.c) (1097 строк) | работает; экран RUN — на кадрах `n6/n7/n8` |
| **VTEST** | Тестер битрейта/GOP живого видео: правит таблицу режимов `0x106459CC` в ОЗУ, CARD SPEED (128 МиБ запись), журнал `A:\VTEST.TXT` | [`mv10/apps/vtest/vtest.c`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/apps/vtest/vtest.c) | собиралась, стенд |
| **NES** | Эмулятор NES (файлы `.NES` с карты) | [`mv10/apps/nes146/nes/`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps/nes146/nes) (ядро крупное — не копировано) | работает (S140) |
| **BTSCAN** | Проба Bluetooth: включает классический Bluetooth штатными запросами, поиск устройств (нашёл 8BitDo Pro 2), журнал на карту | `git/src/apps/btscan/btscan.c` + [`build_btscan.py`](../tools/apps/build_btscan.py) | v5/v6 проверены 2026-11-13 |
| **HWPROBE** | Аппаратная перепись (таблицы режимов, регистры) — «пробы 2–4» из истории проекта | `git/src/apps/hwprobe/` | работал |
| **ENCTEST** | Пробы кодировщика | `git/src/apps/enctest/` | работал (см. z50-h264-codec) |
| **card** (линукс) | Диагностика чтения SD и журнализация из NKA-приложения: проверяет набор файлов `A:\Z50LINUX\NKATEST\` (размер+CRC32) и пишет отчёт `A:\Z5LOG000.TXT` — «карта читаема до загрузки Linux» | [`линукс/nka/card.c` в z50-linux](https://github.com/n510z/z50-linux/blob/main/nka/README.ru.md) (сборка [`линукс/nka/build.py`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/nka/build.py) через `build_nka`) | стенд |
| **SUSTEST** | Проба `tk_sus_tsk`/`tk_rsm_tsk` (suspend/resume UI) | `git/src/tools/nka/sustest.c` | работал (S139/S140) |

Кадры работы: `n6-app.png` (VDLAB, главное меню), `n7-app-down2.png` (курсор вниз),
`n8-exit-row.png` (строка EXIT), `n9-after-exit.png` (меню камеры после выхода приложения),
`app-sheet.png` (контактный лист) — все в `images/remote-camera/`; полная серия —
[gallery.ru.md](gallery.ru.md).

![VDLAB](../images/remote-camera/n6-app.png) ![курсор вниз](../images/remote-camera/n7-app-down2.png) ![EXIT](../images/remote-camera/n8-exit-row.png) ![после выхода](../images/remote-camera/n9-after-exit.png)

BTSCAN в стенде Unicorn (сборка v7):

![экран BTSCAN в стенде Unicorn](../images/stand/btscan-screen.png)

*Bluetooth включён из приложения, поиск завершён: в списке «8BITDO PRO 2» и безымянное
устройство (модель ARM926 стенда «находит» два устройства), внизу подсказки кнопок
▽=SELECT OK=PAIR MENU=EXIT. Стенд `tools/apps/test_btscan.py`. [UNI] На камере сборка v5
(2026-11-13) включала Bluetooth из приложения, поиск находил 8BitDo Pro 2; сопряжение
не запускалось — [archive/apps-dev-log.ru.md](archive/apps-dev-log.ru.md).*

NES на host-стенде PC: ядро `tools/nka/nes/nes_core.c` с собственным тест-картриджем
`testrom.py` — игр в репозитории нет, только ядро и свой тест-картридж; ввод — байт пада
NES, который `tools/nka/bt/padmap.h` собирает из отчёта Bluetooth-геймпада (привязки
хранит NES.CFG):

| Покой, 30 кадров | «Вправо», 37 кадров | «Вправо» 200, затем «влево» 9 | Кнопка A, 5 кадров |
|---|---|---|---|
| ![ядро NES на host-стенде, покой](../images/nes/nes-host-still.png) | ![полоса прокручена на 37 пикселей вправо](../images/nes/nes-host-scroll-right.png) | ![прокрутка 191: второй nametable занимает большую часть кадра](../images/nes/nes-host-scroll-right-left.png) | ![спрайт 1 на 5 строк выше](../images/nes/nes-host-pad-a.png) |

*Поле вертикальных полос (тайл 5) прокручивается падом; при прокрутке 191 большую часть
кадра занимает сплошной второй nametable; нажатие A поднимает спрайт 1 на 5 строк.
Host-стенд ядра (`nes_host.c`, тест `test_nes_host.py`).*

## Не здесь (смежные репозитории)

- **LUTLAB** (выбор LUT из приложения, v28 с фоновым режимом) и **live** (живой вид из
  приложения) → **z50-open-gate**; в проект «меню из карты» они входят как будущие клиенты
  почтового ящика ext-loader (страница «Video LUT» в меню).
- **SAPP** (`out/sapp/SAPP*.BIN` — загрузочные/диагностические модули второй части флеша,
  не NKA) → **z50-sapp**.
- Linux-сторона меню (рендер меню замены ОС [`линукс/menu_render_linux.go`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/menu_render_linux.go): курсор-акцент,
  перерисовка только изменённых строк, пары хромы LCD 720×480) → **z50-linux**. Там же все
  NKA-приложения диагностики Linux ([`линукс/nka/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka)): `card.c` (см. таблицу выше),
  `touch_capture.c`, `lcdref.c`, `wifi_snapshot.c`, `h264_trace.c`, `power_trace.c`,
  `input_capture.c` — [линукс/nka в z50-linux](https://github.com/n510z/z50-linux/blob/main/nka/README.ru.md).
- USB-инструменты (`z50_console.py`, `z50_remote.py`, `z50_nka_state.py`) → **z50-firmware-re**;
  использование в контексте меню — [tools.ru.md](tools.ru.md).

## Как попробовать (загрузчик S138+ на камере)

1. Сохранить свой `SNAKE.NKA` с карты, положить вместо него собранное приложение
   `<имя>.NKA`, переименованное в `SNAKE.NKA`.
2. Видеорежим → MENU → страница «Разм. кадра/част. кадров» → строка **Apps: SNAKE.NKA** → OK.
3. Повторный выбор строки, пока приложение работает = запрос на выход (или строка EXIT внутри
   приложения).
4. Автоотключение камеры на время опытов выключать в меню (наблюдение BTSCAN v7).
5. Правила и ограничения приложений — [apps-platform.ru.md](apps-platform.ru.md), § 7.
