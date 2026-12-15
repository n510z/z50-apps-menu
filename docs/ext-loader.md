# Extension loader: menu entries from files on the card (prototype, sub-investigation M4)

[Русская версия](ext-loader.ru.md)

A prototype of the "menu from card" mechanism that does not depend
on the native menu: the loader finds NKA applications on the card and runs the selected one with
an argument; a resident app receives new arguments through a "mailbox" without a restart.

**Status: everything was done on Unicorn and cross-gcc; the stand is 20 tests / 20 OK (147
checks; a consolidated check re-run — `ext-loader/COORD-rerun-stand.log`, 194 s). Nothing of this
was camera-verified.** Evidence classes: [STATIC] static, [UNI] Unicorn, [CAM] camera, [HYP] design choice.

## 1. Card file layout

```
A:\APPS\*.NKA      applications (NKA1 format + the EXT1 metadata block, § 2)
A:\LUT\*.NKC       LUTs (already so; the "Video LUT" page is a project, see README)
A:\EXT\MENU.TXT    optional menu-row descriptor (§ 3)
```

Only files change: drop an app in — a row appears; delete it — the row disappears.

## 2. Application metadata: the extended NKA1 header

Correction to earlier beliefs: the NKA1 header is **52 bytes, not 44**
(`struct.calcsize('<IHHIIIIIIHH16s') == 52`; confirmed by the loader code and the builder; the
old documents [`APPS-PLATFORM-RU.md`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/docs/research/APPS-PLATFORM-RU.md) §2 and [`mv10/docs/07`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/07-APPS-AND-FIRMWARE-DEV-RU.md) were wrong). The 22 bytes of the base
header cannot hold a 20–24-character name + flags + default argument + version, so an "extended
header" was chosen: an **EXT1** block right after the header, `hdr_size = 128`. The scan reads
only the first 128 bytes of the file — no seek needed (`app_api_t` has none, sequential reads
only [STATIC]); the application image starts at the same offset, the CRC is computed over the image
as before. An "end-of-image" block was rejected exactly because seek is missing; a separate
descriptor file — as a second source of truth (desync on rename).

```
+0   u32  magic 'NKA1' (0x31414b4e)
+4   u16  hdr_size = 128          +6   u16 api_version = 1
+8   u32  image_size              +12  u32 bss_size
+16  u32  entry_off               +20  u32 reloc_off     +24 u32 reloc_count
+28  u32  stack_size = 0x4000     +32  u16 priority = 0x26   +34 u16 crc16 (image only)
+36  char[16] name               T-Kernel task name (ASCII)
--- EXT1 block (present when hdr_size >= 96; the builder writes 128) ---
+52  u32  'EXT1' (0x31545845)     +56  u16 ext_size = hdr_size-52   +58 u16 ext_version = 1
+60  u32  flags                   +64  u32 app version (free format)
+68  char[28] disp               display name, ASCII 32..126, up to 27 characters
+96  char[32] defarg             default argument, ASCII 32..126, up to 31 characters
+128 image (image_size bytes: code + .data + relocation table), then bss (not in the file)
```

Flags (`EXT_FLAG_*` in `ext-loader/ext_mail.h`): `0x01` RESIDENT, `0x02` BACKGROUND (menu hint),
`0x04` HIDDEN (not listed), `0x30` mode mask (`0x00` ANY, `0x10` PHOTO, `0x20` VIDEO, `0x30`
VIEW); a valid mask is `0x37`, unknown bits reject the file [HYP].

Compatibility (defined and stand-verified [UNI]):
- an old file (hdr_size 52) loads as before: disp from `name[16]`, flags 0, empty defarg
  (test `test_legacy_hello_file`);
- a new file on old firmware (the flashed S138 loader): it only opens `A:\SNAKE.NKA`; a file
  with hdr_size 128 is honestly rejected, code −12 (`loader.c:73`);
- the vdlab `run_nka` (52-byte head, image from +52): a new file fails the CRC → −16.

## 3. The row descriptor `A:\EXT\MENU.TXT`

ASCII, CRLF or LF, `;` or `#` comments. Row format:
`label | mode | action | file | argument` (spaces trimmed):

