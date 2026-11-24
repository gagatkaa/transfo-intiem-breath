# Final projection: 3 projectors, 3 Kinects, sprites, pads

> **What this is:** the TouchDesigner file for the event, built by one script on the **free** licence. It builds on [`combined-prototype`](../combined-prototype/).
>
> **Status:** the script is written. The pad and firefly logic was tested in a simulation, and the shaders were compiled and rendered outside TouchDesigner (the previews below). It has **not yet run in real TouchDesigner**. All art in `art/` is a **placeholder** until Rafaela's drawings are ready.

![](preview-rabbit-deer.png)

| Pad 3 + 4: mushrooms, trees glow | All 4: breathe in | All 4: burst |
|---|---|---|
| ![](preview-mush-trees.png) | ![](preview-all4-in.png) | ![](preview-all4-burst.png) |

(The 3 projector images put side by side with a 10 % overlap, rendered outside TD. The cloud of fireflies in the middle is a test visitor in front of Kinect 2.)

## What's new compared to the combined prototype

| | Combined prototype | Final projection |
|---|---|---|
| Projectors | 2 | **3**, each its own 1280×720 slice + Window COMP |
| Backgrounds | 2 PNGs, edge to edge | **3 PNGs** (`background_1/2/3.png`), **soft-blended** where they overlap (10 % by default) |
| Depth | 1 Kinect over the whole wall | **1 Kinect per projector**. Kinect 1 only sees people in front of projector 1, and so on |
| Rabbit | 9 separate PNGs | **sprite sheet** `rabbit_sheet.png` |
| Deer, mushrooms | drawn shapes | **sprite sheets** `deer_sheet.png`, `mushroom_sheet.png` |
| Bushes | drawn shapes | **`bushes.png`**. It rustles when the rabbit goes in or comes out |
| Fireflies | 8 sliders | **17 sliders**, incl. colour, brightness, twinkle, speed and the all-4 glow |
| Arduino | `PAD1:1` @ 115200 | **the same**, nothing to change on the Arduino |

## The pads

| Pad | What happens |
|---|---|
| **1** press | The rabbit peeks out of the left bush, looks around, and hops across the wall into the right bush. The next press sends it back. |
| **2** press | The deer steps out from behind a tree, stands and breathes, then walks back. It stays as long as someone stands on the pad. |
| **3** hold | Mushrooms grow along the floor, starting near pad 3, and glow. They fade when you step off. |
| **4** hold | The trees sway and the moss glows in a slow breathing rhythm. |
| **All 4** hold | **Special moment.** The fireflies gather in the middle and the forest fills with light (3.5 s), then they burst out over all 3 projectors. |

## What's in this folder

| File | What it is |
|---|---|
| `td/build_final_projection.py` | Builds the whole network |
| `art/` | The 7 art files. **Placeholders now.** Replace them with the real art, same names |
| `preview-*.png` | What it looks like |

## The art files

Put all 7 in one folder (by default `art/` next to this README). The names must be exactly these:

| File | Size | What to draw |
|---|---|---|
| `background_1.png` | 1280 × 720 | left part of the forest (projector 1) |
| `background_2.png` | 1280 × 720 | middle part (projector 2) |
| `background_3.png` | 1280 × 720 | right part (projector 3) |
| `rabbit_sheet.png` | max 1280 × 1280 | rabbit hop, frames in a grid. Placeholder: 4 columns × 2 rows = 8 frames of 256 × 256 |
| `deer_sheet.png` | max 1280 × 1280 | deer walk cycle. Placeholder: 4 × 2 = 8 frames of 320 × 320 |
| `mushroom_sheet.png` | max 1280 × 1280 | one mushroom growing, small to big. Placeholder: 6 × 1 = 6 frames of 128 × 128 |
| `bushes.png` | max 1280 × 1280 | one bush (used twice, the right one mirrored). Placeholder: 640 × 400 |

**Why max 1280:** the free licence shrinks any image bigger than 1280 px. So a whole sprite sheet has to fit in 1280 × 1280.

