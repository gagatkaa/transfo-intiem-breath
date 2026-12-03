# Final installation: the TouchDesigner file for the event

> **What this is:** the final TD file, built by one script on the **free** licence: 3 Kinects, 3 projectors with a soft blend, the forest in 3 layers (separate images per projector), the sprites, the 4 pads, the breathing glow and the idle moments.
>
> **Status:** the script is written. The pad, idle and firefly logic ran in a simulation, and all 10 shaders were compiled and rendered outside TouchDesigner (the previews below). It has **not yet run in real TouchDesigner**. All art in `art/` is a **placeholder** (each image says `PLACEHOLDER back 1` etc. in its corner).

![](preview-idle.png)

| Pad 1 rabbit + pad 2 deer | Pad 3 mushrooms + pad 4 trees and leaves |
|---|---|
| ![](preview-pad1-rabbit-pad2-deer.png) | ![](preview-pad3-mushrooms-pad4-leaves.png) |
| **Idle: the deer looks out, a faint rabbit far away** | **All 4 pads: the burst** |
| ![](preview-idle-deer-far-rabbits.png) | ![](preview-all4-burst.png) |

`preview-your-rabbit-and-deer-test.png` is a test with your rabbit and deer sheets (from your screenshots). `preview-breath-in-vs-out.png` shows the same spot breathing in (left) and out (right). `preview-idle-rabbit-ears-zoom.png` shows the ears over the bush.

(The 3 projector images put side by side with the 10 % overlap, rendered outside TD.)

## What it does

| | What happens |
|---|---|
| **Breath** | One clock for the whole forest: **4 s in, 6 s out**. The **glow of the fireflies and the mushrooms** swells on the inhale and fades on the exhale. The trees sway gently with it. (The layers don't move apart any more; that is the "Breath drift" slider, now 0.) |
| **Depth** | Fireflies on all 3 layers: far = small, dim, bluer; front = big and soft. Mushrooms on all 3 layers too: small far away, big in front. **Only the front fireflies fly to the visitors** the Kinects see. |
| **Pad 1** press | The rabbit peeks out of its **front bush at the far left** and hops across the whole wall, on the front ground, into the **front bush at the far right**. Next press: back again. |
| **Bushes** | 4 bushes: 2 big ones on the **front** layer at the far left and far right (the rabbit hides there), and 2 smaller ones on the **middle** layer at 30 % and 70 % (decoration). All 4 use `bushes.png`. |
| **Pad 2** press | The deer steps out from behind its tree, stands and breathes, walks back. Stays while someone stands on the pad. |
| **Pad 3** hold | Mushrooms grow on every layer, starting near pad 3: front first, then middle, then far away. About 30 % of the mushrooms are always there, breathing. |
| **Pad 4** hold | **The trees move** (gusts roll through the forest), **leaves fall from every tree layer** (half of them near pad 4), land on the ground and fade. The leaves are blue-green. (The old "roots of light" in the trunks is **off**; it can be switched on again on the **Pad 4** page.) |
| **All 4** | The fireflies gather in the middle (3.5 s), then burst out over all 3 projectors. |
| **Idle** | Nobody on a pad for **1 minute**: the **rabbit's ears pop up** over its front bush (they twitch, go down, come up once more), or the **deer looks out from behind its tree**. They take turns, again after every minute without a pad. |
| **Middle rabbit** | Also an idle moment (they take turns with the ears and the deer): a smaller rabbit peeks out of one **middle** bush and hops to the other one. |
| **Far rabbits** | Every 45 to 120 s, 1 (sometimes 2) **faint rabbits hop on the back layer**, small and in the haze, so you only notice them if you look. |
| **Ambient** | Every 25 to 60 s: fireflies flash in a wave, a few leaves fall, or eyes blink in the dark. |

## What's in this folder

| | |
|---|---|
| `td/build_final_installation.py` | builds the whole network |
| `art/` | the 14 art files (TD loads them all from here on its own). **Placeholders.** Replace them with the real art, same names |
| `tools/make_placeholder_art.py` | how the placeholders were made (not needed for the event) |
| `preview-*.png` | what it looks like |

## The art files

All in one folder: by default **`E:/BT/art`** (change it on the Art page). Anything missing there falls back to the placeholders in `art/` next to this README. The names must be exactly these:

| File | Size | What it is |
|---|---|---|
| `back_1.png`, `back_2.png`, `back_3.png` | 1280 × 720, **opaque** | the far forest, one piece per projector. Ground line at about **30 %** of the height |
| `mid_1.png`, `mid_2.png`, `mid_3.png` | 1280 × 720, **transparent** | the middle trees + middle ground, ground line at about **20 %** |
| `front_1.png`, `front_2.png`, `front_3.png` | 1280 × 720, **transparent** | the big front trunks + front ground, ground at about **7 %**. Keep the middle open |
| `rabbit_sheet.png` | max 1280 × 1280 | rabbit: frame 1 sitting, the rest one hop |
| `deer_sheet.png` | max 1280 × 1280 | deer walk (now 4 × 2) |
| `mushroom_sheet.png` | max 1280 × 1280 | mushroom version 1 growing, small to big |
| `mushroom_sheet_2.png` | max 1280 × 1280 | mushroom version 2 growing, small to big. Every mushroom is version 1 or 2 at random (about half each) |
| `bushes.png` | max 1280 × 1280 | one bush, used 4 times (2 front, 2 middle; the right ones mirrored) |

`_1` = projector 1 (left), `_2` = middle, `_3` = right.

**Cutting the layers:** paint each layer as **one wide image of 3584 × 720** and cut it into 3 pieces of 1280 × 720 starting at **x = 0, 1152 and 2304**. The pieces overlap by 128 px; that strip is shown by both projectors and blended, so it must be the same on both pieces. If you change the overlap, the **Image cut points** line on the **Projectors** page shows the new size and cut points.

**Sprite rules:** transparent PNG, the animal faces **right**. **The layout doesn't matter:** TD finds every drawing in the sheet by itself (any number of rows and columns, frames don't have to line up in a grid) and reads them top row first, left to right. Just leave a little empty space between the drawings. Each frame is drawn with its lowest point (the feet) on the ground, so there's no need to line up the feet. Rabbit frame 1 = sitting, deer frame 1 = standing, mushroom frame 1 = tiny. The Textport prints e.g. `rabbit_sheet -> found 6 frames`. If it can't find them, it says so and uses columns / rows / frames from the Art page. (Switch off **Find the sprite frames by themselves** on the Art page to use columns / rows / frames instead.)