- label 1..23 characters 32..126;
- mode ANY/PHOTO/VIDEO/VIEW;
- action RUN (`ext_spawn`) / SEND (`ext_send` to the running one) / STOP (`ext_stop`);
- file — an 8.3 name `[A-Z0-9_~^]` + `.NKA` (case-insensitive, stored upper case);
- argument 0..31 characters 32..126, may be empty.

A bad row is skipped and counted; a row longer than 160 characters is skipped entirely. Sample —
`ext-loader/MENU.TXT`. The parser `ext_manifest.c` uses only `app_api_t` services (no direct
addresses), so the same C builds for ARM and natively on a PC; the host test
`test_ext_manifest_host.c` — 30 checks (the first run caught and fixed a use-after-free).
Why ASCII-only: FAT 8.3 names are ASCII [STATIC]; the app font is ASCII 32..95 (lower case rendered
as upper) [STATIC]; the only row ever inserted on the camera, "Apps: SNAKE.NKA", was ASCII and worked
[CAM].

## 4. The loader API (`ext-loader/ext_loader.c`)

The state block — 16 RAM words, the address is the `EXT_STATE` define (in this build
`0xd0395ef0`, a prototype address; not camera-verified [HYP]). An application finds the mailbox
**without hardcoded addresses**: `api->stop_request − 1` = the start of the block (see
`ext_mail.h`; demonstrated by `app_b.c`).

```
[0] 'EXT1' — app alive         [1] stop_request        [2] last exit code
[3] spare                      [4] running index       [5] "mailbox unread"
[6] mailbox pointer (64 B)     [7] mailbox generation (+1 per ext_send)
[8] list (heap)                [9] record count        [10..12] scan: stage/counters
[13] copy of the folder path
```

