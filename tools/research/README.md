# tools/research/ — stands of the sub-investigations of the 2026-12-04 series

[Русская версия](README.ru.md)


Copies of the stands of two sub-investigations of the "menu from card" series of
2026-12-04: **M4** (the extension loader — menu entries from files on the card,
[`m4-ext-loader/`](m4-ext-loader/)) and **W1** (the early label of the "Apps: SNAKE.NKA" row in WO-A1,
[`w1-apps-early-label/`](w1-apps-early-label/)). The results are described in
[docs/ext-loader.md](../../docs/ext-loader.md) (stand 20/20) and
[docs/wo-a1-early-label.md](../../docs/wo-a1-early-label.md) (stand 9/9); the series
tools — [tools/README.md](../README.md). The complete mechanical list —
[FILES.tsv](FILES.tsv): 4 files, 2026-12-04.

## Files

| File | What it does |
|---|---|
| [`m4-ext-loader/build_ext.py`](m4-ext-loader/build_ext.py) | builds the ext-loader prototype and NKA1 applications with extended metadata (`hdr_size` 128) |
| [`m4-ext-loader/test_ext_loader.py`](m4-ext-loader/test_ext_loader.py) | Unicorn stand of the prototype: `ext_scan` / `ext_spawn` / `ext_send` / mailbox |
| [`w1-apps-early-label/build_apps_early_label.py`](w1-apps-early-label/build_apps_early_label.py) | WO-A1: the exact WO + the early label of the Apps row (text slot `0x3f`) |
| [`w1-apps-early-label/ram_probe.py`](w1-apps-early-label/ram_probe.py) | reads the menu engine RAM of WO in QEMU: descriptors, slots, objects, tables |

Note: [`w1-apps-early-label/ram_probe.py`](w1-apps-early-label/ram_probe.py) is a variant of the QEMU RAM probe; its extended
clone sits at the top level of [`tools/`](../) (see [tools/README.md](../README.md)).

## How to run, and status

- Dependencies from the imports column of FILES.tsv: `unicorn`, `capstone` (the M4
  stand); `build_nka`, `z50_native`, `video_profiles_lab`, `z30_extensions`,
  `boot_health`, `session_z50`, `z50_input` — workspace modules, not part of this
  repository; `ram_probe.py` needs an installed QEMU.
- **All 4 scripts carry hard-coded workstation paths (the `USERPATH` flag in FILES.tsv)
  — edit the paths at the top of a script before running it. 2 scripts mention firmware
  images (`FWREF` — WO and WO-A1; the images themselves are not part of the
  repository).**
- Status: historical stands, kept as the record of how the M4 and W1 results were
  obtained; not maintained. WO-A1 was never verified on a camera (see
  [docs/wo-a1-early-label.md](../../docs/wo-a1-early-label.md)).

## Provenance

- workspace: [`isledovania/2026-12-04-menu-ext`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/README.md) — the [`m4-ext-loader/`](m4-ext-loader/),
  [`w1-apps-early-label/`](w1-apps-early-label/) subfolders; copies taken 2026-12-06; file dates 2026-12-04.