**Where things stand on the wall:** move the deer and the 4 bushes with the **position** sliders on the **Art** page (0 = left edge of the wall, 1 = right edge): front bushes 0.035 and 0.965, middle bushes 0.30 and 0.70, deer 0.45 (paint a **wide** tree there in the mid layer so the deer can hide). The height of each layer's ground is on the Art page too. The pads' effect positions are at 20/40/60/80 % (`PAD_X` at the top of `world_script`). Paint ~30 px of extra branches above the top edge of the tree layers: the sway moves the tops a little.

## Set it up, one step at a time

**You need:** TouchDesigner 2023 or newer, the Arduino on USB, the 3 Kinects, 3 projectors (or test on 1 screen).

### 1. Get the files on your PC

Copy the whole `final-installation` folder to `E:/BT/transfo-intiem-breath/prototypes/final-installation/`.

### 2. Build it

1. Close the Arduino Serial Monitor and other TD files that use the Arduino or the Kinects.
2. TouchDesigner: **File → New**, press **Alt+T**, paste this and press **Enter**:
   ```python
   exec(open(r'E:/BT/transfo-intiem-breath/prototypes/final-installation/td/build_final_installation.py').read())
   ```
3. The Textport says `all 14 art files found` and a second later `installation: all 39 shaders OK`. If it names a problem, copy those lines to me.
4. **File → Save As** → `installation.toe`.

### 3. Look at it

Double-click the **installation** box and look at `preview`: the 3 projectors side by side, small. `out1`, `out2`, `out3` are the full projector images.

### 4. Try the pads without the Arduino

Click the **installation** box, **Pads** page. **Test pad 1** and **2** are buttons (press once). **Test pad 3** and **4** are switches: on = someone is standing on it. **Test all 4 pads** = the special moment.

On the **Idle** page you can show the rabbit ears, the deer peek and the far rabbits right away. To see the real idle: set **Seconds without a pad** to 10, wait.

### 5. The real pads

**Pads** page → **Arduino COM port** (for example `COM7`). Press the real buttons: the small dots on the floor light up. Nothing changes on the Arduino (`PAD1:1` / `PAD1:0` at 115200).

### 6. The Kinects

**Kinects** page. Each projector has: **depth from** (Kinect / None), **Kinect number** (0, 1, 2) and **mirror**.

- A Kinect not plugged in yet? Set that projector to **None**.
- If Kinect 2 shows the people of projector 3, swap the **Kinect number** of those two.
- Step out of view and hold **Capture empty room** for 1 second.

Check: `depth_1`, `depth_2`, `depth_3` show you as a bright shape.

### 7. The projectors and the blend

1. Windows: **Settings → System → Display → Extend these displays**.
2. Click `window1`, set **Monitor** to projector 1, press **Open as Separate Window**. Same for `window2` and `window3`.
3. **Projectors** page → **Show: Alignment grid**. Drag **Overlap between projectors (%)** (10 by default) until the grid lines run straight from one projector into the next and the yellow circle in each overlap is **one** clean circle. Everything follows the slider live.
4. **Show: Flat grey**: the overlaps should be as bright as the rest. Brighter → raise **Blend gamma**; darker → lower it.
5. Keystone: drag the corners of `keystone1`, `keystone2`, `keystone3`.
6. **Show** back to **Scene**.

