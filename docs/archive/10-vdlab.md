# 10. VDLAB 2 — a laboratory application, a USB bridge and a full USB debugger (RAM writing, remote call)

[Русская версия](10-vdlab.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\10-VDLAB-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/10-VDLAB-RU.md), 2026-11-15.

Date: 2026-11-15 (V2; V1 of 2026-11-14 was closed after an external check; the camera session of 2026-11-15
tested S146 and found its last defect → S147-USBW). Evidence classes — as in
[`DEV-GUIDE-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/DEV-GUIDE-RU.md): [UNI] Unicorn test stand, [EMU] PC mock transport, [CAM] camera.

Components: the application **VDLAB 2** (video modes, an auto-ladder for the encoder maximum, launching an NKA from the card,
RAM tools, the **USB BRIDGE screen** — controlling the camera from a PC without manual figures), the firmware patch
**S147-USBW** (RAM writing FEE3 and a function call FEE4 over USB) and the PC console `z50_console.py`.
Everything is built in [`mv10/apps`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps); nothing outside `mv10` was changed.

## Camera session 2026-11-15 (S146 on the camera, VDLAB 2 with the USB screen open)

Checked on the camera [CAM]: the model/fw read; **the FEE7 identity 'UWS2' + gateway 1** (my dispatcher
0x94FD lives in the PTP task and answers — the FEE4/FEE7 channel works); the FEE1 magic of S70R intact (the S73 chain
untouched); the live mode table is read by FEE2 (3216×2160 30p, 180M on this camera); **the bridge
was detected** — the VDLAB 2 mailbox was found via the STATE[3] cell (0xC2AC3C88, magic 'VDL1'). What did not work:
the first FEE3 write — WPD accepts the data phase, but the transaction dies (HRESULT 0x802A0006), the bytes
do not arrive. The cause was found by disassembly: **slot +0xC of entry 0x94FE (0x1053D683) —
the transport's "receive completion"** — forwards the subcommand to a lookup in the subcommand table
(0x10347BF4 → 0x10347D70), returns 0 for an unknown code, and the transport aborts the transaction before
slot +0x14, where my handler sat. The stock F02E confirms the pipeline: begin (+0x10) returns 1,
+0xC is simply "received" (the stub 0x10328582 calls GET_RXBUF 0x10419810 / GET_RXLEN 0x10419824),
the copy is made by +0x14 (GET_RXBUF → ARM-memcpy 0x1017306C → SEND_RESP). S147 fixes exactly +0xC.

## 0. What the check of 2026-11-15 found and what was fixed (V1 → V2)

The external check found four blockers of V1; they were checked against the sources — **all four confirmed**,
plus a fifth one was found, our own:

| # | V1 defect | Check | Fix in V2 |
|---|---|---|---|
| 1 | FEE3 sat on entry No. 2 of the operations table = **0x94FF** (data FROM the camera); entry No. 1 = **0x94FE** (data TO the camera) was not patched → there was physically no writing over USB. FEE4/FEE5 hung on 0x94FF, and the console sent them via 0x94FD | table dump: rec0=0x94FD (begin 0x11e1591d, the S73 chain), rec1=0x94FE (stock 0x1053d693/99), rec2=0x94FF (S70R 0x11e13d69/99) | S146 patches **rec0 begin** (FEE4/FEE7) and **rec1 begin+data** (FEE3); rec2 is not touched at all. Behaviorally checked by test_usbwrite.py |
| 2 | The Thumb-bit test `lsls r0,#31; bcs` checked **bit 1**, not bit 0: an even address passed (a switch into ARM state), a correct Thumb one with bit 1 was rejected | Unicorn: 0x80000004 passed, 0x80000003 was rejected | `lsrs r0,#1; bcc parmfail` — now bit 0 exactly is checked |
| 3 | `call fn 0` was impossible: arg was chased through CHK with length 0, and CHK(addr,0) always refused | the CHK semantics from build_usb_debug_s69 | arg is not checked at all (it is just r0); the window is checked only for func |
| 4 | The console read the response as a flat tuple, but `z50_ptp.send()` returns `(код, кортеж_параметров)` with the status in `params[0]` → info/modes/call crashed, words/read returned empty | a mock camera with the exact transport semantics | the console was rewritten; test_usb_console.py — 15/15 on the mock |
| 5 | (our own, found by the V2 stand) `run_nka` read the header as 44 bytes and the CRC from offset 38; the real `nka_header_t` is **52 bytes, crc16 at +34** (38 landed in the task name) → RUN on the camera would always have returned −16 | app_api.h + test_vdlab RUN-via-bridge | the header is 52 bytes, the CRC from +34; the nested entry was checked (it returns 0x34) |

Also from the feedback: MODES now refuses APPLY/RESTORE on a foreign table layout; LADDER takes
the baseline BEFORE applying and latches only the CHANGED reading (camera log 2026-11-15:
`ENC PARAMS PTR = 0` at idle — the block keeps the previous session); PEEK/DUMP check the read window;
the hex editor is cancelled by a flag, not by the value 0xDEADBEEF; RUN restores and RE-SAVES the OSD
frame (restore frees the copy) and redraws the list; the S146 builder runs its dispatchers in
Unicorn (test_usbwrite.py) instead of only comparing bytes.

## 1. What was built and by what it was checked

| Component | Files | Check |
|---|---|---|
| VDLAB 2 | `apps/vdlab/vdlab.c` → `apps/out/vdlab/SNAKE.NKA` (15 976 bytes, sha `809985fb…`) | test_vdlab.py **10/10 [UNI]** |
| S147-USBW | `apps/fwpatch/build_usbwrite.py` → `apps/out/usbw/EG1630WH.BIN` (31 426 234 bytes, sha `2ffd2155…`, CRC remainder 0, exactly 4 words changed) | test_usbwrite.py **17/17 [UNI]**; the FEE7/FEE4 channel and the reads — [CAM] on S146 |
| PC console | [`apps/usb/z50_console.py`](../../tools/apps/usb/z50_console.py) | test_usb_console.py **15/15 [EMU]** (a mock camera) |

Camera: the log `E:\VDLAB.TXT` (2026-11-15) confirmed on S144 the launch of V1, the table search
(`TABLE VIEW CCA459CC` — the PA of this camera is 0xCCA00000), a clean exit; `PTR=0` at idle formed the basis
of the V2 ladder rule. FEE3/FEE4/FEE7 and the bridge have not yet been checked on the camera.

## 2. VDLAB 2 — screens

The menu: MODES / LADDER / RUN / RAM / **USB** / EXIT. The log of every operation — `A:\VDLAB.TXT`
(saved before every risky step). Exiting via MENU always removes the PRM1 hooks.

### 2.1 MODES — bitrate and GOP on the fly
The table `0x106459CC` (a RAM copy of the image), the groups 4K High / 4K Norm-Low / FHD High / FHD Norm-Low,
8…480 Mbit/s (average = 5/6), GOP KEEP/1/3/6/12/15/24/30/60, RESTORE, CARD SPEED 128 MiB.
APPLY/RESTORE refuse if `table_ok()` has not confirmed the stock layout. It takes effect from the
next recording start.

### 2.2 LADDER — the automatic encoder maximum
The sizes: 3840×2160, 3584×2304, 3072×2688, 3328×2480, 3456×2304, 3216×2160. For each:
the baseline BEFORE applying → APPLY (PRM1 `0xD038C000`) → "record ~5 s, press OK"; only a
reading DIFFERENT from the baseline is latched (a stale session does not count). OK accepts, ▶
skips, MENU stops. The result "MAX VIDEO: W×H". Requires a selected OG size.

### 2.3 RUN — programs from the card
Our own NKA1 loader (a 52-byte header, CRC-16/XMODEM from +34, relocations, bss, cache
clean-invalidate, a call with the same `app_api_t`, freeing after return). After a nested
program the OSD frame is restored and re-saved. It also works via the bridge (BR_RUN).

### 2.4 RAM — memory tools
PEEK (4 words, the read window: the image + RAM), DUMP 64 KiB to `A:\RAM_XXXXXXXX.BIN` (the window is checked
in full), POKE (the window `0x80000000..0xD1000000` or the writable mode table; `dsb` +
`cache_clean`, everything into the log). Hex editor: any 32-bit value can be entered, MENU — cancellation by a flag.

### 2.5 USB BRIDGE — control from a PC (the main novelty)
The screen arms the mailbox in the heap and publishes its address in the free STATE[3] cell of the NKA
loader (`0xD0395EEC`, the S144 manifest: [0] run, [1] stop, [2] result, [3] log — while the application is running,
the slot is ours). The mailbox: magic 'VDL1', seq/ack, a command, 4 arguments, a status, 4 results, 0x600 bytes
of data. The application polls the mailbox every 50 ms (cache_inval — another core writes FEE3), executes
the command **in the application's task** (safe for the screen/files/settings) and answers. MENU — stop,
the cell and magic are zeroed, the mailbox is freed. The S146-USBW firmware is required (a write into the mailbox = FEE3).

Commands: IDENT, LIVE (the live encoder parameters), PEEK/POKE, GROUP (the bitrate/GOP of a group), LADDER
(a size or off), TABLE (30 rows), RUN (an 8.3 name), LOG (the log tail), INFO, READ, WRITE (the
POKE window, word by word), SETTING (reading a setting). Everything is duplicated into `A:\VDLAB.TXT`.

## 3. S147-USBW — RAM writing and a call over USB

The basis — an exact S144 image from the camera (its manifest keeps the debug-layout of S70R). Exactly
**four words** of the operations table are changed (S146 = three words without the slot +0xC — it did
not work on the camera, see the session above):

| Slot | Was | Became | What is there |
|---|---|---|---|
| rec0 (0x94FD) begin +0x10 | 0x11e1591d (the S73 chain) | `fd_begin2` | **FEE4** call(func=param2 Thumb, arg=param3) in the PTP task, the return value in the response; **FEE7** identification (the magic 'UWS2' + the gateway, without a gateway); everything else (FEE1/FEE2, the FEE3-override of S73, FEE5/FEE6) — to the previous chain. **[CAM]** the channel works |
| rec1 (0x94FE) begin +0x10 | 0x1053d693 (stock) | `fe_begin2` | **FEE3**: a check of the gateway (setting 0x158e==1) + of the write window + of the length ≤0x8000, a return of 1 = accept the reception (like the begin of F02E) |
| rec1 (0x94FE) **+0xC** rxc | 0x1053d683 (stock) | `fe_rxc2` | **S147**: "the reception is consumed", `movs r0,#1` — without this the transport aborts the transaction (found on the camera); the stock (F02E) — to the previous vendor 0x1053D682 |
| rec1 (0x94FE) data +0x14 | 0x1053d699 (stock) | `fe_data2` | **FEE3** data phase: REPEATED validation (the S70R lesson), GET_RXBUF (0x10419810), a copy by ARM-memcpy **0x1017306C** (the one the stock F02E itself uses), `dsb sy` + `cache_clean` (the lessons of S28/S150), the response SEND_RESP; the stock F02E (file loading) — to the previous handlers |

rec2 (0x94FF) is not touched: FEE0/FEE1/FEE2 work as in S144/S70R byte for byte.

The write window (FEE3): RAM `0x80000000..0xD1000000` (the main RAM, the RAM copy of the image with the mode
table — on this camera PA 0xCCA459CC, the PRM1 block, the heap). The call window (FEE4 func): the image
`0x10020000..0x12000000` + the same RAM — firmware functions can be called too; arg is not checked.
Identity: FEE7 → the magic `0x32535755` ('UWS2'), the gateway value; FEE1 still answers
with the S70R magic (0x53373052) from the S73 chain — by it one can see that the old channel is intact.

## 4. The PC console `apps/usb/z50_console.py`

The transport — [`emulator/tools/z50_usb/z50_ptp.py`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/tools/z50_usb/z50_ptp.py) (Windows WPD, unchanged). Response parsing
was fixed: `send()`/`write()` → `(код, параметры)`, the status in `params[0]`, the words in `params[1:5]`.

```
python -B z50_console.py status      # EVERYTHING AT ONCE: the model, both builds, the bridge, OG, live parameters
python -B z50_console.py words 106459CC 28        # memory words (FEE2)
python -B z50_console.py read C180A7E8 1000 out.bin [--bulk]
python -B z50_console.py write D038CBE0 hex:000F0F00 --yes   # FEE3, ≤32 KiB per request
python -B z50_console.py call 10172348 5 --yes                # FEE4 (bit 0 = Thumb)
python -B z50_console.py modes                   # the live mode table

python -B z50_console.py bident | binfo | blive | bpeek ADDR | bsetting 158E
python -B z50_console.py bgroup 0 200            # 4K HIGH = 200 Mbit/s
python -B z50_console.py bladder 3840 2160 --yes # apply the size; bladder off — remove
python -B z50_console.py btable | brun TEST.NKA --yes | blog
python -B z50_console.py bread ADDR LEN [out.bin] | bwrite ADDR hex:... --yes
```

The user scenario: power the camera on in video mode → the Apps application → VDLAB 2 → the USB item →
plug in the cable → on the PC `status` — the camera is visible and controllable. All dangerous commands require `--yes`.

## 5. What was checked by what

- **VDLAB 2 [UNI] test_vdlab.py 10/10**: the exit 0x600d by the scenario; the accessible table + the stock
  layout; APPLY 4K High = 200/166 Mbit/s on rows 0/2/4; PRM1 removed at exit; the ladder:
  the baseline 3216×2160 NOT latched, the changed 3840×2160 accepted, MAX in the log; bridge IDENT
  (magic, version 2), PEEK, TABLE (840 bytes, row 0 = the PA of the table), RUN of a nested NKA (the entry
  returned 0x34, the OSD restored), the cell cleared and the mailbox freed at exit.
- **S147-USBW [UNI] test_usbwrite.py 17/17**: a rebuild = the artifact, exactly 4 words of the body changed;
  an even func refused (the payload was not executed), an odd one with arg 0 executed and returned a value;
  func in the image window with arg 0x1234; func outside the windows refused; the FEE7 identity; FEE1 and a short
  container go to the S73 chain; F02E — to the stock handlers of begin and +0xC; **FEE3 rxc: a return of 1, no
  response and no side effects**; begin: RAM→1 without a response, an image VA → 0x201D, the gateway → 0xA001,
  a length of 0/greater than 0x8000 → 0x201D; the data phase: the copy from the receive buffer lands in the target (word for word),
  cache_clean(addr,len), the response OK; a change of the gateway/window between phases — a refusal without memcpy. Entry No. 2
  (0x94FF) is not changed. **[CAM]** on S146 the following were checked: the FEE7 response, the liveness of the FEE1/FEE2 reads and
  the bridge detection; the FEE3 channel — I am waiting for the S147 firmware.
- **The console [EMU] test_usb_console.py 15/15**: info, words, modes (30 rows), read to a file and --bulk,
  write with --yes and a read-back, call, all the bridge commands, the status pipeline, the absence of the bridge —
  a tidy error.
- NOT checked on the camera: FEE3/FEE4/FEE7, the bridge, the USB screen. Rollback — powering the camera
  off; firmware rollback — reflashing S144/the stock.

## 6. The order of the first experiments on the camera

1. **Without flashing**: SNAKE.NKA (VDLAB 2) onto the card → Apps → run MODES (APPLY → recording),
   LADDER over the sizes, RAM PEEK/DUMP; send back `A:\VDLAB.TXT`.
2. **Flash S146-USBW** (`EG1630WG.BIN`): `info` (both magics) → `words 106459CC 28` →
   `write` of one word into a safe cell (for example the PRM1 tail) → `words` again.
3. **Bridge**: VDLAB 2 → USB → the cable → `status` → `bident`/`binfo`/`modes`/`bgroup 0 200` →
   recording on the camera → `blive` → `bladder 3840 2160 --yes` → recording → `blive` → `blog`.
4. **FEE4** — last and only with a payload written by FEE3 (or a firmware function from the image
   window with a known-safe r0).

## 7. Risks

- FEE3/FEE4 — the first write over USB in the project: the window and the gateway limit the damage, but a write into an occupied
  area may bring down the task/camera before power-off.
- FEE4 executes code in the PTP task: the task stack was not measured; the payload must be short and
  end with `bx lr`.
- Returning a response from the data phase of 0x94FE — a [STATIC] hypothesis from the image (the stock F02E sends the response the same way);
  if the camera answers differently, this will be seen immediately on the first `write`.
- The live encoder parameters (ptr[0]/ptr[1] = W/H) — a hypothesis from a single session: the ladder writes
  8 words of the block into the log and is protected by the rule "only a change from the baseline".
- The bridge cell STATE[3] is occupied only while VDLAB 2 is running; outside the application it belongs again
  to the loader (it writes the pointer of the log line there before/after the launch).
