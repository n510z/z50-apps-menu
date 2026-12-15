# Z50 menu engine data model (C 2.60, stock and WO)

[Русская версия](menu-data-model.ru.md)

Established by static analysis of the firmware image, QEMU RAM
reads and camera runs (the research series of 2026-12-04). Image base `0x10020000`, file offset = address − base.
Evidence classes: [CAM] camera, [QEMU] QEMU, [UNI] Unicorn, [STATIC] static, [HYP] hypothesis; composite forms — [STATIC/CAM], [STATIC/HYP], [QEMU+HYP].

Main conclusion: **the menu is data, not code.** A page = a 6-word descriptor, a row = 7 words,
each page has its own init function. All of it lives in RAM and is filled from the image at boot.
"Menu from the card" therefore does not require rewriting the engine — append rows and hook the
page initialization.

## 1. Page registry

- Location: flash `0x11d44d48` … `0x11d4ed20`, **930 nodes × 44 B (0x2c)**, sorted by id
  (page id 0x2…0x3ff) [STATIC, verified on all 930 records].
- Node (11 words):

```
+0x00  (id << 16) | 2
+0x04  0xc183770c            shared pointer ("handle"/vtable stub)
+0x08  0
+0x0c  0
+0x10  pointer to the page's FUNCTION GROUP (flash 0x1067c838..0x1068120c)
+0x14..+0x24  0 ×5
+0x28  pointer to the RAM descriptor  — the LAST word of the node
```

