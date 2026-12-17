# z50-apps-menu — движок меню и запуск приложений с SD-карты (Nikon Z50)

[English version](README.md)

<!-- quick-start -->
**RU**  Проект показывает, как Nikon Z50 читает меню с SD и запускает приложения NKA. Начните с разбора файла меню на ПК или соберите демонстрационное приложение из исходников.

**EN**  Explore how the Nikon Z50 reads menus and launches NKA apps from an SD card. Test the menu parser on a PC or compile a small example.

## Проверка на ПК · Check on your PC

| Русский | English |
|---|---|
| Для теста M4 нужны Python 3.12 и обычный GCC в PATH. Все заголовки уже в [include/](include/). | The M4 test uses Python 3.12 and host GCC on PATH. All headers are in [include/](include/). |
| Ожидайте `HOST TEST: all checks passed`. Камера и соседние проекты не нужны. | Expect `HOST TEST: all checks passed`. No camera or sibling repositories needed. |

**Code → Download ZIP** · Распакуйте проект и откройте PowerShell в папке с [reproduce.py](reproduce.py). / Extract the project and open PowerShell in the folder containing [reproduce.py](reproduce.py).

```powershell
py -3.12 -B reproduce.py
```

### Сборка HELLO.NKA · Build HELLO.NKA

**RU**  Установите Arm GNU Toolchain (`arm-none-eabi-gcc` в PATH). [Сборщик](tools/build_nka.py) создаёт новый файл. Для запуска нужен совместимый загрузчик NKA. Штатное меню Nikon его не содержит.

**EN**  Install Arm GNU Toolchain with `arm-none-eabi-gcc` on PATH. The [builder](tools/build_nka.py) creates a new file. Running it requires a compatible NKA loader, absent from the stock Nikon menu.

```powershell
py -3.12 tools/build_nka.py hello --output out/HELLO.NKA
```

Все проверенные цели / Tested targets — `hello`, `snake`, `snakex`, `sustest`, `dirtest`, `audtest`, `nes`. [Расширенный загрузчик](ext-loader/README.ru.md) · [Extension loader](ext-loader/README.md).

**RU** · [Запуск NKA](docs/running-apps.ru.md) · [Формат](docs/apps-platform.ru.md) · [Загрузчик](docs/ext-loader.ru.md)

**EN** · [Launch NKA](docs/running-apps.md) · [Format](docs/apps-platform.md) · [Loader](docs/ext-loader.md)

[Опыты по теме / Related tests (reports in Russian)](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/README.ru.md) · [Все 12 серий / All 12 series](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/README.ru.md)

<!-- /quick-start -->

