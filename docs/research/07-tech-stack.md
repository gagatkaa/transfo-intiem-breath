# Tech stack and wiring

Source: FigJam board, page *05 · Tech stuff*, sections *Current tech stack (13 Nov)* and *Wiring plan · 4 pads (13 Nov)*, and the concept doc. Updated to the final decisions: **one projection wall** and an **ESP32-S3**.

> The board's 13 Nov version still shows two walls with 3 projectors and a classic ESP32 pin map. This file follows the final concept. Items marked **(to confirm)** are adjusted from the board and still need a check.

## The stack

| Layer | Part | What it does |
|---|---|---|
| **In** | Depth sensor (Kinect v2 + PC adapter) | Sees where people stand, also in the dark (infrared). Read in TouchDesigner with the Kinect TOP |
| **In** | 4 floor pads | A lever microswitch under a plywood plate in each pad |
| **Controller** | ESP32-S3 | Reads the 4 pads, sends `P3:1` / `P3:0` over USB serial |
| **Core** | TouchDesigner | One file on one show PC: forest, fireflies, breathing pulse (6 per minute), pad events |
| **Out** | Projector(s) on one wall | Transfo's standard beamers, corner pinned to the wall. 1 beamer, or 2 with a soft edge blend if the wall is wider than ~5 m **(to confirm)** |

## The flow

```
Depth sensor ──USB 3──────────┐
                              ▼
4 floor pads ──wire──► ESP32-S3 ──USB serial──► Show PC · TouchDesigner ──HDMI──► Projector(s) ──► one wall
                                                  · Kinect TOP → fireflies
                                                  · Serial DAT → forest events
                                                  · breathing pulse, 10 s cycle
                                                  · Window COMP per projector
```

## How we build each part

**Fireflies (depth sensor)**

1. Swap the webcam in our depth prototype for the Kinect TOP.
2. Remap depth so near = bright.
3. Fireflies follow the near zone (already works in the prototype).
4. Test in a dark room.

Needs: Kinect v2, PC adapter, a USB 3 port, Windows. One Kinect sees about 0.5 to 4.5 m in front of it, so place it to cover the main viewing area in front of the wall.

**Floor pads → ESP32-S3 → TouchDesigner**

1. ESP32-S3 reads 4 pins with `INPUT_PULLUP` and a 30 ms debounce, and prints `P1:1` when pad 1 is pressed and `P1:0` when released.
2. TouchDesigner's Serial DAT reads the lines (115200 baud) and triggers forest events.
3. 3 or more pads at once = one big shared breath.

Fallback with no code: a "zero delay" USB arcade encoder (about €10) shows up as a game controller, read with the Joystick CHOP.

**Projection on one wall**

1. One forest canvas in TouchDesigner.
2. One Window COMP per projector.
3. Corner pin to the wall; soft blend where two projectors overlap.
4. Test brightness on site during build-up (7 to 12 Dec).

Projector notes from the board: a standard beamer has a throw ratio of about 1.5 (a 5 m wide image needs the beamer ~7.5 m from the wall). Mount it high (3.5 m+) so the beam passes over heads. Ask for at least 3,000 ANSI lumens. Project on a light surface, never on black fabric.

## Wiring plan

Each pad holds only its switches and the end of its cable: no breadboard, no electronics on the floor. Cables run flat along the floor edge to the wall under rubber cable covers or gaffer tape, about 10 m each, and plug into the control box with a 2-pin plug.

**Inside one pad:** 2 microswitches wired in parallel (main in the middle, backup near a corner). If one breaks, the other still closes the circuit. Solder, then cover each joint with heat shrink.

| Pad wire | Goes to |
|---|---|
| Wire A (signal) | Switch NO → ESP32-S3 GPIO pin |
| Wire B (return) | Switch COM → GND |

### Pin map

The board's 13 Nov pin map (GPIO 13, 14, 25, 26, spare 27) was made for a classic ESP32. **GPIO 25 and 26 are not usable on an ESP32-S3** (25 does not exist, 26 is used by the flash), so the map needs to change. Proposed **(to confirm on the actual board)**:

| Pad | ESP32-S3 pin | Return | Sends to TD |
|---|---|---|---|
| Pad 1 | GPIO 4 | GND | `P1:1` / `P1:0` |
| Pad 2 | GPIO 5 | GND | `P2:1` / `P2:0` |
| Pad 3 | GPIO 6 | GND | `P3:1` / `P3:0` |
| Pad 4 | GPIO 7 | GND | `P4:1` / `P4:0` |
| Spare | GPIO 15 | GND | `P5:1` / `P5:0` |

Pins to avoid on the ESP32-S3: strapping pins 0, 3, 45 and 46; GPIO 19 and 20 (USB); GPIO 26 to 32 (flash); and GPIO 33 to 37 on boards with octal PSRAM.

**Control box:** ESP32-S3 on a screw-terminal adapter in a small box, powered and connected by one USB data cable to the show PC. The show PC, Kinect adapter and projectors run from Transfo's 230 V power strips.

## Buy list

| Item | Qty | Where | Price |
|---|---|---|---|
| Kinect v2 (second-hand) | 1 | 2dehands / Marktplaats | €30–50 |
| Kinect v2 PC adapter (USB 3 + power) | 1 | Online | €15–30 |
| Lever microswitch 5–15 A (V-type / KW11) | 9 (2 per pad + 1 spare) | Online, pack of 10 | €3–5 |
| Plywood 9 mm + 6 mm, foam strips, EVA foam | for 4 pads | DIY store offcuts, puzzle mats | €20–35 |
| Felt or fake moss cover | 4 | Action / hobby shop | €7–15 |
| 2-core bell wire | ~40 m (4 × 10 m) | DIY store | €10–15 |
| ESP32-S3 screw-terminal adapter + small box | 1 + 1 | DIY store / online | €5–10 |
| 2-pin plug + socket pairs | 4 | Online / electronics shop | €3–5 |
| Gaffer tape + rubber cable protectors | 2 rolls + 2 | Borrow first | €20–45 |
| HDMI cable 10–15 m (only if we cannot borrow) | 1–2 | Online | €0–30 |
| Active USB 3 extension (only if the Kinect is far) | 1 | Online | €0–25 |

**Total: about €115 to €280.** €115 if we borrow the PC, projectors, HDMI cables and tape; €280 if we buy every small part. The TouchDesigner Educational licence (+ about €280) only if we want full HD.

**Already have or borrow:** ESP32-S3 board, the depth → TouchDesigner firefly prototype, a show PC with a dedicated GPU (school or team), projectors and power strips (Transfo).

## Reliability

- TouchDesigner auto-starts with the PC; the whole project is one file we can restart in a minute.
- If a sensor fails, the forest keeps breathing on its own.
- Spares on site: 1 pad, 1 ESP32-S3, spare microswitches.
- 5-hour burn-in test during build-up week.