### 8. Swap in the real art

**All art comes from the art folder and connects on its own.** Every image node (`back_1` … `front_3`, `rabbit_sheet`, `deer_sheet`, `mushroom_sheet`, `bushes`) reads its file from the **Art folder** on the **Art** page (default **`E:/BT/art`**), so you never connect images by hand.

1. Save the real image into the art folder with the same name (for example `mid_2.png`). `.png` or `.jpg` both work.
2. That's it: TD checks the folder every second and loads a new or changed file by itself.
3. The **Art files** line on the **Art** page says `all 13 art files found`, or which ones are **MISSING**, or which ones still use the **PLACEHOLDER** (a file that is not in your art folder is taken from `prototypes/final-installation/art/` until you add yours).
4. Your art in another folder? Change **Art folder** on the Art page (backslashes, quotes or a `\` at the end are fine); all 14 nodes follow. **Reload all art now** reloads everything.

## The controls (click the installation box)

- **Pads:** COM port, test pads, pad dots, **pad 3 mushrooms grow time** (1.5 s) and **go away time** (2.5 s), **how quick each mushroom plays its drawings** (1.5). 
- **Breath:** breathe in / out seconds, **glow breathes** (fireflies + mushrooms), tree sway, breath drift (0 = off), light rays, dust.
- **Pad 4:** how much the trees move, leaves per second, leaf size, roots of light on/off (off) + strength + colour.
- **Idle:** idle on/off, middle rabbit on/off + size + Show now, **seconds without a pad** (60), rabbit ears on/off + how much comes up, deer peek on/off, far rabbits on/off + gaps + how visible + size, **Show now** buttons.
- **Ambient:** events on/off, gaps, each event on/off + **Show now**.
- **Fireflies:** number (whole wall), size, glow, brightness, colour, twinkle, **flying speed** (0.5; the fireflies stay spread over the whole wall at any speed), flutter, pull to visitors, near threshold, silhouette.
- **All 4 pads** (the special moment): **Show now** button, breathe-in time (3.5 s), gather size and place (left / right, height), glow strength + colour, burst strength (0.6), extra sparks (300), how long the sparks last (5 s), **break before the next one** (30 s), **only once while people stay on the pads** (on).
- **Art:** **blend between drawings** for rabbits + deer (0.4) and for mushrooms (1) (0 = jump, 1 = smoothest), **Deer up / down**, **positions** of the deer and the 4 bushes (0 = left edge of the wall, 1 = right edge), **extra bush under each front bush** (on by default: a copy of each front bush right under it, lower down, that covers the rabbit body when its ears peek: size, sideways, up / down), **ground height of each layer** (where the deer, rabbit, bushes and mushrooms stand), art folder, art files found / missing, reload all art, brightness per layer, haze, sprite sizes and grids, **mushrooms per layer** (back 45, middle 35, front 24, whole wall) and **up / down per layer**, **share of mushrooms that are always there** (0.5), front bushes height, middle bushes height.
- **Kinects:** per projector depth from / number / mirror, distances, capture empty room.
- **Projectors:** show (scene / grid / flat grey), **overlap %**, image cut points, edge blend on/off, blend gamma, overall brightness.

## How it works (for later)

```
Arduino → serial1 → pads ──┐
kinectN → kinect_smallN → kinect_depthN → depth_switchN → depth_N ─┐   (N = 1, 2, 3)
                        world (Script TOP, every frame) ───────────┼── input 0 of every shader
per projector N:
s1_back_N(back_N, mushrooms) → s2_far_N(far rabbits) → s3_deer_N → s4_mid_N(mid_N: roots, rays, leaves)
  → s4b_midbush_N(2 middle bushes) → s5_mush_N → s6_front_N(front_N: roots)
  → s7_rabbit_N(front ground) → s8_bushes_N(2 front bushes, front leaves, fireflies, sparks)
  → s9_final_N(depth_N: silhouette, all-4 glow, grid, EDGE BLEND) → keystoneN → outN → windowN
out1 + out2 + out3 → preview
```

- Every shader has 3 inputs: world, the picture so far, one image (TD's max that connects reliably by script).
- `world` writes one small float texture: fireflies sorted by layer and x (so each pixel only looks at the fireflies near it, keeps it fast on 3 projectors), effect values, leaves, sparks.
- Shader errors: the `..._errors` Info DATs under each shader.
- Timings and positions: top of `world_script` (`GROUND`, `PAD_X`, `BUSH_X`, `DEER_TREE_X`, `EARS_TIME`, …).
