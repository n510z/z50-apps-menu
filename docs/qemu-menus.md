# Menus in QEMU: why they do not open (sub-investigation M3, 2026-12-04)

[Русская версия](qemu-menus.ru.md)

> On December 10 [S169](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/S169-STATUS-RU.md) demonstrated menus and tab navigation in QEMU. This separate run gives no camera evidence for WO-A1.

Question: can the emulator open the camera's native menus and
drive the cursor? Answer: **not until the error state is removed**. All frames are the
emulator's screen (OSD) output (720×480, the scanout model), not the camera. Classes:
[QEMU] QEMU, [STATIC] static, [HYP] hypothesis.

The frame of the screen with the error dialog and the blinking "Err" (the baseline state of
the series) is published once, in the emulator repository: [images/boot-error-dialog.png](https://github.com/n510z/z50-qemu-emulator/blob/main/images/boot-error-dialog.png).

## 1. The working launch recipe (taken from emu_watch.py)

- Firmware `EG1630WO.BIN` (S156-LOG, WO); the card — a copy of `sd-lab.img` (snapshot=on) with
  `SNAKE.NKA` in the FAT32 root.
- device_env: `z50_input.camera_status_env()` + `Z50_EXMCU_LENS_ACK=1` + calibration NOR
  (item 0x3b) + `Z50_TG_PERIODIC_TEST=1`, `Z50_TG_PAIRED_TEST=1`, `Z50_LCD_SCANOUT_TEST=1`.
- Checkpoint `0x10035708` (~27 s wall); the session only on a local disk (`Z50_SESSION_DIR`).
- Screen timing [QEMU]: after the checkpoint `gui-latest.ppm` appears at 15–20 s, a meaningful
  frame by 25–35 s (wait ≥35 s).
- Boot milestones every run [QEMU]: power 4, battery 1, settings restored, `pending_mask=0`,
  `initialization_ready=1`, calibration accepted (version 35), `setup_state=2`.

## 2. What happens on a MENU press

The movie-mode screen comes up, but with the "Error. Turn camera off and then on again." dialog
and a blinking "Err", a crossed-out REC. A MENU press (and arrows, OK, dials, touch) leaves the
frame byte-identical [QEMU]. But the key path works almost to the end — breakpoints [QEMU]:

| point | hit |
|---|---|
| `0x101ac8ac` key worker (word-1 compare) | YES (r1 = 0x8000, the MENU bit) |
| `0x101acb08` worker: subscriber call | YES |
| `0x10090eb6` input routing to the app | YES |
| `0x10090f0a` delivery to the app | YES |
| `OPEN_MENU 0x10208d02` | **NO** |
| `MENU_EVENT 0x1038449a` | **NO** |

Key manager: mgr `0xc1817134`, subscriber `0xc181b090` (APPCTL), pending=0, inhibit=0 [QEMU].

## 3. The UI-mode table ("which app is current")

The getter `0x100e6208` returns `[0xc1817280 + mode*12 + 0x10]`; the mode byte is `0xc1817280`.
The table as read in QEMU [QEMU]:

| mode | object | tag | input handler (+0x4c) |
|---|---|---|---|
| 0 | `0xc1824df8` | APPIDLE | `0x10279ad5` |
| 1 | `0xc1833138` | **APPMENU** | `0x10384299` |
| 2 | `0xc1841fd8` | APPPLAY | `0x104db7c7` |
| 3 | `0xc1824ef8` | **APPLV** | `0x102f17d0` |
| 4 | `0xc1841b6c` | APPMSG | `0x1027af05` |

The mode byte in QEMU after boot = **3 (APPLV)**: the firmware sits in the live-view/shooting
app.

## 4. Where exactly the press dies

1. The key reaches the APPLV handler `0x102f17d0` (hit with r0=r1=`0xc1f94a34`, word 1 =
   0x8000 MENU; lr=`0x10090f0f`) — and silence: `OPEN_MENU`/`MENU_EVENT` are not called, the
   frame does not change [QEMU].
2. A forced mode change `0xc1817280 := 1` (APPMENU, holds ≥10 s): the menu handler `0x10384299`
   receives MENU — and also does not open; `CURRENT_PAGE 0x1041e094()` = 0 [QEMU].
3. A direct call `OPEN_MENU(0xc1833138, 1)`: the menu object initializes (tag APPMENU, pointers
   `0x10384063/0x103840ab/0x1038424d`), `+0xc=1`, `+0xd=1` — but `CURRENT_PAGE`=0 and the frame
   does not change [QEMU].

![QEMU: after a direct OPEN_MENU no menu is drawn](../images/qemu/r4-d01-after-direct-open.png)

## 5. Conclusion and the cause

The menu subsystem is alive (the task processes open events, the tag changes), but in the error
state the key handlers never reach the opening, and pages are not registered. The main suspect
is the active error dialog ("Err"); it also blocks keys on the camera and is the same blocker
that rejects recording (S167; the cause not found there either). Not found [STATIC/HYP]: the concrete
condition inside `0x102f17d0`/`0x10384299` that swallows the key. The very first check in
`0x102f17d0` is a call to `0x102ef8ae` (the event handler): "false" → all key processing is
skipped [STATIC]. It is a key state machine with a dozen conditions; a QEMU trace with breakpoints
inside it is needed.

Consequence for "menu from card": **the Apps row and the "white field" cannot be shown in
QEMU** — the frame-size page does not open; the label (slot `0x3f`, id `0x2352`) is not written;
the NKAAPP loader never runs even though `SNAKE.NKA` is on the card [QEMU].

## 6. What to fix so menus work in the emulator (in order)

1. Remove the error state (the main one): find the condition the firmware treats as an error and
   give the MCU model what it expects (candidates from doc 15 `7.6: MCU answers channel 10
   command 1, channel 17 command 3, R8).
2. Disassemble the swallowing check in `0x102f17d0` and `0x10384299`: which state variable they
   test before `OPEN_MENU`/`MENU_EVENT`; then set it with a diagnostic override (as `mode:=1`
   safely held in run 6).
3. After the menu opens — pages: deliver `OPEN_MENU` → the frame-size page → compare the QEMU
   frame with the camera frame ([`remote-camera/n4.png`](../images/remote-camera/n4.png)). Only then can the "white field" be
   hunted in the emulator.
4. No QEMU rebuild is required: all blockers are in the firmware state and the MCU answer
   models [QEMU].

First things first: [roadmap.md](roadmap.md), item 8. The emulator itself and its recipes —
the **z50-qemu-emulator** repository.
