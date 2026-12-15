# tools/nka/ — исходники компонентов NKA-приложений: звук, Bluetooth HID-хост, NES

[English version](README.md)

Исходники (C) компонентов NKA-приложений и их host-тесты: вывод звука на динамик камеры
(`z50_audio.h`), Bluetooth HID-хост для сопроцессора ARM926 ([`bt/`](bt/)) и ядро NES (Dendy),
на котором собран S146 — запуск NES-картриджей с карты памяти. Запуск NES на камере
показан в [docs/running-apps.ru.md](../../docs/running-apps.ru.md); формат NKA —
[docs/apps-platform.ru.md](../../docs/apps-platform.ru.md). Полный mechanical-список
файлов — [FILES.tsv](FILES.tsv): 22 файла, 2026-11-12 … 2026-11-14; жёстко вбитых путей
рабочей станции нет (`USERPATH` — 0), упоминаний образов прошивки нет (`FWREF` — 0).

## О дубликатах

Ранее в `tools/apps/nes146/nes/` лежала ещё одна, третья копия ядра эмулятора
(`nes_core.c`, `nes_core.h`, `nes_main.c`); 2026-12-06 она удалена как дубликат. Остались
две рабочие копии: [`nes/`](nes/) — ядро, которое собирают host-тесты `test_nes_host.py` и
`test_nes_sound.py` из той же папки, и [`nes146/nes/`](nes146/nes/) — комплект сборки S146, чей
`nes_main.c` подключает [`bt/padmap.h`](bt/padmap.h) (после чистки ядро `nes_core.c`/`nes_core.h`
хранится только в [`nes/`](nes/)).

## Файлы

| Файл | Что это |
|---|---|
| [`z50_audio.h`](z50_audio.h) | вывод звука для NKA-приложений: 48 кГц, 16 бит, на динамик камеры |
| [`audtest.c`](audtest.c) | QEMU-самопроверка команд звукового тракта [`z50_audio.h`](z50_audio.h) (звуковое железо не трогается) |
| [`dirtest.c`](dirtest.c) | QEMU-самопроверка вызова листинга каталога `0x102e38ba(path, маска, callback)` |
| [`sustest.c`](sustest.c) | QEMU-самопроверка `nka/exclusive.h` и kernel clock: worker-задача считает, main приостанавливается |
| [`bt/btpad.h`](bt/btpad.h) | Bluetooth-геймпад для NKA: HID-хост HIDH926 в ARM926 + родной classic-BT-стек стока |
| [`bt/hidh926.c`](bt/hidh926.c) | HIDH926: Bluetooth HID-хост для ARM926 (блоб C2.60, исполняется на 0xc1000000) |
| [`bt/hidh926.h`](bt/hidh926.h) | общий блок: один layout для кода ARM926 (`hidh926.c`) и приложения EG (`btpad.h`) |
| [`bt/hidh926_blob.h`](bt/hidh926_blob.h) | СГЕНЕРИРОВАНО `tools/build_hidh926.py` из [`bt/hidh926.c`](bt/hidh926.c) — не править; образ ARM926 6188 Б на 0xc1235d00 |
| [`bt/padmap.h`](bt/padmap.h) | отчёт геймпада → кнопки NES, без HID-дескриптора (у камеры нет SDP-пути) |
| [`nes/nes_core.c`](nes/nes_core.c), [`nes/nes_core.h`](nes/nes_core.h) | ядро NES (Dendy): 6502, построчный PPU, пад 1, звук (два pulse, triangle, noise, DMC); один сканлайн = 341 точка PPU |
| [`nes/nes_main.c`](nes/nes_main.c) | NES.NKA: NES-картриджи на Z50; игр в составе программы нет |
| [`nes/nes_host.c`](nes/nes_host.c) | host-обвязка ядра для [`test_nes_host.py`](nes/test_nes_host.py): `nes_host ROM.nes FRAMES PADS.txt OUT.ppm [RATE OUT.raw]` |
| [`nes/ref6502.py`](nes/ref6502.py) | эталонный 6502 (NES-вариант, без decimal mode) для дифференциального теста ядра |
| [`nes/test_nes_host.py`](nes/test_nes_host.py) | host-тесты ядра [`nes/nes_core.c`](nes/nes_core.c) (сборка системным gcc) |
| [`nes/test_nes_sound.py`](nes/test_nes_sound.py) | host-тест звука ядра: свои картриджи, по одному каналу на картридж; WAV |
| [`nes/testrom.py`](nes/testrom.py) | свой тест-картридж (mapper 0, 16 КиБ PRG + 8 КиБ CHR); сторонних ROM нет |
| [`nes146/nes/nes_main.c`](nes146/nes/nes_main.c) | NES.NKA сборки S146; подключает [`bt/padmap.h`](bt/padmap.h) |
| [`nes146/nes/bt/btpad.h`](nes146/nes/bt/btpad.h) | Bluetooth-геймпад, копия S146 (с собранным HID-хостом) |
| [`nes146/nes/bt/hidh926.c`](nes146/nes/bt/hidh926.c), `hidh926.h` | копии S146 HID-хоста ARM926 |
| [`nes146/nes/bt/hidh926_blob.h`](nes146/nes/bt/hidh926_blob.h) | СГЕНЕРИРОВАНО; образ ARM926 6420 Б на 0xc1235d00, sha256 `56165d1e718b…` |

## Как запускать

- Host-тесты NES исполняются на обычном PC: `python -I nes/test_nes_host.py` (нужен
  системный gcc — тест сам собирает `nes_core.c`) и `python -I nes/test_nes_sound.py`
  (модуль `wave` — стандартная библиотека). `ref6502.py`, `testrom.py` — стандартная
  библиотека Python 3.
- `audtest.c`, `dirtest.c`, `sustest.c` исполнялись в QEMU как приложения (см.
  репозиторий z50-qemu-emulator).
- Сборка `.NKA` из этих исходников — рабочим сборщиком (`build_nka`), в репозитории —
  [`tools/apps/build_nes146.py`](../apps/build_nes146.py) и [`tools/apps/build_hidh148.py`](../apps/build_hidh148.py). Заголовки из рабочей
  среды (в этот репозиторий не входят): `z50_text.h`, `z50.h`, `nka/exclusive.h`.

Статус: исторические исходники в том виде, в каком они использовались при сборках
S146–S151; не сопровождаются. NES-картриджи на камере запускались (кадры и журнал — в
[docs/running-apps.ru.md](../../docs/running-apps.ru.md)); host-тесты воспроизводимы на PC.

## Первоисточники

- workspace: [`mv10/tools/nka`](./) — оригиналы компонентов (на этот путь
  ссылается сгенерированный [`bt/hidh926_blob.h`](bt/hidh926_blob.h)), и [`Z:\proshivka\mv10\apps\nes146\`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps/nes146) —
  комплект S146; копии сняты 2026-12-06; диапазон дат файлов 2026-11-12 … 2026-11-14.
