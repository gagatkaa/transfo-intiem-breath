# Firefly wall: depth fireflies over multiple projectors

> **What we're testing:** can the depth-camera fireflies (from [`depth-to-td`](../depth-to-td/)) run across the multi-projector setup (from [`span-multiple-projectors`](../span-multiple-projectors/)) as **one wall**, in **one TouchDesigner file**, on the **free** licence?
>
> **How:** one network, `firefly_wall`. The fireflies fly across the whole wall from projector to projector and gather wherever a visitor stands. Each projector gets its own 1280×720 image, with soft edge blending in the overlap. Built for 2 projectors, switch to 3 with one line.
>
> **Status:** the build script is written but **not yet tested in TouchDesigner**. See [Next steps](#next-steps-for-the-installation).

---

## Contents

- [Why it's built this way](#why-its-built-this-way)
- [What's in this folder](#whats-in-this-folder)
- [Run it](#run-it)
- [Line up the projectors](#line-up-the-projectors)
- [Tune the fireflies](#tune-the-fireflies)
- [Add a third projector](#add-a-third-projector)
- [How it works](#how-it-works)
- [Switch to the Kinect](#switch-to-the-kinect)
- [Troubleshooting](#troubleshooting)
- [Next steps for the installation](#next-steps-for-the-installation)

## Why it's built this way

The two earlier prototypes don't fit together as they are:

- The **depth-to-td** fireflies draw one 960×540 image on the CPU. That's one projector's worth, and drawing three 1280×720 images on the CPU would be far too slow.
- The free licence caps every image at **1280×1280 px**, so we can't make one wide image and cut it up. The **span-multiple-projectors** test solves this by letting every projector render only its own slice of a shared world on the GPU.

So the work is split in two:

| Part | Runs on | What it does |
|---|---|---|
| Firefly **movement** | CPU (Python, same code as depth-to-td) | Moves the fireflies over the whole wall and pulls them to visitors. Outputs a tiny texture: **one pixel per firefly** (position + brightness). |
| Firefly **drawing** | GPU (one GLSL shader per projector) | Each projector reads that texture and draws only the fireflies on its own part of the wall, plus glow, background and edge blend. |

This means no image is ever wider than 1280 px. The fireflies still cross the seams smoothly, because every slice reads the same positions.

| | Per projector | For 3 projectors |
|---|---|---|
| Resolution | 1280 × 720 | three separate 1280 × 720 images |
| Output | one Window COMP | `window1`, `window2`, `window3` |
| Overlap | ~15% of image width | blended at both seams |

## What's in this folder

| File | What it is |
|---|---|
| `td/build_firefly_wall.py` | Script that builds the whole TouchDesigner network for you |
| `depth-camera.html` | The browser depth camera page (Depth Anything v2), same as in depth-to-td |

## Run it

**You need:** TouchDesigner 2023 or newer (free licence is fine), Chrome or Edge, a webcam, and 2 or 3 projectors connected to one computer. Without projectors you can still test it by watching `out1` / `out2` in the network or opening the windows on a second monitor.

1. **Windows display settings:** choose **Extend these displays** and set each projector to its native resolution.
2. **Build the network.** In TouchDesigner open a new project, press `Alt+T` for the Textport and run:
   ```python
   exec(open(r'<path-to-your-repo>/prototypes/firefly-wall-combined/td/build_firefly_wall.py').read())
   ```
   ⚠️ **Replace `<path-to-your-repo>` with where the repo is on your own computer.** Everyone's path is different. For example, if you cloned it to `E:\BT\transfo-intiem-breath`, the line becomes:
   ```python
   exec(open(r'E:/BT/transfo-intiem-breath/prototypes/firefly-wall-combined/td/build_firefly_wall.py').read())
   ```
   Tip: in File Explorer, Shift + right-click `build_firefly_wall.py` → **Copy as path**, paste it between the quotes, and remove the extra `"` marks. Backslashes are fine thanks to the `r` in front.

   This builds `/project1/firefly_wall`. If any setting could not be applied, the Textport lists it so you can set it by hand. Running the script again rebuilds everything from scratch.
3. **Save** the project as `firefly_wall.toe` (File → Save As). From then on you just open that file.
4. **Start the depth camera.** Open `depth-camera.html` in Chrome or Edge, press **Start**, allow the camera and tick **Send to TD**. The label switches to *connected* and `depth_in` starts updating. The first time, the page downloads the model, so be online.
5. **Open the windows.** Go inside `firefly_wall`. Click `window1`, set **Monitor** to projector 1, check that borders are off, and press **Open as Separate Window**. Repeat for `window2` and projector 2. Close a window again with `Esc` or **Close Window** on the Window COMP.
6. **Walk in front of the camera.** The fireflies fly to where you are on the wall.

## Line up the projectors

Click the `firefly_wall` box and open its **Projectors** parameter page:

| Control | What it does | Default |
|---|---|---|
| **Show** | Scene (fireflies) / Alignment grid / Flat grey | Scene |
| **Overlap** | How much neighbouring images overlap (share of image width) | 0.15 |
| **Edge blend on** | Fades each image out over the overlap | on |
| **Blend gamma** | Corrects the fade for the projector's light curve | 2.2 |
| **Brightness** | Overall brightness | 1.0 |

1. **Show → Alignment grid.** Each projector gets a tinted grid (red = 1, green = 2, blue = 3) and its number as dots at the top.
2. **Aim the projectors physically** so their images overlap by about 15% of the image width. Turn **off** the projectors' own keystone correction.
3. **Match the overlap.** Set **Overlap** to how much the images really overlap on the wall.
4. **Fine-tune the corners.** Drag the corners in `keystone1` / `keystone2` (Corner Pin TOPs) until the grid lines meet and the **yellow circle in the overlap looks like one circle**.
5. **Check the blend.** **Show → Flat grey.** The overlap should be as bright as the rest:
   - brighter stripe → raise **Blend gamma**
   - darker stripe → lower **Blend gamma** (start at 2.2)
6. **Show → Scene** and walk past the camera to see the fireflies follow you across the seam.

## Tune the fireflies

Click the `firefly_wall` box and open its **Fireflies** parameter page:

| Control | What it does | Default |
|---|---|---|
| **Number of fireflies** | How many there are (max 2000). More costs more GPU time. | 400 |
| **Firefly size (px)** | Size of the bright core | 3 |
| **Glow size (px)** | Size of the soft halo around each firefly | 14 |
| **Near threshold** | Depth (1 = closest) that counts as "someone is here" | 0.55 |
| **Pull to visitors** | How strongly fireflies fly to a visitor | 0.5 |
| **Flutter** | Random movement | 0.4 |
| **Breath length (s)** | Length of one slow, shared pulse of light | 5 |
| **Visitor silhouette** | How visible the faint green silhouette of visitors is (0 = off) | 1 |

The camera image is stretched over the whole wall: the left edge of the camera image is the left edge of the wall. If visitors and fireflies move in opposite directions, toggle **Mirror** on the depth camera page.

The `stats` CHOP gives `presence`, `cx`, `cy` and `fps` as channels, so you can drive sound or other effects with them.

## Add a third projector

Change one line at the top of the script and run it again:

```python
PROJECTORS = 3
```

That adds `slice3`, `keystone3`, `out3` and `window3`. The middle projector now blends on both sides, and the fireflies spread over the wider wall automatically.

## How it works

```
webcam ─► depth-camera.html (Depth Anything v2 in Chrome)
              │  WebSocket ws://127.0.0.1:9980
              ▼
firefly_wall
  webserver1 (Web Server DAT) ─► depth_in ─► depth_source ──────────────┐
                              ├► cam_in                                 │ input 1
                              └► stats (presence, cx, cy, fps)          ▼
  swarm (Script TOP, 1 px per firefly) ──input 0──► slice1 (GLSL) ─► keystone1 ─► out1 ─► window1 → projector 1
                                                ├─► slice2 (GLSL) ─► keystone2 ─► out2 ─► window2 → projector 2
                                                └─► slice3 (GLSL) ─► keystone3 ─► out3 ─► window3 → projector 3
```

- **Depth in.** The browser page sends the depth image over a WebSocket. `webserver1` receives it and `depth_in` shows it. `depth_source` is the single point everything reads depth from.
- **Movement.** `swarm` runs the same firefly logic as depth-to-td: fireflies drift, pick new targets now and then, and when part of the depth image is "near" they fly to the visitor. Positions are in wall coordinates, so they move freely over all projectors. `ticker` updates `swarm` every frame. Its pixels are 32-bit float, so positions stay exact on a wall that is 2000+ px wide.
- **One wall, many slices.** `slice1`, `slice2`, `slice3` run the same shader (`slice_shader`). Each knows its own number, the number of projectors and the overlap. It reads the firefly positions and draws only the fireflies that land on its part of the wall, plus a glow halo, the faint visitor silhouette and the placeholder forest.
- **Edge blending.** The shader fades each image out over the overlap. A gamma curve (~2.2) undoes the projector's light curve, so the **light** of two fading images adds up to an even 100%.
- **Keystone and output.** A Corner Pin TOP per projector corrects for the angle, and each `out` Null TOP feeds its own full-screen Window COMP.

## Switch to the Kinect

The browser's AI depth is **relative** and needs light, so it won't work in the dark venue. Everything only reads from `depth_source`, so swapping is one connection:

1. Add a **Kinect TOP** (Kinect v2, Windows, Kinect for Windows SDK 2.0) set to the depth image.
2. Remap the distances (Math TOP or Level TOP) so the visitor zone is bright: near = 1, far wall = 0.
3. Wire that into `depth_source` instead of `depth_in`. The browser page is then no longer needed.

The exact remap values depend on where the Kinect hangs, so set them on site.

## Troubleshooting

| Problem | Fix |
|---|---|
| Page keeps saying "waiting for TD…" | Open `http://127.0.0.1:9980` in Chrome. If it says "firefly_wall is running", use `ws://127.0.0.1:9980` in the page, not `localhost`. If that tab can't connect, the build script hasn't run or `webserver1` isn't Active. |
| Windows firewall prompt | Allow TouchDesigner, otherwise the page can't connect |
| Fireflies jump in steps or sit in a grid | `swarm` isn't 32-bit: set its **Pixel Format** (Common page) to *32-bit float (RGBA)* |
| Fireflies don't react to visitors | Check `depth_in` updates; lower **Near threshold**; make sure the room is lit (the AI depth needs light) |
| Fireflies move the opposite way from visitors | Toggle **Mirror** on the depth camera page |
| Low frame rate | Lower **Number of fireflies** or **Glow size**. Every pixel checks every firefly, so the cost grows with both and with the number of projectors. |
| Black slices | Check every `slice` has `swarm` in input 0 and `depth_source` in input 1, and look at the shader's errors in the GLSL TOP's info |
| Window opens on the wrong screen | Change **Monitor** on that Window COMP and reopen it |
| Bright or dark stripe in the overlap | Raise (bright) or lower (dark) **Blend gamma**, and check **Overlap** matches the wall |
| Grid lines don't meet across the seam | Adjust the corners in `keystone1` / `keystone2` |
| Textport lists settings it couldn't apply | Set those parameters by hand, usually a TouchDesigner version difference |

## Next steps for the installation

1. **First run in TouchDesigner:** build it, fix anything the Textport reports, and save `firefly_wall.toe`.
2. **Test on 2 projectors** (sprint goal): fireflies cross the seam, follow a visitor, and the frame rate holds at 60 fps.
3. **Measure the GPU cost with 3 slices** and the default 400 fireflies. This feeds the show PC requirements.
4. **Replace the placeholder forest** with Jan's forest, either inside the shader or as a third input of the slices.
5. **Swap in the Kinect** for the dark venue (see above), and connect the pads to the same network later.
6. **Add preview images** (`preview-wall.png`) once it runs, like in the other prototypes.
