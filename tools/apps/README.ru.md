# tools/apps/ — сборщики, Unicorn-стенды и исходники NKA-приложений

[English version](README.md)

Копии из рабочей среды: сборщики `build_*.py` (сборка `.NKA` через рабочий сборщик
`build_nka`), испытательные стенды `test_*.py` (скомпилированный ARM-код приложения в
Unicorn на подставном окружении или на настоящем коде прошивки) и исходники самих
NKA-приложений серии исследований 2026-11 (сборки S140–S156). Что из этого запускается
на камере и что при этом видно — [docs/running-apps.ru.md](../../docs/running-apps.ru.md);
формат NKA и правила приложений — [docs/apps-platform.ru.md](../../docs/apps-platform.ru.md);
кадры — [docs/gallery.ru.md](../../docs/gallery.ru.md). Полный mechanical-список файлов
с размерами, датами, импортами и флагами — [FILES.tsv](FILES.tsv).

## Состав: 53 файла (2026-11-13 … 2026-11-28)

Верхний уровень — 29 скриптов; исходники приложений — 11 подпапок, 24 файла.

| Группа | Файлов | Что делает | Примеры |
|---|---|---|---|
| `build_*.py` | 9 | сборка NKA-приложений (read-only вызов рабочего сборщика `build_nka`, в репозиторий не входит) | [`build_btscan.py`](build_btscan.py), [`build_nes146.py`](build_nes146.py), [`build_vdlab.py`](build_vdlab.py) |
| `test_*.py` | 19 | Unicorn-стенды приложений и прошивочных патчей (S148–S156); [`test_usb_console.py`](test_usb_console.py), [`test_remote_console.py`](test_remote_console.py) — mock-камерные тесты PC-консоли | [`test_btscan.py`](test_btscan.py), [`test_nes151.py`](test_nes151.py), [`test_vdlab.py`](test_vdlab.py) |
| [`check_hwboot.py`](check_hwboot.py) | 1 | сверка `A:\HWBOOT.BIN` (HWPROBE 3, этап 15) с образом EG и журналом `HWPROBE.TXT` | — |

| Подпапка | Файлов | Приложение / назначение |
|---|---|---|
| [`btscan/`](btscan/) | 1 | BTSCAN.NKA v7 — классическое Bluetooth-сканирование из NKA-приложения ([`btscan.c`](btscan/btscan.c)) |
| [`enctest/`](enctest/) | 1 | ENCTEST — «лестница» размеров кадров H.264-кодировщика ([`enctest.c`](enctest/enctest.c)); пробы кодировщика — репозиторий z50-h264-codec |
| [`enctest2/`](enctest2/) | 3 | ENCTEST 2, фаза A: per-frame время кодирования поверх USB, без изменения прошивки ([`encprobe.py`](enctest2/encprobe.py), [`z50_enctest2.py`](enctest2/z50_enctest2.py) + стенд) |
| [`lcdsnap/`](lcdsnap/) | 2 | LCDSNAP 2 — read-only снимок регистров старта LCD для драйвера дисплея Linux |
| [`paneltest/`](paneltest/) | 2 | PANELTEST 1 — старт LCD-панели на стоке, чтение калибровки и гаммы |
| [`paneltest2/`](paneltest2/) | 2 | PANELTEST 2 — пошаговое приведение системы на стоке к виду Linux при работающем LCD |
| [`paneltest3/`](paneltest3/) | 3 | PANELTEST 3 — старт дисплея по последовательности Linux внутри стока; [`paneltest3_seq.h`](paneltest3/paneltest3_seq.h) сгенерирован из журнала исследования Socionext LCD 2026-11-24 |
| [`regsnap/`](regsnap/) | 2 | REGSNAP 1 — постраничные снимки регистров стока с включённым LCD |
| [`regsnap2/`](regsnap2/) | 2 | REGSNAP 2 — системные страницы, не покрытые REGSNAP 1 (38 страниц → `A:\S<page>.BIN`) |
| [`usb/`](usb/) | 5 | PC-консоль: [`z50_console.py`](usb/z50_console.py) (управление по сервисному каналу 0x94FD/FE/FF, FEE0–FEE7), [`z50_remote.py`](usb/z50_remote.py) (экран и клавиши камеры на PC), [`z50_bootlog.py`](usb/z50_bootlog.py), [`z50_emu_inputs.py`](usb/z50_emu_inputs.py), [`z50_toneprobe.py`](usb/z50_toneprobe.py) |
| [`vtest/`](vtest/) | 1 | VTEST — живой тест bitrate/GOP в режиме видео ([`vtest.c`](vtest/vtest.c)) |

Каталоги `linuxapp/` (LINUXAPP — загрузка Linux из работающего стока: `linuxapp.c`, зонды
образа `disasm_probe.py`, `gic_scan.py`, `l1table_probe.py`, `park_stub.py`, сборка и стенд)
и `usbclk/` (USBCLK — read-only снимок/трасса тактовых регистров) здесь не дублируются:
байт-в-байт копии живут в соседнем репозитории
[z50-linux](https://github.com/n510z/z50-linux/blob/main/README.ru.md) —
[tools/research/socionext-lcd/a4-linuxapp/src/](https://github.com/n510z/z50-linux/tree/main/tools/research/socionext-lcd/a4-linuxapp/src)
и [tools/sapp-sessions/](https://github.com/n510z/z50-linux/tree/main/tools/sapp-sessions)
(`session-2026-11-22/test_usbclk.py`, `session-2026-11-22-r40/usbclk.c`).

## Как запускать

- Python 3; запуск в стиле репозитория: `python -I -B <script.py>`. Сторонние пакеты из
  колонки импортов FILES.tsv: `unicorn` (большинство стендов), `PIL` (`test_btscan.py`,
  `test_remote_console.py`, [`usb/z50_remote.py`](usb/z50_remote.py)), `tkinter` ([`usb/z50_remote.py`](usb/z50_remote.py)).
- Зависимости из рабочей среды (в этот репозиторий не входят): сборщик `build_nka`;
  стенды-фикстуры `test_apps_s140`, `test_apps_s145`; модели и сборщики патчей
  `arm926_hidh_model`, `build_rmt152`, `build_rmt153`, `build_usbwrite`, `build_s149`,
  `build_log155`, `build_log156`; служебные модули `video_profiles_lab`, `z50_ptp`,
  `z50_debug`.

Статус: исторические скрипты исследований, сохранены как запись о том, как был получен
каждый результат; не сопровождаются. **32 из 53 скриптов несут жёстко вбитые пути
рабочей станции (флаг `USERPATH` в FILES.tsv) — перед запуском исправьте пути в начале
скрипта. 19 скриптов упоминают образы или модули прошивки (флаг `FWREF`) — сами образы
в репозиторий не входят.**

## Первоисточники

- workspace: [`mv10/apps`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps) — оригиналы скриптов и исходников (в комментариях
  файлов упоминаются `nes146/`, [`usb/`](usb/), `fwpatch/`, `hwprobe/`, `vdlab/`, [`vtest/`](vtest/)),
  копии сняты 2026-12-06; диапазон дат файлов 2026-11-13 … 2026-11-28.
- workspace: [`isledovania/2026-11-24-socionext-lcd`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-11-24-socionext-lcd/README.ru.md) — журнал регистров
  дисплея, из которого сгенерирован [`paneltest3/paneltest3_seq.h`](paneltest3/paneltest3_seq.h).
