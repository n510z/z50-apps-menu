# tools/ — menu analysis and RAM reading tools

[Русская версия](README.ru.md)

Tools of the "menu from card" research series of 2026-12-04: static analysis of the firmware
image (menu pages, menu roots, handlers) and reading the menu structures from RAM in QEMU.
A detailed description with examples — [docs/tools.md](../docs/tools.md).

## Subfolders

| Folder | What |
|---|---|
| [apps/](apps/README.md) | builders and Unicorn stands of the NKA applications of the 2026-11 series (S140–S156) and the application sources: BTSCAN, ENCTEST, LINUXAPP, PANELTEST, REGSNAP, the USB console, VTEST |
| [nka/](nka/README.md) | NKA component sources: the [`z50_audio.h`](nka/z50_audio.h) sound, the ARM926 Bluetooth HID host ([`bt/`](nka/bt/)), the NES core with host tests ([`nes/`](nka/nes/)), the S146 kit ([`nes146/nes/`](nka/nes146/nes/)) |
| [research/](research/README.md) | stands of the sub-investigations M4 and W1 of the 2026-12-04 series ([`m4-ext-loader/`](research/m4-ext-loader/), [`w1-apps-early-label/`](research/w1-apps-early-label/)) |

## Files

| File | What it does |
|---|---|
| [`page.py`](page.py) | dumps a menu page by id from an image: descriptor `0x11d87f74 + id*24`, rows, OK/◀ records |
| [`roots.py`](roots.py) | menu roots: pages opening ≥6 subpages via the generic `0x1041ce21` handler |
| [`openers.py`](openers.py) | who opens a given page, with which handler |
| [`menu_pages.py`](menu_pages.py) | full image scan: 405 descriptors, 930 registry nodes, histograms (`pages.json`) |
| [`ram_probe.py`](ram_probe.py) | reads the menu RAM in QEMU (WO/WO-A1): descriptors, slots, objects, tables → JSON |

## Usage

```bash
# statics (the firmware image is passed as an argument):
python -I -B page.py <image> 0xd5 0xd6 --brief
python -I -B roots.py <image>
python -I -B openers.py <image> 0xd5
python -I -B -X utf8 menu_pages.py <image>

# a QEMU RAM probe:
python -I -B -X utf8 ram_probe.py --emulator-dir <emulator> --firmware <EG1630WO.BIN> \
    --sd-image <sd-lab.img> --settle 40 --out ram-probe.json
```

## Dependencies

- `page.py`, `roots.py`, `openers.py`, `menu_pages.py` — the Python 3 standard library only.
- `ram_probe.py` — depends on the emulator modules `z50_input`, `boot_health`, `session_z50`
  (the **z50-qemu-emulator** repository); a workspace-only dependency (not part of this
  repository): the module folder is passed via `--emulator-dir`. An installed QEMU is needed
  (on Windows `tasklist` is used to check for concurrent runs).

## Provenance

- workspace: [`coord`](./) — the folder the copies of `page.py`, `roots.py`,
  `openers.py`, `ram_probe.py` were taken from (2026-12-04).
- The sub-investigation M2 stand (`m2_stand.py`) was not copied into the repository —
  workspace: [`m2-apps-row-glitch`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/REPORT-RU.md).
