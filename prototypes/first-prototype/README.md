# Combined prototype: pads + depth fireflies + 2 projectors

> **What we're testing:** the whole installation loop in **one TouchDesigner file** on the **free** licence: the 4 floor pads (Arduino), the depth-camera fireflies and the forest spread over 2 projectors as one wall. Every pad does something different in the scene.
>
> **Status:** the build script is written. The pad logic was tested in a simulation and the shader was compiled and rendered outside TouchDesigner (the previews below). It has **not yet run in real TouchDesigner**.

It joins three earlier prototypes into one network called `combined`:

| From | What it brings |
|---|---|
| [`depth-to-td`](../depth-to-td/) | webcam depth over WebSocket, fireflies that fly to visitors |
| [`multi-projector`](../multi-projector/) / [`firefly-wall-combined`](../firefly-wall-combined/) | one wall over several projectors, edge blending, keystone |
| [`arduino-buttons-to-td`](../arduino-buttons-to-td/) | 4 buttons on the Pro Micro, `PAD1:1` / `PAD1:0` over USB serial |

The forest is still a **placeholder** (dark trunks, two bushes, a rabbit made of simple shapes). Jan's forest replaces it next sprint.

## What each pad does

| Pad | Action | What happens |
|---|---|---|
| **1** | press | **Rabbit.** It peeks out of the bush on the left, looks around, then hops across the whole wall into the bush on the right. The next press sends it back the other way. Presses while it is running are ignored. |
| **2** | press | **Breath ripple.** Two soft blue rings of light breathe out from the pad's spot and fade over 6 seconds. |
| **3** | hold | **Glowing mushrooms.** While you stand on it, teal mushrooms grow along the forest floor, starting near the pad and spreading out. Step off and they slowly fade. |
| **4** | hold, then step off | **Gather and burst** (breathe in, breathe out). While held, all fireflies fly together into a warm glow. When you step off, they burst outward with a ring of light and drift back. |
| **3 or 4 pads** | together | **Shared breath.** The whole forest slowly brightens while 3+ pads are held. |

Small dots on the floor light up while a pad is pressed, so you can see TD gets the signal. Turn them off on the **Pads** page.

| Pad 1: rabbit peeks out | Pad 2: breath ripple |
|---|---|
| ![](preview-pad1-rabbit-peek.png) | ![](preview-pad2-ripple.png) |
| **Pad 1 + 3: rabbit hops, mushrooms grow** | **Pad 4: gather (held)** |
| ![](preview-pad1-rabbit-hop-pad3-mushrooms.png) | ![](preview-pad4-gather.png) |
| **Pad 4: burst (released)** | |
| ![](preview-pad4-burst.png) | |

(Previews are the 2 projector images put side by side, rendered outside TouchDesigner.)

## What's in this folder

| File | What it is |
|---|---|
| `td/build_combined_prototype.py` | Builds the whole network for you |
| `preview-*.png` | What each pad effect looks like |

You also need, from the other prototype folders:

- `../arduino-buttons-to-td/pad-test.ino`: the Arduino sketch. **No change needed**, the one you already uploaded works.
- `../firefly-wall-combined/depth-camera.html`: the depth camera page.

## Set it up, step by step

**You need:** TouchDesigner 2023 or newer, the Arduino Pro Micro with the 4 buttons on USB, Chrome or Edge, a webcam, and 2 projectors (or a second monitor) on the laptop.

### 1. Check the Arduino

1. Plug in the Pro Micro. The `pad-test.ino` sketch should already be on it.
2. Find its COM port: in the Arduino IDE, **Tools → Port** (for example `COM7`), or in Windows **Device Manager → Ports (COM & LPT)**.
3. **Close the Arduino Serial Monitor and your old `pad-test` TouchDesigner file.** Only one program can use a COM port at a time. If something else has it open, TD can't read the buttons.

### 2. Windows display settings

1. Connect both projectors.
2. **Settings → System → Display**, choose **Extend these displays**, and set each projector to its native resolution.

### 3. Build the network

1. Open TouchDesigner and start a **new project** (File → New).
2. Press **Alt+T** to open the Textport.
3. Paste this line and press **Enter**:
   ```python
   exec(open(r'E:/BT/transfo-intiem-breath/prototypes/combined-prototype/td/build_combined_prototype.py').read())
   ```
   If your repo is somewhere else, change the path. In File Explorer, Shift + right-click the `.py` file → **Copy as path**, paste it between the quotes and remove the extra `"` marks.
4. The Textport prints `combined built at /project1/combined ...`. If it also prints **"Some settings could not be applied"**, set those by hand (each line names the node and the parameter).
5. **File → Save As** → `combined.toe`. From now on you just open this file.

### 4. Set the COM port and test the pads

1. In `/project1`, click the **combined** box once (don't go inside) and open the parameter window (**P** if it's not open).
2. Open the **Pads** page. Set **Arduino COM port** to your port, for example `COM7`.
3. **First test without the Arduino:** on the same page, click and hold **Test pad 1 … Test pad 4**. Look at the `out1` / `out2` viewers inside `combined` and you should see the effects from the table above.
4. **Then press the real buttons.** The floor dots light up and the effects happen.
   - Nothing happens? Go inside `combined` and look at `serial1`. New `PAD1:1` lines must appear when you press. Then check `pads` (Constant CHOP): `pad1` should go to 1 while pressed.

### 5. Start the depth camera

1. Open `prototypes/firefly-wall-combined/depth-camera.html` in **Chrome or Edge**.
2. Check the address field says `ws://127.0.0.1:9980` (not `localhost`).
3. Press **Start**, allow the camera, and tick **Send to TD**. The label switches to *connected*, and `depth_in` inside `combined` starts updating.
4. Walk in front of the camera: the fireflies fly to where you are on the wall. The room needs light for the AI depth.

