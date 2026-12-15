# The Apps row "white field" defect and the early-label rule

[Русская версия](apps-row-white-field.ru.md)

Sub-investigation M2 report + build history. Evidence classes:
[CAM] camera, [UNI] Unicorn, [STATIC] static, [QEMU] QEMU, [HYP] hypothesis.

## 1. Symptom

- Movie mode, the "Frame size/frame rate" page, row 16 `Apps: SNAKE.NKA` (the last one): on the
  **first** page open there is no title — a blank white field, not even highlighted [CAM].
- USB-console frames of 2026-11-16 (WL, Russian UI): `n4.png` — right after opening our row is
  off-screen; `n5full.png`/`n5crop.png` — end of the page: the yellow cursor bar + the orange
  "active value" marker in the icon cell, no text; `n6-app.png` (2 minutes later) — the VDLAB app
  is already running, so row selection works [CAM].
- The Open Gate rows `3216x2160 30p/25p OG` (slots `0x3d/0x3e`, flags `0x1201`, icons
  `0x818/0x817`) and the S13 quality rows (slots `0x3a/0x3b/0x3c`) render fine [CAM].

![frame size page](../images/remote-camera/n4.png)
![white field](../images/remote-camera/n5crop.png)
![VDLAB running](../images/remote-camera/n6-app.png)

## 2. Cause: the page draws its rows BEFORE its init runs

This was caught and fixed before — the S12/S13 edit history is recorded in the series' builder
log (`build_safe.py`, lines 58–66 and 202–206; the file is not part of this repository, see
"Provenance"):

| Fact | Class |
|---|---|
| **S12** (camera, 2026-10-30): "labels blank on the first page open after boot (rows drawn before page init fills the slots)" — the page draws its rows **before** its initialization; a label written only in the init is invisible until the row is redrawn (cursor move, reopen) | [CAM] |
| **S13** (camera, 2026-10-30): labels started being written early — from the record reader (runs during live view) and from the quality callback, "while the slot is empty" (ensure). The defect went away | [CAM] |
| In WO, 40 s after boot, slots `0x3a…0x3e` are filled, `0x3f` is empty — only the page-init stub writes it, as its first operation | [QEMU], [UNI] (the sub-investigation M2 stand) |
| **S138**: no early write for the Apps row — in diagnostic build r0 reading the word `0xc201dcc0` in the reader hook stalled the QEMU boot (run log not kept) | [STATIC, builder comment] |
| The S135 builder contained an early fill of six slots including `0x3f`; whether that build was camera-verified with the early fill is not recorded | [STATIC] |
| Flags `0x1200` without an icon are not the cause: quality rows with the same flags render fine | [CAM] |
| If the slot's buffer pointer is zero at write time, SET_TEXT silently skips, and nobody repeats the write later | [UNI] |

Mechanics: the frame-size page opens, the engine draws the rows from whatever slots exist at that
moment; slot `0x3f` is empty → a white bar with the cursor. The init writes the label, but nobody
redraws the row until the cursor moves. Our "High…", "3216x2160…" rows are labeled early, so only
Apps is affected.

**Rule for the "menu from card" project**: labels of dynamic rows must be in the slots **before**
the page opens (early fill + ensure); the page init is only good for the row count, cursor and
marker.

Not proven: the row-drawing function was not found (no direct slot-table reads at draw time in
the decompilation). "Draws before init" is an explanation consistent with the S12 record and with
the defect disappearing in S13, but the mechanism itself was not seen in code [HYP]. The "last row
on the page" candidate is not excluded by a direct experiment (S136 with 15 rows was clean, but
S138 added both the 16th row and the init-only label — two changes at once); it is less likely:
S12 caught the same defect on another page without a "last row".

## 3. Unicorn stand (sub-investigation M2): what happens on page open

WO image, our S138 init wrapper executed natively; SET_TEXT/UI_GET/SELECT_CURSOR — recording
stubs [UNI]:

