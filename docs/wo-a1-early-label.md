# WO-A1 — the "white field" fix candidate (early label for the Apps row)

[Русская версия](wo-a1-early-label.ru.md)

Sub-investigation W1, research series of 2026-12-04.

| Parameter | Value |
|---|---|
| Base | exact WO `EG1630WO.BIN` (sha256 `39cbfe04bd0a0e62532451f4b7f46474e18b74784a306b267575ce4f44d511ac`) |
| Body edit | exactly one BL: 4 bytes at `0x11e16d7c` (`fff7caff` → `02f056fb`), target retargeted `0x11e16d14 → 0x11e1942c` |
| Appended | 144 bytes — the `labels3` routine at `0x11e1942c` (no data: the three strings already exist in the image) |
| Result | `EG1630WO-A1.BIN`, 31,429,822 B; unpublished ([release/README.md](../release/README.md)) |
| sha256 | `aed06ed4dcc32881b6512f4e25bc991e88dc9e57aae994d5984cac0688849cc7` |
| Module CRC | recomputed, residue 0 |
| Unicorn stand | **9 of 9** ([`test_apps_early_label.py`](../wo-a1/test_apps_early_label.py), log [`stand.log`](../wo-a1/stand.log)) |
| QEMU | clean boot, slot `0x3f` = "Apps: SNAKE.NKA" before the page opens ([`ram-probe-a1.json`](../wo-a1/ram-probe-a1.json)) |
| **Camera** | **NOT verified. The image was never flashed; the decision on flashing is still open.** |

## 1. The idea

The same as in S13 (which cured the S12 defect): the label must be in the slot **before** the
page opens (see [apps-row-white-field.md](apps-row-white-field.md)). WO already has an early
hook — the S136 ensure stub at `0x11e16d78`, which an existing BL at `0x11e16d7c` routes to the
label routine for `0x3d/0x3e`. WO-A1 retargets this BL to an appended routine that fills
**three** slots — `0x3d`, `0x3e` and `0x3f` ("Apps: SNAKE.NKA") — each only while the slot is
empty, and falls through to the native S13 continuation. The card is not read; boot time is
unchanged. The same mechanism S135 used on the camera for six slots `0x3a…0x3f`.

## 2. The labels3 routine (all of the appended code)

For each slot: if the buffer pointer (word +4 of the slot record) is non-zero and (without
force) the first buffer byte is zero — call `SET_TEXT 0x10413658(string, slot, 0)`. Style 0. No
writes to foreign slots. Pseudocode and the exact assembly — `wo-a1/build_apps_early_label.py`
(function `labels3`).

## 3. Unicorn stand — 9/9

`test_apps_early_label.py`: the real hook of the WO-A1 image and the real native S13
continuation are executed; `SET_TEXT` is replaced by a recording recorder. Checks (log
`stand.log`):

1. six empty slots → six labels in the order 0x3d, 0x3e, 0x3f, 0x3a, 0x3b, 0x3c;
2. the BL lands in the appended routine (≥ `0x11e19000`): `0x11e1942c`;
3. all labels present → nothing is written;
4. slot `0x3f` has no buffer → Apps skipped, the others written;
5. the Apps label already present → only the five empty ones written;
6. a foreign text in a slot is left alone (force = 0);
7. control (WO): `0x3f` is not written early;
8. the body differs in exactly the four bytes of the BL;
9. the image grows by exactly the 144 appended bytes.

## 4. QEMU

`ram_probe.py --settle 40` (WO-A1 vs WO, checkpoint `0x10035708`, RAM reads — see
[tools.md](tools.md), § QEMU):

- the boot reaches the checkpoint, the power state is the same (4);
- page descriptors, registry node `0xd5` and page-object pointers are byte-identical to WO;
- **slot `0x3f` = "Apps: SNAKE.NKA"** (len 15, buffer `0xc201aa91`); empty in WO;
- the boot stall recorded for diagnostic build r0 (`build_open_gate_s138.py:138`) did not
  reproduce.

Caveats: the run went concurrently with an unrelated VM (timings not representative); QEMU does
not open menus ([qemu-menus.md](qemu-menus.md)), so "the row is visible on the very first open"
can only be proven on the camera.

## 5. The full list of changes relative to WO

4 bytes of one BL command + 144 appended bytes at the tail. Nothing else. Rollback — flash WO.

## 6. Camera verification (the camera owner)

Power on → movie mode → open the frame-size page immediately, without moving the cursor → the
Apps row labeled **from the very first frame**. Plus the diagnosis before flashing, which needs
no flashing at all — [apps-row-white-field.md](apps-row-white-field.md), § 5.

## 7. Files

| File | What |
|---|---|
| [`wo-a1/build_apps_early_label.py`](../wo-a1/build_apps_early_label.py) | builder (requires the exact WO; verifies expected bytes before each edit; refuses to overwrite the result) |
| [`wo-a1/test_apps_early_label.py`](../wo-a1/test_apps_early_label.py) | Unicorn stand, 9 checks |
| [`wo-a1/EG1630WO-A1.json`](../wo-a1/EG1630WO-A1.json) | build metadata: sha256, edits, QEMU run |
| `wo-a1/EG1630WO-A1.BIN` | the image itself (31,429,822 B) — not stored in the tree; unpublished ([release/README.md](../release/README.md)), rebuilt by the builder from the exact WO |
| [`wo-a1/stand.log`](../wo-a1/stand.log) | 9/9 stand log |
| [wo-a1/ram-probe.json](../wo-a1/ram-probe.json) · [log](../wo-a1/ram-probe.log) | WO RAM reads (control) |
| [wo-a1/ram-probe-a1.json](../wo-a1/ram-probe-a1.json) · [log](../wo-a1/ram-probe-a1.log) | WO-A1 RAM reads (slot `0x3f` filled) |
| [`tools/page.py`](../tools/page.py), [`tools/roots.py`](../tools/roots.py), [`tools/ram_probe.py`](../tools/ram_probe.py), [`tools/openers.py`](../tools/openers.py) | research-series tools (same copies as in w1) |

## Provenance

- workspace: [`isledovania/2026-12-04-menu-ext/w1-apps-early-label`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label) — sources and test results. The image is unpublished.
- workspace: [`Z:\proshivka\isledovania\2026-12-04-menu-ext\w1-apps-early-label\COORD-NOTES-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/COORD-NOTES-RU.md)
  — the consolidated check notes.