**Rules for the sprite sheets (tell Rafaela):**
1. Transparent background, PNG.
2. All frames the same size, in a grid. Frames are read **left to right, then the next row**.
3. The animal **faces right** and its feet touch the **bottom edge** of each frame, centred.
4. Rabbit: frame 1 = sitting. All frames together = one hop.
5. Deer: frame 1 = standing still. All frames together = one walk cycle.
6. Mushroom: frame 1 = tiny, last frame = fully grown.
7. Bush: the bottom edge sits on the forest floor.

If a sheet has a different grid, change **columns / rows / frames** on the **Art** page. No need to rebuild.

**Painting the 3 backgrounds with blending:** with **Overlap 0.1** the last 10 % (128 px) of `background_1.png` lands on the same spot of the wall as the first 10 % of `background_2.png`. Same for 2 and 3. Paint those strips the same on both images. Easiest: paint one wide image of **3584 × 720** and cut it into 3 pieces of 1280 px, starting at x = 0, 1152 and 2304. If the projectors overlap more or less on the wall, change **Overlap** on the **Projectors** page and use a new step of `1280 × (1 − overlap)`.

## Set it up, one step at a time

**You need:** TouchDesigner 2023 or newer, the Arduino on USB, the Kinects with their adapters, 3 projectors (or test on 1 screen).

### 1. Get the files on your PC

Copy the whole `final-projection` folder into your repo: `E:/BT/transfo-intiem-breath/prototypes/final-projection/`.

### 2. Build it

1. Close the Arduino Serial Monitor and the old `combined.toe` (only one program can use the Arduino and the Kinects).
2. Open TouchDesigner, **File → New**.
3. **Alt+T** opens the Textport. Paste this and press **Enter**:
   ```python
   exec(open(r'E:/BT/transfo-intiem-breath/prototypes/final-projection/td/build_final_projection.py').read())
   ```
4. The Textport says `projection built at /project1/projection`, `all 7 art files found` and, a second later, `all shaders OK`.
   If it lists **"Some settings could not be applied"**, set those by hand (each line names the node).
5. **File → Save As** → `projection.toe`.

### 3. Tell it how many Kinects you have

Click the **projection** box once, open the **Kinects** page.

- **Only 1 Kinect plugged in?** Set **Projector 2: depth from** and **Projector 3: depth from** to **None**.
- **All 3 Kinects?** Leave all on **Kinect**. If Kinect 2 shows the people of projector 3, swap the **Kinect number** (0, 1, 2) of those two projectors.
- Step out of view and hold **Capture empty room** for 1 second.

Check: inside `projection`, `depth_1`, `depth_2`, `depth_3` show you as a bright shape when you stand in front of that Kinect.

Each Kinect needs its own USB controller (a laptop often has only 1 or 2: test early, a PCIe USB card in a desktop is safest). Point them so their views only touch at the edges.

### 4. Test the pads

1. **Pads** page: set **Arduino COM port** (for example `COM7`).
2. Hold **Test pad 1 … 4**, or tick **Test all 4 pads together**. Watch `out1`, `out2`, `out3` inside `projection`.
3. Then press the real buttons. The small dots on the floor light up.

The final pads on the ESP32 work the same way, as long as it sends `PAD1:1` / `PAD1:0` at 115200. Only the COM port changes.

### 5. Put it on the projectors

