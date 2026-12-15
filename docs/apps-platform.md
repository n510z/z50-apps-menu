# The NKA application platform: the in-firmware loader, format, ABI

[Русская версия](apps-platform.ru.md)

Adapted from the applications-platform chapter of the
series' documentation (the primary source — see "Provenance"). The platform is "CHDK/Magic
Lantern for T-Kernel": a small loader is flashed into
the firmware once, while the programs (`.NKA` files) live on the SD card and change without
reflashing. The Nikon firmware stays native.

## 1. The big picture

```
camera menu (movie mode) → "Frame size/frame rate" page → 16th row "Apps: SNAKE.NKA"
   → nka_menu (our code appended to the EG image tail)
   → a new T-Kernel task "NKAAPP" (priority 0x26, 16 KB stack, attribute 0x41)
   → reads A:\SNAKE.NKA into the heap (malloc), checks header and CRC-16, applies relocations,
     zeroes bss, cache clean+invalidate, calls the entry with app_api_t
   → the app runs as a regular task beside the camera tasks
   → exit: memory freed, task deleted (tk_exd_tsk)
```

- The loader is flashed in builds S138 and newer (`EG1630WB.BIN` and everything built on it:
  WL, WM…). The app is a file on the card: replaceable without reflashing [CAM].
- The loader runs **one file with the fixed name `A:\SNAKE.NKA`**; choosing among several files
  is done only inside the VDLAB 2 shell (the RUN screen, its own NKA1 loader). The extension
  loader "many files → many menu rows" is a prototype, [ext-loader.md](ext-loader.md).
- Works **only in movie mode** (setting `0x158e == 1`, `0x10172412(0x158e,0,0,0)`) — this is
  **our own gate**, not a native one; in photo mode the row does nothing [UNI]. How to remove it —
  [roadmap.md](roadmap.md).
- Selecting the row while an app runs sets `api->stop_request` ("stop").
- Without the file the task exits immediately (code −10 in RAM).

## 2. The NKA1 format (52 bytes)

| Offset | Size | Field | What |
|---:|---:|---|---|
| 0 | 4 | `magic` | `NKA1` (`0x31414b4e`) |
| 4 | 2 | `hdr_size` | 52; the loader requires `== sizeof(nka_header_t)` |
| 6 | 2 | `api_version` | minimum `app_api_t` version (now 1) |
| 8 | 4 | `image_size` | bytes of code+data after the header (including the relocation table), multiple of 4, 1…512 KB |
| 12 | 4 | `bss_size` | zeroed tail, ≤ 512 KB |
| 16 | 4 | `entry_off` | entry offset from the image start, bit 0 = Thumb |
| 20 | 4 | `reloc_off` | relocation table offset (a u32 array of word offsets), multiple of 4 |
| 24 | 4 | `reloc_count` | record count; `reloc_off + 4*count <= image_size` |
| 28 | 4 | `stack_size` | **ignored by the loader** (the stack is always 0x4000) |
| 32 | 2 | `priority` | **ignored** (always 0x26) |
| 34 | 2 | `crc16` | CRC-16/XMODEM (poly 0x1021, init 0) of the image |
| 36 | 16 | `name` | task name (ASCII), informational |

**The historical "44 bytes" mistake**: older documents called the header 44 bytes. The real size
is 52, `crc16` at +34 — confirmed by the loader code, the builder (`HEADER =
'<IHHIIIIIIHH16s'` = 52), and by the fact that VDLAB 1 with 44 bytes "would always return −16".

The format extension (the EXT1 block, `hdr_size` 96/128: disp/flags/defarg/version) —
[ext-loader.md](ext-loader.md), § 2.

### Relocations

The builder links the app **from address 0** with `-mword-relocations`; absolute sites
`R_ARM_ABS32`/`R_ARM_TARGET1` go into the table, the loader adds the load address. Relative
relocations (REL32, THM_CALL, JUMP24, etc.) are allowed and not listed. Consequences: no
libc/libgcc (`-nostdlib`), no 64-bit division or floats; the compiler may emit its own
`memcpy`/`memset` (fixed with `static`); a two-pass link (the second pass reserves space for the
table). Entry: `int32_t main(const app_api_t *api, uint32_t argc, const char *arg)`.

## 3. The loader (`apps/loader.c`)

Compiled with `arm-none-eabi-gcc` for its final address in the EG image, **no `.data`/`.bss`**
(the EG image is read-only for the CPU — a write gives a Data abort). State — four RAM words at
`0xd0395ee0`: `[0]` the `'RUN1'` flag, `[1]` stop request, `[2]` last result, `[3]` log string
pointer. File read: open mode 0 + `0x102e37b8` (success `0x04390080`); `cache_clean_inval` on
the buffer before every read (the S28 lesson: a stale cache line and the card DMA disagreed).

`nka_run` error codes: −10 open did not return `0x04390080` (no file/card); −11 header not read;
−12 header failed `header_ok`; −13 malloc/truncated file; −14 CRC; −15 bad relocation record;
0/the entry value — success.

The `app_task`: `STATE[2] = nka_run(...)`, `STATE[0] = 0`, `tk_exd_tsk()`. Creation per the S27
recipe: `T_CTSK` attr `0x41`, priority `0x26`, stack `0x4000`, name `"NKAAPP"`. A second call
while the app runs sets `STATE[1] = 1` and returns 1.

## 4. The `app_api_t` table (version 1, 108 bytes; flashed — cannot change without reflashing)

