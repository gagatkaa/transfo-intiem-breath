# Span one scene over multiple projectors

> **What we tested:** can one continuous scene (dark forest + fireflies) run across several projectors on **one wall**, with invisible seams, on the **free** TouchDesigner licence?
>
> **Answer:** yes. Each projector gets its own 1280×720 image and its own Window COMP, and soft edge blending hides the overlap. Built for 2 projectors, switch to 3 with one line.

![Scene: top row is what each projector receives, bottom row is how the light adds up on the wall](preview-scene.png)

*Top row: the two images exactly as they are sent to the projectors. Bottom row: simulated wall, where the light of both projectors adds up into one seamless forest.*

---

## Contents

- [Why it's built this way](#why-its-built-this-way)
- [What's in this folder](#whats-in-this-folder)
- [Run it](#run-it)
- [Line them up on the wall](#line-them-up-on-the-wall)
- [Add a third projector](#add-a-third-projector)
- [How it works](#how-it-works)
- [Troubleshooting](#troubleshooting)
- [Next steps for the installation](#next-steps-for-the-installation)

## Why it's built this way

The free (Non-Commercial) TouchDesigner licence caps every image at **1280×1280 px**. A single wide image for three projectors (3840×720) is therefore impossible. Instead, every projector renders **only its own slice** of a shared world, and each slice goes to its own full-screen window:

| | Per projector | For 3 projectors |
|---|---|---|
| Resolution | 1280 × 720 | three separate 1280 × 720 images |
| Output | one Window COMP | `window1`, `window2`, `window3` |
| Overlap | ~15% of image width | blended at both seams |

## What's in this folder

| File | What it is |
|---|---|
| `build_projector_test.py` | Script that builds the whole TouchDesigner network for you |
| `preview-scene.png` | The firefly test scene: per-projector images and the combined wall |
| `preview-grid.png` | The alignment grid, used to line up the projectors |

## Run it

**You need:** TouchDesigner 2023 or newer (free licence is fine), and 2 or 3 projectors connected to one computer.

1. **Windows display settings:** choose **Extend these displays** and set each projector to its native resolution.
2. **Build the network.** In TouchDesigner open a new project, press `Alt+T` for the Textport and run (with your own path to the repo):
   ```python
   exec(open(r'E:/BT/transfo-intiem-breath/prototypes/span-multiple-projectors/build_projector_test.py').read())
   ```
   This builds `/project1/projector_test`. If any setting could not be applied, the Textport lists it so you can set it by hand. Running the script again rebuilds everything from scratch.
3. **Open the windows.** Go inside `projector_test`. Click `window1`, set **Monitor** to projector 1, check that borders are off, and press **Open as Separate Window**. Repeat for `window2` and projector 2. Close a window again with `Esc` or **Close Window** on the Window COMP.
4. **Get the controls.** Click the `projector_test` box and open its **Projectors** parameter page:

| Control | What it does | Default |
|---|---|---|
| **Show** | Scene (fireflies) / Alignment grid / Flat grey | Scene |
| **Overlap** | How much neighbouring images overlap (share of image width) | 0.15 |
| **Edge blend on** | Fades each image out over the overlap | on |
| **Blend gamma** | Corrects the fade for the projector's light curve | 2.2 |
| **Brightness** | Overall brightness | 1.0 |

## Line them up on the wall

![Alignment grid: the yellow circle sits in the overlap and must look like one clean circle on the wall](preview-grid.png)

*Each projector gets a tinted grid (red = 1, green = 2, blue = 3) and its number as dots at the top. When the projectors are lined up, the two halves of the yellow circle become one clean circle (bottom row).*

1. **Show → Alignment grid.**
2. **Aim the projectors physically** so their images overlap by about 15% of the image width. Turn **off** the projectors' own keystone correction.
3. **Match the overlap.** Set **Overlap** to how much the images really overlap on the wall.
4. **Fine-tune the corners.** Drag the corners in `keystone1` / `keystone2` (Corner Pin TOPs) until the grid lines meet and the **yellow circle in the overlap looks like one circle**.
5. **Check the blend.** **Show → Flat grey.** The overlap should be as bright as the rest:
   - brighter stripe → raise **Blend gamma**
   - darker stripe → lower **Blend gamma** (start at 2.2)
6. **Show → Scene** and watch fireflies fly across the seam.

## Add a third projector

Change one line at the top of the script and run it again:

```python
PROJECTORS = 3
```

That adds `slice3`, `keystone3`, `out3` and `window3` (blue grid, three dots), and the middle projector now blends on both sides.

## How it works

```
slice_shader (Text DAT, one shared GLSL shader)
      │
      ├─► slice1 (GLSL TOP) ─► keystone1 (Corner Pin) ─► out1 ─► window1 → projector 1
      ├─► slice2 (GLSL TOP) ─► keystone2 (Corner Pin) ─► out2 ─► window2 → projector 2
      └─► slice3 (GLSL TOP) ─► keystone3 (Corner Pin) ─► out3 ─► window3 → projector 3
```

- **One world, many slices.** `slice1`, `slice2`, `slice3` are GLSL TOPs that all run the same shader. Each one knows its own number, the number of projectors and the overlap, so it draws exactly its part of one shared world. That's why the slices line up and content can cross from one projector into the next, without ever making one big image.
- **Edge blending.** The shader fades each image out over the overlap. A gamma curve (~2.2) undoes the projector's own light curve, so the **light** of two fading images adds up to an even 100%.
- **Keystone.** A Corner Pin TOP per projector corrects for the projector not hitting the wall straight on.
- **Output.** Each `out` Null TOP feeds its own Window COMP, which goes full screen on one projector.

## Troubleshooting

| Problem | Fix |
|---|---|
| Window opens on the wrong screen | Change **Monitor** on that Window COMP and reopen it |
| Visible bright stripe in the overlap | Raise **Blend gamma**, or check that **Overlap** matches the real overlap |
| Visible dark stripe in the overlap | Lower **Blend gamma** |
| Grid lines don't meet across the seam | Adjust the corners in `keystone1` / `keystone2` |
| Textport lists settings it couldn't apply | Set those parameters by hand, usually a version difference in TouchDesigner |
| Image looks soft or stretched | Set the projector to its native resolution in Windows display settings |

## Next steps for the installation

For *Breath*, the real forest and fireflies replace the test scene, but the pattern stays the same:

**every slice renders its part of the shared world → edge blend → Corner Pin → Window COMP**

Open questions to test on site: the real overlap and throw distance at the venue, whether one computer can drive three projectors smoothly, and how the brightness of the blend holds up in the event's lighting.