- **Correction to the M1 report**: the first word of a node is NOT an "object template"; it is
  the last word of the *previous* node (the previous page's descriptor pointer). A node's own
  descriptor pointer is its last word. Early analyses read the nodes shifted by one word [STATIC].
- Function group = 5 word-pointers (thumb|1): `[0]` init on page open, `[1]` close/no-op,
  `[2]` shared stub `0x1041d0fc`, `[3]` row-state check, `[4]` no-op/extra hook. Composition read
  from the image [STATIC]; behavior of words 1/2/4 is [HYP].

## 2. Page descriptor

Two copies: the ROM template array `0x11d87f74 + id*24` (1024 slots, id 0..0x3ff) and live
descriptors in RAM, where the image is copied at boot. The RAM pointer is the last word of the
registry node. Verified in QEMU [QEMU] (WO, 40 s after boot): the frame-size page descriptor is RAM
`0xc187bd58` = `[1000, 112897e0, 11180608, 11e17ea0, 11e18060, 00070010]` — the same 16 rows as
in the image; quality — `0xc187bd70`. On a real camera this is readable over USB without
flashing: `z50_console.py words C187BD58 6` [CAM].

```
descriptor = 6 words (24 B):
  [0] page type
  [1] geometry — array of groups (n, ptr, ptr, ptr) with packed 16-bit coordinates (x|y)
  [2] layout — variable 0x40..0xa0 B structure: coordinates, screen template id (0x619/0x61a…)
  [3] rows table — array of 7-word rows (stride 28 B)
  [4] events table — array of pointers (one per row)
  [5] high 16 bits — subtype/screen set; low 16 bits — ROW COUNT
```

Types (word 0), histogram over 405 found descriptors [STATIC]: `0x1000` ×116 — list (the frame-size
page); `0x1008` ×99 — value list (quality: 2 rows); `0x1002` ×57 / `0x1003` ×2 — menu items with
a value column (roots); `0x1030` ×31 — grids; the rest (`0x1010` 14, `0x1018` 12, `0x1020` 24,
`0x1028` 30, `0x100a` 6, `0x1038` 4, `0x1040` 8, `0x1012`/`0x1013` 1 each) are undecoded. For
types `0x1002/0x1003/0x1030/0x1040` word 4 is often NOT an event-table array [HYP].

### Known pages

| id | ROM descriptor | RAM | type | rows | what | class |
|---|---|---|---|---|---|---|
| `0xd1` | `0x11d8930c` | `0xc187faa8` | 0x1003 | 28 | movie-menu root | [STATIC/CAM] |
| `0xd5` | `0x11d8936c` | `0xc187bd58` | 0x1000 | 13→16 (WO) | "Frame size/frame rate" | [CAM] |
| `0xd6` | `0x11d89384` | `0xc187bd70` | 0x1008 | 2→3 (WO) | "Video quality" | [CAM] |
| `0x2bb` | `0x11d8c0fc` | `0xc187b0f8` | 0x1003 | 34 | custom settings | [HYP, by composition] |
| `0x255` | `0x11d8b76c` | `0xc187e338` | 0x100a | 14 | playback menu | [HYP] |
| `0x13d` | `0x11d89d2c` | `0xc187a738` | 0x1000 | 20 | 20 identical stub rows — "My menu" candidate (**not** the photo-menu root) | [STATIC/HYP] |
| `0x125` | `0x11d89aec` | `0xc187c4c0` | 0x1002 | 24 | 24 stub rows, filled from RAM | [STATIC/HYP] |
| `0x307` | `0x11d8c81c` | — | 0x1002 | 12 | "My menu"/Setup candidate | [HYP] |

Four more long lists — 41, 42, 9 and 12 rows (`0x1a5`, `0x22c`, `0x18f`, `0x307`) — look like
setup/photo/retouch menus but are not pinned down: the "slot → text" dictionary could not be
decoded (pool strings lie without separators). **The photo-menu root page id is unknown** — an
open question (diagnostics: [roadmap](roadmap.md), item 1).

### RAM-assembled pages (native samples)

- `0x125` — 24 twin rows `[slot 0, w1/w2 0xffff, w3 0, flags 0x1, icon 0x50, id 0x1fee]`: all
  rows identical, slot empty, one id for all — dispatch goes by cursor index, content is
  substituted by the initializer (init group `0x10355f04`) [STATIC].
- `0x13d` — 20 identical stubs (id `0x205e…0x2071`, shared handler `0x1038633d`) [STATIC].
- Conclusion: the engine supports a page whose texts and actions are determined at runtime;
  Picture Control C-1..C-9 with file-supplied names is built in RAM the same way [HYP].

## 3. Row

```
row = 7 words / 28 B:
  [0] text slot        index into the text-slot table (0xffff = none)
  [1] value slot       right column («DSC», «AUTO1», «HIGH»); 0xffff = none
  [2] second slot      undecoded (for slow 24p rows: 0xca, 0x3e0)
  [3] almost always 1  (in grids 4, 0x13, 0)
  [4] flags            base 0x1000; +1 icon; exactly 0x400 = row HIDDEN; ours use +0x200
  [5] icon             resource number (0x818/0x817 on the size rows); 0xffff = none
  [6] row id           u16 at +0x18 of the row; cursor and marker look it up by it
```

Flags — histogram over 2189 rows of 405 descriptors [STATIC]: `0x1000` 778, `0x1001` 540 (bit 0 =
has icon: 185 `0x1001` rows with an icon vs 118 `0x1000` rows with icon `0xffff`), `0x1005` 77,
`0x1045` 135, `0x1040` 78 / `0x1041` 60, `0x400` 93 (bit 10), `0x1200/0x1205` 8/8,
`0x2000xxxx` (bit 29) ~311, `0x10000000` 20. The working pair for our rows is `0x1200`/`0x1201`
(camera, S136/S137) [CAM]; the combination "0x200|icon" does not occur in stock.

Row hiding: `0x1041a956` (visible position) skips rows with flags exactly `0x400` — this is how
the stock conditionally hidden item works (row 2 of the movie-menu root `0xd1`) [STATIC/CAM].

Example — the movie-menu root `0xd1` (order matches camera frames [CAM]):

| # | slot | value | opens | on screen |
|---|---|---|---|---|
| 0 | 314 | — | `0xd2` | Reset movie shooting menu |
| 1 | 739 | `0x4a1` | — | File naming (DSC) |
| 2 | 760 | — | `0xd4` | hidden in this state |
| 3 | 992 | — | `0xd5` | Frame size/frame rate |
| 4 | 850 | — | `0xd6` | Video quality |
| 5 | 1240 | `0xbf` | `0xd7` | Movie file type |
| 6 | 354 | — | `0xd8` | ISO sensitivity settings |
| 7 | 764 | `0x4a5` | `0xdc` | White balance |
| 8 | 820 | `0xd6` | `0xf4` | Picture Control |
| 9… | | | `0xfe`, `0x105`, `0x106`… | Shooting, focus, AF areas, VR, microphone… |

## 4. Events and handlers

Each row has a table of **0x100 B = 16 records × 16 B**: `[event code, handler|1, aux function,
param]`. Decoded codes [CAM: S135–S138 patched and camera-tested them]:

| code | record | meaning |
|---|---|---|
| `0x270` | 12 | OK / confirm |
| `0x24a` | 6 | ◀ |
| `0x24f` | 7 | ▶ |
| `0x3a4..0x3ad` | — | cursor events, handled higher (`FUN_1041a43c`, offset code−0x3a4) |

The rest (`0x242…0x249`, `0x261…0x264`, `0x2c1`, `0x1f7`, `0x307`) are undecoded. Quality page:
both rows — [12] → setter (`0x10429cc1`/`0x10429ccb`), [6]/[7] → the same setter.

**Most useful**: an item that opens a subpage uses the generic handler **`0x1041ce21`**, and the
page id sits in the event param. "Add an item that opens a page" = a row + the record
`[0x270, 0x1041ce21, 0, page_id]` (example: row 4 of the movie-menu root, param `0xd6` → frame
size). Menu roots are found exactly by this handler (`tools/roots.py`).

Key-press path [STATIC]: `MENU_EVENT 0x1038449a(code)` → `FUN_10384326` (mapping, default
0x3a4) → `0x1041a43c` (cursor codes) → `0x1041cada` → `0x1041c710` (current page `0x1041e094`,
objects via `PAGE_GETTER 0x1041468a(context 0..6, index)` — 7 tables of 44-byte nodes in RAM,
base pointers `0xc2011538`) → the row's event-table handler. How the row index is passed to the
handler is unknown; not a blocker for the project (a stub per row, see
[ext-loader](ext-loader.md), "Integration"). Direct proof of "code → record index": on the
quality page OK = `0x270` = index 12 [CAM].

## 5. Page object and initialization

- Page object: `+0x28` → context: `+0x0c` — rows-table pointer, `+0x14` (u16) — row count;
  `+0x16`/`+0x18` — scroll and cursor [QEMU: dumps of `MENU_OBJECT 0xc1833138`,
  `QUALITY_OBJECT 0xc1839ba8`].
- `FUN_1041a9ec` (id → row index) and `FUN_1041aa18` (SELECT_CURSOR) **fall back to row 0 on an
  unknown id** — "marker in the wrong place" risk. `FUN_1041cb70` — SELECT_CURRENT (the
  "active value" marker).
- A page's init = word `[0]` of its function group. Slots: frame size `0x1067d8b4` (native init
  `0x10428768`), quality `0x1067d8c8` (`0x104288c4`). S136/S138 replaced exactly this slot — the
  camera called our copy [CAM]. Full table of 930 groups — `init_table.json` (original location:
  `m1-menu-static/init_table.json`; scanner — `tools/menu_pages.py`).