- `int32 ext_scan(const char *folder)` — normalizes the path (appends `\`), frees the previous
  list, the native directory listing `0x102e38ba` (mask 0x27) with a callback that, in the file
  service task, copies the 8.3 name of `*.NKA` (no folders, attribute 0x10) and the size (limit
  32); then opens each file, reads the header and EXT1, sorts by name. HIDDEN never listed. An
  empty/missing folder — 0 records (`0x102e38ba` answers `0x04390084` in both cases [QEMU: S142]).
  Returns the count or <0: −1 argument/heap, **−2 "an application is running"** (a rescan under
  a live app is forbidden — the list is the source of its path).
- `ext_count()` / `ext_name(i)` / `ext_flags(i)`.
- `int32 ext_spawn(i, args)` — path `FOLDER\NAME` from the list; `args==0` → the metadata
  defarg; the task per the S138 recipe (attr 0x41, priority 0x26, 16 KB stack, argc=1, a string
  argument). Selecting a running non-resident again — stop_request and return 1 (the S138 rule:
  the menu asks a second time). cre/sta failures clean up after themselves.
- `int32 ext_send(i, args)` — the "mailbox": a copy of the string (1..63) into the mailbox,
  `cache_clean`, an unread message is **replaced** (the last choice is the wanted state; a queue
  for "chose another LUT" is not needed). Errors: −1 not running, −2 args==0, −3 empty/≥64,
  −4 no buffer.
- `int32 ext_stop(i)` — stop_request (a soft exit; for mailbox apps equivalent to
  `ext_send(i,"!quit")`).
- `int32 ext_run(stacd, exinf)` — the task body: reads/validates the header (52/96/128), the
  image into the heap, CRC-16/XMODEM, relocations, bss, cache, calls `entry(&API, 1, arg)`.
  After the exit — the result into `[2]`, cleanup, `tk_exd_tsk`.

Every firmware pointer is the same address set as in the flashed loader `loader.c`
(`apps/loader.c` here): malloc `0x10172349`, cache `0x101db081/011/04d`, tasks
`0x10035fdc/0x10036444/0x10036048/…`, files `0x102e3643/47/…/0x102e37b9`, directory listing
`0x102e38ba`, descriptor file-read `0x102924cb`. The image is read-only: the build rejects
`.data/.bss`; no `ldrex/strex` (verified by disassembling).

## 5. The stand — 20/20

`test_ext_loader.py` (20 tests, 147 checks): cross-gcc code executed in Unicorn (Cortex-A15),
every firmware service replaced by a recording stub; the directory listing is a driven state
machine; fixtures check the malloc/free balance, unclosed files, ctsk bytes.

Key tests: sorting and EXT1 metadata; broken files (short, bad magic, bad ext-magic) never
listed; hdr_size 96 (no defarg) accepted, 64 rejected; 40 files → 32 listed + 8 skipped; bad CRC
is listed but `ext_run` returns −14 with a clean heap; empty/foreign folder → 0 records; a
legacy file (52 B) loads; spawn delivers the argument to the entry (log "A argc=1 arg=ONE");
args==0 → defarg; a second selection of a running non-resident → only stop_request; cre/sta
failures clean up; ext_send — replacement of unread, the 63/64 boundary; resident: a second
spawn = send without a restart; the full "LUT without a restart" scenario:
`ONE | MAIL TWO | MAIL !quit` → log "B argc=1 arg=ONE|MAIL TWO|MAIL !quit|QUIT", heap/files
clean; a byte-exact check of the 128-byte header; the manifest host test.

## 6. How it fits the menu engine (integration)

The roles are separated (important):

| When | What | By whom |
|---|---|---|
| after boot, once live view is up; and in the init of the **parent** page (movie-menu root) | `ext_scan` → labels into slots "while empty" | the extension host (a separate task; **not** in the reader hook) |
| when the page with our rows opens | only the row count, cursor, marker | the page-init stub |
| row selection | `ext_spawn` / `ext_send` / `ext_stop` per the flags and the MENU.TXT action | the row stub |

**The rule: the scan must not run in the init of the page that shows the rows** — a label
written in a page's init produces the "white field"
([apps-row-white-field.md](apps-row-white-field.md)). While an application runs, rescan is
forbidden (−2) — show the page from the previous list. Card removed — the scan yields 0, the
page stays native. More files than reserved rows — the first K, the rest through a separate
page (not designed).

The row reserve on the page (K = 4–8): a rows table + an event table per row appended to the
image tail, the descriptor (words 3/4/5) pointed at them; the handler — one stub per row (the
S135/S138 trick: the handler-argument convention is not needed).

## 7. What is NOT verified

- The camera: nothing.
- Directory listing of a nested path `A:\APPS\` on the real FAT: QEMU only verified the root
  `A:\` (S142); the stand models the path. Format: the folder with a trailing backslash for
  listing, `A:\APPS\NAME.NKA` for opening.
- The `EXT_STATE 0xd0395ef0` address and the image base `0x00800000` are prototype; at
  integration time the firmware builder must assign them (as S138 assigned `0xd0395ee0`).
- `api->file_read` (`0x102924cb`) is used only in `ext_manifest_load`; not run in QEMU/camera.
- A rescan with the card removed returns 0 and frees the previous list; "keep the previous
  menu" is the menu engine's job (not done).
- VDLAB.NKA with the new metadata is built (`ext-loader/out/VDLAB.NKA`); never run under the
  loader.

## 8. Files

`ext-loader/`: `ext_loader.c`, `ext_mail.h` (the EXT1 and state-block contracts),
`ext_manifest.c` (the MENU.TXT parser, ARM+host), `test_ext_manifest_host.c`, `app_a.c` (log
`A:\AA_LOG.TXT`, the `!loop` mode), `app_b.c` (a resident engine, mailbox, `!quit`),
`build_ext.py` (read-only import of `build_nka.py`, its own two-pass `build_app_ext` with the
128-byte header), `test_ext_loader.py`, `MENU.TXT` (sample), `COORD-rerun-stand.log` (the 20/20
re-run), `out/` — HELLO.NKA, AA.NKA, BB.NKA, VDLAB.NKA.

## Provenance

- workspace: [`isledovania/2026-12-04-menu-ext/m4-ext-loader`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/m4-ext-loader/REPORT-RU.md) — the
  sub-investigation M4 report (`REPORT-RU.md`) and the primary sources of every file of this
  prototype.