- **A** (slot pointers valid, buffers empty — first open): log =
  `text('Apps: SNAKE.NKA', 0x3f)`, `text('3216x2160 30p OG', 0x3d)`,
  `text('3216x2160 25p OG', 0x3e)`, 5×ROW_STATE/ROW_ENABLE, `cursor(0x1847)`,
  `current(0x1847, 1)`. The label **is written on open**; the marker lands on the native 25p row.
- **B** (slot `0x3f` pointer = 0): SET_TEXT silently skipped, no errors; the label never appears
  and nobody writes it later — there are no other writers of slot `0x3f` in the image [UNI+STATIC].
- **C** (everything filled — reopen): labels rewritten, cursor/marker the same.
- **D** (Open Gate 25p mode): `cursor(0x2351)`, `current(0x2351,1)` — the marker legally moves
  to the OG row.

The "active value" marker on the Apps row (n5) is NOT set by the init (stand A/D) — likely
source: common code after row selection [HYP].

## 4. The WO-A1 fix candidate

See [wo-a1-early-label.md](wo-a1-early-label.md): one BL (`0x11e16d7c → 0x11e1942c`) retargeted
inside the existing early hook, +144 B, fills `0x3d/0x3e/0x3f` while the slots are empty. Stand
9/9; QEMU — clean boot, slot `0x3f` filled before the page opens. **Not camera-verified; the
image was never flashed, the decision on flashing is still open.**

A less preferred alternative from M2 (not applied): make the Apps row a structural copy of the
camera-proven OG row — flags `0x1200 → 0x1201` and icon `0xffff → 0x818`. Removes the only
"0x1200 without icon" combination on the page, but does not cure the "draws before init"
mechanism itself.

## 5. Verifying the diagnosis on the current firmware without flashing (USB, 10 minutes)

Tools — see [tools.md](tools.md); the USB chain itself is documented in the **z50-firmware-re**
repository.

1. Movie mode, **without opening** the frame-size page:
   `python -B apps\usb\z50_console.py words C201DCBC 3` — the slot `0x3f` record (length,
   pointer, style). Expectation: length 0 (as in QEMU).
2. Open the frame-size page and bring the cursor to the Apps row so it has no text. **Without
   moving** the cursor, repeat the command, then `read <pointer> 40` — the text itself (the
   pointer is the second word of the record; in QEMU it is `C201AA91`, on camera it may differ).
   - length 15, text "Apps: SNAKE.NKA" → the label is written but the row is not redrawn:
     the "draws before init" diagnosis is confirmed;
   - length 0 or pointer 0 → the label was never written: the diagnosis is wrong, look in the
     init (zero buffer).
3. A few cursor moves, a frame — for comparison.
4. Also: with the PHOTO menu open, `words C2011538 7` and the first 44 bytes at each non-zero
   pointer — this yields the photo-menu root page id.

## 6. Not proven / open

- The row-drawing function (slot read → glyphs) and its flag/cursor/marker branches — not found;
  the "text appears after cursor moves" mechanism remains hypothesis H6a.
- Who calls the early hook `0x11e13178` (and whether it is called at all in the current WO
  chain) — not found: WO has no bl/blx/literal targeting it. The `0x11e13178` decompilation is
  not stock — it is the tail of our builds (stock ends at `0x11e1303a`).
- Who allocates the slot buffers and writes the table pointers, and when — not found.
- A full census of stock-occupied slots — not done (see the census in
  [menu-data-model.md](menu-data-model.md), § 6).
- "Redraw a row" after the page is open is impossible with the known API: no row/page-object
  rebuild function was found. The reliable trick today — rewrite the slot text on every page
  open and keep the text constant between opens [STATIC+HYP].

## Provenance

- workspace: [`emulator/tools/build_safe.py`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/tools/build_safe.py) — the series' builder edit log
  (lines 58–66 and 202–206: the S12/S13 records of the defect and its fix).
- workspace: [`isledovania/2026-12-04-menu-ext/m2-apps-row-glitch`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/REPORT-RU.md) — the
  sub-investigation M2 report.
- workspace: [`mv10/apps/out/remote-camera`](../images/remote-camera/) — the camera frames of 2026-11-16
  (`n4`, `n5`, `n6` and the whole n-frame series).
