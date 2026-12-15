# Tools: menu analysis, RAM reads, stands

[Русская версия](tools.ru.md)

Copies of the research-series tools of 2026-12-04 — in this
repository's `tools/` (primary sources — see "Provenance" at the end of the page). The USB
tools (`z50_console.py` itself, the FEE0–FEE7 transport, WPD/MTP) — the **z50-firmware-re**
repository; this page covers their use in the menu context.

## 1. Static image analysis (PC, no execution)

| Tool | Run | What it does |
|---|---|---|
| [`tools/page.py`](../tools/page.py) | `python -I -B page.py <image> 0xd5 0xd6 [--brief]` | page dump by id: descriptor `0x11d87f74 + id*24`, rows (slot/flags/icon/id), OK/◀ records from the event tables |
| [`tools/roots.py`](../tools/roots.py) | `python -I -B roots.py <image>` | menu roots: pages opening ≥6 subpages via the generic `0x1041ce21` handler (page id in the event param) |
| [`tools/openers.py`](../tools/openers.py) | `python -I -B openers.py <image> [id...]` | who opens page X, with which handler |
| [`tools/menu_pages.py`](../tools/menu_pages.py) | `python -I -B -X utf8 menu_pages.py <image>` | full scan: 405 descriptors, 930 registry nodes, type/flag histograms (the series' result — `pages.json`) |

Example `page.py` output for the frame-size page (stock): rows with flags `0x1001` and icons
`0x8xx`; row 4 (frame size) has an OK record `0x270` with the `0x1041ce21` handler and the page
id in the param; our Apps row corresponds to slot `0x3f`, flags `0x1200`, id `0x2352` (in WO).

## 2. Reading menu RAM on a live camera (USB, no flashing)

Console: [`mv10/apps/usb/z50_console.py`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/apps/usb/z50_console.py) (documented in **z50-firmware-re**). FEE0/FEE1/FEE2 reads
work on the S70R-lineage firmware already on the camera; FEE3 writes / FEE4 calls require
S148-USBW.

```bash
# the frame-size page descriptor (6 words) — the same values QEMU reads at 0xc187bd58:
python -B apps/usb/z50_console.py words C187BD58 6

# the text-slot 0x3f record (length, pointer, style) — "white field" diagnostics:
python -B apps/usb/z50_console.py words C201DCBC 3

# the text itself, at the pointer from the slot record:
python -B apps/usb/z50_console.py read C201AA91 40

# the base pointers of the 7 page-node tables (PAGE_GETTER 0x1041468a):
python -B apps/usb/z50_console.py words C2011538 7
```

Every `send/write` returns (response_code, params); the handler status is `params[0]` (`0x2001`
— success). Screen snapshots: `z50_remote.py screenshot` (WL and newer).

## 3. Reading menu RAM in QEMU (`tools/ram_probe.py`)

```bash
python -I -B -X utf8 ram_probe.py --settle 40 --out ram-probe.json
# --allow-concurrent — for read-only control runs only (timings are not representative)
```

The recipe as M3's (see [qemu-menus.md](qemu-menus.md)): WO + a card copy, checkpoint
`0x10035708`, then `--settle` seconds of running, then memory reads only: descriptors
(`0xc187bd40..0xc187faa8`), slots `0x36..0x42, 0x353, 0x354, 0x3e0`, the objects
`MENU_OBJECT 0xc1833138` / `QUALITY_OBJECT 0xc1839ba8` (+ the context via +0x28), the 7 node
tables `0xc2011538`, flash controls (`0x11d471a0`, `0x11d8936c`). The series' results:
`wo-a1/ram-probe.json` (WO) and `wo-a1/ram-probe-a1.json` (WO-A1: slot `0x3f` =
"Apps: SNAKE.NKA").

## 4. Unicorn stands

| Stand | What it executes | Result |
|---|---|---|
| [`wo-a1/test_apps_early_label.py`](../wo-a1/test_apps_early_label.py) | the real early hook of the WO-A1 image + the native S13 continuation; SET_TEXT — a recorder | 9/9 ([`wo-a1/stand.log`](../wo-a1/stand.log)) |
| [`ext-loader/test_ext_loader.py`](../ext-loader/test_ext_loader.py) | [`ext_loader.c`](../ext-loader/ext_loader.c) code (cross-gcc) in a Unicorn Cortex-A15, every firmware service stubbed | 20/20, 147 checks ([`ext-loader/COORD-rerun-stand.log`](../ext-loader/COORD-rerun-stand.log)) |
| [M2 test harness](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/m2_stand.py) | the S138 page-init wrapper, cases A–D | see [apps-row-white-field.md](apps-row-white-field.md), § 3 |

The stand pattern: the code executes natively, firmware services are replaced by recording
stubs, fixtures check the malloc/free balance and side effects. Without the stock image (except
when the image hook itself is under test).

## 5. Image building (edits on top of WO)

- `wo-a1/build_apps_early_label.py` — the WO-A1 builder: verifies expected bytes before every
  edit, recomputes the module CRC-16, refuses to overwrite the result. It imports the
  workspace modules `video_profiles_lab` and `z30_extensions.patch` (a workspace-only
  dependency, not included in the repository; see "Provenance").
- The full S135–S139 build chain (`build_open_gate_s13x.py`) and the NKA builder
  (`build_nka.py`) are described in **z50-open-gate** / **z50-firmware-re**.
- The rules for any edit: a builder on top of the exact WO, expected-byte checks, CRC-16, a
  Unicorn stand, a QEMU boot run, and only then the camera.

## 6. Sibling repositories

| Repository | What lives there |
|---|---|
| **z50-firmware-re** | the USB transport, [`z50_console.py`](../tools/apps/usb/z50_console.py), [`z50_remote.py`](../tools/apps/usb/z50_remote.py), the FEE0–FEE7 analysis |
| **z50-qemu-emulator** | the emulator, `z50_input.py`, `boot_health.py`, `session_z50.py` (used by `ram_probe.py`) |
| **z50-linux** | `menu_render_linux.go` (the replacement-OS menu renderer), the NKA diagnostics [`линукс/nka/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka) |
| **z50-open-gate** | the S135–S139 builders, LUTLAB, live |
| **z50-cpu-perf** | performance counters (the same research series) |

## Provenance

- workspace: [`emulator/tools`](https://github.com/n510z/z50-qemu-emulator/tree/main/workspace-2026-12-16/tools) — the series' builders (`build_safe.py`,
  `build_open_gate_s13x.py`, `build_nka.py`) and the modules `video_profiles_lab`,
  `z30_extensions.patch`.
- workspace: [`coord`](../tools/) — the copies the `tools/` files of this repository
  were taken from.
- workspace: [`m2_stand.py`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/m2_stand.py) — the M2 harness in the shared archive.
