# Depth camera → TouchDesigner (prototype 1)

![Fireflies preview](preview-fireflies.png)

A webcam + AI depth model in the browser sends live depth and camera images to TouchDesigner. TouchDesigner then turns them into fireflies that gather around visitors.

```
webcam ─► depth-camera.html (Depth Anything v2 in Chrome)
              │  WebSocket ws://127.0.0.1:9980
              ▼
TouchDesigner /project1/depth_link
  webserver1 (Web Server DAT) ─► depth_in ─► depth_source (Null TOP)
                               ├► cam_in
                               └► stats (Constant CHOP: presence, cx, cy, fps)
  depth_source ─► fireflies (Script TOP) ─► glow (Blur) ─► mix (add) ─► out1
```

## Run it

1. **TouchDesigner:** open a new project, press `Alt+T` for the Textport and run:
   ```python
   exec(open(r'C:/path/to/td/build_depth_link.py').read())
   ```
   This builds `/project1/depth_link`. Running it again rebuilds it. The Textport prints any setting it could not apply.
2. **Browser:** open `depth-camera.html` in Chrome or Edge, press **Start** and allow the camera.
3. Tick **Send to TD**. The label switches to *connected*, and `depth_in`, `cam_in` and `out1` start updating.
4. Walk towards the camera. When enough of the image is "near", the fireflies fly to you.

## Troubleshooting

- **Page keeps saying "waiting for TD…"**: open `http://127.0.0.1:9980` in Chrome. If it says "depth_link is running", TD is fine and the page address is the problem: use `ws://127.0.0.1:9980`, not `localhost`. On Windows, `localhost` can resolve to IPv6, where TD isn't listening. If the tab can't connect, the build script hasn't run or `webserver1` is not Active.
- Allow TouchDesigner through the Windows firewall when asked.

## What gets sent

| Message | Content |
|---|---|
| Binary, kind 0 | Depth image, 1 channel, 0–255 (255 = closest), model resolution (e.g. 308×168) |
| Binary, kind 1 | Camera image, RGB, same size (untick *Send camera* to skip it) |
| Text (JSON) | `presence` (share of the image in the near zone), `cx`/`cy` (centre of the near zone, 0–1), `fps` |

Binary header: `'DPTH'`, kind (u8), channels (u8), 2 padding bytes, width (u16 LE), height (u16 LE), then the pixels.
The near zone uses the page's **Near/Far cut-off** sliders. `stats` in TD gives you these values as CHOP channels, so you can drive sound or anything else with them.

## Tuning

Click the `depth_link` box and open its **Fireflies** parameter page. It has sliders for number of fireflies, firefly size, glow size, near threshold, pull to visitors, flutter and breath length. Colours and output size (960×540) are at the top of the `ff_script` DAT.

## Troubleshooting

- **Page keeps saying "waiting for TD…"**: open `http://127.0.0.1:9980` in Chrome. If it says "depth_link is running", TD is fine and the page address is the problem: use `ws://127.0.0.1:9980`, not `localhost`. On Windows, `localhost` can resolve to IPv6, where TD isn't listening. If the tab can't connect, the build script hasn't run or `webserver1` is not Active.
- Allow TouchDesigner through the Windows firewall when asked.

## What gets sent

| Message | Content |
|---|---|
| Binary, kind 0 | Depth image, 1 channel, 0–255 (255 = closest), model resolution (e.g. 308×168) |
| Binary, kind 1 | Camera image, RGB, same size (untick *Send camera* to skip it) |
| Text (JSON) | `presence` (share of the image in the near zone), `cx`/`cy` (centre of the near zone, 0–1), `fps` |

Binary header: `'DPTH'`, kind (u8), channels (u8), 2 padding bytes, width (u16 LE), height (u16 LE), then the pixels.
The near zone uses the page's **Near/Far cut-off** sliders. `stats` in TD gives you these values as CHOP channels, so you can drive sound or anything else with them.

## Tuning

At the top of the `ff_script` DAT: `COUNT` (how many), `DOT` (size in pixels), `NEAR` (depth that counts as a person), `PULL`, `WANDER`, `BREATH_SECONDS`, colours and output size (960×540). Glow strength is the `size` parameter on `glow`.

## Switching to the Kinect

The fireflies only read from `depth_source`. They expect the red channel to run 0–1 with **1 = closest**. To use a Kinect instead of the browser:

1. Add a **Kinect TOP** (Kinect v2, Windows, Kinect for Windows SDK 2.0 installed) and set it to the depth image.
2. Remap its distances so the visitor zone becomes bright, e.g. with a **Math TOP** (Range page) or a **Level TOP**, so the near distance becomes 1 and the far wall becomes 0.
3. Wire that into `depth_source` instead of `depth_in`. The browser page is then no longer needed.

The exact remap values depend on where the Kinect hangs, so set them once the Kinect is on site.

## Limits and next steps

- The AI depth is **relative**: the closest thing in view is always "white". It does not give metres, and it needs light. In the dark venue it will not work, so for the event swap `depth_in` for a **Kinect TOP** (Kinect v2, Windows) and keep the rest of the network.
- Free TouchDesigner caps each image at 1280×1280. Keep one output per wall at or below that.
- The fireflies run on the CPU (about 10 ms per frame at 960×540). If you need thousands of fireflies, move them to a GLSL/particle setup later.
- The page loads the model from the internet the first time, so run it once online before going offline.
