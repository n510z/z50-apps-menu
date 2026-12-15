# M2: the defect of the "Apps: SNAKE.NKA" row (a white box on first opening)

[Русская версия](m2-apps-row-glitch-report.ru.md)

> Archival document. Original: [`Z:\proshivka\isledovania\2026-12-04-menu-ext\m2-apps-row-glitch\REPORT-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m2-apps-row-glitch/REPORT-RU.md), 2026-12-04.

Date: 2026-12-04. Assistant M2. The firmware on the camera — the chain up to WO (`<workspace>\mv10\apps\out\usbw\EG1630WO.BIN`).
Classes: [STATIC] static analysis of the image bytes, [UNI] Unicorn test stand, [CAM] camera/owner, [HYP] hypothesis.

## 0. The symptom (facts [CAM])

- Video mode, the "Frame size/frame rate" page, row 16 `Apps: SNAKE.NKA` (position 15, the last one):
  at the first opening of the page there is no name, the row looks like a white box, it is not even highlighted [CAM, the owner's words].
- USB console frames (WL, 2026-11-16, `<workspace>\mv10\apps\out\remote-camera\`): `n4.png` — right after
  opening, the cursor and the "active value" marker are on the stock rows, our row is off-screen; `n5full/n5crop.png`
  — the end of the page after scrolling: our row = the yellow cursor bar + an orange block in the icon cell,
  full height, WITHOUT TEXT; `n6-app.png` (2 min later) — the VDLAB application is already running, i.e. the row selection
  works [CAM].
- The Open Gate rows `3216x2160 30p/25p OG` (slots 0x3d/0x3e, flags 0x1201, icons 0x818/0x817) and the rows
  of the S13 quality page (slots 0x3a/0x3b/0x3c, flags 0x1200, icon 0xffff) display normally [CAM:
  reports S135P/S136/S137, the owner's words].

## 1. Text slots: the 0xc201d9c8 table

**A slot entry = 12 bytes** [STATIC, decompilation and disassembly of `0x10413658`]:

| offset | meaning |
|---|---|
| +0 | the text length in bytes (a word) — written by SET_TEXT after copying |
| +4 | the pointer to the text buffer — it must be non-zero BEFORE the SET_TEXT call; who sets it — not found |
| +8 | the style number (the third SET_TEXT argument, 0 in all our calls) |

**SET_TEXT `0x10413658`(text*, slot, style)** [STATIC]:
1. `r5 = 0xc201d9c8 + слот*12`; call `0x10172f6c([r5+4], 0x33)` (a service over the buffer; its meaning is not understood);
2. `0x10249408([r5+4], текст, 0x32)` — copying with a limit of **50 bytes**;
3. `0x102066f2([r5+4])` → the length → written into word +0; the style → into word +8;
4. into the style array `0xc201d9c8 + 0xe10 + стиль*16` 8+ bytes are copied from the ROM style table `0xc1823580`.
   There is NO deferred/"dirty" marking: the text is copied into the buffer immediately. No "dirty" markers for redrawing
   are visible inside SET_TEXT (no global except the table itself is written) [STATIC].
- `UNICODE_TEXT 0x104136b4` — the same for UTF-16, a limit of 24 characters; the only direct call from `0x103a5e92` [STATIC].

**The table size**: the style array starts at `+0xe10` → exactly **300 slots** (0..0x12b) before it [STATIC].
The text buffers themselves are separate RAM (our tests always mapped arbitrary RAM onto them); where the firmware
allocates them — **not found** [STATIC]. Not a single word of stock code writes `таблица+слот*12+4`: in the whole stock only
3 literals point into the table range — the base `0xc201d9c8` at SET_TEXT (`пул 0x10413a20`) and at the reader `FUN_104117f6`
(`пул 0x104118ac`), plus two word combinations in data (`0x11c51ee8`, `0x10952558`) [STATIC]. So the slot pointers
are not set by an addressed write from module code (data initialization from a ROM block — a candidate, not verified) [HYP].
At camera power-on the table is filled by…: **not found**; for the known "early hook" see below.

**S13 reader hook `0x11e13178`** [STATIC, disassembly of WO]: it starts with a check of the slot 0x3a pointer
(`0xc201dc84`), then 0x3b (`0xc201dc90`), then 0x3c (`0xc201dc9c`, which also has a check of the first byte ≠ 'L'),
and if all three pointers are non-zero — three SET_TEXT calls with the fixed strings `0x11e136b8/0x136f8/0x13738`
(slots 0x3a, 0x3b, 0x3c, style 0). The body ends with `pop {r0-r4,pc}` at `0x11e131ec`. Since S135 the head
of the function is replaced by a jump to our stub "our slots (only empty ones) → the S13 body with `+10`".
**Who calls `0x11e13178` — NOT FOUND**: in WO there is not a single bl/blx/b.w to it, not a single literal
`0x11e13178/79` (checked with aligned and unaligned scans), not a single pair `movw 0x3178/movt 0x11e1`
(a scan of the whole image by encodings). Either the call comes from outside this module, or the hook in the current chain
is dead [STATIC]. At the same time, the S138 experiment with an early write of slot 0x3f in this hook stopped the QEMU boot
(`reports/s138/loader-probe-r0-early-label.json`, build `output/diag-s138-loader-r0-early-label`) — i.e. in the
QEMU run the code at this address executed at power-on (a synthetic call by the debugger or a live path) [UNI].

**Quality and language**: the quality page at opening calls the S13 init `0x11e13438` (slot `0x1067d8c8`),
which itself makes three unconditional SET_TEXT calls (0x3a/0x3b/0x3c, Latin script, style 0), then `UI_GET 0xb04…` [STATIC].
A separate "re-reading of the slots on a language change" was not found; the Latin captions do not depend on the language [STATIC].

**Slot 0x3f is not used in the stock**: there are no literals `0xc201dcc0` (ptr), `0xc201dcb8` (len), `0xc201dcc4` (style)
in the stock or WO; the only writer is our stub `label_stub` [STATIC].

**Slot cleanup at page opening/closing or tab switching**: code that clears/frees the slots
was not found [STATIC].

## 2. Row rendering: what is known and what is not

- The page descriptor (6 words), rows 28 bytes = `[слот, w1, w2, w3=1, флаги, значок, id]`,
  an event table of 16×16 bytes (the handler at +4, the last word of an entry 0x1/0x3a4/0x3a5/0x6 — looks like a redraw
  mask [HYP]). For the slow rows (24p x5) w1=0xca (the slot of the second caption), w2=0x3e0 [STATIC, WO dump].
- Universal event handlers [STATIC]: `0x247/0x261 → 0x1041ce06`: `CURRENT_PAGE` (0x1041e094) → `0x1041cc60`;
  `0x248/0x262 → 0x1041ce12` → `0x1041cc4a`; `0x242 → 0x1041ce22` = `bx lr` (empty); `0x243 → 0x1041ce24`:
  `UI_GET(0x2200)==1 ? 0x1046b830 : 0x10384004 + 0x1041620c(?, 0x40000)`; `0x244 → 0x1041ce4a`:
  `0x102d2172() ? 0x10384004 + 0x1041620c(?, 0x10000) : …(?, 0x108000)`; `0x24a/0x24f/0x270` — the row setter.
- **The function that reads the row slot and draws the text/glyphs — NOT FOUND.** Direct reads of the slot table
  in the stock code, apart from the writers (SET_TEXT/UNICODE_TEXT) and one reader `FUN_104117f6` (measurement: it iterates
  over the first three slots, counts the non-empty ones and the total length; it works with the blocks `0xc2019908…`; there are no direct calls —
  it is called via a pointer), do not exist [STATIC]. So the row text at rendering time is read not by a table
  literal but through pointers/copies in the page objects (the page globals `0xc2011538[7]`, objects with a 0x2c stride,
  `PAGE_GETTER 0x1041468a`) — but the builder of the row objects itself and the branches "selected/not selected/icon/0x200/
  white text on white" were **not found** during the research series [STATIC, "not found"].
- What 0x1200 means for rendering: in the stock, on the size page (type `hi=7` in word 5 of the descriptor) ALL
  stock rows have flags 0x1001 and a valid icon; on the quality page (type `hi=2`) our rows 0x1200
  without an icon render normally [CAM]. The combination "0x1200, icon 0xffff" on a type 7 page does not
  occur in the stock; we have exactly one — on the Apps row [STATIC, WO dump]. A glyph/row cache, updated only
  on cursor movement, — not found (the rendering mechanism has not been uncovered).

## 3. The Unicorn test stand (protocol)

The script `m2_stand.py` (in the M2 folder). The WO image; the page initialization `0x11e17d84` (our S138 wrapper
`label(1)` → a copy of the S136 init → the stock tail) executes natively; SET_TEXT/UI_GET/MODE_QUERY/SELECT_CURSOR/
SELECT_CURRENT/ROW_STATE/ROW_ENABLE — write-recording stubs; SIZE_KEY and TABLE_FIND execute natively; the triple
of the current mode {2,5,0} (2160 25p, as in the n4/n5 frames [CAM]). Results [UNI]:

- **A (the slot pointers are valid, the buffers are empty — the first opening)**: log = `text('Apps: SNAKE.NKA', 0x3f, 0)`,
  `text('3216x2160 30p OG', 0x3d, 0)`, `text('3216x2160 25p OG', 0x3e, 0)`, 5×ROW_STATE/ROW_ENABLE,
  UI_GET 0xb03/0xb01/0xb02, `cursor(0x1847)`, `current(0x1847, 1)`. That is, the 0x3f caption **is written at
  page opening**, and SELECT_CURRENT receives the **stock** 25p row, not ours [UNI].
- **B (the slot 0x3f pointer = 0)**: SET_TEXT for 0x3f is silently skipped (the stub checks the pointer),
  the other calls are the same; there is no error. If the pointer is zero at the moment of opening — the caption will not appear and
  **nobody will write it later** (there are no other writers of slot 0x3f in the image) [UNI+STATIC].
- **C (everything is already filled — a repeated opening)**: the captions are rewritten anew, the cursor/marker are the same [UNI].
- **D (REQ='OGT1', the 25p triple)**: `cursor(0x2351)`, `current(0x2351,1)` — with Open Gate enabled the marker
  legitimately moves to the OG 25p row [UNI].

Native row rendering could not be raised on the stand and was not attempted in full: the rendering path is not
uncovered statically (see item 2), the S136/S138 tests also explicitly state "the menu is not drawn" [STATIC]. The reason is not
time/environment but the absence of a found entry point for row rendering.

## 4. Hypotheses

| # | Hypothesis | Verdict | By what |
|---|---|---|---|
| H1 | Slot 0x3f is overwritten by another page/tab | **refuted** | there is not a single reference to slot 0x3f in the stock; no clearing code was found [STATIC] |
| H2 | SET_TEXT sets deferred text; on the first frame the text is not yet built | partially: there is no deferral in SET_TEXT (it copies immediately) [STATIC]; but "the first frame draws emptiness, then redraws" is not refuted — rendering is not uncovered | [STATIC]+[CAM] |
| H3 | The 0x1200 flags enable a "dynamic" branch that is filled only when the row is updated | **refuted as the root cause**: the quality rows with the same 0x1200 and icon 0xffff render normally [CAM]; on WO this is the only 0x1200 row on a type 7 page — a contribution is possible only in combination with the page type [HYP] |
| H4 | The row is drawn as selected, with white text on a light background | not confirmed: the rendering function was not found; on n4/n5 the yellow/orange markings are drawn, and there is no text at all — it looks more like empty text than color [CAM+HYP] |
| H5 | The caption is not set because the slot pointer is still 0 at initialization | **the mechanism is confirmed on the stand** (B: silent skipping, then nobody will write it) [UNI], but as the sole cause it **contradicts [CAM]**: the text appears on the camera later, and there is nobody to write it except our init stub [STATIC] |
| H6a | The first build of a page row happens BEFORE the page is filled (the row text is snapshotted at the page build/first rendering; the captions of the "early" slots 0x3a-0x3e live from power-on — if the reader hook actually executes) | **the best of the living ones**: consistent with [CAM] (it appears after several moves), with the information that the rows 0x3a-0x3e (early) are not affected, and with the QEMU stop of the early hook [UNI]; not directly proven — rendering was not found [HYP] |
| H6b | The row count limit of a type 7 page (the 16th row, the last position) breaks the build of the first rendering | not checked; S136 with 15 rows was clean on the camera [CAM], S138 added the 16th → the symptom appeared [CAM→HYP] |
| — | The "active value" marker on our row (n5) | the init does NOT put it there (stand A/D [UNI]); the probable source — common code after the row selection (the engine marks the selected row as current; the selection worked — n6 [CAM]) | [HYP] |

Overall status of the cause: narrowed down to "the text of row 15/16 does not make it into the first rendering, although SET_TEXT at
page opening executes"; the exact mechanism (a row build cache, the 16-row limit, the 0x1200 branch on
a type 7 page) is **not proven** — the row rendering function was not found.

## 5. The fix (a proposal to the builder, NOT applied)

**The main one (minimal risk, one line in the builder `build_open_gate_s138.py`)** — make the Apps row
a structural copy of the camera-verified OG row (S136/S137 kept on the camera 15 rows, two of them
`0x1201 + icon`; the owner confirms that the OG rows are not affected):

```python
# was: struct.pack('<7I', slot, 0xffff, 0xffff, 1, 0x1200, 0xffff, row)
put('rows', rows + struct.pack('<7I', slot, 0xffff, 0xffff, 1, 0x1201, 0x818, row))
```
i.e. **flags 0x1200 → 0x1201 and icon 0xffff → 0x818** (the icon of the stock 2160 30p row, as in S137).
We remove the only combination on a type 7 page of "no icon + 0x200". Risk: only the flags word
and the icon change; the handler, slot, and id are not touched; the text does not depend on the icon.

**Additional ones (depending on the result of the camera check)**:
- if the white box remains — move the row from position 15 (the last one) to position 4-5 (a check of H6b), or
  limit the page to 15 rows, moving Apps to the quality page;
- if the diagnostics (item 6) show ptr==0 at the moment of the white box — we return to H5 and add filling
  of the caption into the "early" hook next to 0x3d/0x3e (first repeating the QEMU probe r0-early-label in order to understand
  the reason for its stop).

**For future dynamic rows**: the slots — 300 in total (0..0x12b) [STATIC]; occupied by us 0x3a-0x3f, by stock
pages — not inventoried (not found; before occupying a slot ≥0x40 a scan of the word0 of all rows of all
page descriptors is needed). "Redraw the row" after the page opening with the found API is impossible: the functions
for rebuilding the row/page object were not found; the reliable technique today — rewrite the text in the slot
at every page opening (our init stub already does this) and keep the text constant between
openings [STATIC+HYP].

## 6. How to check the cause on the camera (USB console, WL/WO)

`<workspace>\mv10\apps\usb\z50_remote.py screenshot` (available since WL+):

1. **Frame 1**: video mode → power the camera on → immediately open the size page → the first frame where the Apps row
   is visible (scroll down so that the cursor stays at the top of the page, if possible). Expectation under H6a:
   the row without text.
2. **Frame 2**: 3-5 cursor moves up/down → a frame. Under H6a/H2 the text appears; under H5 — it does not.
3. **Frame 3**: close the page, open it again → a frame. The text right away = "the first row build" (H6a/H2);
   no text again = the slot is really empty (H5) or the rewrite does not happen.
4. **Reading RAM with the console at the moment of the white box** (the decisive probe, if z50_remote has mem-read, as in
   E-01): `длина слота 0x3f` = the word `0xc201dcb8`, `указатель` = `0xc201dcc0`, then a dump of 20 bytes at
   the pointer. `len=0/ptr=0` → H5; `len=15` and the bytes `Apps: SNAKE.NKA` → the cause is in rendering (the H6a/H6b/H3 branch
   of type 7), not in writing.

## 7. What is not proven / not done

- The rendering function of a menu row (the slot read → glyphs) and its branches by flags/cursor/marker — not found;
  the mechanism "the text appears after cursor moves" remains the hypothesis H6a.
- Who calls the early hook `0x11e13178` (and whether it is called in the current chain) — not found.
- Who and when allocates the slot buffers and writes the pointers into the table — not found.
- A full inventory of the occupied text slots of the stock — not done.
- The "active value" marker on our row in n5 — the exact source was not found (the init does not put it there [UNI]).
- QEMU was not assigned — there are no dynamic runs; the Unicorn test stand is not proof of hardware operation.

## Files

- `<workspace>\isledovania\2026-12-04-menu-ext\m2-apps-row-glitch\REPORT-RU.md` — this report
- `<tmp>\z50-r3\work\m2-apps-row-glitch\m2_stand.py` — the Unicorn test stand (cases A-D)
- `<tmp>\z50-r3\work\m2-apps-row-glitch\zat.py` — disassembler/literal scan
- `<tmp>\z50-r3\work\m2-apps-row-glitch\blscan.py` — a scan for BL/BLX/b.w over the image

## Provenance

- `<workspace>` — the research workspace [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.md) (not included in the repository); `<tmp>` — the temporary directory of the workstation `C:\tmp`.
