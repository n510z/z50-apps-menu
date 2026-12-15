# Release: the WO-A1 image (the Apps-row fix candidate)

[Русская версия](README.ru.md)

There are no firmware images in the git tree — and there will not be. The single large
deliverable of this repository, the **WO-A1** image (`EG1630WO-A1.BIN`), ships as a GitHub
Release asset. It is built by [`wo-a1/build_apps_early_label.py`](../wo-a1/build_apps_early_label.py) from an exact `EG1630WO.BIN`
base; the tree keeps the builder, the stand, the metadata and the logs, but not the image
itself.

## The asset

| Asset | Size | SHA-256 |
|---|---|---|
| `EG1630WO-A1.BIN` | 31,429,822 B (≈30.0 MiB) | `aed06ed4dcc32881b6512f4e25bc991e88dc9e57aae994d5984cac0688849cc7` |

What it is relative to the base: exactly one BL retargeted (`0x11e16d7c → 0x11e1942c`),
144 bytes of an early-label routine appended to the image tail, the module CRC-16 recomputed.
Nothing else (the file is +144 B longer).

## What is proven and what is not

- Unicorn stand: **9 of 9** ([`wo-a1/test_apps_early_label.py`](../wo-a1/test_apps_early_label.py), log [`wo-a1/stand.log`](../wo-a1/stand.log)) [UNI].
- QEMU: clean boot; slot `0x3f` = "Apps: SNAKE.NKA" filled before the page opens
  ([`wo-a1/ram-probe-a1.json`](../wo-a1/ram-probe-a1.json)) [QEMU].
- **Not camera-verified: nothing.** The image was NEVER flashed to a camera; the decision on
  flashing is still open. The post-flash verification is described in
  [docs/wo-a1-early-label.md](../docs/wo-a1-early-label.md), § 6.

## How to rebuild the asset (reproduction)

1. Take the exact `EG1630WO.BIN` base from your own materials (the stock Nikon firmware is
   not distributed here); its SHA-256:
   `39cbfe04bd0a0e62532451f4b7f46474e18b74784a306b267575ce4f44d511ac`.
2. `python -I -B -X utf8 wo-a1/build_apps_early_label.py <EG1630WO.BIN> <out-dir>` — the
   builder verifies the expected bytes, recomputes the CRC-16 and refuses to overwrite.
   A workspace-only dependency (not included): the `video_profiles_lab` and
   `z30_extensions.patch` modules (see [`wo-a1/README.md`](../wo-a1/README.md)).
3. Run the stand: `python -I -B wo-a1/test_apps_early_label.py` (needs `unicorn`,
   `capstone`).
4. Assemble the asset folder: `python -I -B release/make_release.py --asset <EG1630WO-A1.BIN>`
   — checks the SHA-256 against the table above, copies the asset into `release/out/` and
   writes `SHA256SUMS.txt`.

## Warnings

- This is a research image produced by editing the stock Nikon Z50 firmware (C 2.60). It was
  **never flashed** and has not been verified on a camera.
- Flashing a camera with a wrong or damaged image can brick it. Verify the SHA-256 before any
  use (`sha256sum` or [`release/make_release.py`](make_release.py)).
- Rollback: flash the previous build (WO). Powering the camera off clears everything living
  in RAM.
- The "white field" diagnosis without flashing (USB reads only) —
  [docs/apps-row-white-field.md](../docs/apps-row-white-field.md), § 5.
- The stock Nikon firmware is owned by Nikon Corporation; the modified image is for research,
  use at your own risk.