| Off | Field | Value | Class |
|---:|---|---|---|
| 0x00/0x04 | `version`/`size` | 1 / 0x6c | |
| 0x08/0x0c | `malloc`/`free` | `0x10172349`/`0x1017235b` | [CAM] |
| 0x10/0x14 | `memcpy`/`bzero` | `0x10172fb5`… see [`loader.c`](../apps/loader.c) | [CAM] |
| 0x18–0x20 | `cache_clean_inval`/`cache_clean`/`cache_inval` | `0x101db081/…011/…04d` | [CAM] |
| 0x24–0x34 | `tk_cre_tsk`/`tk_sta_tsk`/`tk_dly_tsk`/`tk_ext_tsk`/`tk_exd_tsk` | `0x10035fdc`/`0x10036444`/`0x10036094`/`0x100360e4`/`0x1005223c` | [CAM] |
| 0x38–0x48 | `file_path`/`file_open`/`file_read`/`file_write`/`file_close` | `0x102e3643`/`0x102e3647`/`0x102924cb`/`0x102924fb`/`0x102e36d3` | [CAM] |
| 0x4c | `settings_get` | `0x10172413` | [CAM] |
| 0x50 | `buttons` | `0xc25565e8` | [CAM] |
| 0x54 | `disp_lcd` | `0x20144000` | [QEMU]/[CAM] |
| 0x58/0x5c | `keymap`/`keymap_count` | `EXMCU_KEYMAP_Z50` (6 keys) | [CAM] |
| 0x60 | `log(const char*)` | writes the pointer into `STATE[3]` | [UNI] |
| 0x64 | `stop_request` | `0xd0395ee4` | [UNI] |
| 0x68 | `touch` | `0xc18171a4` | [CAM] |

Note: descriptor-based `file_read` is unused by the apps — the working read is `0x102e37b9` via
the context (`z50.h`). Everything beyond the table (time, file listing, sound, UI suspension,
whole-file save) — direct C2.60 addresses in the `z50.h`, `exclusive.h`, `z50_text.h`,
`z50_audio.h` headers (copies in `apps/`); no reflashing needed for them.

## 5. Build history (the loader and its environment)

| Build | File | What | Status |
|---|---|---|---|
| S136 | `EG1630W9.BIN` | frame-size menu (15 rows), both Open Gate rows | camera, works |
| S137 | `EG1630WA.BIN` | + OG row icons (flags `0x1201`, icons `0x818`/`0x817`) | camera, works |
| **S138** | `EG1630WB.BIN` | + the loader (+2332 B), the `Apps: SNAKE.NKA` row (16th, slot `0x3f`, id `0x2352`) | camera, works |
| S139 | `EG1630WC.BIN` | + LCD crop release after recording stop | not camera-verified |
| S140 | same firmware | Snake and NES as card files | camera, works |

Builders: `build_open_gate_s13x.py`, the loader code (copied here as `apps/loader.c`), the NKA
builder `build_nka.py` — described in **z50-open-gate** / **z50-firmware-re**. The Apps-row defect
and its candidate WO-A1 — [apps-row-white-field.md](apps-row-white-field.md) /
[wo-a1-early-label.md](wo-a1-early-label.md).

## 6. The "camera-less" mode (UI suspend/resume)

An app can suspend the UI tasks (`tk_sus_tsk 0x80180100` / `tk_rsm_tsk 0x80190100` — absent
from the Nikon firmware, function numbers derived from the kernel numbering; proven in QEMU,
works on the camera, S139/S140). The order: wait 300 ms → read the files → suspend the UI
(`APPIDLE`, `APPMENU`, `APPPLAY`, `APPLV`, `APPMSG`, `APPTHUMB`; save the layer frame ≈1 MB) →
work → restore the frame and resume in reverse order. Live view, sensor, recording, USB keep
running. Wrappers — `ui_suspend`/`ui_resume` in `apps/exclusive.h`.

## 7. Application rules (summary)

1. `tk_dly_tsk(ms)` in every loop pass; priority 0x26 is above many camera tasks.
2. Wait 300 ms first (the menu-row handler returns to its own task).
3. Read from the card only into `malloc` memory, `cache_clean_inval` before reading; after
   writing for the screen — `cache_clean`.
4. Large arrays in bss, not on the stack (16 KB).
5. Exit on MENU (wait for release) + a touch-screen escape exit.
6. The app entry may simply `return`; tasks it created must use `tk_ext_tsk`/`tk_exd_tsk`.
7. Do not write into the firmware image (read-only), sensor/recording registers, or persistent
   memory.
8. Save a log to the card **before** each risky step.
9. First step of any "does not start" diagnostics — the length and hash of the card file versus
   the build (HWPROBE 4 "did not run" because of a truncated `SNAKE.NKA` copy; the loader
   returned −13). USB diagnostics: `z50_nka_state.py` reads `STATE 0xd0395ee0` through FEE2
   (see **z50-firmware-re**).

What an app cannot do: start in photo mode (our gate; no native obstacle seen in the engine —
[HYP]); choose among several files (a single name; solved by ext-loader / the VDLAB RUN screen);
restart the camera (`tm_exit(-1)` untested); use the network directly (the network lives on the
ARM926).

## Provenance

- workspace: [`git\docs\06-apps-platform\01-nka-format-and-loader.md`](01-nka-format-and-loader.md) — the applications-platform
  chapter this document was adapted from.
- workspace: [`emulator\tools\`](https://github.com/n510z/z50-qemu-emulator/tree/main/workspace-2026-12-16/emulator/tools) — the series' builders (`build_open_gate_s13x.py`,
  `build_nka.py`).
- workspace: [`mv10\docs\07`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/07-APPS-AND-FIRMWARE-DEV-RU.md) — the older document with the historical "44 bytes" mistake
  (see § 2).
