# M1: static analysis of the Z50 menu engine (EG C2.60, stock `z50-eg-stock.bin`)

[Русская версия](m1-menu-static-report.ru.md)

> Archival document. Original: [`Z:\proshivka\isledovania\2026-12-04-menu-ext\m1-menu-static\REPORT-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m1-menu-static/REPORT-RU.md), 2026-12-04.

Date: 2026-12-04. Officer: M1. Image: `<workspace>\emulator\firmware\extracted\z50-eg-stock.bin`
(31 404 090 bytes, base `0x10020000`, offset = address − 0x10020000). All addresses are confirmed
by reading image bytes [STATIC], by Ghidra decompilation [STATIC], or by the camera in earlier
builds [CAM]; hypotheses are marked [HYP]. QEMU was not assigned. Tool: `menu_pages.py` (in this
folder), output `pages.json`, initializer table `init_table.json`, excerpts — `decomp\`.

---

## 1. Data model (schema)

```
PAGE REGISTRY (flash, 930 entries, stride 0x2c = 44 bytes)
  0x11d44d48 .. 0x11d4ed20, sorted by id
  entry: +0x00 obj_template (a RAM address 0xc187xxxx, a 24-byte object template)
          +0x04 (id << 16) | 2            id = PAGE NUMBER (0x2..0x3ff)
          +0x08 0xc183770c                shared pointer ("handle"/vtable stub)
          +0x0c, +0x10 0
          +0x14 pointer to the PAGE FUNCTION GROUP (flash 0x1067c838..0x1068120c)
          +0x18..+0x28 0
  [STATIC] verified on the 930 entries; id 0xd5 = the frame size page, 0xd6 = quality (matches QUALITY_PAGE)

PAGE FUNCTION GROUP = 5 pointer words (thumb|1):
  [0] init  — called when the page is opened (slot 0x1067d8b4 = frame size → 0x10428768|1;
              0x1067d8c8 = quality → 0x104288c4|1)
  [1] close/no-op (for quality 0x104288fa = `bx lr`)
  [2] shared stub 0x1041d0fc (reads SettingDataService 0x2200, decides "whether one may exit")
  [3] row state check: FUN_1042294c(setting, param) == 0 (for quality 0x104288fc,
      setting 0x4e)
  [4] no-op / extra hook
  [STATIC] the group composition was read from the image; the behavior of words 1/2/4 is [HYP] (the function bodies are small)

DESCRIPTOR ARRAY (flash), index = page id, stride 24 bytes:
  0x11d87f74 + id*0x18, ids 0..0x3ff (1024 slots, up to 0x11d8df6c)
  before the base (0x11d8798c..0x11d87f5c) lies a separate segment of the same kind of 24-byte entries
  with a different numbering (the registry is not tied to it)
  [STATIC] an exact match for id 0xd5 → 0x11d8936c and id 0xd6 → 0x11d89384; 359 of the 930 registry ids
      point to entries of the "list page" format; there are no literal references to 0x11d87f74 in the code —
      access is by the formula base+id*24 — [HYP] (no other way to address a descriptor was found)

PAGE DESCRIPTOR (24 bytes = 6 words), examples:
  frame size 0x11d8936c: [0x1000, 0x112897e0, 0x11180608, 0x11187764, 0x111a8f68, 0x0007000d]
  quality     0x11d89384: [0x1008, 0x11289770, 0x11180668, 0x111878d0, 0x111a8f9c, 0x00020002]
  word 0 — the page TYPE (see the histogram below);
  word 1 — geometry: an array of groups (n, ptr, ptr, ptr), n = the number of entries in a group,
           ptr → arrays of packed 16-bit coordinates (x|y), 3 arrays per group;
           several pages share word 1 (0x11289770 at 0xd6, 0xd4, 0xd2, …)
           [STATIC the form; the exact meaning (screen/state variants) — [HYP]]
  word 2 — a variable-length "layout" structure (0x40..0xa0 bytes): +0x00 a small number
           (quality 0x352, size 0x3e0 — matches "header slot − 1" in only 86 of 405
           cases), +0x10/+0x14 and +0x30/+0x34 — pairs of 16-bit coordinates, +0x1c the identifier
           of a screen template (0x619 for size, 0x61a for quality) [STATIC bytes; the field semantics — [HYP]]
  word 3 — the string table address (an array of 7-word rows, stride 28 bytes) — confirmed by the camera [CAM]:
           S136 changed word 3 at 0x11d89378 and new rows appeared on the camera;
           for types 0x1030/0x1040/0x1002/0x1003 word 3 also looks like a string table
  word 4 — the event table address: an array of pointer words (one per row), each →
           a 0x100-byte table = 16 entries of 16 bytes: [event code, handler|1, extra function, param]
           [STATIC/CAM] — for types 0x1000/0x1008/0x1010/0x1018 and part of 0x1020/0x1028;
           for types 0x1002/0x1003/0x1030/0x1038/0x1040 word 4 is often NOT an array of event tables
           (the parser gets garbage) — the role of word 4 there is different [HYP]
  word 5 — the high 16 bits = subtype/screen set (0x7 for size, 0x2 for quality, 0x8, 0x1…),
           the low 16 bits = the NUMBER OF ROWS [STATIC/CAM: S136 set 15 and 16 rows — the camera displayed them]

ROW (28 bytes = 7 words): [text_slot, w1, w2, w3, flags, icon, row_id]
  slot    — the text slot number (RAM 0xc201d9c8 + slot*12, a pointer to the text at +4); 0xffff = none
  w1, w2  — usually 0xffff; in many rows a pair (value_slot, hint_slot) or
            (0x0481, 0x0225)-like pairs — see page id 0 (0x226,0x481,0x225) [HYP]
  w3      — almost always 1; grids contain 0x13 and 0 [STATIC]
  flags   — see the histogram below
  icon    — the resource icon number (0x818/0x817 on the size rows [CAM from S137]; 0xef5, 0xf14, 0x119e —
            grid icons); 0xffff = none
  id      — the row identifier; handlers pass it on (SELECT_CURSOR 0x1041aa18(obj, id), etc.)

DESCRIPTOR TYPES (word 0), a histogram over the 405 found:
  0x1000 ×116, 0x1008 ×99, 0x1002 ×57, 0x1030 ×31, 0x1028 ×30, 0x1020 ×24, 0x1018 ×12,
  0x1010 ×14, 0x100a ×6, 0x1038 ×4, 0x1003 ×2, 0x1012 ×1, 0x1013 ×1, 0x1040 ×8
  [STATIC] the type semantics were not decoded; empirically: 0x1000 — a list page (frame size),
      0x1008 — a value list (quality: 2 rows), 0x1020/0x1028 — small pages of 2–12 rows,
      0x1030 — large grids/lists of 32–53 rows [HYP]
```

## 2. Row flags — a histogram over the whole image (2189 rows from 405 descriptors)

| flags | rows | where found (by page types) | interpretation |
|---|---|---|---|
| `0x1000` | 778 | 0x1000 (49), 0x1008 (499), 0x1018 (54)… | the basic "list row" without an icon [CAM: our S135 rows were 0x1200 without an icon] |
| `0x1001` | 540 | 0x1000 (167), 0x1030 (230), 0x1020 (56) | basic + bit 0 = HAS AN ICON [CAM: S137 — 185 rows 0x1001 have an icon, 118 rows 0x1000 have 0xffff] |
| `0x1005` | 77 | 0x1003 (39), 0x1040, 0x20001005 | basic + bit 2; the meaning is not decoded [HYP: a row with a subordinate page?] |
| `0x1045` | 135 | 0x1002 (58), 0x1040 (36), 0x1010 (5) | variants with bits 2/6/10; not decoded |
| `0x1040` | 78, `0x1041` 60 | 0x1000 (40/27), 0x1008 (20) | bits 6/8/10; not decoded |
| `0x400` | 93 | 0x1002 (61), 0x1000 (23) | bit 10; not decoded |
| `0x1200`/`0x1205` | 8/8 | pages of type 0x1013 and 0x100a | THE STOCK contains rows with "our" 0x200 bits — bit 9 is not unique to us [STATIC] |
| `0x20001005` | 112, `0x20001205` 136, `0x2000124d` 30, `0x20001001` 33 | 0x1008 (56+18+30), 0x1030 (100) | bit 29 (0x20000000) on rows of value pages and grids; not decoded |
| `0x10000000` | 20 | 0x1030, 0x1008 | bit 28; found on the grid header row of page id 8 (w3=0x13) |
| `0x1`/`0x2`/`0x5`/`0x40`/`0x0` | 42/7/28/3/37 | small pages, the template id 0x125 (0x1) | without 0x1000 — service rows |

Practical conclusion for insertions: the working pair for our own rows is `0x1200`/`0x1201` (camera, S136/S137)
[CAM]; the combination `0x200|1` does not occur in the stock (the S137 remark stands).

## 3. Event table (0x100 bytes per row)

16 entries of 16 bytes each: `[event_code, handler|1, extra_function, parameter]`. The event codes are the same
ones MENU_EVENT receives as input. Summary statistics (how many entries have a non-zero handler):
indices 0..12 are occupied in 2100–2280 tables out of ~2280, indices 13/14 — 1181/1225, index 15 — 1486.
On the quality page (both rows): [12] code `0x270` = CONFIRM (OK) → the quality setter
(`0x10429cc1`/`0x10429ccb`); [6] `0x24a` and [7] `0x24f` → the same setter (◀/▶ on a value row
also selects it) [CAM: S135/S136 patched indices 6, 7, 12 and the selection worked on the camera].
The "cursor" event codes `0x3a4..0x3ad` are handled higher up (FUN_1041a43c: offset `code-0x3a4`),
`0x3ae`/`0x3af` are service codes [STATIC decomp].
Mapping the remaining codes to buttons (0x242/0x243/0x244/0x247/0x248/0x249/0x261..0x264/0x2c1/0x307)
is not decoded — see "not found".

## 4. menu_pages.py and pages.json

`menu_pages.py <образ> [--out pages.json]`: scans the image for the 6-word descriptor signature
(word0 0x1000..0x10ff, words 1–4 valid flash pointers, word 5: 1≤low≤128, high≤0xff),
parses the rows and event tables, builds histograms, parses the registry (930 entries).
Found: **405 descriptors**, **930 registry entries**. In `pages.json`: for every page — the address,
type, number of rows, slots, ids, flags, event table addresses and validity. Weak spot: for types
0x1002/0x1003/0x1030/… word 4 is not an event table; such pages are marked `events_ok: false`.
The full list of initializer groups — `init_table.json` (930 entries id → [group, init]).

## 5. Page table (the main results; tabs are partly a hypothesis)

Confirmed [STATIC/CAM]:

| id | address | type | rows | what it is |
|---|---|---|---|---|
| 0xd5 | 0x11d8936c | 0x1000 | 13 | "Frame size/frame rate" (video) [CAM] |
| 0xd6 | 0x11d89384 | 0x1008 | 2 | "Image quality" High/Normal (video) [CAM] |
| 0x125 | 0x11d89aec | 0x1002 | 24 | A TEMPLATE of 24 identical rows (slot 0, id 0x1fee, icon 0x50) — filled in RAM [HYP which exactly: a folder list/playback/the i-menu] |
| 0x3c | 0x11d88514 | 0x1008 | 8 | 8 rows with ids 0x19cd..0x19d4 — by composition similar to "Choose Picture Control" (Auto/Standard/…/Flat) [HYP] |
| 0 | 0x11d87f74 | 0x1028 | 7 | a small page, rows with slot pairs [?] |
| 1 | 0x11d87f8c | 0x1028 | 12 | 12 rows — by size similar to the i-menu/a grid [HYP] |
| 6 | 0x11d88004 | 0x1030 | 32 | a grid: slots+icons (0xef5, 0xf14, 0x119e…) [HYP: candidates i-menu/tabs] |
| 8 | 0x11d88034 | 0x1030 | 35 | a grid: a header row (w3=0x13, flags 0x10000000) + 34 rows [HYP] |

Large lists — candidates for tab roots [HYP, rows/a run are needed for an exact match]:

| id | address | type | rows | first dozen row ids | candidate |
|---|---|---|---|---|---|
| 0xd1 | 0x11d8930c | 0x1003 | 28 | 0x16bb, 0x16be, 0x16d3, 0x16bf, 0x16c5, 0x185f… | the root of the VIDEO shooting menu (28 items) |
| 0x13d | 0x11d89d2c | 0x1000 | 20 | 0x205e..0x2071 | the root of the PHOTO shooting menu (20 items) |
| 0x2bb | 0x11d8c0fc | 0x1003 | 34 | 0x1668, 0x1327, 0x1331… | custom settings (Custom) — sections/items |
| 0x255 | 0x11d8b76c | 0x100a | 14 | 0x1c3e, 0x1c41, 0x1c44… | the playback menu (Playback) |
| 0x307 | 0x11d8c81c | 0x1002 | 12 | 0x154c, 0x154d, 0x154e… | "My menu" / Setup [HYP] |
| 0x2ce/0x2d2 | 0x11d8c2c4/0x11d8c324 | 0x1008 | 50/53 | 0x1619, 0x13b9… / 0x142d… | long value lists (rates/languages/time zones) |

How the tab list works (switching ◀ ▶): in this model a tab is simply another list page
with its own id; ◀/▶ on the ROOT page are events of the `0x3a4` family (cursor/tab shift) in
FUN_1041a43c; no separate "tab table" was found [HYP]. String resources: row texts live in
RAM slots (`0xc201d9c8+slot*12`); in flash there are UTF-16LE pools per language (a German pool was found at ~0x10d15exx
"Qualität…", a French one at ~0x10d33f22 "Qualité/taille d'image…"; the English pool was not located);
slots are filled at boot by the "early" S13 routine (RAM 0xc201dc84, slot 0x3d), and at page opening —
`SET_TEXT 0x10413658(текст, слот, 0)`. The language dependence is in the choice of the pool when filling the slots
[HYP: the "language → pool" table itself was not found].

## 6. Value pages and pages from RAM

- A value page = type 0x1008, 1–N option rows, each row has its own event table, OK/◀/▶ →
  its own setter (quality: 2 rows × 2 tables `0x1118c5d4`/`0x1118c6c4`, setters `0x10429cc0`/`0x10429cca`)
  [STATIC/CAM]. Every setting has its own static list page (no shared "assembled" value
  page is visible) [STATIC judging by the number of 0x1008 pages = 99].
- **Proof of the "from RAM" engine**: page id 0x125 (0x11d89aec) — 24 twin rows
  `[слот 0, w1/w2 0xffff, w3 0, флаги 0x1, значок 0x50, id 0x1fee]`: all the rows are identical, the slot is empty,
  one id shared by all — so the dispatch is by cursor number, not by id; the content must be substituted
  from RAM by the initializer (the init of group 0x10355f04). This is the stock specimen of a page assembled
  in RAM [STATIC structure, HYP purpose]. Plus [CAM]: S138 — the row `Apps: SNAKE.NKA`, the caption is placed
  into the slot when the page is opened, and the camera draws it. Picture Control C-1..C-9 with names from
  files: there are no static strings for them in the image (page 0x3c contains only the 8 factory ones) —
  so the list is completed in RAM the same way [HYP].

## 7. The page object, initializers, event path

- The object: a 24-byte template in flash (registry +0x00, for quality 0xc187bd28), the live object in RAM
  (QUALITY_OBJECT 0xc1839ba8, MENU_OBJECT 0xc1833138). Who copies the template — not found (see "not found").
  The init function receives the object and does not read the descriptor (quality 0x104288c4: SettingDataService(0xb04)
  → SELECT_CURSOR 0x1041aa18 / SELECT_CURRENT 0x1041cb70) [STATIC decomp].
- The init call slot = word [0] of the group that registry +0x14 points to; S136 patched 0x1067d8b4 —
  our copy was called on the camera [CAM]. The full table: 930 groups (one per registry entry)
  in the range 0x1067c838..0x1068120c, group stride 20 bytes (5 words), the list in `init_table.json`
  (id → [group, init]). Neighboring groups overlap
  in words: for quality the group 0x1067d8c8 = [0x104288c5, 0x104288fb, 0x1041d0fd, 0x104288fd, 0x10428911].
- Event path: a key press → MENU_EVENT 0x1038449a(code) → mapping (FUN_10384326 on the current object,
  default 0x3a4) → FUN_1041a43c(code) (the cursor codes 0x3a5..0x3ad move the cursor; the others) → FUN_1041cada →
  FUN_1041c710 (it walks the objects via PAGE_GETTER 0x1041468a(context 0..6, index) — 7 tables
  of 44-byte nodes in RAM, the base pointers in RAM 0xc2011538) → the call of the handler from the row's event table
  [STATIC decomp; the exact handler-call index inside 0x1041c710 is [HYP], the function is huge].
  Direct proof of "event code → entry index": for quality OK = code 0x270 = index 12,
  ◀/▶ = 0x24a/0x24f = indices 6/7 [CAM].

## 8. The registry and descriptor substitution

- Finding a page by number: the id is in the high half of word +0x04 of the registry entry; the descriptor — by the formula
  0x11d87f74 + id*0x18 (item 1). `0xd6` = QUALITY_PAGE — confirmed by the bytes (the word 0x00d60002 in entry
  0x11d471bc) [STATIC].
- Substituting the descriptor with a RAM copy: statically, the point where the descriptor is read was not found (there are neither literals
  nor movw/movt with the array base; words 3/4 of the descriptors are not quoted by the code directly — only the S136-style
  "editing words in the image body" is proven [CAM]). Therefore the working scheme is as in S136/S138: edit
  the descriptor/tables in the image body, and substitute the RAM copy via the function group (an init slot of the form
  0x1067d8b4) [HYP for a RAM substitution at the descriptor level].
- More rows than stock: word 5 (the low 16) controls the number of rows; S136 passed 15 and 16
  rows on a page of 13 [CAM]. No upper limit was found statically (the cursor buffer and the arrays are in
  RAM, their size is not statically visible); risk: the engine may lack RAM for rows/tables —
  the stock keeps up to 53 rows per page (0x2d2), so the margin is ≥ 50 rows [STATIC].

## 9. The i-menu (the i button)

No separate i-menu descriptor has been identified in the array. Candidates: grid pages of type 0x1030
(id 1: 12 rows; id 6: 32 rows; id 8: 35 rows with a header row). The i-menu events in MENU_EVENT are
the branches 0x288 and 0x304 [STATIC decomp]. The "i-menu slot → item" table (the setting that
"Configure the i-menu" edits) was not found. Adding an item: it cannot be confirmed without a run — not found.

## 10. Insertion points for "dynamic rows from a map" (ranking)

1. **Rows+tables in the image body + the group init slot** (the S136/S138 path, proven by the camera [CAM]):
   the descriptor `0x11d87f74+id*0x18` (words 3/4/5), the row/event tables in the flash tail, slot captions
   at page opening. Displaced: 12–28 bytes per descriptor + the table bytes. Risk: low. It works in both
   modes if the page exists in both.
2. **Own rows in an existing page, id ≥ 0x2300** (routing into our dispatcher): add
   a row with id 0x2350+ and a handler in the event tables (indices 6/7/12). The handler is an ordinary
   thumb function; in photo mode the path is the same (the restriction "start a task only at 0x158e==1" is ours,
   from S138; no stock obstacle is visible in the engine: a handler = a function called from the menu task,
   it may create a T-Kernel task) [HYP: starting a task from a handler in photo mode was not run].
   Risk: low-medium (replacing the row's event tables).
3. **A page clone in the tail + substitution of descriptor words** (an extension of item 1): a new page = a copy
   of the descriptor with a new id? NO — the id is part of the registry (obj/group); a new page needs a registry
   entry in RAM [HYP] or the reuse of an existing id. The simple way: grow the number of rows and route
   by id, do not multiply pages. Risk: medium.
4. **A hook on the opening of any page**: a single function "reads the 6 words of the descriptor" was not found; the candidate
   is the menu task between MENU_EVENT and FUN_1041c710 [HYP]. A cheap alternative with the same effect —
   patch the init slot of the specific page's group (as S136 did) [CAM].
5. **A new tab**: no separate tab table was found; a tab = a list page + its entry in
   something that is currently not found (probably assembled in RAM from settings). Not confirmed — the risk
   is high; do it after a QEMU/camera run.

## 11. Text slots — a census

The slots are 12-byte entries in RAM `0xc201d9c8 + slot*12`, the text pointer at +4 [STATIC/CAM].
By the static strings of the image: **880 distinct slots**, the highest occupied one is **0x736**.
Substantial FREE ranges (not referenced by any static string):
`0x0001–0x0073` (115 slots; our 0x3d–0x3f are here — verified on the camera [CAM]), `0x0311–0x032f` (31),
`0x045a–0x04d3` (116), `0x0622–0x067c` (91), `0x06b5–0x06ec` (56), `0x0721–0x0734` (20).
The low slots 0x00–0x73 are not quoted by static strings, but they are filled by the boot for other
screens — check with a run before mass use [HYP]. Slot 0 = an empty placeholder
(page id 0x125) [STATIC].

## 12. Not found / open questions

1. The function that reads the 6 words of the descriptor, and the place where `0x11d87f74 + id*24` is computed (no literals).
2. What copies the registry object template into RAM, and who calls the function group (between MENU_EVENT and
   FUN_1041c710).
3. The role of word 4 for types 0x1002/0x1003/0x1030/0x1040 (not an event table).
4. The semantics of the word 2 (layout) fields and of the flags 0x400/0x1040/0x1045/0x2000xxxx.
5. The "button code → event" table (0x242..0x307): which codes are MENU/DISP/protect/delete.
6. The tab table and "language → string pool".
7. The i-menu: the descriptor, the item table, the configuration mechanics.
8. The "My menu" and "Choose folder" pages, Picture Control loading: which ids — candidates are listed
   in items 5/6; an exact match requires a run (QEMU is at M3) or string resources.

## Files

- `REPORT-RU.md` — this report.
- `menu_pages.py` — the scanner (run: `python -I -B -X utf8 menu_pages.py <образ>`).
- `pages.json` — 405 descriptors, the registry, histograms.
- `init_table.json` — 741 groups: id → [group, init].
- `decomp\` — 11 functions: PAGE_GETTER 0x1041468a, 0x1041c710, 0x1041a43c, 0x1041cada, MENU_EVENT
  0x1038449a, OPEN_MENU 0x10208d02, the size init 0x10428768, the quality init 0x104288c4,
  0x104288fc, shared 0x1041d0fc, 0x10414674.

## Provenance

- `<workspace>` — the research workspace [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.md) (not included in the repository).
