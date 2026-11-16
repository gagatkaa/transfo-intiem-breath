# Firefly wall: depth fireflies over multiple projectors (combined demo)

This prototype merges two earlier ones into one TouchDesigner network:

- **depth-to-td**: a webcam with an AI depth model in the browser sends depth to TouchDesigner, and fireflies gather around visitors.
- **multi-projector**: one continuous scene is split over 2 (or 3) projectors, with soft edge blending where the images overlap.

The result is one wall. The fireflies fly across it from projector to projector and gather wherever someone stands. It runs on the **free** TouchDesigner licence because every projector gets its own 1280×720 image.

```
webcam ─► depth-camera.html (Depth Anything v2 in Chrome)
              │  WebSocket ws://127.0.0.1:9980
              ▼
TouchDesigner /project1/firefly_wall
  webserver1 ─► depth_in ─► depth_source ─────────────┐
             ├► cam_in                                │
             └► stats (presence, cx, cy, fps)         ▼
  swarm (Script TOP, 1 pixel per firefly) ─► slice1 (GLSL) ─► keystone1 ─► out1 ─► window1 ─► projector 1
                                          └► slice2 (GLSL) ─► keystone2 ─► out2 ─► window2 ─► projector 2
                                          (└► slice3 …                                        projector 3)
```

## What's in this folder

| File | What it is |
|---|---|
| `td/build_firefly_wall.py` | Builds the whole network in TouchDesigner. |
| `depth-camera.html` | The browser depth camera page from depth-to-td, unchanged. |

## Run it

1. **Projectors:** connect them and choose **Extend these displays** in Windows display settings, with each projector at its native resolution. If you have no projectors yet, the demo still runs: watch `out1` and `out2` in the network, or open the windows on a second monitor.
2. **TouchDesigner:** open a new project, press `Alt+T` for the Textport and run:
   ```python
   exec(open(r'E:/BT/transfo-intiem-breath/prototypes/firefly-wall-combined/td/build_firefly_wall.py').read())
   ```
   This builds `/project1/firefly_wall`. Running it again rebuilds it. The Textport lists any setting it couldn't apply, so you can set those by hand.
3. **Save** the project as `firefly_wall.toe` (File › Save As). From now on you only need to open that file.
4. **Browser:** open `depth-camera.html` in Chrome or Edge, press **Start**, allow the camera and tick **Send to TD**. The label switches to *connected* and `depth_in` starts updating.
5. **Windows:** go inside `firefly_wall`. Click `window1`, set **Monitor** to projector 1 and press **Open as Separate Window**. Do the same for `window2` and projector 2. Close a window with `Esc` or **Close Window**.
6. Walk in front of the camera. The fireflies fly to where you are on the wall.

## Line up the projectors

Click the `firefly_wall` box and open its **Projectors** page.

1. **Show › Alignment grid.** Each projector gets a tinted grid (red = 1, green = 2, blue = 3) and dots at the top showing its number.
2. Aim the projectors so the images overlap by about 15% of the image width. Turn off the projectors' own keystone.
3. Set **Overlap** to match the real overlap. Fine-tune by dragging the corners in `keystone1` / `keystone2` until the grid lines meet and the **yellow circle in the overlap looks like one circle**.
4. **Show › Flat grey.** The overlap should be about as bright as the rest. A brighter stripe means you raise **Blend gamma**, and a darker stripe means you lower it (start at 2.2).
5. **Show › Scene** to go back to the fireflies.

## Tuning the fireflies

On the **Fireflies** page of the `firefly_wall` box:

| Slider | What it does |
|---|---|
| Number of fireflies | How many fireflies there are, up to 2000. More fireflies cost more GPU time. |
| Firefly size (px) | Size of the bright core. |
| Glow size (px) | Size of the soft halo around each firefly. |
| Near threshold | The depth (1 = closest) that counts as "someone is here". |
| Pull to visitors | How strongly the fireflies fly to a visitor. |
| Flutter | Random movement. |
| Breath length (s) | Length of one slow, shared pulse of light. |
| Visitor silhouette | How visible the faint green silhouette of the visitors is (0 = off). |

The camera image is stretched over the whole wall, so the left edge of the camera image is the left edge of the wall. The page's **Mirror** checkbox flips it if visitors move the wrong way.

## Third projector

Change `PROJECTORS = 2` to `3` at the top of the build script and run it again. That adds `slice3`, `keystone3`, `out3` and `window3`. The fireflies spread over the wider wall automatically.

## How it works

- The firefly **movement** is the same code as in depth-to-td and runs in Python. Instead of drawing an image, `swarm` outputs a tiny texture with one pixel per firefly: x across the whole wall, y, and brightness. It is 32-bit float so the positions stay exact on a 2000+ px wide wall.
- Each projector slice is a GLSL TOP running the same shader (`slice_shader`). It knows its own number, the number of projectors and the overlap. It reads the firefly texture and the depth image and draws only its own part of the wall. That's why the fireflies cross the seams smoothly without one big image, which the free licence would cap at 1280 px.
- The shader then fades each image out over the overlap (edge blend). Each image goes through a Corner Pin (keystone) to a Window COMP on its projector.
- The background is the placeholder dusk forest from the multi-projector test. Jan's forest replaces it later in the same spot in the shader (or as a third input of the slices).

## Switching to the Kinect

The fireflies only read from `depth_source`, just like in depth-to-td. Wire a Kinect TOP (remapped so the visitor zone is bright, 1 = closest) into `depth_source` instead of `depth_in`. The browser page is then no longer needed. See `prototypes/depth-to-td` for details.

## Troubleshooting

- **The page keeps saying "waiting for TD…"**: open `http://127.0.0.1:9980` in Chrome. If it says "firefly_wall is running", TD is fine, so check the address in the page is `ws://127.0.0.1:9980` and not `localhost`. If that tab can't connect, the build script hasn't run or `webserver1` is not Active. Allow TouchDesigner through the Windows firewall when asked.
- **The fireflies jump or sit in a grid**: `swarm` isn't 32-bit. Set its **Pixel Format** (Common page) to *32-bit float (RGBA)*.
- **Low frame rate**: lower **Number of fireflies** or **Glow size**. Every pixel checks every firefly, so the cost grows with both and with the number of projectors.
- **Only one firefly cloud on the wall, or black slices**: check that every `slice` has `swarm` in input 0 and `depth_source` in input 1, and that the Textport printed no problems for the slices.

## Status

The build script is written but has not been tested in TouchDesigner yet. Run it once and check the Textport for any settings it couldn't apply. Still to test: 2 projectors on a real wall and the frame rate with 3 slices.
