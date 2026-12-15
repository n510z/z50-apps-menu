# tools/apps/ — builders, Unicorn stands, and NKA application sources

[Русская версия](README.ru.md)


Copies from the workspace: the `build_*.py` builders (assembling `.NKA` through the
workspace builder `build_nka`), the `test_*.py` test stands (the compiled ARM code of an
application executed in Unicorn against a stub environment or against real firmware code),
and the sources of the NKA applications of the research series of 2026-11 (builds
S140–S156). What runs on the camera and what it shows —
[docs/running-apps.md](../../docs/running-apps.md); the NKA format and application rules —
[docs/apps-platform.md](../../docs/apps-platform.md); frames —
[docs/gallery.md](../../docs/gallery.md). The complete mechanical file list with sizes,
dates, imports, and flags — [FILES.tsv](FILES.tsv).

## Contents: 53 files (2026-11-13 … 2026-11-28)

The top level holds 29 scripts; the application sources are 11 subfolders, 24 files.

| Group | Files | What it does | Examples |
|---|---|---|---|
| `build_*.py` | 9 | building NKA applications (read-only call of the workspace builder `build_nka`, not part of the repository) | [`build_btscan.py`](build_btscan.py), [`build_nes146.py`](build_nes146.py), [`build_vdlab.py`](build_vdlab.py) |
| `test_*.py` | 19 | Unicorn stands of the applications and firmware patches (S148–S156); [`test_usb_console.py`](test_usb_console.py), [`test_remote_console.py`](test_remote_console.py) — mock-camera tests of the PC console | [`test_btscan.py`](test_btscan.py), [`test_nes151.py`](test_nes151.py), [`test_vdlab.py`](test_vdlab.py) |
| [`check_hwboot.py`](check_hwboot.py) | 1 | checks `A:\HWBOOT.BIN` (HWPROBE 3, stage 15) against the EG image and the `HWPROBE.TXT` log | — |

| Subfolder | Files | Application / purpose |
|---|---|---|
| [`btscan/`](btscan/) | 1 | BTSCAN.NKA v7 — classic Bluetooth discovery from an NKA application ([`btscan.c`](btscan/btscan.c)) |
| [`enctest/`](enctest/) | 1 | ENCTEST — the frame-size ladder of the H.264 encoder ([`enctest.c`](enctest/enctest.c)); encoder probes — the z50-h264-codec repository |
| [`enctest2/`](enctest2/) | 3 | ENCTEST 2, phase A: per-frame encode time over USB, no firmware change ([`encprobe.py`](enctest2/encprobe.py), [`z50_enctest2.py`](enctest2/z50_enctest2.py) + a stand) |
| [`lcdsnap/`](lcdsnap/) | 2 | LCDSNAP 2 — read-only snapshot of the LCD bring-up registers for the Linux display driver |
| [`paneltest/`](paneltest/) | 2 | PANELTEST 1 — panel bring-up on the stock firmware, reading calibration and gamma |
| [`paneltest2/`](paneltest2/) | 2 | PANELTEST 2 — step-by-step making the stock system look like Linux with the LCD working |
| [`paneltest3/`](paneltest3/) | 3 | PANELTEST 3 — the Linux display start-up sequence inside the stock firmware; [`paneltest3_seq.h`](paneltest3/paneltest3_seq.h) was generated from the log of the Socionext LCD research of 2026-11-24 |
| [`regsnap/`](regsnap/) | 2 | REGSNAP 1 — page-by-page snapshots of the stock registers with the LCD on |
| [`regsnap2/`](regsnap2/) | 2 | REGSNAP 2 — the system pages REGSNAP 1 did not cover (38 pages to `A:\S<page>.BIN`) |
| [`usb/`](usb/) | 5 | PC console: [`z50_console.py`](usb/z50_console.py) (full control over the service channel 0x94FD/FE/FF, FEE0–FEE7), [`z50_remote.py`](usb/z50_remote.py) (the camera screen and keys on the PC), [`z50_bootlog.py`](usb/z50_bootlog.py), [`z50_emu_inputs.py`](usb/z50_emu_inputs.py), [`z50_toneprobe.py`](usb/z50_toneprobe.py) |
| [`vtest/`](vtest/) | 1 | VTEST — live bitrate/GOP tester in movie mode ([`vtest.c`](vtest/vtest.c)) |

The `linuxapp/` (LINUXAPP — booting Linux from the running stock firmware: `linuxapp.c`, the
image probes `disasm_probe.py`, `gic_scan.py`, `l1table_probe.py`, `park_stub.py`, build and
stand) and `usbclk/` (USBCLK — read-only snapshot/trace of the clock registers) folders are
not duplicated here: byte-identical copies live in the sibling repository
[z50-linux](https://github.com/n510z/z50-linux/blob/main/README.md) —
[tools/research/socionext-lcd/a4-linuxapp/src/](https://github.com/n510z/z50-linux/tree/main/tools/research/socionext-lcd/a4-linuxapp/src)
and [tools/sapp-sessions/](https://github.com/n510z/z50-linux/tree/main/tools/sapp-sessions)
(`session-2026-11-22/test_usbclk.py`, `session-2026-11-22-r40/usbclk.c`).

## How to run

- Python 3; run in the repository style: `python -I -B <script.py>`. Third-party packages
  from the imports column of FILES.tsv: `unicorn` (most stands), `PIL` (`test_btscan.py`,
  `test_remote_console.py`, [`usb/z50_remote.py`](usb/z50_remote.py)), `tkinter` ([`usb/z50_remote.py`](usb/z50_remote.py)).
- Workspace-only dependencies (not part of this repository): the builder `build_nka`;
  the stand fixtures `test_apps_s140`, `test_apps_s145`; the models and patch builders
  `arm926_hidh_model`, `build_rmt152`, `build_rmt153`, `build_usbwrite`, `build_s149`,
  `build_log155`, `build_log156`; the service modules `video_profiles_lab`, `z50_ptp`,
  `z50_debug`.

Status: historical research scripts, kept as the record of how each result was obtained;
not maintained. **32 of the 53 scripts carry hard-coded workstation paths (the `USERPATH`
flag in FILES.tsv) — edit the paths at the top of a script before running it. 19 scripts
mention firmware images or modules (the `FWREF` flag) — the images themselves are not part
of the repository.**

## Provenance

- workspace: [`mv10/apps`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps) — the originals of the scripts and sources (the
  file comments mention `nes146/`, [`usb/`](usb/), `fwpatch/`, `hwprobe/`, `vdlab/`, [`vtest/`](vtest/)),
  copies taken 2026-12-06; the file date range is 2026-11-13 … 2026-11-28.
- workspace: [`isledovania/2026-11-24-socionext-lcd`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-11-24-socionext-lcd/README.md) — the display register
  log [`paneltest3/paneltest3_seq.h`](paneltest3/paneltest3_seq.h) was generated from.
