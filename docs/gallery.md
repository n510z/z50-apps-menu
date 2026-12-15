# Frame gallery: camera and emulator

[Русская версия](gallery.ru.md)

Every image in this repository on one page. The real-camera frames were captured over the USB
console on 2026-11-16 (WL firmware, Russian UI) — they show builds of the S13x series with our
rows in the camera menu. The frames are grouped by scenario: menu navigation, key presses,
control dials, the information display, gestures (swipes, flicks, pinch), taps, launching and
leaving an app. The frames that show a room interior in live view are published by the
maintainers' decision of 2026-12-06. The QEMU frames are the emulator's screen (OSD) output at
720×480. The raw frames of these runs are mirrored left-to-right (a property of the scanout
model's output), so in this repository they are mirrored back and read as on the screen;
they are not the camera's image. Details — in the documents referenced by the captions.

## Real-camera frames (`images/remote-camera/`, 2026-11-16)

### The "white field" defect and the frame-size menu

![movie-menu root, end of scrolling](../images/remote-camera/n1-menu-end.png)

*The movie shooting menu root («МЕНЮ РЕЖ. ВИДЕОСЪЕМКИ»), scrolled to the end (the n-frame
series of 2026-11-16; the `n3.png` frame of the series is a byte-identical duplicate of
`n1-menu-end.png`, so it was not copied).
See [apps-row-white-field.md](apps-row-white-field.md).*

![the menu scrolled to the last row](../images/remote-camera/n2-menu-end.png)

*The same movie-menu root scrolled to the last row: the yellow cursor on "Понижение шума
ветра" (wind noise reduction, OFF). Camera, 2026-11-16. [CAM]
See [apps-row-white-field.md](apps-row-white-field.md).*

![the "Frame size/frame rate" page right after opening](../images/remote-camera/n4.png)

*The "Frame size/frame rate" page right after opening: the OG rows `3216x2160 30p/25p OG` are
in place, our Apps row is still off-screen. Camera, 2026-11-16.
See [apps-row-white-field.md](apps-row-white-field.md).*

![the same frame zoomed: OG rows, cursor, marker](../images/remote-camera/n4zoom.png)

*The same frame zoomed: the yellow cursor bar and the orange "active value" marker on the
native rows — the reference look of working rows. Camera, 2026-11-16.*

![the "white field": the Apps row without text](../images/remote-camera/n5.png)

*The main exhibit — the "white field": the Apps row without text, with the cursor and marker
on it. Camera, 2026-11-16. See [apps-row-white-field.md](apps-row-white-field.md).*

![the "white field", full screen](../images/remote-camera/n5full.png)

*The same defect, full screen: the end of the "Frame size/frame rate" page, the Apps row —
yellow cursor + orange marker in the icon cell, no text. Camera, 2026-11-16.*

![the "white field", close-up crop](../images/remote-camera/n5crop.png)

*A crop of the `n5full` frame: the unlabeled Apps row, close up. This is the defect the
WO-A1 candidate cures ([wo-a1-early-label.md](wo-a1-early-label.md)). Camera, 2026-11-16.*

### The VDLAB app running from the card

![VDLAB, main screen](../images/remote-camera/n6-app.png)

*The VDLAB app launched from the card through the Apps row (captured 2 minutes after the
"white field" frames — row selection works). Camera, 2026-11-16.
See [running-apps.md](running-apps.md).*

![VDLAB: cursor down](../images/remote-camera/n7-app-down2.png)

*VDLAB: the cursor moved one row down — the app reacts to the buttons. Camera, 2026-11-16.*

![VDLAB: the EXIT row](../images/remote-camera/n8-exit-row.png)

*VDLAB: the EXIT row — the regular way out of the app back to the menu. Camera, 2026-11-16.*

![the camera menu after leaving the app](../images/remote-camera/n9-after-exit.png)

*The camera menu after leaving VDLAB: the interface returned to its initial state.
Camera, 2026-11-16.*

### Key presses (the k-series)

![the setup menu, cursor on the firmware version](../images/remote-camera/k1-menu.png)

*The setup menu «МЕНЮ НАСТРОЙКИ»: battery saving ON, release without card LOCK, the yellow
cursor on the "Firmware version" row — key navigation in the native menus (frame k1 of the
k-series). Camera, 2026-11-16. [CAM]*

![the setup menu, another page](../images/remote-camera/k2-down.png)

*The setup menu, the page from "Format memory card" to "Viewfinder color balance": the
cursor on the first row of the page (frame k2 of the k-series; the file name points to a
Down press). Camera, 2026-11-16. [CAM]*

![the k1 page without the cursor bar](../images/remote-camera/k4-left.png)

*The same setup-menu page as in frame k1 ("Единообразие маркировки" … "Версия прошивки"):
the yellow cursor bar is not visible on the rows (frame k4 of the k-series; the file name
points to a Left press). Camera, 2026-11-16. [CAM]*

![the custom settings menu, page a–g](../images/remote-camera/k5-up.png)

*The custom settings menu «МЕНЮ ПОЛЬЗ. НАСТРОЕК»: the a–g pages from "Reset custom
settings" to "Video" (frame k5 of the k-series). Camera, 2026-11-16. [CAM]*

![the "Reset custom settings" dialog, Yes/No](../images/remote-camera/k7-ok.png)

*The "Reset custom settings" dialog with the Да/Нет (Yes/No) choice, the cursor on "Нет"
(No) — opened from the custom settings menu (frame k7 of the k-series; the file name points
to an OK press). Camera, 2026-11-16. [CAM]*

![the shooting screen after a half-press](../images/remote-camera/k9-half.png)

*The movie-mode shooting screen (1/30, F1.8, ISO AUTO 640) with no menu open — frame k9 of
the k-series (the file name points to a half-press of the shutter). Camera, 2026-11-16. [CAM]*

### Control dials (the d-series)

![the shooting screen, initial values](../images/remote-camera/d1-main+1.png)

*The movie-mode shooting screen without a menu: mode M, AF-F, 2160 25p, counter 53m53s,
1/30, F1.8, ISO AUTO 640 — the starting state of the d-series (frame d1). Camera,
2026-11-16. [CAM]*

![the shooting screen, a dial step](../images/remote-camera/d2-main-1.png)

*The same screen after turning a dial one step: the aperture F2, ISO AUTO 800 (frame d2 of
the d-series). Camera, 2026-11-16. [CAM]*

![the shooting screen, the next value](../images/remote-camera/d3.png)

*The d-series: the shutter 1/40, the aperture F2, ISO AUTO 1100 (frame d3). Camera,
2026-11-16. [CAM]*

![the shooting screen, one more step](../images/remote-camera/d4.png)

*The d-series: 1/30, F2, ISO AUTO 800 (frame d4). Camera, 2026-11-16. [CAM]*

![the shooting screen, back to the initial values](../images/remote-camera/d5.png)

*The d-series: the values returned to the initial 1/30, F1.8, ISO AUTO 640 (frame d5).
Camera, 2026-11-16. [CAM]*

![the shutter/aperture/ISO value sheet](../images/remote-camera/dials-sheet2.png)

*Crops of the d-series exposure values: 1/40 F2 ISO AUTO 1100 → 1/30 F2 ISO AUTO 800 →
1/30 F1.8 ISO AUTO 640 — the screen reacting to the control dials. Camera, 2026-11-16. [CAM]*

### The information display (the screen-osd series)

![the shooting screen with all the information](../images/remote-camera/screen-osd-step1.png)

*The shooting screen with the full information set (step 1 of the screen-osd series): mode
M, AF-F, 2160 25p, the audio level meter, 1/30, F1.8, ISO AUTO 640. Camera, 2026-11-16. [CAM]*

![the shooting screen with the display hidden](../images/remote-camera/screen-osd-step4.png)

*The last frame of the screen-osd series (step 4): almost all the information is hidden,
only status lines in the corners. Camera, 2026-11-16. [CAM]*

![the screen with the hidden display, frame sh1](../images/remote-camera/sh1.png)

*sh1: the shooting screen, the display information hidden (a small frame, 320×180).
Camera, 2026-11-16. [CAM]*

![the screen with the hidden display, frame sh2](../images/remote-camera/sh2.png)

*sh2: the same state, the next frame of the sh-series. Camera, 2026-11-16. [CAM]*

![the screen with the hidden display, frame sh3](../images/remote-camera/sh3.png)

*sh3: the same state, the next frame of the sh-series — visually identical to
screen-osd-step4. Camera, 2026-11-16. [CAM]*

![live view with the full movie-mode OSD, frame c1](../images/remote-camera/c1-both-step1.png)

*c1-both-step1: live view with the full OSD of the movie mode: mode M, AF-F, SD, WB A1,
2160 25p, the counter 19m48s, touch OFF, the audio level meters, 1/30, F1.8, ISO AUTO 640;
a room interior in the live view. Camera, 2026-11-16. [CAM]*

![live view without the OSD, frame c2](../images/remote-camera/c2-live-step2.png)

*c2-live-step2: the same view without the OSD — the live picture only (a small frame,
360×240). Camera, 2026-11-16. [CAM]*

![OSD and live view together, frame screen-both](../images/remote-camera/screen-both-step2.png)

*screen-both-step2: the OSD and the live view together (a small frame, 360×240). Camera,
2026-11-16. [CAM]*

![a small copy of the screen with the OSD, frame sh4](../images/remote-camera/sh4.png)

*sh4: a small copy of the same screen with the OSD over the live view (160×106). Camera,
2026-11-16. [CAM]*

### Swipes, flicks, pinch (the w-series)

![the menu after a swipe up](../images/remote-camera/w2-swipe-up.png)

*The movie shooting menu after a swipe up (frame w2): the page scrolled to "Работа с реж.
Picture Control", the yellow cursor on the top row of the page. Camera, 2026-11-16. [CAM]*

![the menu after a flick down](../images/remote-camera/w3-flick-down.png)

*The movie shooting menu after a flick down (frame w3): the scroll returned to the first
page, the yellow cursor on "Режим Picture Control", the last row of the page. Camera,
2026-11-16. [CAM]*

![a pair of frames: flick and pinch](../images/remote-camera/flick-pinch.png)

*A pair of "flick and pinch" frames side by side: the yellow cursor on "Режим Picture
Control" (left) and on "Качество видео" (right) — moving the cursor over the menu by
gestures. Camera, 2026-11-16. [CAM]*

### Taps (the t-series, frames from `images/remote-camera/`)

![the movie menu in the tap series](../images/remote-camera/t2-tap.png)

*The first page of the movie shooting menu in the tap series (frame t2): the rows from
"Сброс меню реж. видеосъем." to "Режим Picture Control"; the yellow cursor bar is not
visible on the page. Camera, 2026-11-16. [CAM]*

![the shooting screen after leaving the menu](../images/remote-camera/t3-exit.png)

*The final frame of the tap series (t3, "exit"): the shooting screen without the menu, the
display information hidden. Camera, 2026-11-16. [CAM]*

![a tap-series contact sheet: two menus](../images/remote-camera/tap-sheet.png)

*A contact sheet of the tap series: the custom settings menu (cursor on "Сброс польз.
настроек") and the movie shooting menu side by side — a different variant of the
`images/apps-ui/tap-sheet.png` sheet. Camera, 2026-11-16. [CAM]*

![the playback menu in the tap series](../images/remote-camera/t4-tap-play.png)

*The playback menu «МЕНЮ РЕЖИМА ПРОСМОТРА» (from "Удалить" to "Оценка") — frame t4 of the
tap series, a different variant of the `images/apps-ui/t4-tap-play.png` frame. Camera,
2026-11-16. [CAM]*

### Contact sheets of the series

![contact sheet: the Apps row and launching the app](../images/remote-camera/app-sheet.png)

*Contact sheet: the Apps row and launching the app — the whole "cursor on the row → VDLAB"
sequence on one sheet. Camera, 2026-11-16.*

![contact sheet: native setup menus](../images/remote-camera/keys-sheet.png)

*Contact sheet of the native setup/custom menus (key navigation) — the background our rows
were added to. Camera, 2026-11-16.*

![contact sheet: screen reaction to the dials](../images/remote-camera/dials-sheet.png)

*The screen reacting to the control dials; the value crops are on the `dials-sheet2.png`
sheet above. Camera, 2026-11-16.*

![the menu opened by touch](../images/remote-camera/k6-right.png)

*A menu opened by touch: the touch screen and the keys lead to the same pages. Camera,
2026-11-16.*

![contact sheet: the whole frame series](../images/remote-camera/sheetA.png)

*Contact sheet of the whole 2026-11-16 frame series, part A.*

![contact sheet: the whole frame series, part B](../images/remote-camera/sheetB.png)

*Contact sheet of the whole 2026-11-16 frame series, part B.*

## Touch frames (`images/apps-ui/`, camera, 2026-11-16)

![contact sheet of menu touches](../images/apps-ui/tap-sheet.png)

*A contact sheet of menu touches: pages open by touch exactly as by keys — one and the same
engine. Camera, 2026-11-16.*

![a touch in playback](../images/apps-ui/t4-tap-play.png)

*A touch in playback mode: the sensor events reach the playback apps. Camera, 2026-11-16.*

![a touch during the FEE9 probe](../images/apps-ui/w1-fee9-tap.png)

*A touch during the FEE9 probe over USB: the sensor event is visible in the console at the
moment of the frame. Camera, 2026-11-16. See [tools.md](tools.md).*

## QEMU (`images/qemu/`, 2026-12-04, the emulator OSD)

*The baseline QEMU run: the movie-mode screen with the "Error. Turn camera off and then on
again." dialog and a blinking "Err" — menus do not open in this state. This frame is published
once, in the emulator repository: [images/boot-error-dialog.png](https://github.com/n510z/z50-qemu-emulator/blob/main/images/boot-error-dialog.png)
(the file is byte-identical to the `r2-s01-baseline-blink` frame of this run; the raw frame was
left-right mirrored, the published one is mirrored back). 2026-12-04. See
[qemu-menus.md](qemu-menus.md).*

![QEMU: after a direct OPEN_MENU no menu is drawn](../images/qemu/r4-d01-after-direct-open.png)

*After a direct `OPEN_MENU(0xc1833138,1)` call: the APPMENU object is initialized, but no
menu is drawn — the screen unchanged. 2026-12-04. See [qemu-menus.md](qemu-menus.md).*

## The Bluetooth stand (`images/stand/`, the Unicorn stand)

![the BTSCAN screen in the Unicorn stand](../images/stand/btscan-screen.png)

*The screen of the BTSCAN application (build v7) in the Unicorn stand: Bluetooth was
switched on from the application, the inquiry finished; the list shows «8BITDO PRO 2» and a
nameless device — the stand's ARM926 model "finds" two devices; the button hints at the
bottom read ▽=SELECT OK=PAIR MENU=EXIT. The `tools/apps/test_btscan.py` stand. [UNI]
On the camera, build v5 (2026-11-13) switched Bluetooth on from the application and the
search found the 8BitDo Pro 2; pairing was not run —
[archive/apps-dev-log.md](archive/apps-dev-log.md).*

## The NES core on a PC host stand (`images/nes/`)

Frames of the NES-core host stand: the render is `nes_host.c` from the repository core
`tools/nka/nes/nes_core.c` (the `test_nes_host.py` test), the cartridge is our own
`testrom.py`, no third-party ROM exists in the repository; the input is the NES pad byte
from `tools/nka/bt/padmap.h` (the Bluetooth gamepad report, the bindings stored in NES.CFG).

| Idle, 30 frames | "Right", 37 frames | "Right" 200, then "Left" 9 | Button A, 5 frames |
|---|---|---|---|
| ![the NES core on the host stand, idle](../images/nes/nes-host-still.png) | ![the stripe field scrolled 37 pixels right](../images/nes/nes-host-scroll-right.png) | ![scroll 191: the second nametable fills most of the frame](../images/nes/nes-host-scroll-right-left.png) | ![sprite 1 five rows higher](../images/nes/nes-host-pad-a.png) |

*The field of vertical stripes (tile 5) scrolls with the pad: "Right" held for 37 frames —
the field scrolled by 37 pixels; "Right" 200 and "Left" 9 — scroll 191, the solid second
nametable fills most of the picture; button A (5 frames) lifts sprite 1 by five rows.
The 4-row status bar is split off by the sprite 0 hit. A host stand of the core.*

## Provenance

- workspace: [`mv10/apps/out/remote-camera`](../images/remote-camera/) — the full camera frame series of
  2026-11-16 (six byte-identical duplicates were not copied: `n3.png` = `n1-menu-end.png`,
  `k3-up.png` = `k1-menu.png`, `k8-left.png` = `t1-menu.png` = `k6-right.png`,
  `w1-fee9-tap.png` = `t2-tap.png`, `w4-pinch.png` = `n9-after-exit.png`; sha256 check
  2026-12-06).
- workspace: [`isledovania/2026-12-04-menu-ext`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/README.md) — the QEMU run frames and logs.