### 6. Put it on the projectors

1. Go inside `combined`. Click `window1`, set **Monitor** to projector 1, check **Borders** is off, press **Open as Separate Window**.
2. Same for `window2` and projector 2.
3. To line them up: click the `combined` box → **Projectors** page → **Show: Alignment grid**, and follow [Line up the projectors](../firefly-wall-combined/README.md#line-up-the-projectors). Set **Show** back to **Scene** after.
4. Close a window with **Esc** or **Close Window** on the Window COMP.

## Settings

Click the **combined** box. It has three parameter pages:

- **Pads:** COM port, the 4 test buttons, floor dots on/off, rabbit size.
- **Fireflies:** number, size, glow, near threshold, pull to visitors, flutter, breath length, visitor silhouette (same as firefly-wall-combined).
- **Projectors:** show (scene / grid / flat grey), overlap, edge blend, blend gamma, brightness.

More values are at the top of the `world_script` DAT inside `combined`. After editing, the change is live:

| Value | What it does |
|---|---|
| `PAD_X` | Where on the wall each pad's effect starts (0 = left, 1 = right). Set these to match where the pads lie on the floor. |
| `BUSH_X`, `GROUND` | Where the rabbit's bushes are, height of the forest floor |
| `HOP_LEN`, `HOP_HEIGHT`, `HOP_TIME`, `PEEK_OUT`, `LOOK_TIME` | How the rabbit moves |
| `RIPPLE_LIFE` | How long the breath ripple lasts |
| `GROW_TIME`, `FADE_TIME` | How fast the mushrooms grow and fade |
| `GATHER_Y`, `GATHER_RADIUS`, `BURST` | Where the fireflies gather and how hard they burst |

The colours and shapes are in the `slice_shader` DAT.

## How it works

```
Arduino Pro Micro ─USB serial "PAD1:1"─► serial1 (Serial DAT) ─► pads (Constant CHOP: pad1..pad4)
                                                                     │
webcam ─► depth-camera.html ─WebSocket─► webserver1 ─► depth_in ─► depth_source
                                                                     │
                       ticker (every frame) ─► world (Script TOP) ◄──┘   reads pads + depth + Test pad buttons
                                                 │  row 0: one pixel per firefly
                                                 │  row 1: effect data (rabbit, ripple, mushrooms, gather)
                                                 ▼
                     slice1 (GLSL) ─► keystone1 ─► out1 ─► window1 → projector 1
                     slice2 (GLSL) ─► keystone2 ─► out2 ─► window2 → projector 2
```

- **Pads.** `serial1` reads lines from the Arduino. `serial_callbacks` turns `PAD2:1` into `pad2 = 1` on the `pads` CHOP. The Test pad buttons on the Pads page do the same thing without the Arduino.
- **world** runs once per frame in Python. It notices when a pad is **just pressed** or **just released**, runs the rabbit's little state machine (hidden → peek → hop → rest → hop … → hidden), ages the ripple, grows the mushrooms, moves the fireflies, and writes everything into a tiny 32-bit float texture.
- **The slices** are one GLSL shader per projector. Each one reads that texture and draws only its own part of the wall: forest, mushrooms, rabbit, bushes, fireflies and glow, then the edge blend. That way the rabbit and the fireflies cross the seam smoothly and no image is wider than 1280 px (free licence).

## Add a third projector

Change `PROJECTORS = 2` to `3` at the top of the script and run it again. The wall gets wider. The rabbit's bushes and the pad spots stay at the same share of the wall.

## Switch to the Kinect

Same as in firefly-wall-combined: wire the remapped Kinect TOP into `depth_source` instead of `depth_in`. See [Switch to the Kinect](../firefly-wall-combined/README.md#switch-to-the-kinect).

## Troubleshooting

| Problem | Fix |
|---|---|
| `serial1` shows an error or "could not open port" | Wrong COM port, or another program has it open: close the Arduino Serial Monitor and the old pad-test file. Unplug and replug the Arduino, then toggle **Active** on `serial1` off and on. |
| `serial1` gets lines but nothing happens | Look at `pads`. If it stays 0, check the lines look exactly like `PAD1:1`, and that **Row/Callback Format** on `serial1` is **One Per Line**. |
| Test buttons work, real buttons don't | Serial problem, see the two rows above. |
| Pad 1 does nothing | The rabbit is still running. Wait until it is back in a bush (about 7 s), then press again. |
| Pad 3 / 4 only flash | These are **hold** pads: keep the button pressed. |
| Page keeps saying "waiting for TD…" | Use `ws://127.0.0.1:9980`, allow TouchDesigner through the Windows firewall, check `webserver1` is Active. |
| Fireflies jump or sit in a grid | `world` isn't 32-bit: set its **Pixel Format** (Common page) to *32-bit float (RGBA)*. |
| Black slices | Each `slice` needs `world` in input 0 and `depth_source` in input 1. Errors are in the GLSL TOP's info (middle-click it). |
| Low frame rate | Lower **Number of fireflies** or **Glow size** on the Fireflies page. |
| Window opens on the wrong screen | Change **Monitor** on that Window COMP and reopen it. |

## Next steps

1. **First run in real TouchDesigner** with the Arduino and 2 projectors. Fix anything the Textport reports, save `combined.toe`.
2. **Set `PAD_X`** to where the pads will lie in front of the wall, so each effect starts near the person who pressed.
3. **Replace the placeholders** with Jan's forest and rabbit (as images or video into the slices).
4. **Swap the buttons for the real pads** once they're built (same wiring: pin to GND).
5. **Add sound** later: the `pads` and `stats` CHOPs can drive audio directly.
