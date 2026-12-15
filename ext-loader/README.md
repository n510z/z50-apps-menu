# ext-loader/ — the extension loader prototype

[Русская версия](README.ru.md)

A "menu from card" prototype: the loader finds NKA applications on the card
(`A:\APPS\*.NKA`) and runs the selected one; a resident app receives new arguments through a
"mailbox" without a restart. The full write-up — [docs/ext-loader.md](../docs/ext-loader.md).

**Status: the stand is 20/20 (147 checks); nothing was camera-verified.**

## Files

| File | What |
|---|---|
| [`ext_loader.c`](ext_loader.c) | the loader: `ext_scan`/`ext_spawn`/`ext_send`/`ext_stop`/`ext_run`, a 16-word state block |
| [`ext_mail.h`](ext_mail.h) | the EXT1 and state-block contracts (`EXT_W_*`, `EXT_FLAG_*`) |
| [`ext_manifest.c`](ext_manifest.c) | the `A:\EXT\MENU.TXT` parser (builds for ARM and natively on a PC) |
| [`test_ext_manifest_host.c`](test_ext_manifest_host.c) | the parser host test, 30 checks |
| [`app_a.c`](app_a.c) | the stub logging app (`A:\AA_LOG.TXT`, the `!loop` mode) |
| [`app_b.c`](app_b.c) | the resident "LUT engine": mailbox, `!quit` |
| [`build_ext.py`](build_ext.py) | builds apps with the 128-byte header (EXT1) and the loader itself |
| [`test_ext_loader.py`](test_ext_loader.py) | the Unicorn stand: 20 tests / 147 checks |
| [`MENU.TXT`](MENU.TXT) | a sample row descriptor |
| [`COORD-rerun-stand.log`](COORD-rerun-stand.log) | the 20/20 stand re-run log |
| [`out/`](out/) | built samples: `HELLO.NKA`, `AA.NKA`, `BB.NKA`, `VDLAB.NKA` (≤ 200 KB) |

## Usage

```bash
# build (needs cross-gcc and the workspace modules):
python -I -B build_ext.py --out-dir out

# the stand:
python -I -B test_ext_loader.py
```

## Dependencies

- `build_ext.py` — `arm-none-eabi-gcc` and the `build_nka` module from the research workspace
  (not included in the repository): the `Z50_WORKSPACE_TOOLS` environment variable;
  `--with-vdlab` also needs `Z50_MV10_APPS`.
- `test_ext_loader.py` — `unicorn`, `capstone`, the same `Z50_WORKSPACE_TOOLS`.
- The manifest host test — any gcc; the `Z50_FW_INCLUDE` variable points at the firmware
  headers folder (a workspace-only dependency).

## Provenance

- workspace: [`isledovania/2026-12-04-menu-ext/m4-ext-loader`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/REPORT-RU.md) — all files of
  this folder (2026-12-04), the `REPORT-RU.md` report.
