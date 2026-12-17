# Gallery of NKA applications that run from the card

[Русская версия](running-apps.ru.md)

[Build seven apps from this repository](../README.md). The instructions below describe the early S138 loader. For XZ use the [MODS guide](https://github.com/n510z/z50-sd-mods/blob/main/GUIDE.md).

Applications are `.NKA` files on the SD card; the S138 loader
runs `A:\SNAKE.NKA` from the "Apps" row (see [apps-platform.md](apps-platform.md)). The loader
expects exactly the name `SNAKE.NKA`, so a built app is renamed to `SNAKE.NKA` before it goes
to the card. This page lists the small sources (the `apps/` folder); large projects are not
duplicated, links are given instead.

## Applications

| App | What it does | Source | On camera |
|---|---|---|---|
| **SNAKE** | Snake: draws into the GUI overlay on top of the camera UI, arrows/OK/MENU; the "camera-less" mode (UI suspend) | [`apps/snake_main.c`](../apps/snake_main.c) (entry), [`apps/snake_x.c`](../apps/snake_x.c); the core is host-tested separately | works (S138/S140) |
| **hello** | Minimal app: checks the "build → loader runs it" loop | [`apps/hello.c`](../apps/hello.c) | loop verified |
| **VDLAB 2** | Video lab: the mode table (bitrate/GOP), LADDER, the RUN screen with its own NKA loader (runs any `.NKA` from the card), RAM peek/dump/poke, the USB bridge to a PC console | [`apps/vdlab.c`](../apps/vdlab.c) (1097 lines) | works; the RUN screen on frames `n6/n7/n8` |
| **VTEST** | Live-video bitrate/GOP tester: edits the mode table `0x106459CC` in RAM, CARD SPEED (128 MiB write), log `A:\VTEST.TXT` | [`mv10/apps/vtest/vtest.c`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/apps/vtest/vtest.c) | built, stand-tested |
| **NES** | NES emulator (`.NES` files from the card) | [`mv10/apps/nes146/nes/`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps/nes146/nes) (a large core — not copied) | works (S140) |
| **BTSCAN** | Bluetooth probe: turns on classic Bluetooth with native requests, device inquiry (found an 8BitDo Pro 2), logs to the card | `git/src/apps/btscan/btscan.c` + [`build_btscan.py`](../tools/apps/build_btscan.py) | v5/v6 verified 2026-11-13 |
| **HWPROBE** | Hardware census (mode tables, registers) — "probes 2–4" of the project history | `git/src/apps/hwprobe/` | worked |
| **ENCTEST** | Encoder probes | `git/src/apps/enctest/` | worked (see z50-h264-codec) |
| **card** (linux) | SD-read and logging diagnostic as an NKA app: verifies the `A:\Z50LINUX\NKATEST\` file set (size+CRC32) and writes a report `A:\Z5LOG000.TXT` — "the card is readable before Linux boots" | [`линукс/nka/card.c` in z50-linux](https://github.com/n510z/z50-linux/blob/main/nka/README.md) (built by [`линукс/nka/build.py`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/nka/build.py) via `build_nka`) | stand |
| **SUSTEST** | The `tk_sus_tsk`/`tk_rsm_tsk` (UI suspend/resume) probe | `git/src/tools/nka/sustest.c` | worked (S139/S140) |

Working frames: `n6-app.png` (VDLAB, main menu), `n7-app-down2.png` (cursor down),
`n8-exit-row.png` (the EXIT row), `n9-after-exit.png` (the camera menu after the app exits),
`app-sheet.png` (contact sheet) — all in `images/remote-camera/`; the full series —
[gallery.md](gallery.md).

![VDLAB](../images/remote-camera/n6-app.png) ![cursor down](../images/remote-camera/n7-app-down2.png) ![EXIT](../images/remote-camera/n8-exit-row.png) ![after exit](../images/remote-camera/n9-after-exit.png)

BTSCAN in the Unicorn stand (build v7):

![the BTSCAN screen in the Unicorn stand](../images/stand/btscan-screen.png)

*Bluetooth was switched on from the application, the inquiry finished: the list shows
«8BITDO PRO 2» and a nameless device (the stand's ARM926 model "finds" two devices), the
button hints at the bottom read ▽=SELECT OK=PAIR MENU=EXIT. The `tools/apps/test_btscan.py`
stand. [UNI] On the camera, build v5 (2026-11-13) switched Bluetooth on from the application
and the search found the 8BitDo Pro 2; pairing was not run —
[archive/apps-dev-log.md](archive/apps-dev-log.md).*

NES on a PC host stand: the core `tools/nka/nes/nes_core.c` with our own test cartridge
`testrom.py` — the repository contains no game, only the core and our own test cartridge;
the input is the NES pad byte that `tools/nka/bt/padmap.h` builds from the Bluetooth
gamepad report (the bindings are stored in NES.CFG):

| Idle, 30 frames | "Right", 37 frames | "Right" 200, then "Left" 9 | Button A, 5 frames |
|---|---|---|---|
| ![the NES core on the host stand, idle](../images/nes/nes-host-still.png) | ![the stripe field scrolled 37 pixels right](../images/nes/nes-host-scroll-right.png) | ![scroll 191: the second nametable fills most of the frame](../images/nes/nes-host-scroll-right-left.png) | ![sprite 1 five rows higher](../images/nes/nes-host-pad-a.png) |

*The field of vertical stripes (tile 5) scrolls with the pad; at scroll 191 the solid second
nametable fills most of the picture; pressing A lifts sprite 1 by five rows. A host stand of
the core (`nes_host.c`, the `test_nes_host.py` test).*

## Not here (sibling repositories)

- **LUTLAB** (LUT selection from an app, v28 with a background mode) and **live** (live view
  from an app) → **z50-open-gate**; in the "menu from card" project they figure as future
  clients of the ext-loader mailbox (the "Video LUT" page in the menu).
- **SAPP** (`out/sapp/SAPP*.BIN` — boot/diagnostic modules of the second flash part, not NKA) →
  **z50-sapp**.
- The Linux side of menus (the replacement-OS menu renderer [`линукс/menu_render_linux.go`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/menu_render_linux.go):
  the accent cursor, redrawing only changed rows, LCD 720×480 chroma pairs) → **z50-linux**.
  All of its NKA diagnostics apps live there too ([`линукс/nka/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka)): `card.c` (see the table
  above), `touch_capture.c`, `lcdref.c`, `wifi_snapshot.c`, `h264_trace.c`, `power_trace.c`,
  `input_capture.c` — [линукс/nka in z50-linux](https://github.com/n510z/z50-linux/blob/main/nka/README.md).
- USB tooling (`z50_console.py`, `z50_remote.py`, `z50_nka_state.py`) → **z50-firmware-re**;
  its use in the menu context — [tools.md](tools.md).

## How to try (an S138+ loader on the camera)

1. Back up your card's `SNAKE.NKA`, then put the built app `<name>.NKA` in its place,
   renamed to `SNAKE.NKA`.
2. Movie mode → MENU → the "Frame size/frame rate" page → the **Apps: SNAKE.NKA** row → OK.
3. Selecting the row again while the app runs = a stop request (or the EXIT row inside the app).
4. Turn off the camera's auto power-off for the duration of the experiments (the BTSCAN v7
   observation).
5. App rules and limits — [apps-platform.md](apps-platform.md), § 7.
