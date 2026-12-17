# z50-apps-menu — menu engine and running apps from the SD card (Nikon Z50)

[Русская версия](README.ru.md)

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

[Опыты по теме / Related tests (reports in Russian)](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/README.md) · [Все 12 серий / All 12 series](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/README.md)

<!-- /quick-start -->

> **[Support the project](https://donatr.ee/zondst/)** · Development took nearly two months. Your support helps me continue researching the Nikon Z50, test new features on the camera and release updates.

The result of reverse engineering (the research series of 2026-12-04, firmware C 2.60): how
the Nikon Z50 camera menu works at the data level, how rows are added to it (the
«Apps: SNAKE.NKA» row), why the Apps row was first drawn as a blank "white field", the
**WO-A1** fix candidate, the **extension loader** prototype (menu entries from files on the
card), and a gallery of **NKA** applications that run from the card.

## On the Nikon Z50 display

The video shows the SD Add-ons menu. See below for the separate status of the earlier WO-A1 prototype. Select a frame to watch that moment on YouTube.

| SD Add-ons → Apps | Calibration apps |
| --- | --- |
| [![SD Add-ons → Apps](images/demo-sd-addons.jpg)](https://youtu.be/uACvmyoeXV8?t=236) | [![Calibration apps](images/demo-apps.jpg)](https://youtu.be/uACvmyoeXV8?t=220) |

## Status and legend

| Class | Meaning |
|---|---|
| **[CAM]** | confirmed on the physical camera (logs, files, frames) |
| **[QEMU]** | executed by real firmware code in QEMU |
| **[UNI]** | executed in Unicorn / on a host stand with stub services |
| **[STATIC]** | derived from image bytes / disassembly / decompiled C — not executed |
| **[HYP]** | hypothesis, unverified |
| **[EMU]** | model only: Unicorn / QEMU / test stand |

Honest status: the menu rows and running apps from the card are camera-confirmed [CAM]; the
**WO-A1** candidate and the extension-loader prototype were **never verified on a camera**
(stand and QEMU only); the WO-A1 image was never flashed. On December 10 [S169](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/S169-STATUS-RU.md) demonstrated menus and tab navigation in QEMU. This separate run gives no camera evidence for WO-A1.

## Repository map

| Path | What |
|---|---|
| [docs/menu-data-model.md](docs/menu-data-model.md) | **Menu engine data model**: page registry (flash `0x11d44d48`, 930 nodes × 44 B), descriptors (6 words, RAM copies), rows (7 words), event tables (0x100 B per row), text slots (`0xc201d9c8 + slot*12`), page initializers |
| [docs/apps-row-white-field.md](docs/apps-row-white-field.md) | The Apps row "white field" defect: the page draws its rows **before** its init runs; the rule "labels must be in the slots before the page opens" |
| [docs/wo-a1-early-label.md](docs/wo-a1-early-label.md) | **WO-A1** — fix candidate: one BL retargeted (`0x11e16d7c → 0x11e1942c`), +144 B, early label for slot `0x3f`; stand 9/9, QEMU clean; **not camera-verified** |
| [docs/ext-loader.md](docs/ext-loader.md) | **Extension loader** (prototype): EXT1 metadata in NKA1 (`hdr_size=128`), `A:\EXT\MENU.TXT`, the `ext_scan/ext_spawn/ext_send/ext_stop` API, mailbox for residents; stand 20/20 |
| [docs/apps-platform.md](docs/apps-platform.md) | Application platform: NKA1 format (52 B), `app_api_t`, the `A:\SNAKE.NKA` loader (S138), application rules |
| [docs/running-apps.md](docs/running-apps.md) | Gallery of runnable apps: SNAKE, VDLAB, NES, BTSCAN, HWPROBE, the card diagnostic; LUTLAB/live — see z50-open-gate |
| [docs/qemu-menus.md](docs/qemu-menus.md) | Why menus do not open in QEMU (the «Err» error state); the MENU key path down to its last link |
| [docs/tools.md](docs/tools.md) | Tools: [`page.py`](tools/page.py), [`roots.py`](tools/roots.py), [`ram_probe.py`](tools/ram_probe.py), [`menu_pages.py`](tools/menu_pages.py), USB RAM reads `z50_console.py words C187BD58 6`, Unicorn stands |
| [docs/roadmap.md](docs/roadmap.md) | Camera verification order, open questions, decisions still open |
| [docs/gallery.md](docs/gallery.md) | **Frame gallery**: every image of the repository with captions (camera 2026-11-16, QEMU 2026-12-04) |
| [docs/archive/](docs/archive/README.md) | archive of the original research reports: verbatim Russian originals and full English translations (addresses, experiment logs, probes) |
| [wo-a1/](wo-a1/README.md) | Builder + Unicorn stand + JSON + WO-A1 run logs; the image is unpublished ([release/](release/README.md)) |
| [ext-loader/](ext-loader/README.md) | Prototype sources [`ext_loader.c`](ext-loader/ext_loader.c), [`ext_manifest.c`](ext-loader/ext_manifest.c), [`ext_mail.h`](ext-loader/ext_mail.h), tests (20/20), sample `.NKA` files |
| [apps/](apps/README.md) | Small app and loader sources: [`loader.c`](apps/loader.c), [`snake_main.c`](apps/snake_main.c), [`hello.c`](apps/hello.c), [`vdlab.c`](apps/vdlab.c), headers |
| [tools/](tools/README.md) | Menu analysis tools (clones of the research-series tools, 2026-12-04) |
| [tools/apps/](tools/apps/README.md) | Builders and Unicorn stands of the NKA applications of the 2026-11 series (S140–S156) and the application sources: BTSCAN, ENCTEST, LINUXAPP, PANELTEST, REGSNAP, the USB console, VTEST (62 files) |
| [tools/nka/](tools/nka/README.md) | NKA component sources: the [`z50_audio.h`](tools/nka/z50_audio.h) sound, the ARM926 Bluetooth HID host ([`bt/`](tools/nka/bt/)), the NES core with host tests ([`nes/`](tools/nka/nes/)), the S146 kit ([`nes146/nes/`](tools/nka/nes146/nes/)) |
| [tools/research/](tools/research/README.md) | Stands of the sub-investigations M4 and W1 of the 2026-12-04 series ([`m4-ext-loader/`](tools/research/m4-ext-loader/), [`w1-apps-early-label/`](tools/research/w1-apps-early-label/)) |
| [images/](images/README.md) | Real-camera frames ([`remote-camera/`](images/remote-camera/), 2026-11-16), QEMU frames ([`qemu/`](images/qemu/)), touch ([`apps-ui/`](images/apps-ui/)) — an illustrated index |
| [release/](release/README.md) | Preparing a local WO-A1 build, [`make_release.py`](release/make_release.py) |

## How it works — in brief

- **The menu is data, not code.** A page = a 6-word descriptor in RAM (copied from the image at
  boot), a row = 7 words, each page has its own function group (word [0] = init on open).
  "Menu from the card" does not require rewriting the engine — append rows and hook the page init.
- **The rule learned the hard way** (S12, camera 2026-10-30): a page draws its rows **before**
  its init runs. A label written only in the init shows as a blank "white field" until the cursor
  first moves. Labels of dynamic rows must be in the slots **before** the page opens (the S13
  early-fill pattern; in WO the ensure stub sits at `0x11e16d78`).
- **WO-A1** is the minimal fix candidate for the `Apps: SNAKE.NKA` row: retarget one BL to an
  appended routine that fills slots `0x3d/0x3e/0x3f` while they are empty.
  sha256 `aed06ed4dcc32881b6512f4e25bc991e88dc9e57aae994d5984cac0688849cc7`. **Never flashed;
  the flashing decision is still open.** Build notes — [release/](release/README.md).
- **The extension loader** (prototype, Unicorn 20/20): `A:\APPS\*.NKA` → menu rows; a resident
  app receives new arguments through a mailbox without a restart. The scan must **not** run in
  the init of the page that shows the rows (labels would be late — same rule).
- In the December 4 M3 test, the MENU key reached the application handler in the Err state without drawing the menu.

## Frames

The real camera's frame-size page with our OG rows and the white-field Apps row:

![frame size page](images/remote-camera/n4.png) ![white field](images/remote-camera/n5crop.png)

The video-menu root with our Apps row — scrolled to the end and to the last row:

![video menu root, end of scrolling](images/remote-camera/n1-menu-end.png) ![menu scrolled to the last row](images/remote-camera/n2-menu-end.png)

*Left — the video-menu root «МЕНЮ РЕЖ. ВИДЕОСЪЕМКИ» scrolled to the end (the n-series);
right — the same root scrolled to the last row, the yellow cursor on «Понижение шума ветра»
(wind-noise reduction, OFF). Camera, 2026-11-16. [CAM]*

The VDLAB app running from the card: ![VDLAB](images/remote-camera/n6-app.png)
After the app exits, the camera menu returns to its initial state:
![camera menu after exit](images/remote-camera/n9-after-exit.png)

*The camera menu after exiting VDLAB (frame [`n9-after-exit.png`](images/remote-camera/n9-after-exit.png)): the interface is back in
its initial state. Camera, 2026-11-16. [CAM]*

The BTSCAN app (the Bluetooth probe) in the Unicorn stand — the application screen (build v7):

![BTSCAN screen in the Unicorn stand](images/stand/btscan-screen.png)

*Bluetooth was switched on from the application, the inquiry finished: the list shows
«8BITDO PRO 2» and a nameless device (the stand's ARM926 model "finds" two devices), the
button hints at the bottom read ▽=SELECT OK=PAIR MENU=EXIT. The [`tools/apps/test_btscan.py`](tools/apps/test_btscan.py)
stand. [UNI] On the camera, build v5 (2026-11-13) switched Bluetooth on from the application
and the search found the 8BitDo Pro 2; pairing was not run —
[docs/archive/apps-dev-log.md](docs/archive/apps-dev-log.md).*

The NES (Dendy) core from [`tools/nka/nes/`](tools/nka/nes/) on a PC host stand ([`nes_host.c`](tools/nka/nes/nes_host.c), the
[`test_nes_host.py`](tools/nka/nes/test_nes_host.py) test) with our own test cartridge ([`testrom.py`](tools/nka/nes/testrom.py)); the input is the NES pad
byte that [`tools/nka/bt/padmap.h`](tools/nka/bt/padmap.h) builds from the Bluetooth gamepad report (the bindings are
stored in NES.CFG). The repository contains no game — only the core and our own test
cartridge:

| Idle, 30 frames | "Right", 37 frames | "Right" 200, then "Left" 9 | Button A, 5 frames |
|---|---|---|---|
| ![NES core on the host stand, idle](images/nes/nes-host-still.png) | ![the stripe field scrolled 37 pixels right](images/nes/nes-host-scroll-right.png) | ![scroll 191: the second nametable fills most of the frame](images/nes/nes-host-scroll-right-left.png) | ![sprite 1 five rows higher](images/nes/nes-host-pad-a.png) |

*The field of vertical stripes (tile 5) scrolls with the pad; at scroll 191 the solid second
nametable fills most of the picture; pressing A lifts sprite 1 by five rows. A host stand of
the core.*

All frames with captions — the gallery: [docs/gallery.md](docs/gallery.md) (camera
2026-11-16, QEMU 2026-12-04, the BTSCAN stand and the NES core host stand 2026-12-06).

## Sibling repositories

- **[z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.md)** — Open Gate, LUTLAB, live apps; the
  S135–S139 builders;
- **[z50-linux](https://github.com/n510z/z50-linux/blob/main/README.md)** — the Linux replacement OS; its menu renderer
  (`menu_render_linux.go`) and the NKA diagnostics apps for Linux boot ([`линукс/nka/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka);
  `card.c` lives there — [../z50-linux/nka/README.md](https://github.com/n510z/z50-linux/blob/main/nka/README.md));
- **[z50-qemu-emulator](https://github.com/n510z/z50-qemu-emulator/blob/main/README.md)** — the QEMU emulator used for the
  [QEMU] experiments;
- **[z50-firmware-re](https://github.com/n510z/z50-firmware-re/blob/main/README.md)** — firmware analysis and the USB tooling
  ([`z50_console.py`](tools/apps/usb/z50_console.py), FEE0–FEE7);
- **[z50-sapp](https://github.com/n510z/z50-sapp/blob/main/README.md)** — boot/diagnostic modules of the second flash part;
- **[z50-ghidra](https://github.com/n510z/z50-firmware-re/blob/main/z50-ghidra/README.md)** — Ghidra projects and the search methodology;
- **[z50-h264-codec](https://github.com/n510z/z50-h264-codec/blob/main/README.md)** — encoder probes (ENCTEST);
- **[z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.md)** — performance counters;
- **[nikon-research-landscape](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/README.md)** — the overview map of
- [z50-firmware-reconstruction](https://github.com/n510z/z50-firmware-reconstruction/blob/main/README.md) — a readable C reconstruction of the EG module by verified contracts, the symbol map with evidence classes, the EG-RECON image with self-tests
  the whole research series.

## Credits

The "menu from card" research series of 2026-11…2026-12: sub-investigations M1 (menu statics),
M2 (the Apps-row defect), M3 (menus in QEMU), M4 (the extension loader), W1 (the WO-A1 early
label) — see the corresponding documents. The USB console and the FEE0–FEE7 transport — the
z50-firmware-re repository.

## License and rights

This repository is published under a free license, **GNU GPL v3.0 or later**
(`GPL-3.0-or-later`); the license text is the [LICENSE](LICENSE) file in the
repository root. The license covers the own materials: the documentation, the
sources of the menu engine and the applications ([`apps/`](apps/), [`ext-loader/`](ext-loader/)), the own
tools, stands and stand data. Files without their own SPDX header are covered by
the repository license.

- Files carrying an `SPDX-License-Identifier: GPL-3.0-or-later` header keep it (the
  sources in [`apps/`](apps/) and [`ext-loader/`](ext-loader/), the folders [`tools/apps/`](tools/apps/), [`tools/nka/`](tools/nka/), [`tools/research/`](tools/research/), the file
  [`tools/menu_pages.py`](tools/menu_pages.py)); the header matches the repository license.
- Third-party components keep their own licenses: QEMU (GPL), Unicorn (GPLv2 / BSD-2 for the
  bindings), Capstone (BSD-3) — used at build and stand time, not part of the tree.
- The Nikon firmware is owned by Nikon Corporation; the firmware images themselves (including
  WO-A1) are excluded from the tree and have not been published in Releases.
- The pictures and frames of this research (including the frames showing a room interior)
  are published under the repository license by the maintainers' decision of 2026-12-06.

Anyone reusing the materials must name this repository and the original
repositories and projects listed in the Credits section.

## Provenance

[Series summary, December 4](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-MENU-IZ-KARTY-ITOGI-RU.md) · [Experiment index](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/README.md) · [Camera frames](images/remote-camera/) · [Annotated gallery](docs/gallery.md)

| Test | Original report (Russian) | Data and tools |
|---|---|---|
| [M1](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static) | [Menu structure](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/REPORT-RU.md) | [pages](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/pages.json) · [initialization](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/init_table.json) · [script](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/menu_pages.py) |
| [M2](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch) | [Blank Apps row](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/REPORT-RU.md) | [Unicorn test](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/m2_stand.py) · [analysis](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/zat.py) |
| [M3](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus) | [Six QEMU runs](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/REPORT-RU.md) | [17 emulator frames](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/frames) · [script](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/menu_probe5.py) · logs [1](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run1-console.log) [2](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run2-console.log) [3](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run3-console.log) [4](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run4-console.log) [5](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run5-console.log) [6](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m3-qemu-menus/probe-run6-console.log) |
| [M4](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader) | [SD extension loader](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/REPORT-RU.md) | [menu example](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/MENU.TXT) · [20 tests](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/COORD-rerun-stand.log) · [test](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/test_ext_loader.py) |
| [W1](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label) | [WO-A1 early label](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/COORD-NOTES-RU.md) | [test log](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/stand.log) · [WO](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/ram-probe.json) · [WO-A1](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/ram-probe-a1.json) |

M3 shows the emulator display. WO-A1 was tested in the harness and QEMU. It was never installed on the camera.