- The init receives the object and does not read the descriptor (quality:
  `SettingDataService(0xb04)` → `SELECT_CURSOR`/`SELECT_CURRENT`) [STATIC].

## 6. Text slots

- RAM table: `0xc201d9c8 + slot*12`, record = `[length, buffer pointer, style]`; style attributes
  in parallel at `0xc201ebd8 + slot*16` (copied from ROM `0xc1823580 + style*16`). Right before
  the style array (`+0xe10`) there are exactly **300 slots** (0..0x12b) [STATIC].
- Buffers come in 51-byte blocks; addresses follow allocation order, not a formula (in QEMU our
  slots `0x36…0x41` landed consecutively at `0xc201a8c6 + (slot − 0x36)*0x33`) — **take the
  buffer address from the slot record**, do not compute it [QEMU].
- Writing: `SET_TEXT 0x10413658(text, slot, style)` — ASCII, copies up to 50 bytes immediately
  (no "dirty" flags); `UNICODE_TEXT 0x104136b4` — UTF-16, up to 24 characters (enough for
  Cyrillic). The slot `0x3f` record is at `0xc201dcbc`. If the buffer pointer is zero at write
  time, `SET_TEXT` silently skips, and nobody repeats the write later [UNI].
- The native way to show text: write a slot → bind an element `FUN_10412e42(element, slot)` →
  show `FUN_10412e2c(element, 1)` ("dirty" flag +0x44 on the element, +0x48 on the parent).
  For page rows the binding is done by the engine when it builds the page, from row word [0] [HYP].