1. Windows: **Settings → System → Display → Extend these displays**.
2. Inside `projection`, click `window1`, set **Monitor** to projector 1, press **Open as Separate Window**. Same for `window2` and `window3`.
3. **Projectors** page → **Show: Alignment grid**. Move the projectors until the yellow circle in each overlap is one clean circle. Then **Show: Flat grey**: the overlaps should be as bright as the rest (if they're brighter, raise **Blend gamma**; darker, lower it).
4. Set **Show** back to **Scene**.

### 6. Swap in the real art

Copy Rafaela's files over the placeholders in `art/` (same names). If TD still shows the old picture, click that Movie File In node (`background_1`, `rabbit_sheet`, …) and press **Reload File** in its parameters. Then:

- Set `GROUND`, `BUSH_X` and `DEER_TREE_X` at the top of the `world_script` DAT (inside `projection`) so the animals stand on the painted floor and the deer comes out from behind a painted tree.
- Set the sizes on the **Art** page (rabbit / deer / mushroom / bush height).

## Settings

Click the **projection** box. It has 5 pages:

- **Pads:** COM port, test buttons, floor dots.
- **Fireflies:** number, size, glow size, brightness, **colour**, twinkle speed, flying speed, flutter, pull to visitors, near threshold, breath length, visitor silhouette, and the all-4 moment: glow strength, glow colour, gather size, burst strength, extra sparks.
- **Art:** art folder, background brightness, tree sway, and per sprite: height, facing right, columns / rows / frames. Mushroom count and glow. Bush height, mirror the right bush.
- **Kinects:** per projector: depth from (Kinect / webcam page / none), Kinect number, mirror. Nearest / furthest distance, capture empty room.
- **Projectors:** show (scene / grid / flat grey), overlap, edge blend, blend gamma, brightness.

At the top of `world_script` (live after you edit):

| Value | What it does |
|---|---|
| `PAD_X` | Where the pads lie along the wall (0 = left, 1 = right). Pad 3's mushrooms start here |
| `BUSH_X`, `DEER_TREE_X`, `GROUND` | Where the bushes and the deer's tree are, height of the floor |
| `RABBIT_SIT_FRAME`, `RABBIT_HOP_FIRST`, `RABBIT_HOP_LAST` | Which frame it sits on, which frames play during a hop (0 = up to the last frame) |
| `SPRITE_LIFT` | `False` if the rabbit frames already have the jump height drawn in |
| `DEER_STAND_FRAME`, `DEER_WALK_FIRST`, `DEER_WALK_LAST`, `DEER_STEP_TIME` | Which deer frames stand and walk, how fast one step cycle is |
| `HOP_*`, `PEEK_*`, `DEER_WALK*`, `DEER_STAND`, `GROW_TIME`, `FADE_TIME`, `TREES_ON/OFF`, `INHALE_TIME`, `REST_TIME` | Timings |

## How it works

```
Arduino ─"PAD1:1"─► serial1 ─► pads (CHOP) ──────────────┐
Kinect 1 ─► kinect_small1 ─► kinect_depth1 ─► depth_switch1 ─► depth_1 ─┐
Kinect 2 ─► …                                             ─► depth_2 ─┤
Kinect 3 ─► …                                             ─► depth_3 ─┤
                                                                      ▼
                           ticker (every frame) ─► world (Script TOP) + anim (Script CHOP)
                                                     fireflies          rabbit / deer / mushrooms / trees / bushes
For each projector N:
  background_N + deer_sheet + mushroom_sheet ─► artA_N ─┐
                       rabbit_sheet + bushes ─► artB_N ◄┘
               world + depth_N + artB_N ─► sliceN ─► keystoneN ─► outN ─► windowN
```

- Every GLSL TOP has at most 3 inputs (a 4th input didn't connect reliably when built by script).
- `artA` and `artB` read positions and sprite frames from the `anim` CHOP. `slice` reads the fireflies from `world`. All of them know which part of the wall they are, so the rabbit, deer and fireflies cross from one projector to the next.
- Each Kinect's people are placed on its own projector's part of the wall, so the fireflies fly to the person in front of that projector.
- Shader errors: look at the `artA_N_errors`, `artB_N_errors`, `sliceN_errors` Info DATs.

## Troubleshooting

| Problem | Fix |
|---|---|
| Red `kinect2` / `kinect3` | That Kinect isn't plugged in: set its projector to **None** on the Kinects page. Or 2 Kinects on one USB controller: use another USB port. |
| Kinect TOP has no **Sensor** parameter (Textport says so) | Pick the Kinect by hand on `kinect1/2/3` |
| A sprite looks cut in half or shows 2 animals | Wrong **columns / rows** on the Art page |
| Animal faces the wrong way | Untick **drawn facing right** on the Art page |
| A dark or light line between projectors | Projectors not lined up: use the grid (step 5). Overlap on the wall must match **Overlap** |
| `serial1` "could not open port" | Wrong COM port, or the Serial Monitor / old TD file still has it open |
| Test pads work, real ones don't | Look at `serial1`: new `PAD1:1` lines must appear. Row/Callback Format must be **One Per Line** |
| Fireflies jump or sit in a grid | `world` must be 32-bit float (Common page → Pixel Format) |
| Low frame rate | Lower **Number of fireflies** or **Glow size**, or **Number of mushrooms** |
