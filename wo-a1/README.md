# wo-a1/ — building and verifying the WO-A1 candidate

[Русская версия](README.ru.md)

WO-A1 is the minimal fix candidate for the Apps-row "white field": exactly one BL command
retargeted to an appended early-label routine (+144 B). The full write-up —
[docs/wo-a1-early-label.md](../docs/wo-a1-early-label.md); the release rules —
[release/README.md](../release/README.md). The `EG1630WO-A1.BIN` image itself is not stored
in the tree — it can be built locally and has not been released.

## Files

| File | What |
|---|---|
| [`build_apps_early_label.py`](build_apps_early_label.py) | builder: verifies the expected bytes, appends `labels3`, recomputes the CRC-16, refuses to overwrite |
| [`test_apps_early_label.py`](test_apps_early_label.py) | Unicorn stand: 9 checks executing the real image hook |
| [`EG1630WO-A1.json`](EG1630WO-A1.json) | build metadata: sha256, edits, QEMU run |
| [`stand.log`](stand.log) | the 9/9 stand log |
| [`ram-probe.json`](ram-probe.json) / [`ram-probe.log`](ram-probe.log) | WO RAM reads (control) |
| [`ram-probe-a1.json`](ram-probe-a1.json) / [`ram-probe-a1.log`](ram-probe-a1.log) | WO-A1 RAM reads (slot `0x3f` = "Apps: SNAKE.NKA") |

## Usage

```bash
# build (the base EG1630WO.BIN image is passed as an argument):
python -I -B -X utf8 build_apps_early_label.py <EG1630WO.BIN> <out dir>

# the stand:
python -I -B test_apps_early_label.py

# release packaging (SHA-256 check + SHA256SUMS.txt):
python -I -B ../release/make_release.py --asset <out dir>/EG1630WO-A1.BIN
```

## Dependencies

- The builder — workspace modules (not included in the repository): `video_profiles_lab` and
  `z30_extensions.patch`; their folders are given via the `Z50_WORKSPACE_TOOLS` and
  `Z50_WORKSPACE_UPSTREAM` environment variables.
- The stand — `unicorn`, `capstone`.
- The QEMU probe — the [`tools/ram_probe.py`](../tools/ram_probe.py) tools and the **z50-qemu-emulator** repository.

## Status

Stand 9/9, QEMU — clean boot, slot `0x3f` filled before the page opens. **Not camera-verified;
the image was never flashed; the decision on flashing is still open.**

## Provenance

- workspace: [`isledovania/2026-12-04-menu-ext/w1-apps-early-label`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/COORD-NOTES-RU.md) — all files
  of this folder (2026-12-04), including the built image.
