# ENCTEST 2, phase A: H.264 coder frame time on a live recording (2026-11-15)

[Русская версия](enctest2-readme.ru.md)

> Archival document. Original: Z:\proshivka\mv10\apps\enctest2\README-RU.md.

Tags (the tags of the original are given in Latin form): [К] — the result was obtained on a real camera; [HYP, agrees with all 5 modes] — the author's hypothesis, consistent with all five shooting modes.

Without reflashing and without a card: everything over USB on S148 (FEE3 RAM write, FEE4 call).

## How it is arranged

- `encprobe.py` — a generator of the probe (~1 KiB of code + 96 KiB journals) for an address taken from `malloc`.
  Two hooks — one pointer word each in RAM, the firmware code is not edited:
  - A: `0xC1807E64` — the coder register write function in the per-frame path `0x1052CEF0`
    (on the camera, during recording, nothing went through it — see below);
  - B: `0xC1806E40` — the event handler of the H264EV1 task (`0x102BECA4` reads the cell on every interrupt 110,
    calls `handler(status)`; status `0x24070C28`, bit 12 = frame ready). Installed at the start of recording.
  The stub writes (CNTPCT 48 MHz, the arguments) and passes control to the original with all registers.
- `z50_enctest2.py setup` — a wrapper of `malloc(size, 0)` in the data area of the VDLAB 2 mailbox (FEE4 passes only r0),
  loading, verification, `ping`. The block is not freed; the address — `enctest2-state.json`.
- `z50_enctest2.py run --seconds 3 [--d0a0 N]` — D1F0 = 1, the write `920A`, installing, removing, `920B`,
  restoring D0A0, reading the journals, parsing. Recording does not start with an open application (A004): exit VDLAB.
- `test_encprobe.py` — the Unicorn stand 9/9 (the stubs, a tail call with untouched registers, overflow,
  removal, a "foreign" cell is not touched).

## Results on the camera [CAM] (S148, `reports/`)

There is no software "start" of each frame: only the resets `0xC30` and `0x464` went through the cells, and during recording
the coder is started by hardware on the input frames. The events of interrupt 110 are visible:
`0x1000` on every frame and `0x10000`/`0x20000` alternately once every 3 frames (a ring of 3 input buffers).

| D0A0 | Mode | Coder frame | Period | event → ready | ready → event |
|---|---|---|---|---|---|
| 1 | 4K25 | 3840×2160 | 40.00 ms | 24.65 ms | 15.38 |
| 0 | 4K30 | 3840×2160 | 33.37 ms | 25.24 ms | 8.13 |
| 7 | 1080p30 | 1920×1080 | 33.37 ms | 12.22 ms | 21.14 |
| 5 | 1080p60 | 1920×1080 | 16.68 ms | 12.23 ms | 4.46 |
| 3 | 1080p120 | 1920×1080 | 8.34 ms | 6.12 ms | 2.23 |

"Ready" sits on the frame grid with a spread of ±0.2 ms. The "event → ready" interval does not depend on fps
(1080p30 = 1080p60) or on the number of macroblocks (in 1080p it is twice, not four times shorter than in 4K), but changes together with
the sensor mode (120p twice as fast). Conclusion [HYP, agrees with all 5 modes]: this is the frame readout time
(rolling shutter + ISP), the coder follows the rows and finishes almost immediately after the last one.

Consequences:
- the coder manages 8160 macroblocks in ≤ 6.12 ms and 32 400 in ≤ 25.24 ms → **no less than ~1.33 million macroblocks/s**
  (≥ 135 % of the level 5.1, 983 040). This is a lower bound: the coder never once chose its real limit;
- at this speed of one coder: 3840×2160 ≥ 41 fps, 3:2 3936×2624 ≥ 33 fps, 4608×3072 ≥ 24 fps,
  the whole sensor 5568×3712 ≥ 16 fps;
- reading out the 4K band (the open gate chain of S144) takes ~25 ms → with this sensor mode more than ~39 fps cannot be shot.

## Next (phase B)

