# Roadmap: camera verification, open questions, decisions still open

[Русская версия](roadmap.ru.md)

Compiled from the summary document of the research series
of 2026-12-04 (§8–9; see "Provenance"). The decisions on flashing the camera are still open;
step 1 is a USB read with no flashing.

## 1. Camera verification order

1. **"White field" and address diagnostics** (10 minutes, no flashing) —
   [apps-row-white-field.md](apps-row-white-field.md), § 5: slot `0x3f` before/after the first
   page open; also the photo-menu root id (`words C2011538 7` with the PHOTO menu open + 44 B
   at each non-zero pointer).
2. **The WO-A1 decision** (the Apps row fix): the stand 9/9 and QEMU are passed, not
   camera-verified. Verification after flashing: the row labeled from the very first page open.
   sha256 `aed06ed4…94cc7`; rollback — flash WO.
3. **The first build with the extension host (minimum)**: a row reserve on the frame-size page
   (K = 4), the extension loader, no photo-mode changes. 2–3 applications in `A:\APPS` on the
   card. Expectations: the row count equals the file count, labels = disp, selection launches
   the right app; an empty folder = the native page.
4. **Photo mode**: the same insertion into the photo-menu root (the id from item 1), launching
   a simple app (log + exit) from photo mode, removing our `0x158e==1` gate for these rows.
5. **The "Video LUT" page** and the screenless LUTLAB v29 (accepting a LUT via an
   argument/mailbox).
6. For every step: a log on the card, rollback — the previous build, power-cycling clears
   everything that lives in RAM.

What to verify on the stand for "row count from the card" (item 3): (a) after the native init
the page-context row count = native + found; (b) cursor and marker on the native rows; (c)
selecting each row calls its stub; (d) without a card and with an empty folder the page is
native.

## 2. The roadmap table

| Step | What | Dependency |
|---|---|---|
| 1 | Camera: §1 item 1 diagnostics + the photo-menu page id | 10 minutes, no flashing |
| 2 | Camera: WO-A1 — the Apps row fix | the flashing decision is still open |
| 3 | Stand: native page init with the row count "native + n"; cursor and marker on native rows | PC |
| 4 | Extension loader: the prototype is ready (20/20); verify a nested-path `A:\APPS\` listing in QEMU, flash into WO | item 3 |
| 5 | Build: 4 reserved rows + early labels from the card | items 1, 4 |
| 6 | Photo mode | item 5 on camera |
| 7 | "Video LUT": the page + the screenless LUTLAB v29 | item 5 |
| 8 | Emulator: remove the error state → menus in QEMU | separate work, also needed for recording; see [qemu-menus.md](qemu-menus.md) |

## 3. What the "menu from card" project has not proven

- That the engine does not store the row count somewhere else besides the page context
  (`[obj+0x28]+0x14`) — to be checked on the camera.
- How the row index is passed to the handler. Not a blocker: a stub per row bypasses the
  question; the convention can be learned on the stand by running `0x1041c710` on a synthetic
  event.
- Early label fill **from the card** (reading at boot): in S138 such a write stalled the QEMU
  boot; the project routes around it with a separate task after live view is up, but that is
  unverified. Without card reads the early fill is clean in QEMU (WO-A1).
- Spawning a T-Kernel task from a menu-item handler in photo mode.
- The row-count limit per page type (stock has up to 53 — page `0x2d2`).
- A directory listing of a nested path on the real FAT (QEMU only saw the `A:\` root).

## 4. Engine open questions

The full list — [menu-data-model.md](menu-data-model.md), § 9. Briefly: the photo-menu root id;
string-pool decoding (slot → text); the row-handler argument convention; the tab mechanism; the
i-menu (descriptor and element table); the row-drawing function; "language → string pool"; who
allocates the slot buffers; who calls the early hook `0x11e13178` in the current chain.

## 5. Decisions still open (as of 2026-12-04)

1. Whether to flash WO-A1 (stand and QEMU passed; verification — §1 item 2).
2. Whether to edit the emulator sources (a new encoder model, a hook, IRQ 110 instead of the
   dormant 106) — that belongs to video recording, not menus, but it blocks menus in QEMU too
   (the shared error state).
3. Whether to download OpenIPC/qemu-bench — needed only for the "real encoder" step in the
   emulator.

## 6. Safety rules (for any edit)

A builder on top of the exact WO; an expected-byte check before every edit; a recomputed module
CRC-16; a Unicorn stand (the native page init + our stubs); a QEMU boot run
(`photo_safety_probe`); and only then the camera. Rollback — flash the previous build; powering
the camera off clears everything living in RAM.

## Provenance

- workspace: [`Z:\proshivka\isledovania\2026-12-04-MENU-IZ-KARTY-ITOGI-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-MENU-IZ-KARTY-ITOGI-RU.md) — the series
  summary document (its §8–9 became the basis of this document).
- workspace: [`emulator/emulator/qemu`](https://github.com/n510z/z50-qemu-emulator/tree/main/workspace-2026-12-16/emulator/qemu) — the emulator sources whose possible
  edits § 5 item 2 is about.
