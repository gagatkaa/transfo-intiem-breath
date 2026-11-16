# Multi-projector test (2 projectors, ready for 3)

One continuous scene (dark forest + fireflies) split over two projectors, with soft edge blending where the two images overlap. Works on the **free** TouchDesigner licence: each projector gets its own 1280×720 image.

![Scene: top = what each projector gets, bottom = how it adds up on the wall](preview-scene.png)
![Alignment grid: the yellow circle sits in the overlap and must look like one clean circle](preview-grid.png)

*(Top row: the two images as sent. Bottom row: simulated wall where the light of both projectors adds up.)*

## Run it

1. Connect both projectors to the computer. In Windows display settings choose **Extend these displays**, and set each projector to its native resolution.
2. In TouchDesigner open a new project, press `Alt+T` for the Textport and run:
   ```python
   exec(open(r'C:/path/to/td/build_projector_test.py').read())
   ```
   This builds `/project1/projector_test`. The Textport lists any setting it couldn't apply.
3. Go inside `projector_test`. Click `window1`, set **Monitor** to projector 1, check that borders are off, and press **Open as Separate Window**. Do the same for `window2` and projector 2. (Close a window again with `Esc` or with **Close Window** on the Window COMP.)
4. Click the `projector_test` box and open its **Projectors** parameter page.

## Line them up on the wall

1. **Show → Alignment grid.** Each projector gets a tinted grid (red = 1, green = 2) and a number of dots at the top.
2. Physically aim the projectors so their images overlap by roughly 15% of the image width. Turn off the projectors' own keystone.
3. Set **Overlap** to match how much they really overlap. Then fine-tune each image by dragging the corners in `keystone1` / `keystone2` (Corner Pin TOPs) until the grid lines meet and the **yellow circle in the overlap looks like one circle**.
4. **Show → Flat grey.** The overlap should be about as bright as the rest. If it's a brighter stripe, raise **Blend gamma**. If it's a darker stripe, lower it (start at 2.2).
5. **Show → Scene** to see fireflies flying across the seam.

## Third projector

Change `PROJECTORS = 2` to `3` at the top of the script and run it again. That adds `slice3`, `keystone3`, `out3` and `window3` (blue grid, three dots).

## How it works

`slice1`, `slice2` are GLSL TOPs that all run the same shader (`slice_shader`). Each one knows its own number, the number of projectors and the overlap, so it draws its own part of one shared world. That's why the slices line up and the content can cross from one projector into the next, without ever making one big image (which the free licence would cap at 1280 px). The shader also fades each image out over the overlap, with a gamma curve so the light of the two projectors adds up to an even brightness.

For the real installation, the forest and fireflies replace the test scene, but the pattern stays the same: every slice renders its part of the shared world → edge blend → Corner Pin → Window COMP.
