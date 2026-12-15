# BTSCAN — a trial of "Bluetooth device search" on the Nikon Z50 (C2.60)

[Русская версия](apps-dev-log.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\apps\README-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/apps/README-RU.md), 2026-11-13.

Tags (the tags of the original are given in Latin form): [U] / [execution in Unicorn] — executed in the Unicorn emulator; [М] — checked on a model only (stand/mock without camera code); [S] — established by static analysis of the firmware code (disassembly/decompiled code); [S + стенд] — from static code analysis and a test-stand check; [К] — verified on a real camera.

Date: 2026-11-13. Status: **v5 on the camera 2026-11-13: Bluetooth is enabled from the application, the search finds the 8BitDo Pro 2. v6 on the camera: pairing did not start (the ▶ press never reached the trial). v7 — pairing by itself and via OK — built and checked on the test stand, not run on the camera.** Buttons — not done.

The NKA application calls stock firmware functions that the camera itself does not use
(analysis — [`../ARM926-BT-LAB-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/ARM926-BT-LAB-RU.md), sections 6–7): device search, event reception, name request.
The goal of the trial is to find out whether the search works on a real camera and whether it sees the 8BitDo Pro 2 gamepad.

## Files
| File | What it is |
|---|---|
| [`btscan/btscan.c`](../../tools/apps/btscan/btscan.c) | source |
| [`build_btscan.py`](../../tools/apps/build_btscan.py) | build (uses [`emulator/tools/build_nka.py`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/tools/build_nka.py) read-only) |
| [`test_btscan.py`](../../tools/apps/test_btscan.py) | Unicorn test stand |
| `out/BTSCAN.NKA` | application v7, 8328 bytes, sha256 `164a6eeb…ac51fcbf` |
| `out/card/SNAKE.NKA` | the same file under the name the camera loader expects |
| `out/btscan-screen.png`, `out/btscan-test.json` | screen capture and stand report |

Build and check:
```
python build_btscan.py
python -I test_btscan.py <workspace>/emulator/firmware/extracted/z50-eg-stock.bin out/BTSCAN.NKA out/btscan-screen.png out/btscan-test.json
```

## What is checked on the stand
Real firmware code is executed: registration of the handlers `0x102fa2ca`, `CAM_Inquiry 0x102fa50a`,
`CAM_GetRemoteName 0x102fa544`, command wrappers, event dispatcher `0x102fa2dc`. Only the
send to the ARM926 (`0x1030b402` → "accepted"), the mutex and the ARM926 itself are replaced by the model (the stand "finds" two devices).
Eleven checks passed (v2, Bluetooth off in the menu):
- the application itself requested starting classic Bluetooth (`{1,0,0,0,0,0}`, waiting for the result) before the first command;
- on exit the handlers were removed first, then the stop request `{1,0}` was sent and its completion awaited;
- command 14 went out on channel 2 with the arguments (8, 20), expected answer `0x100e`;
- two `0x4006` events were parsed into a list (name, address, class, signal level), `0x4007` ended the search;
- on the ▶ button command 16 went out with a pointer to the address `00:00:00:00:00:00`, the `0x4008` event delivered the name;
- on exit the handlers were removed (the table cells zeroed), the log written to a file.

The stand does **not** check: real transfer to the ARM926, the Bluetooth stack, the radio, stopping the camera interface
(there is no task table in the stand), the device record format on a real camera.

## Running on the camera
1. Bluetooth in the camera menu does **not** need to be enabled (v2). If the stack is not running, the application itself sends the stock request
   to the Bluetooth service "start classic Bluetooth" — the same one the firmware issues before its own SPP transfer
   (`0x102e77b0`, call in the firmware `0x102e97ea`), and on exit sends "stop" (`0x102e77f8`). On the screen
   `ON=1`. Pairing with a phone and the "Start pairing" menu item are not needed for the trial.
2. Save your own `SNAKE.NKA` from the card, put `out/card/SNAKE.NKA` on the card.
3. Gamepad: switch it off, then hold **B + Start** (Android mode, classic Bluetooth), then the pairing button
   for 3 seconds — the indicators will start running. The **X + Start** mode is no good for the first experiment: in it the gamepad
   may not answer a general search.
4. Video mode → menu → "Apps". The search starts by itself and runs for about 10 seconds.
5. Buttons: **OK** — search again, **▲▼** — selection, **▶** — request the name of the selected device,
   **MENU** or a touch of the screen — exit.

### What is on the screen
```
STACK=1 RET=2 PEND=FFFF      STACK — the stack is running; RET — the answer to a command; PEND — the expected answer (FFFF = none)
DONE ST=0000 N=2 EV=2        ST — completion status; N — devices in the list; EV — events received
>8BITDO PRO 2
 00:00:00:00:00:00 002508 -48      address, device class, signal level
```
`RET`: 2 — command accepted, 1 — stack not running, 0x12 (18) — bad argument. `ON=1` — the stack was started by the application.

### What to send after the experiment
The file **`A:\BTSCAN.TXT`** from the card. It contains all the steps, return codes and the first 48 bytes of each device record.
The file is written **before** every risky call, so the last line shows where it stopped.

## Risks
- **Starting the stack may not return** (v2): the request waits for the service's answer. In the stand the service itself, the chip power-on
  and the ARM926 loading are not executed — only the camera will check that. The last log line would then be
  `call BluetoothService start (classic)`. The name buffer pointer (`name buffer pointer`) is also written to the log: if it
  is zero, the start may end with an error (`start ret=0`).
- **The call may not return** if the ARM926 does not answer. Then the application task hangs until the camera is switched off.
  The camera interface is stopped only after the first call returns, so the camera should remain
  controllable; the last log line will be `call CAM_Inquiry`.
- If the "accepted" answer (`0x100e`) does not come, the Bluetooth layer on the main processor will remain with a held
  mutex — the stock SnapBridge connection may not work until the camera is rebooted (`PEND` not `FFFF`).
- The device record pointer comes from ARM926 memory; the application copies it only if the address lies within
  `0xC0000000..0xD0000000`. If the camera returns something else — the list will be empty while `EV` is greater than zero.
- Nothing is written to camera memory or to flash; after a reboot everything is as it was.

## What the trial does not do
Pairing and receiving the gamepad buttons. Those are the next steps: pairing — the stock events `0x4002/0x4005` and the command
`SSPCONFIRM`; buttons — the HID channels (L2CAP 0x11/0x13), which the camera stack does not have and which will have to be added into the
ARM926 block.

## Camera experiment, v2 (2026-11-13) — `../evidence/camera/btscan-v2-2026-11-13.txt`
```
start ret=1          the service started classic Bluetooth (chip power, CAM_Init) — works
inquiry ret=2        command 14 reached the ARM926 and was accepted
TIMEOUT, events=0    in 26 s neither devices nor "search finished" arrived
```
What this means. "Accepted" is only queueing into the stack. The real result the stack puts into the reply
event `0x100e` (ARM926 search function `0xc104c48a`): 2 — the search started, `0x16` — the stack or the radio is not ready yet,
`0x12` — bad argument. v2 did not read this answer. Since not even "search finished" arrived, the search, most likely,
never started — the probable reason is `0x16`: after power-on v2 waited only 0.3 s, and the chip after power is applied
loads its firmware. This is an assumption; v3 will check it.
Along with that: the flag `0xC1241104` cannot be read from the main processor — the ARM926 memory `0xC1000000…0xC15FFFFF` is
cached on its side (page table `0xc1238000`), the main processor sees a stale value. v3 does not use the flag.

## What was changed in v3
- **The search does not stop**: the next one starts right after the previous one ends; a refusal is repeated after a second.
  The device list is not reset, identical addresses are not duplicated.
- After the stack is started, a 2 s pause.
- The answer to every command is written: on screen `ANS=100E:0002` (answer code : status), in the file lines `msg …`.
- All free events `0x40xx` are listened to — everything the ARM926 sends will get into the file.
- ▶ (name): the search is cancelled first, resumed after the answer. The OK button is gone.

### v3 screen
```
RET=2 ANS=100E:0002 ON=1     RET — queued; ANS — the stack's answer (0002 searching, 0016 not ready, 0012 argument)
SCANNING 3S #5 N=1 EV=9      state, seconds, search number, devices, messages from the ARM926
```
If `ANS` stays `0000:0000` — reply events do not reach the application at all; if `100E:0016` and it does not change within a
minute — the stack does not reach readiness with this way of enabling it, and one has to analyze what it lacks.

## Camera experiment, v3 (2026-11-13) — `../evidence/camera/btscan-v3-2026-11-13.txt`
```
start ret=1
scan 1..12  ret=2      every search command accepted
 msg 100E p1=00000016  and to each one the stack answered 0x16
```
The assumption from the v2 analysis was confirmed, the pause did not help. `0x16` is returned by the ARM926 search function
`0xc104c48a` when in the stack context `0xc1240f18` the field `+0xc` (open transport) is not greater than zero or the field `+0x10` is not equal to 1.
Both fields are set only by `CAM_Init` (`0xc104bc62`): `+0xc` — the result of `0xc103c2c4`, `+0x10 = 1` — after the
radio answered the initialization (waiting up to 10 s, bit 22 in `+0x14`). So **CAM_Init did not complete successfully
on the camera** (or was not called).

Why the trial did not see this: `start ret=1` means nothing. The service (`0x102e77b0` without a callback) waits for completion
and always returns 1 — its internal callback `0x102e76cf` receives a pointer to the result but checks the pointer itself.
The real result lies behind this pointer: `callback(0x040b0002, &ok)` (`0x102e7d82`).

What starting classic Bluetooth does (`0x102ec522` → `0x102ec70a` → `0x102ec786`):
1. pin configuration (`0x102ebf94`), pin `[0xc18171ec+0x10] = 1`;
2. power request `0x102ec05c(1)`, a 50 ms pause;
3. opening the UART to the chip — channel 3, command 0, speed 3 000 000 (`0x102ec10c` → `0x102fa1dc`); on refusal up to three attempts;
4. `CAM_Init` (answer `0x1000`), then two more commands (`0x102fa3c0`, `0x102fa95e`); the status of each step the service puts into
   `0xc1f96b8c` (code, p1, p2) and stops at a non-zero p1.
Bit 0 in `0xc18171ec` ("classic started") is set even if step 4 failed.

The trial's request coincides with the firmware's own request (`0x102e97ea`: `{1, 0}`, the rest zeros). There is one difference: the firmware
asks for classic when LE is already running (the SnapBridge connection). LE is started differently: a separate pin is raised
(`0x102ec68e(1)`, pin 0xa0), the power and the channel 3 UART are not touched. Perhaps classic needs that pin too —
this is an assumption, v4 will check it.

## What was changed in v4
- Start with a callback: the real result goes to the log (`ok=`), the start time (`ms=`), the service state
  (`svc flags`, `power`) and the last answer of the initialization step (`last init answer=1000 p1=…`).
- Three methods in turn, until the first success: **A** — classic only (like v3); **C** — LE first, then classic
  (as the camera does); **B** — both in one request. Between the methods — a stop.
- On screen instead of `ON=1` — `ST=C1`: the method letter and the result (1 — the stack is running, 0 — no method worked).
- On exit the stop `{1, le}`; if the service callback is still ours — it is zeroed manually.

Stand: 16 checks passed (model: method A refuses, C works). The service itself, the power, the UART and CAM_Init
the stand does not execute.

### Running v4
As before, but **up to a minute may pass before the screen appears** (each failing method waits for the radio's answer).
Do not touch the camera during that time. Then: `ANS=100E:0002` and `SCANNING` — the search is running. Exiting via MENU is mandatory —
otherwise Bluetooth stays enabled until the camera is switched off, and the log stays incomplete.

## Camera experiment, v4 (2026-11-13) — `../evidence/camera/btscan-v4-2026-11-13.txt`
```
start A: classic only     ok=0 ms=808   svc flags=00  last init answer=0000
start C1: LE only         ok=0 ms=404   svc flags=02  last init answer=7000 p1=1
start C2: classic on LE   ok=0 ms=808   svc flags=02
start B: both             ok=0 ms=1212
```
- Classic: the "started" bit is not set and there is no `0x1000` answer — **it never reached CAM_Init**. Three times in a row the
  opening of the UART to the chip failed (channel 3, command 0, `0x102ec10c`); 808 ms is three attempts.
- LE: the initialization command arrived, the ARM926 answered `0x7000` with status 1 — refusal.
- Methods A, B, C are equivalent: the guess about the LE pin is wrong.

The reason, from the firmware code: before any start the camera sends the service **operation 0 with mode 0** (`0x102e762c(&mode, cb)`,
called by `0x102e879e`, firmware calls `0x102a3308…0x102a342c`). On it the Bluetooth task (`0x102ec5dc` → `0x102ec158`)
asks the system listener to bring the module up (codes 4 and 1), waits for confirmation and remembers the time in `0xc1817214`.
The start handler then waits out 300 ms from that mark (`0x102ec54c`). The trial did not perform this operation.
What exactly the listener enables (`0x102465c0`, state `0xc2556618`) — not analyzed.

## What was changed in v5
- As the first step — `prepare: BluetoothService mode 0` with the callback `(0x040b0001, &ok)`; the result, the time and
  the `prepare stamp` mark go to the log.
- Then as in v4: methods A, C, B until the first success.
- On exit the mode is not restored (mode 1 in the firmware sets "sleep" flags in three modules — side effects not
  analyzed). After the experiment switch the camera off and on.

Stand: 17 checks passed (model: the start succeeds only after preparation). The listener, the power, the UART and
CAM_Init the stand does not execute — whether the preparation works only the camera will show.

## Camera experiment, v5 (2026-11-13) — `../evidence/camera/btscan-v5-2026-11-13.txt` — SEARCH WORKS
```
prepare: mode 0         ok=1   (bringing the module up — that was exactly what was missing)
start A: classic only   ok=1   svc flags=01, last init answer=2000, ARM926 ready=1
scan 1..6               100E:0002, 4006, 4007 — the gamepad was found
dev0: 8BitDo Pro 2  00:00:00:00:00:00  class 002508 (gamepad)  RSSI -77
scan 7                  the gamepad left pairing mode — not found
```
The log is cut off after scan 7 (no `leaving`/`exit`) — the trial did not exit via MENU; Bluetooth stayed enabled until
the camera was switched off.

## What is next (before an emulator with a gamepad)
1. **Connection and pairing.** The camera stack has `QUERYSDP` (command 19), `SSPCONFIRM`, `SETPIN`, the key base
   `SETDDB/QUERYDDB`, the events `0x4002` (confirmation request) and `0x4005` (pairing finished). An SDP request to the gamepad
   will check that the camera can connect to it and will show its HID record.
2. **Receiving the buttons (HID).** Among the 115 commands there is no "open L2CAP channel" command; there is no HID host in the stack. Channels 0x11/0x13
   are registrable (checked on the stand), but opening them and parsing the reports will have to be done by our own code on the ARM926.
3. **Passing the buttons to the NES emulator** on the main processor.

## v6 — connection and pairing (▶ on the selected device)
As the firmware itself does it (pairing with a phone, `0x102e5600…0x102e6480`): security mode
`SETSECURITY(1,1)` (`0x102e6466`); on the `0x4002` CONFIRM_REQ event — `SSPCONFIRM(p1 of the event, 1)` (`0x102e5666`);
after pairing — the service query `QUERYSDP(address)` (`0x102e56aa`). The trial does the same, but to the gamepad first.

| Function (Thumb) | Command | Answer | Arguments |
|---|---|---|---|
| `0x102fa59d` QUERYSDP | 19 | `0x1013` | pointer to the 6 address bytes in written order (`E4 17 D8 …`), the ARM926 swaps them itself |
| `0x102fa441` SETSECURITY | 8 | `0x1008` | mode 0..3, flag (firmware: 1, 1) |
| `0x102fa4a5` SSPCONFIRM | 11 | `0x100b` | p1 of the 0x4002 event, 1 = yes |
| event `0x400a` QUERY_COMPLETE | | | p1 — status (0 = success), p2 — bits of the found services |
| event `0x4005` PAIRING_COMPLETE | | | p1 — device, p2 low 16 bits — status (0 = success) |
The event cell number = `code & 0xf` + the group start (`0x102fb03a`): 0x4002 → 2, 0x4005 → 5, 0x400a → 10, 0x400b → 11.

The ▶ sequence: cancel the search → attempt 1: `QUERYSDP` only (a check that the camera connects at all) →
if there was no pairing: attempt 2: `SETSECURITY(1,1)` + `QUERYSDP` → attempt 3: `SETSECURITY(3,1)` + `QUERYSDP`.
Every `0x4002` is confirmed with "yes". An attempt ends with the `0x400a` event or after 40 s. Then the search resumes.

The firmware handler `0x102e6a8b` of the events 0x4002/0x4005/0x400a/0x400b is replaced for the duration of the trial and restored on exit.
Therefore the camera does **not** keep the pairing key (the 0x400b DDB_UPDATE event does not reach the firmware).

Screen — the bottom line: `TRY2 CF=1 PR=1:0000 SDP=2:0000` — the attempt number, confirmation requests, pairings:status
of the last one, service queries:status. The line is yellow — pairing succeeded.

Stand: 19 checks (model: the first attempt without pairing, the second — confirmation request, pairing, services).
What the stand does not check: the real radio, the gamepad's answer, the meaning of the SETSECURITY modes 0..3 (analyzed only from the code
`0xc104c292`: mode → `0xc1049402(mode, 4)`, flag → codes 0x79/0x7a/0x7c/0x7d).

### Running v6
1. Switch the camera off and on. Put `out/card/SNAKE.NKA` on the card.
2. Gamepad: switch off, **B + Start**, then the pairing button for 3 s. The pairing mode of the gamepad lasts about a minute,
   so first start "Apps", wait for the screen, **then** enable pairing on the gamepad.
3. Wait for the line `8BITDO PRO 2`, press **▶**. Wait up to two minutes (up to three attempts of 40 s).
4. Exit via **MENU**, switch the camera off and on, send `A:\BTSCAN.TXT`.

What to watch: `QUERYSDP ret=2 answer=1013:2` — the connection has started; `attempt end: sdp=1 status=…` — the gamepad's answer;
`CONFIRM_REQ` and `paired=1 pair status=00000000` — the pairing went through.

## Camera experiment, v6 (2026-11-13) — `../evidence/camera/btscan-v6-2026-11-13.txt`
The gamepad was found six times, then an exit via MENU. There are no `connect attempt` lines — pairing never started: the ▶ press
did not reach the trial (or ▶ was not pressed; v6 did not record presses). The exit via MENU works, the Bluetooth shutdown too.

## v7 — pairing without buttons
- The first found **gamepad** (device class: major class 5, "peripheral") pairs **by itself**, once,
  as soon as the current search finishes.
- **OK** or **▶** — pair the selected device once more.
- Every press is written to the log (`key=0x…`: 0x10 — OK, 0x08 — ▶, 0x20 — MENU).
- Stand: 21 checks, including "pairing without a press" and "a repeat via OK".

### Running v7
1. Switch the camera off and on, put `out/card/SNAKE.NKA` on the card.
2. Start "Apps", wait for the screen, **then** on the gamepad: switch off, B + Start, the pairing button for 3 s.
3. Do not press anything. When `8BITDO PRO 2` appears, the trial starts pairing by itself — the bottom line `TRY1 …`.
   Wait up to two minutes. A yellow bottom line — the pairing went through.
4. If the gamepad stopped blinking before everything was over — enable pairing on it again and press **OK**.
5. Exit via **MENU**, switch the camera off and on, send `A:\BTSCAN.TXT`.

## Camera experiment, v7 (2026-11-13) — `../evidence/camera/btscan-v7-2026-11-13.txt`
```
auto pair: gamepad found
attempt 1  QUERYSDP → 1013:2, 400A status=0          the camera CONNECTED to the gamepad, the service query went through
           400E LINK_DISCONNECT p1=C13B8E90 p2=8      the link was dropped, reason 8
attempt 2  SETSECURITY(1,1) → 1008:0, QUERYSDP → 400A status=0004000F
attempt 3  SETSECURITY(3,1) → 1008:0, QUERYSDP → 400A status=0004000F
```
Conclusions:
- The camera's outgoing connection to the gamepad **works** (the ACL + SDP link).
- A service query does not require pairing, so `0x4002`/`0x4005` did not come. Pairing should start when the
  HID channels (L2CAP 0x11/0x13), which the gamepad protects, are opened — the stack does not do that itself.
- After the drop the gamepad does not answer new connections: `0x0004000F`, the high part 0x04 — by the HCI error code this is
  a Page Timeout (a conclusion from the value, not verified). Most likely the gamepad left pairing mode. **Every new
  attempt must begin with another Pair on the gamepad.**
- `SETSECURITY` answers 0 (executed immediately), not 2.
- The camera switched itself off by auto power-off before the trial was exited (the log has no `leaving`). Turn the auto power-off off in the menu.

## A finished NES emulator with a gamepad — build S145
In `emulator` an NES with gamepad reception is already built: an HID host is appended into the ARM926 memory (`tools/nka/bt/hidh926.c`,
`btpad.h`, `padmap.h`; analysis in [`emulator/docs/research/BT-GAMEPAD-RU.md`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/docs/research/BT-GAMEPAD-RU.md)). It uses what was found here (the mode 0 preparation,
the classic start, the search) and opens the HID channels 0x11/0x13 itself. Not checked on the camera.
Card copy: `out/nes-s145/SNAKE.NKA` (SHA-256 `d4018d39…6e27e50e5`), instructions in `out/nes-s145/README-RU.txt`.
From the v7 experiment for it: connect while the gamepad is in pairing mode; after a failure — Pair on the gamepad again.

## NES S146 — the emulator with a gamepad based on the BTSCAN trials (2026-11-13)
The user ran S145 — no connection, no logs on the card (`NES.CFG`: Bluetooth enabled, no gamepad selected).
S146 = a copy of the S145 sources (`nes146/nes`, `nes146/nes/bt`; the ARM926 code `hidh926_blob.h` unchanged) + fixes:
- the `A:\BTPAD.TXT` log is saved before the code is installed into the ARM926, before the start, before the STATUS command, before
  the connection and once a second while something is being added;
- the events `0x4002/0x4005/0x400a/0x400d/0x400e` go to the log (confirmation, pairing, SDP, link up/down);
  the firmware handlers are saved and restored;
- after SEARCH the first found gamepad (major class 5) connects without presses;
- after a failure — the yellow hint `NO ANSWER: PRESS PAIR 3 S AGAIN` (a conclusion of BTSCAN v7).
Build `python build_nes146.py` → `out/nes146/SNAKE.NKA`; stand `python -B test_nes146.py` (the S145 stand from
[`emulator/emulator/test_apps_s145.py`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/emulator/test_apps_s145.py) on this build + an auto-connect test): 5 passed, manual selection skipped.
Instructions — `out/nes146/README-RU.txt`. Not checked on the camera.

What is not solved: the gamepad itself will start the pairing when the camera opens its HID channel 0x11 (this is what devices
Bluetooth 2.1+ do) — this is an assumption. The camera's `SETSECURITY` sets the input/output capabilities (`0xc1080da0` writes the mode
into byte +6 of the common structure, `0xc1080d78` — 4 into +7), not the protection level, so v7 could not call the pairing with it.

## NES S147 — installation into a running ARM926 (2026-11-13)
Camera, S146 (`../evidence/camera/nes146-btpad-2026-11-13.txt`): `arm926 reset=00000000` right after power-on
with Bluetooth off → `install -1` (the refusal "the ARM926 is running"), the connection was not reached. So the ARM926 of
the camera is always running, and the S145 installation "while it is held in reset" is impossible.
S147 (`btpad.h`, `bp_install`): if the ARM926 is running — the HIDH926 image is written into the zeroed area `0xc1235d00…0xc1237fff`
(nobody reads it, it is not in the ARM926 cache), then one aligned word of the table `0xc110a420` (atomically).
The 566 stack log calls are not touched (two halfwords in running code cannot be replaced atomically) — there is no stack log.
The installation is after the stock Bluetooth start; a STATUS answer is counted only if the HIDH926 command counter grows
(the old table word may remain in the ARM926 D-cache), up to 12 attempts 0.7 s apart; the table word is checked and
restored if it has become the stock one. If the ARM926 is halted — the former S145 path.
Stand `python -B test_nes147.py`: `S147Live` (the ARM926 runs from the beginning, the first 1–2 commands go to the stock
handler) — 2/2; `S145OnS147` — 3 passed, 2 replaced. File `out/nes147/SNAKE.NKA`
(SHA-256 `15994e51…e304c9be24`). Not checked on the camera.

## NES S148 (2026-11-13)
Camera, S147: "does not boot at all". The reason (probable, no log): with `BLUETOOTH ON` in `NES.CFG` S145–S147
start Bluetooth and the code installation before showing the screen (`nes_main`, before `ui_suspend`) — with STATUS retries for up to ~40 s
of black screen. S148: the Bluetooth start after the screen, with a message.
Also found: the stock `CAM_SetDebugMode` (`0xc108dfa6` → `0xc104c308(x)`: x ≠ 0 → `0xc104942c(1)`, the debug
mode of the stack; x = 0 → `0xc104942c(0)`). While the ARM926 sees the old table word in the cache, the S147 commands (1, 2, 3) went
there. S148: `BT_DEBUGMODE(0)`, HIDH926 takes the operation number from the command line (`hidh926.c`, rebuilt by
`build_hidh148.py` into `nes146/nes/bt/hidh926_blob.h`, the entry the same `0xc123723d`).
Stand `python -B test_nes148.py`: 4 passed, 3 replaced. File `out/nes148/SNAKE.NKA`
(SHA-256 `f30556b5…cc76472c92`). Not checked on the camera.

## NES S149 and S150 — error 301: "mcr p15" in user mode (2026-11-14)
S149: a command without an answer is the last one (the application does not hang, `FAILURE 301`, the screen `BT CPU SILENT`); the entry into HIDH926
invalidated the cache of the area with the `mcr p15` command. Camera (`../evidence/camera/nes149-btpad-2026-11-14.txt`): `install 3`,
`cmd 3 ret=2 NO ANSWER`, `hidh step=0`, the table word in place.

The reason [UNI]: the ARM926 kernel tasks run in user mode (CPSR `0x10`; starting the stock block
from the reset vector: 3.8 million commands in mode `0x10`, kernel calls via `svc`). `mcr p15` there is an undefined command:
the stack task crashes on the very first cache command. In S148 it is `line_clean` in `stage/publish`, in S149 — also the loop at the entry.
The stands before S149 executed HIDH926 in privileged mode and did not see the error.

The kernel calls for the cache (the `svc` handler `0xc11035f0`, number − 6 → table `0xc1103620`; `r0` = address, `r1` = bytes,
both preserved): 6 — return the interrupt mask, 7 — disable interrupts, 8 — invalidate the whole data cache,
9/10 — clean the whole cache, **11 — invalidate lines** (`0xc11036b8`), **12 — clean lines** (`0xc11036dc`),
**13 — clean and invalidate lines** (`0xc1103704`), 14 — wait for the write buffer.

S150 (`hidh926.c`): `hidh_cache(address, bytes, what)` — in user mode `svc 12/11/13`, in privileged mode
(the stack log may be called from there) — the `mcr` itself; the `hidh_command` entry — `svc 13` over the whole area. `HIDH_VERSION` 2.
Stand `python -B test_nes150.py`: the ARM926 model in user mode, `svc` goes to the stock kernel handler;
`UserMode.test_mcr_is_undefined_in_user_mode` reproduces the S149 crash. File `out/nes150/SNAKE.NKA`.
S150 was not checked on the camera.
## NES S151 — pairing does not start (2026-11-14)
Camera, S150 (`../evidence/camera/nes150-btpad-2026-11-14.txt`): `cmd 3 … answer=1009:00000000` (no error 301),
the search found `E417D8637955`, `cmd 1 → open=2`, the event `4009 p1=00000002 p2=53000103` (the link is up, `L2CAP_ConnectReq`
PSM 0x11 returned 2), then nothing until the 8 s time-out; after 15 s a second OPEN (`open=0`, a second channel, the cid of the first
lost); then two `53000305` with status 5 and `400E p2=8`. No `4002/4005` events.

Analysis [STATIC]: the stack is Blue SDK (`SEC_AccessRequest - SecProcessToken returned %s` `0xc10808f2`, the ME context
`0xc13b8bf0`, the channel state string `, Security Pndg` `0xc107875a`). In this SDK the channel-close status 5 is
`L2DISC_SECURITY_BLOCK` (from memory of the SDK, not confirmed by a number in the block). That is, the channel waited for a security
check, it did not complete, the link disappeared (reason 8 — by the HCI code a connection time-out, not verified).
`CAM_SetSecurity(io, flag)` `0xc104c292`: `0xc10492dc(0x79…0x7d)` — the mode into `0xc1240eb8` (`+0xc` = 1: SSP),
`0xc10804a0(flag)` → byte `+8` of the structure `0xc13b9650`, `0xc1080da0(io)` → `+6` (input/output capabilities 0…3),
`0xc1080d78(4)` → `+7` (requirements: general bonding without MITM). `0xc10493ca(incoming)` — the protection level of the CAM services
(1/2/4 incoming, 0x100/0x200/0x400 outgoing). The CAM events: `0x4001` PIN_REQ, `0x4003` PASSKEY_REQ,
`0x4004` PASSKEY_NOTIFY — neither the firmware nor S150 listened to them.

The stack log in a running ARM926 [STATIC + EMU]: all 566 calls go to the stub `0xc11047ec` (Thumb `bx lr`, after it
2 alignment bytes). In the 160 bytes before it — 52 zero alignment bytes `0xc110474c…0xc110477f` (before them
`ldr r0/ldr r2/bx lr` `0xc1104740`, after — their literals `0xc1104780`). S151 writes there `bx pc; nop; ldr pc, [pc, #-4];
.word hidh_log` and changes the stub to `b 0xc110474c` (`0xe7ae`) with one halfword.

S151: the stack log with a live installation (`bp_log_hook`), `CAM_SetSecurity(1, 0)` before the first connection
(`0x102fa441`), `0x4001/0x4003/0x4004` are listened to, a 40 s attempt with a CLOSE at the end, a repeated OPEN in the state
LINKING/CONTROL/INTERRUPT answers 2 without a new request, CLOSE frees the state immediately, unknown events
of the channel and the link go to the log (`530003Ex`, `5300022x`), time in ms on the events. `HIDH_VERSION` 3.
Stand `python -B test_nes151.py`. File `out/nes151/SNAKE.NKA`. Not checked on the camera.

## HWPROBE 1 (2026-11-14) — hardware probe

A read-only application: the processor registers, the GIC, the page table, the core frequency, the memory speed, the RAM size,
the `malloc` pools. The report — `A:\HWPROBE.TXT`. Description, launch procedure and risks — [`../docs/08-HWPROBE-AND-LINUX-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md).

- Source `hwprobe/hwprobe.c`, build `python -B build_hwprobe.py` → `out/hwprobe/SNAKE.NKA`.
- Stand `test_hwprobe.py`: 12 checks, RAM models 512 / 1024 / 2048 MB [UNI]. The stand report — `out/hwprobe/bench-1024.txt`.
- On the camera HWPROBE 1/2 work (2026-11-14), see [../docs/08-HWPROBE-AND-LINUX-RU.md](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md) §7–8.

## HWPROBE 3 (2026-11-14) — hardware probe, third version

Added to HWPROBE 2: stage 14 works (the vector table is copied into an aligned buffer), stage 15 — a dump of
`0x10000000–0x1003FFFF` into `A:\HWBOOT.BIN` (the first 128 KB are absent from the update file), stage 16 — 8 frequency measurements,
stage 17 — read-only reading of the registers of the `0x2002xxxx`/`0x2004xxxx` blocks that the firmware core programs.
Details and the HWPROBE 2 results — [`../docs/08-HWPROBE-AND-LINUX-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md) §8.

- Source `hwprobe/hwprobe.c` (HWPROBE 2 — `hwprobe/hwprobe2.c.bak`), build `python -B build_hwprobe.py` →
  `out/hwprobe/SNAKE.NKA` (HWPROBE 2 — `out/hwprobe2/SNAKE.NKA`).
- Stand `test_hwprobe.py`: 26 checks, RAM models 512 / 1024 / 2048 MB, all pass [UNI]. Needs unicorn on the `PYTHONPATH`.
- Cross-check of the dump on a PC: `python -I -B check_hwboot.py HWBOOT.BIN <z50-eg-stock.bin> HWPROBE.TXT`.
- Works on the camera (2026-11-14): Secure proven, 400 MHz constant, the first 128 KB = the "DSC BootLoader" loader; results — [../docs/08-HWPROBE-AND-LINUX-RU.md](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md) §8.4.

## HWPROBE 4 (2026-11-14) — reading the TOP block and a prefetch test

Added to HWPROBE 3: stage 18 (read-only reading of 80 words of the TOP `0x2B200000`, the reset block `0x2B000000`, `0x28000000`) and stage 19
(the memory speed with the factory `ACTLR`, with the L1 data prefetch enabled and after restoring the factory value).
Details — [`../docs/08-HWPROBE-AND-LINUX-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md) §8.5.

- Source `hwprobe/hwprobe.c` (HWPROBE 3 — `hwprobe/hwprobe3.c.bak`), build `python -B build_hwprobe.py` →
  `out/hwprobe/SNAKE.NKA` (HWPROBE 3 — `out/hwprobe3/SNAKE.NKA`).
- Stand `test_hwprobe.py`: 29 checks, all pass [UNI]; the prefetch effect is not visible in Unicorn.
- Works on the camera (2026-11-14): the L1 prefetch speeds up copying 139 → 398 MB/s, reading 169 → 562 MB/s; no PLL found in TOP ([../docs/08-HWPROBE-AND-LINUX-RU.md](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md) §8.6).

## VTEST (2026-11-14) — bitrate, GOP and card speed on the fly

Changes the bitrate and GOP in the RAM copy of the video mode table (until the camera is switched off, does not touch the flash) and measures the card
write speed. Details — [`../docs/09-ENCODER-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/09-ENCODER-RU.md) §5.

- Source `vtest/vtest.c`, build `python -B build_vtest.py` → `out/vtest/SNAKE.NKA`.
- Stand `test_vtest.py` (`--boot-table` — a read-only table scenario), all checks pass [UNI].
- Was not run on the camera.
## ENCTEST 1 (2026-11-14)

A ladder of coder frame sizes through the live PRM1 block (0xD038C000, the S105 hooks in S144): 3216x2160 → 3840x2160 →
3456x2304 → 3584x2304 → 3328x2480 → 3072x2688, all within the stock reference frames. Build
python -B build_enctest.py → out/enctest/SNAKE.NKA; stand 	est_enctest.py (13 checks, the S144 image by default).
Details and the camera procedure — ../docs/09-ENCODER-RU.md §6. Before ordinary 4K — OFF.

## VDLAB 2 (2026-11-15) — laboratory + USB BRIDGE: controlling the camera from a PC

Combines VTEST + ENCTEST + its own NKA loader + RAM tools + a mail bridge for the
PC console; the full description, the V1 defects and the risks — [`../docs/10-VDLAB-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/10-VDLAB-RU.md).

- Source `vdlab/vdlab.c`, build `python -B build_vdlab.py` → `out/vdlab/SNAKE.NKA`
  (15 976 bytes, sha `809985fb…`).
- Screens: MODES (APPLY refuses with a foreign layout), LADDER (the baseline BEFORE applying,
  latches only the reading that changed — the camera log showed ptr=0 when idle), RUN
  (the NKA header 52 bytes, the CRC from +34; the OSD is restored and re-saved), RAM (a read window in
  PEEK/DUMP, cancelling the hex editor with a flag), **USB** (bridge: a mailbox in the heap, the address published in
  STATE[3] 0xD0395EEC, the commands executed in the application task; S146-USBW needed).
- Stand `test_vdlab.py` [UNI] **10/10**: including bridge IDENT/PEEK/TABLE/RUN of a nested NKA (the entry
  returned 0x34) and clearing the cell/mailbox on exit. Log `A:\VDLAB.TXT`.
- The NES application numbers (nes145/146/147) are a separate series; the firmware step after S144 — S146-USBW.

## S147-USBW (2026-11-15) — RAM writing and a function call over USB (replacement of S145/S146)

`fwpatch/build_usbwrite.py` → `out/usbw/EG1630WH.BIN` on top of the exact S144; exactly **4
words** of the operation table changed. S145 put FEE3 on entry No. 2 (0x94FF — data FROM the camera) instead of entry No. 1
(0x94FE — data TO the camera) and checked the Thumb bit via LSL#31 (= bit 1). The camera session of 2026-11-15
confirmed on S146: **the FEE7 channel 0x94FD is alive** ('UWS2', a gateway), the FEE1/FEE2 reads are intact, **the
VDLAB 2 bridge is detected** — but the FEE3 write was dying: the slot **+0xC of entry 0x94FE — the transport's "receive completion"** (0x1053D683 → 0x10347BF4) looks up the subcommand in the subcommand table and returns 0 for an
unknown one → the transaction breaks off (WPD 0x802A0006) before the +0x14 slot. S147 adds
a +0xC dispatcher "FEE3 → accepted (1)"; the copy is done by +0x14 (GET_RXBUF → ARM-memcpy 0x1017306C — the
same one the stock F02E has → dsb+cache_clean → the answer). The behavioral stand `test_usbwrite.py` [UNI]
**17/17**. On the camera the FEE3 write and the bridge commands await checking; the experiment procedure —
[../docs/10-VDLAB-RU.md](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/10-VDLAB-RU.md) §6.

## PC console usb/z50_console.py (2026-11-15)

V1 parsed the transport answers incorrectly and did not work on a real camera; rewritten: the status —
`params[0]`, the words — `params[1:5]`. Commands: `status` (everything at once), words/read [--bulk]/write/call/
modes + the bridge set `bident binfo blive bpeek bpoke bgroup bladder btable brun blog bread bwrite
bsetting` (VDLAB 2 with the USB screen open and the S146-USBW firmware needed). The dangerous requires `--yes`.
The mock stand `test_usb_console.py` [EMU] **15/15** (a fake camera with the z50_ptp semantics).

## S152-RMT (2026-11-16) — the camera screen and buttons from a PC over USB

`fwpatch/build_rmt152.py` (the handlers in C — `fwpatch/rmt152.c`) → `out/usbw/EG1630WL.BIN`
(revision 2) on top of the exact S148-USBW; **three words** of the operation table changed, 1420 bytes added to
the tail. New in the service channel: `FEE6` — the LCD layer geometry, `FEE5` (0x94FF) — a thinned slice of
the screen layer up to 32 KB (the addresses taken only from the controller registers `0x20144000`), `FEE8` —
press/release the bits of the live key state `0xc25565e8` and hand the stock codec message
to the family 2 handler `0x101acc7b`. The build occupies no RAM of its own.
Revision 1 `EG1630WK.BIN` — **defective**: the answer went to the wrong transport object (`r0` instead of
the `r1` container), the camera broke off the transaction; the buttons were assembled from scratch by frame and would have wiped the words
8/9 of the state. The PC program recognizes WK and refuses to work with it.
**Camera 2026-11-16 with WL [CAM]:** the screen is read (the interface layer 720×480 in 3.4 s, step 4 — 0.5 s),
the MENU/arrows/OK/half-press buttons and both dials work (the dial names were mixed up — fixed),
a screen touch from the PC (`tap`) selects menu tabs. The WL boot in QEMU passed up to the firmware
(`out/usbw/EG1630WL.qemu-boot.json`).
Stands: `test_remote.py` [UNI] **20/20**, `test_remote_console.py` [EMU] **25/25**, `test_touch.py` [UNI] **9/9**.
**S153-TCH** (`fwpatch/build_rmt153.py` → `out/usbw/EG1630WM.BIN`, one word on top of WL, the QEMU boot
passed): `FEE9` — touch from the PC via the publisher and the sensor service log. **Checked on the camera
2026-11-16**: touch, slide, flick, pinch; the buttons in the NKA application (VDLAB); color live view
in its place (the layer position register `LCD +0x0600`).
PC: color live view in its place, `swipe`, `pinch`, a long touch, `shell` (one connection).
The PC program `usb/z50_remote.py`: `info`, `screenshot`, `watch` (a window: the keyboard + a mouse click =
a touch), `key`, `dial`, `raw`, `tap`, `touches`, `plane`. Details — [`../docs/04-USB-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/04-USB-RU.md) §8.8.

**S155-LOG** (`fwpatch/build_log155.py` + `log155.c` → `out/usbw/EG1630WN.BIN`, on top of WM): a log of the camera power-on
in RAM `0xd0388000` — 18 intercepts (APPCTL, the power machine, the MCU answers, the display service, the interface).
Reading over USB: `usb/z50_bootlog.py`. Stand `test_log155.py` [UNI] 43/43, the QEMU boot and `photo_safe` passed,
the log in QEMU — [`emulator/bootlog_qemu.py`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/emulator/bootlog_qemu.py). Not yet installed on the camera. Details — [`docs/15-EMULATOR-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/15-EMULATOR-RU.md) §7.9.

## Provenance

- `<workspace>` — the research workspace [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.md) (not included in the repository).