1. The coder's real limit: frames larger than 8.3 MP (own reference buffers instead of the step `0xBDD800` in `0x102935DC`)
   or synthetic input without the ISP — there the coder will become the bottleneck, and "event → ready" will show its own time.
2. The ISP end of frame (the IMP callbacks in RAM) → the coder's delay after the last row.
3. Reading out the full height of 3712–3728 rows and its time — the open gate fps ceiling on the sensor side.

## Phase B: a frame larger than 8.3 MP (2026-11-15) [CAM]

The method (without code edits): ordinary 4K, the coder height via the PRM1 hook of S105 (`0xD038C000`, the height at `+0xBE4`, the magic
of the latter), the reference frame step — the literal `0x10293954` (the only read, stock `0xBDD800`), written through
the physical alias `0xCC693954`. Step = M − B: reference frame 0 grows in place (B = `0xF5553400`, the area
`0x17BB000`, constant), frame 1 — in a block of heap pool 1 (`z50_enctest2.py alloc`, 20.75 MiB). The addresses are checked against
the live `ctx[2]`; after stopping, the step and PRM1 are restored. Stand 12/12.

| Coder frame | Macroblocks | Event → ready | File |
|---|---|---|---|
| 3840×2160 (4K25) | 32 400 | 24.65 ms | DSC_0223, 78 frames, 0 errors |
| 3840×2560 (4K25) | 38 400 | 29.20 ms | DSC_0224, 3840×2560, 102 frames, 0 errors |

The ratio 1.185 = the ratio of the macroblocks, the free term ≈ 0. So "event → ready" is the **coder time**
(the phase A conclusion about the sensor readout is wrong). The coder speed ≈ **1.32 million macroblocks/s** (P-frames), consistent
with 1080p120 (8160 / 1.32 million = 6.2 ms, measured 6.12). 1080p30/60 is twice slower — a GOP with M = 3 (B-frames).
The coder ceiling: 3840×2160 ≈ 40 fps, 3936×2624 ≈ 32, 4608×3072 ≈ 24, 5568×3712 ≈ 16.

The DSC_0224 picture: at the top the real frame of ~2160 rows, below it — the color plane read as luma (the ISP
delivers only 2160 rows — the next barrier).

After this recording (the stop and the restore went through) the camera **rebooted twice**; it started by itself. The reason is not
established; the hypothesis — building a preview/watching a clip with SPS 2560 (decoder buffers sized for 2160).

## The coder ladder up to overload (2026-11-15, Open Gate 4K25, period 40 ms) [CAM]

The rollback of the step and PRM1 is now performed **before** stopping the recording (the LIVE c0 lesson).

| Coder frame | MP | Macroblocks | Frame time | Clip | Result |
|---|---|---|---|---|---|
| 3840×2160 | 8.3 | 32 400 | 24.65 ms | DSC_0223, 78 frames | normal |
| 3840×2560 | 9.8 | 38 400 | 29.20 ms | DSC_0224, 102 frames, 0 errors | normal |
| 3840×3200 | 12.3 | 48 000 | 36.66 ms | DSC_0232, 102 frames, 0 errors | normal, 0 late frames |
| 3840×3520 | 13.5 | 52 800 | 40.47 ms (> 40) | DSC_0233, **72 frames** in ~4 s, 0 errors | frames are lost, a new IRQ status `0x100000` (5 times), the camera is alive |
| 3840×3776 | 14.5 | 56 640 | 43.3 ms | — | ~9 frames, 5 × `0x100000`, the coder halted; **after the stop the camera disappeared from USB** |

The coder speed in all the steps is 1.305–1.32 million macroblocks/s, the free term ≈ 0: frame time = macroblocks / 1.31 million.
As soon as the frame time is greater than the period, frames are lost (3520); at an overload of ~8 % (3776) the coder stops and
the camera crashes. The practical limit: macroblocks × fps ≤ ~1.28 million (a 2–3 % margin), for example 3840×3200 at 25p,
3840×2560 at 30p (29.2 ms < 33.4), 3840×2160 at ~40p.