- Census over static image rows: 880 slots used, maximum `0x736`; free ranges `0x1…0x73` (our
  `0x3d–0x3f` live here), `0x311…0x32f`, `0x45a…0x4d3`, `0x622…0x67c`, `0x6b5…0x6ec`,
  `0x721…0x734`. Low slots are used by native screens as scratch — verify with a run before
  claiming them [HYP].
- High-numbered slots (`0x353`, `0x354`, `0x3e0`) are zero in QEMU 40 s after boot: the menu
  string resources load only when the menu is opened [QEMU+HYP].
- String resources in flash are UTF-16LE pools per language (German found ~`0x10d15exx`,
  French ~`0x10d33f22`; the English pool not localized). The "language → pool" table is not
  found; **pool decoding ("slot → text") is not done** — an open question.

## 7. Init slots and early fill (summary)

| page | group slot | native init |
|---|---|---|
| frame size `0xd5` | `0x1067d8b4` | `0x10428768` |
| quality `0xd6` | `0x1067d8c8` | `0x104288c4` |

Early label fill "while the slot is empty" — the S13 pattern; in WO the ensure stub sits at
`0x11e16d78` (fills `0x3d/0x3e`), and in WO-A1 the same stub fills `0x3f` too. Why this is
mandatory — see [apps-row-white-field.md](apps-row-white-field.md).

## 8. What this gives ("ways to add your own", from proven to hypothetical)

| # | Way | Proven | Risk |
|---|---|---|---|
| 1 | Own rows in an existing page: rows/events tables appended to the image tail, descriptor words 3/4/5 → the new tables, init slot → stub "labels, then native init" | camera, S136–S138 [CAM] | low |
| 2 | Row count driven by card contents: labels early (early hook), init adjusts the row count in the page context (`[obj+0x28]+0x14`) or flags surplus rows `0x400` | mechanism [STATIC], not executed | medium |
| 3 | Item opening a subpage: `[0x270, 0x1041ce21, 0, id]` | native, decoded [STATIC] | low |
| 4 | Item launching an app: handler → loader → NKA task | camera, S138 [CAM] | low |
| 5 | Same in photo mode: photo-menu root + remove the `0x158e==1` gate | one engine [STATIC]; task spawn from photo mode not run [HYP] | medium |
| 6 | Own list page: reuse a rarely needed page (replace its descriptor and function group) | cannot add new pages to the registry | medium-high |
| 7 | New tab | not found how the tab list is assembled | high, do not attempt |
| 8 | i-menu element | descriptor and element table not identified | high, do not attempt |

## 9. Open questions (engine)

1. The function that reads the 6 descriptor words (`0x11d87f74 + id*24`): no literals in code.
2. Who copies the object template to RAM and who calls the function group between `MENU_EVENT`
   and `0x1041c710`.
3. The role of word 4 for types `0x1002/0x1003/0x1030/0x1040`.
4. Semantics of the layout (word 2) and flags `0x400/0x1040/0x1045/0x2000xxxx`.
5. The "key code → event" table (`0x242…0x307`).
6. The tab table and "language → string pool"; pool decoding.
7. i-menu: descriptor, element table, the "i-menu settings" mechanics (grid candidates of type
   `0x1030`: id 1 (12 rows), 6 (32), 8 (35); i-menu events — branches `0x288`/`0x304` in
   `MENU_EVENT`).
8. The photo-menu root page id.
9. The row-handler argument convention (how a handler learns the row index).

## Files

- `tools/page.py` — dump a page by id from an image; `tools/roots.py` — menu roots (pages that
  open ≥6 pages via `0x1041ce21`); `tools/openers.py` — who opens page X; `tools/menu_pages.py`
  — scanner for all descriptors (405 pages, 930 registry nodes).

## Provenance

- workspace: [`Z:\proshivka\isledovania\2026-12-04-menu-ext\m1-menu-static\REPORT-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/REPORT-RU.md)
  (+ `pages.json`, `init_table.json`, `decomp\` — decompilation of 11 functions).
- workspace: [`Z:\proshivka\isledovania\2026-12-04-menu-ext\w1-apps-early-label\COORD-NOTES-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/w1-apps-early-label/COORD-NOTES-RU.md)
  — the consolidated check notes.
