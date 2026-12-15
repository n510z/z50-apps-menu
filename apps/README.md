# apps/ — NKA application and loader sources

[Русская версия](README.ru.md)

Small sources of the NKA1-format applications and the loader flashed into the firmware
(builds S138 and newer). The platform, format and ABI —
[docs/apps-platform.md](../docs/apps-platform.md); the running gallery —
[docs/running-apps.md](../docs/running-apps.md).

## Files

| File | What |
|---|---|
| [`loader.c`](loader.c) | the `A:\SNAKE.NKA` loader (flashed into the image, S138; error codes −10…−15) |
| [`hello.c`](hello.c) | the minimal app: checks the "build → loader runs it" loop |
| [`snake_main.c`](snake_main.c) | Snake: entry, GUI overlay, the "camera-less" mode |
| [`snake_x.c`](snake_x.c) | Snake: game logic |
| [`vdlab.c`](vdlab.c) | VDLAB 2: the video lab (mode table, an NKA RUN loader, RAM tools) |
| [`exclusive.h`](exclusive.h) | the `ui_suspend`/`ui_resume` wrappers and other direct calls |
| [`z50.h`](z50.h) | C2.60 addresses: files, tasks, screen, touch |
| [`z50_text.h`](z50_text.h) | text slots and SET_TEXT/UNICODE_TEXT |

The Linux-boot diagnostic `card.c` is not part of this repository — it lives in
**z50-linux**: [линукс/nka](https://github.com/n510z/z50-linux/blob/main/nka/README.md).

## Usage

The apps are built by the NKA builder (`build_nka.py`, described in **z50-open-gate** /
**z50-firmware-re**); the result is renamed to `SNAKE.NKA` and placed on the card:

```bash
arm-none-eabi-gcc ... -nostdlib -mword-relocations   # see docs/apps-platform.md, § 2
```

## Dependencies

- `arm-none-eabi-gcc` (an app image is `.text`/`.data` + relocations only, no libc).
- The headers reference fixed C 2.60 firmware addresses; the code does not run outside a Z50
  image.

## Provenance

- workspace: [`mv10\apps\`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps) (the series' applications, 2026-10…2026-12) and
  `git\src\tools\nka\loader.c` — the primary source of `loader.c`. The app files carry
  `SPDX-License-Identifier: GPL-3.0-or-later` headers.