> **[Поддержать проект](https://donatr.ee/zondst/)** · Разработка заняла почти два месяца. Ваша поддержка поможет продолжить исследования Nikon Z50, тестировать новые функции на камере и выпускать обновления.

Результат обратной разработки (серия исследований от 2026-12-04, прошивка C 2.60): как
устроено меню камеры Nikon Z50 на уровне данных, как в него добавляются строки
(«Apps: SNAKE.NKA»), почему строка Apps сначала рисовалась пустым «белым полем», кандидат
исправления **WO-A1**, прототип **загрузчика-расширения** (пункты меню из файлов на карте)
и галерея приложений **NKA**, которые запускаются с карты.

## Кадры с экрана Nikon Z50

На видео показано меню SD Add-ons. Статус более раннего прототипа WO-A1 указан отдельно ниже. Каждый кадр открывает соответствующий момент на YouTube.

| SD Add-ons → Apps | Приложения для калибровки |
| --- | --- |
| [![SD Add-ons → Apps](images/demo-sd-addons.jpg)](https://youtu.be/uACvmyoeXV8?t=236) | [![Приложения для калибровки](images/demo-apps.jpg)](https://youtu.be/uACvmyoeXV8?t=220) |

## Статус и легенда

| Класс | Значение |
|---|---|
| **[CAM]** | подтверждено на физической камере (журналы, файлы, кадры) |
| **[QEMU]** | исполнено настоящим кодом прошивки в QEMU |
| **[UNI]** | исполнено в Unicorn / на стенде хоста с подставными службами |
| **[STATIC]** | выведено из байтов образа / дизассемблирования / декомпиляции — без исполнения |
| **[HYP]** | гипотеза, не проверено |
| **[EMU]** | только модель: Unicorn / QEMU / стенд |

Честный статус: строки меню и запуск приложений с карты подтверждены на камере [CAM];
кандидат исправления **WO-A1** и прототип загрузчика-расширения на камере **не проверялись**
(только стенд и QEMU); образ WO-A1 никогда не прошивался. В [S169](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/S169-STATUS-RU.md) от 10.12.2026 меню и навигация по вкладкам проверены в QEMU. Это отдельный тест без подтверждения работы WO-A1 на камере.

## Состав репозитория

| Путь | Что |
|---|---|
| [docs/menu-data-model.ru.md](docs/menu-data-model.ru.md) | **Модель данных движка меню**: реестр страниц (flash `0x11d44d48`, 930 узлов × 44 Б), дескрипторы (6 слов, ОЗУ-копии), строки (7 слов), таблицы событий (0x100 Б на строку), текстовые слоты (`0xc201d9c8 + слот*12`), инициализаторы страниц |
| [docs/apps-row-white-field.ru.md](docs/apps-row-white-field.ru.md) | Дефект «белое поле» у строки Apps: страница рисует строки **до** своей инициализации; правило «подписи — в слоты до открытия страницы» |
| [docs/wo-a1-early-label.ru.md](docs/wo-a1-early-label.ru.md) | **WO-A1** — кандидат исправления: одна команда BL (`0x11e16d7c → 0x11e1942c`), +144 Б, ранняя подпись слота `0x3f`; стенд 9/9, QEMU чисто; **на камере не проверено** |
| [docs/ext-loader.ru.md](docs/ext-loader.ru.md) | **Загрузчик-расширение** (прототип): метаданные EXT1 в NKA1 (`hdr_size=128`), `A:\EXT\MENU.TXT`, API `ext_scan/ext_spawn/ext_send/ext_stop`, «почтовый ящик» для резидентов; стенд 20/20 |
| [docs/apps-platform.ru.md](docs/apps-platform.ru.md) | Платформа приложений: формат NKA1 (52 Б), `app_api_t`, загрузчик `A:\SNAKE.NKA` (S138), правила для приложений |
| [docs/running-apps.ru.md](docs/running-apps.ru.md) | Галерея запускаемых приложений: SNAKE, VDLAB, NES, BTSCAN, HWPROBE, card-диагностика; LUTLAB/live — см. z50-open-gate |
| [docs/qemu-menus.ru.md](docs/qemu-menus.ru.md) | Почему меню не открываются в QEMU (состояние ошибки «Err»); путь клавиши MENU до последнего звена |
| [docs/tools.ru.md](docs/tools.ru.md) | Инструменты: [`page.py`](tools/page.py), [`roots.py`](tools/roots.py), [`ram_probe.py`](tools/ram_probe.py), [`menu_pages.py`](tools/menu_pages.py), USB-чтение ОЗУ `z50_console.py words C187BD58 6`, стенды Unicorn |
| [docs/roadmap.ru.md](docs/roadmap.ru.md) | Порядок проверки на камере, открытые вопросы, ещё не принятые решения |
| [docs/gallery.ru.md](docs/gallery.ru.md) | **Галерея кадров**: все изображения репозитория с подписями (камера 2026-11-16, QEMU 2026-12-04) |
| [docs/archive/](docs/archive/README.ru.md) | архив исходных отчётов исследований: дословные русские оригиналы и полные английские переводы (адреса, журналы экспериментов, пробы) |
| [wo-a1/](wo-a1/README.ru.md) | Сборщик + стенд Unicorn + JSON + журналы прогона WO-A1; образ не опубликован ([release/](release/README.ru.md)) |
| [ext-loader/](ext-loader/README.ru.md) | Исходники прототипа [`ext_loader.c`](ext-loader/ext_loader.c), [`ext_manifest.c`](ext-loader/ext_manifest.c), [`ext_mail.h`](ext-loader/ext_mail.h), тесты (20/20), примеры `.NKA` |
| [apps/](apps/README.ru.md) | Малые исходники приложений и загрузчика: [`loader.c`](apps/loader.c), [`snake_main.c`](apps/snake_main.c), [`hello.c`](apps/hello.c), [`vdlab.c`](apps/vdlab.c), заголовки |
| [tools/](tools/README.ru.md) | Инструменты разбора меню (клоны инструментов исследовательской серии, 2026-12-04) |
| [tools/apps/](tools/apps/README.ru.md) | Сборщики и Unicorn-стенды NKA-приложений серии 2026-11 (S140–S156) и исходники приложений: BTSCAN, ENCTEST, LINUXAPP, PANELTEST, REGSNAP, USB-консоль, VTEST (62 файла) |
| [tools/nka/](tools/nka/README.ru.md) | Исходники компонентов NKA: звук [`z50_audio.h`](tools/nka/z50_audio.h), Bluetooth HID-хост ARM926 ([`bt/`](tools/nka/bt/)), ядро NES с host-тестами ([`nes/`](tools/nka/nes/)), комплект S146 ([`nes146/nes/`](tools/nka/nes146/nes/)) |
| [tools/research/](tools/research/README.ru.md) | Стенды под-исследований M4 и W1 серии 2026-12-04 ([`m4-ext-loader/`](tools/research/m4-ext-loader/), [`w1-apps-early-label/`](tools/research/w1-apps-early-label/)) |
| [images/](images/README.ru.md) | Кадры настоящей камеры ([`remote-camera/`](images/remote-camera/), 2026-11-16), кадры QEMU ([`qemu/`](images/qemu/)), касания ([`apps-ui/`](images/apps-ui/)) — иллюстрированный указатель |
| [release/](release/README.ru.md) | Подготовка локальной сборки WO-A1, [`make_release.py`](release/make_release.py) |

## Как это работает — в двух словах

- **Меню — это данные, а не код.** Страница = дескриптор из 6 слов в ОЗУ (копия из образа при
  включении), строка = 7 слов, у страницы своя группа функций (слово [0] — инициализация при
  открытии). «Меню из карты» не требует переписывания движка — достаточно дописать строки и
  перехватить инициализацию страницы.
- **Правило, выученное болью** (S12, камера 2026-10-30): страница рисует строки **раньше**,
  чем выполняется её инициализация. Подпись, записанная только в инициализации, показывает
  «белое поле» до первого движения курсора. Подписи динамических строк должны лежать в слотах
  **до** открытия страницы (паттерн ранней заливки S13; в WO — заглушка `0x11e16d78`).
- **WO-A1** — минимальный кандидат исправления строки `Apps: SNAKE.NKA`: перенаправление одной
  команды BL на дописанную процедуру, заполняющую слоты `0x3d/0x3e/0x3f`, пока они пусты.
  sha256 `aed06ed4dcc32881b6512f4e25bc991e88dc9e57aae994d5984cac0688849cc7`. **Не прошивался;
  решение о прошивке ещё не принято.** Описание сборки — [release/](release/README.ru.md).
- **Загрузчик-расширение** (прототип, Unicorn 20/20): `A:\APPS\*.NKA` → строки меню; резидентное
  приложение получает новые аргументы через «почтовый ящик» без перезапуска. Скан **нельзя**
  делать в инициализации страницы, которая показывает строки (подписи опоздают — то же правило).
- В опыте M3 от 04.12.2026 в состоянии Err клавиша MENU доходила до обработчика приложения без отрисовки меню.

## Кадры

Страница «Разм. кадра/част. кадров» настоящей камеры с нашими строками OG и белым полем строки Apps:

![страница размера](images/remote-camera/n4.png) ![белое поле](images/remote-camera/n5crop.png)

Корень видеоменю с нашей строкой Apps — прокрутка до конца и до последней строки:

![корень видеоменю, конец прокрутки](images/remote-camera/n1-menu-end.png) ![меню, прокрученное до последней строки](images/remote-camera/n2-menu-end.png)

*Слева — корень видеоменю «МЕНЮ РЕЖ. ВИДЕОСЪЕМКИ», прокручен до конца (серия n-кадров);
справа — тот же корень, прокрученный до последней строки, жёлтый курсор на «Понижение шума
ветра» (OFF). Камера, 2026-11-16. [CAM]*

Приложение VDLAB, запущенное с карты: ![VDLAB](images/remote-camera/n6-app.png)
После выхода из приложения меню камеры возвращается в исходное состояние:
![меню камеры после выхода](images/remote-camera/n9-after-exit.png)

*Меню камеры после выхода из VDLAB (кадр [`n9-after-exit.png`](images/remote-camera/n9-after-exit.png)): интерфейс вернулся в исходное
состояние. Камера, 2026-11-16. [CAM]*

Приложение BTSCAN (проба Bluetooth) в стенде Unicorn — экран приложения (сборка v7):

![экран BTSCAN в стенде Unicorn](images/stand/btscan-screen.png)

*Bluetooth включён из приложения, поиск завершён: в списке «8BITDO PRO 2» и безымянное
устройство (модель ARM926 стенда «находит» два устройства), внизу подсказки кнопок
▽=SELECT OK=PAIR MENU=EXIT. Стенд [`tools/apps/test_btscan.py`](tools/apps/test_btscan.py). [UNI]
На камере сборка v5 (2026-11-13) включала Bluetooth из приложения, поиск находил
8BitDo Pro 2; сопряжение не запускалось —
[docs/archive/apps-dev-log.ru.md](docs/archive/apps-dev-log.ru.md).*

Ядро NES (Dendy) из [`tools/nka/nes/`](tools/nka/nes/) на host-стенде PC ([`nes_host.c`](tools/nka/nes/nes_host.c), тест [`test_nes_host.py`](tools/nka/nes/test_nes_host.py))
с собственным тест-картриджем ([`testrom.py`](tools/nka/nes/testrom.py)); ввод — байт пада NES, который
[`tools/nka/bt/padmap.h`](tools/nka/bt/padmap.h) собирает из отчёта Bluetooth-геймпада (привязки хранит NES.CFG).
Игры в репозитории нет — только ядро и свой тест-картридж:

| Покой, 30 кадров | «Вправо», 37 кадров | «Вправо» 200, затем «влево» 9 | Кнопка A, 5 кадров |
|---|---|---|---|
| ![ядро NES на host-стенде, покой](images/nes/nes-host-still.png) | ![полоса прокручена на 37 пикселей вправо](images/nes/nes-host-scroll-right.png) | ![прокрутка 191: второй nametable занимает большую часть кадра](images/nes/nes-host-scroll-right-left.png) | ![спрайт 1 на 5 строк выше](images/nes/nes-host-pad-a.png) |

*Поле вертикальных полос (тайл 5) прокручивается падом; при прокрутке 191 большую часть кадра
занимает сплошной второй nametable; нажатие A поднимает спрайт 1 на 5 строк. Host-стенд ядра.*

Все кадры с подписями — галерея: [docs/gallery.ru.md](docs/gallery.ru.md) (камера 2026-11-16,
QEMU 2026-12-04, стенд BTSCAN и ядро NES на host-стенде 2026-12-06).

## Связанные репозитории серии

- **[z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md)** — Open Gate, LUTLAB, live-приложения;
  сборщики S135–S139;
- **[z50-linux](https://github.com/n510z/z50-linux/blob/main/README.ru.md)** — замена ОС на Linux; меню замены ОС
  (`menu_render_linux.go`) и NKA-приложения диагностики Linux ([`линукс/nka/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka);
  `card.c` живёт там — [../z50-linux/nka/README.ru.md](https://github.com/n510z/z50-linux/blob/main/nka/README.ru.md));
- **[z50-qemu-emulator](https://github.com/n510z/z50-qemu-emulator/blob/main/README.ru.md)** — эмулятор (QEMU), на котором
  ставились опыты [QEMU];
- **[z50-firmware-re](https://github.com/n510z/z50-firmware-re/blob/main/README.ru.md)** — разбор прошивки и USB-инструменты
  ([`z50_console.py`](tools/apps/usb/z50_console.py), FEE0–FEE7);
- **[z50-sapp](https://github.com/n510z/z50-sapp/blob/main/README.ru.md)** — загрузочные/диагностические модули второй части
  флеша;
- **[z50-ghidra](https://github.com/n510z/z50-firmware-re/blob/main/z50-ghidra/README.ru.md)** — Ghidra-проекты и методика поиска;
- **[z50-h264-codec](https://github.com/n510z/z50-h264-codec/blob/main/README.ru.md)** — пробы кодировщика (ENCTEST);
- **[z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.ru.md)** — счётчики производительности;
- **[nikon-research-landscape](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/README.ru.md)** — обзорная карта
- [z50-firmware-reconstruction](https://github.com/n510z/z50-firmware-reconstruction/blob/main/README.ru.md) — реконструкция модуля EG на читаемом C по проверенным контрактам, карта символов с классами доказательности, образ EG-RECON с самотестами
  всей серии исследований.

## Авторы

Исследования серии «меню из карты» 2026-11…2026-12: под-исследования M1 (статика меню),
M2 (дефект строки Apps), M3 (меню в QEMU), M4 (загрузчик-расширение), W1 (ранняя подпись
WO-A1) — см. разделы соответствующих документов. USB-консоль и транспорт FEE0–FEE7 —
репозиторий z50-firmware-re.

## Лицензия и права

Репозиторий публикуется под свободной лицензией **GNU GPL v3.0 или новее**
(`GPL-3.0-or-later`); текст лицензии — файл [LICENSE](LICENSE) в корне репозитория.
Лицензия покрывает собственные материалы: документацию, исходники движка меню и
приложений ([`apps/`](apps/), [`ext-loader/`](ext-loader/)), собственные инструменты, стенды и данные
стендов. Файлы без собственного SPDX-заголовка покрыты лицензией репозитория.

- Файлы с заголовком `SPDX-License-Identifier: GPL-3.0-or-later` сохраняют его (исходники [`apps/`](apps/) и [`ext-loader/`](ext-loader/), папки [`tools/apps/`](tools/apps/), [`tools/nka/`](tools/nka/), [`tools/research/`](tools/research/),
  файл [`tools/menu_pages.py`](tools/menu_pages.py)); заголовок совпадает с лицензией репозитория.
- Сторонние компоненты сохраняют свои лицензии: QEMU (GPL), Unicorn (GPLv2 / BSD-2 для
  привязок), Capstone (BSD-3) — используются при сборке и на стендах, в дерево репозитория
  не входят.
- Прошивка Nikon — собственность Nikon Corporation; сами образы прошивки (включая WO-A1) в
  репозиторий не входят и в Releases не опубликованы.
- Кадры и иллюстрации исследования (включая кадры, на которых виден интерьер комнаты)
  опубликованы под лицензией репозитория по решению сопровождающих проекта от 2026-12-06.

При повторном использовании материалов необходимо указывать этот репозиторий,
а также оригинальные репозитории и проекты, перечисленные в разделе «Авторы».

## Первоисточники

[Сводка серии от 4 декабря](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-MENU-IZ-KARTY-ITOGI-RU.md) · [Папки опытов](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/README.ru.md) · [Кадры реальной камеры](images/remote-camera/) · [Галерея с пояснениями](docs/gallery.ru.md)

| Опыт | Первоисточник | Данные и инструменты |
|---|---|---|
| [M1](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static) | [Структура меню](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/REPORT-RU.md) | [страницы](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/pages.json) · [инициализация](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/init_table.json) · [скрипт](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/menu_pages.py) |
| [M2](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch) | [Пустая строка Apps](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/REPORT-RU.md) | [стенд Unicorn](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/m2_stand.py) · [анализ](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/zat.py) |
| [M3](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus) | [Шесть прогонов QEMU](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/REPORT-RU.md) | [17 кадров эмулятора](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/frames) · [скрипт](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/menu_probe5.py) · журналы [1](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run1-console.log) [2](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run2-console.log) [3](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run3-console.log) [4](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run4-console.log) [5](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run5-console.log) [6](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run6-console.log) |
| [M4](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader) | [Загрузчик с SD](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/REPORT-RU.md) | [пример меню](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/MENU.TXT) · [20 тестов](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/COORD-rerun-stand.log) · [стенд](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/test_ext_loader.py) |
| [W1](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label) | [Ранняя подпись WO-A1](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/COORD-NOTES-RU.md) | [стенд](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/stand.log) · [WO](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/ram-probe.json) · [WO-A1](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/ram-probe-a1.json) |

M3 показывает экран эмулятора. WO-A1 проверяли на стенде и в QEMU. На камеру этот образ не устанавливали.
