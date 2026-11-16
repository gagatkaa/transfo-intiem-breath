# Tech research: inputs, controllers and outputs

Source: FigJam board, page *05 · Tech stuff*, sections *Inventory 1 to 6*, *Feasibility* and *Pitch slides · 4 tech directions*. Research dated 29 Oct 2026 (Agata). This was done before the final concept, so it compares many options. The chosen stack is in [07-tech-stack.md](07-tech-stack.md).

**Research question:** which inputs and outputs fit our concept, and are robust enough for five hours with children in a cold, dark industrial space?

**Method:** an inventory of inputs, controllers and outputs, scored on cost, robustness, availability and learning curve. Prices are approximate Belgian/Dutch webshop prices (2026, incl. VAT) and must be checked before ordering.

## What the site demands

| Condition | What it means for the tech |
|---|---|
| 5 hours non-stop, 1,500+ visitors | No resets needed; auto-start on power-up; a spare of every critical part |
| Children 5 to 80, no instructions | Nothing to grab, pull or swallow; cables hidden or taped; sensor reacts within 0.2 s |
| Cold (likely 0 to 8 °C) | Cheap cables and LED-strip glue go brittle; breath condenses on sensors; laptops drain faster |
| Dark | Light outputs look great; camera sensing struggles unless it uses infrared |
| Reverberant, shared hall | Microphones pick up the whole room; no loud sound; avoid light spill onto neighbours |
| Hygiene | No mouthpieces or tubes; contactless sensing or a replaceable surface |

## Inputs: sensing breath and people

### Breath and air

| Sensor | How it works | Cost (€) | Robustness | Verdict |
|---|---|---|---|---|
| Hot-wire wind sensor (Modern Device Rev P) | Measures air speed; reacts to blowing at 10 to 30 cm | 30–45 | Good, no moving parts; needs warm-up and calibration | Best for breath |
| Pinwheel + hall or optical sensor | Blowing spins it; ESP32 counts rotations | 5–15 | Medium, tactile, blades can break | Cheap backup |
| Bellows + pressure sensor (BMP280, MPRLS) | Visitors press or pump | 10–30 + build | Good if sturdy, fully hygienic | Good for physical "breathing" with hands |
| NTC thermistor | Warm breath against cold air | 2–5 | Medium, slow (~0.5–1 s) | Extra signal only |
| Humidity sensor (SHT40) | Moisture in breath | 8–15 | Weak, slow, fogs up | Avoid |
| Microphone (MAX9814, INMP441) | Blowing makes wind noise | 5–10 | Weak in an echoing hall | Avoid |
| Mouthpiece / tube | Blow into a tube | 10 | Fails the hygiene rule | Not allowed |

### Presence and movement

| Sensor | What it senses | Cost (€) | Robustness | Verdict |
|---|---|---|---|---|
| mmWave radar (HLK-LD2410) | Presence, distance, even still people | 5–12 | Good, works in the dark | Best for "someone is here" |
| ToF distance (VL53L1X, TF-Luna) | Exact distance up to 4–8 m | 12–30 | Good indoors | How close someone stands |
| Ultrasonic (HC-SR04) | Distance up to ~3 m | 2–4 | Weak, jittery with many people | Prototyping only |
| PIR | Movement yes/no | 2–5 | Slow, misses people standing still | Wake-up trigger only |
| Depth camera (Kinect, Orbbec, OAK-D) | Body position and movement | 30–350 | Good in the dark (infrared); crowds can confuse tracking | Built-in TouchDesigner support |
| Webcam + MediaPipe | Body pose | 0–60 | Weak in the dark | Prototype only |

**Conclusion at the time:** a hot-wire wind sensor was the best breath input. Later UX research ruled out breath input completely (flu season, single-user, unreliable in an echoing hall), so only the presence side survived. The depth camera became the main sensor.

## Controllers and the signal chain

Sensor → ESP32 → USB serial (or OSC over the network) → TouchDesigner on one computer → output.

| Board | Cost (€) | Good for | Verdict |
|---|---|---|---|
| ESP32 DevKit / ESP32-S3 | 8–15 | Reading sensors; Wi-Fi built in; cheap enough for spares | Use for sensors |
| WT32-ETH01 / Olimex ESP32-POE | 15–30 | ESP32 with wired Ethernet | If stations are far away |
| QuinLED Dig-Uno / Dig-Quad (WLED) | 25–60 | Driving LED strips from TouchDesigner | For LEDs |
| Arduino Uno R4 / Nano | 20–30 | Learning, simple sensors | Fine for a first prototype |
| Teensy 4.1 | 35–45 | Thousands of LEDs | Only if very big |
| Raspberry Pi 5 | 80–120 | Running without a laptop | Not needed, SD cards can corrupt |

**Wired beats wireless:** one USB cable is the simplest and most reliable. Wi-Fi in a busy event space full of phones can drop.

## TouchDesigner

- **Licence:** the free Non-Commercial licence caps output at 1280 × 1280 px per image. The Educational licence (about €280–300, Derivative must approve us as students) is only needed for full HD.
- **Computer:** projection needs a dedicated GPU (NVIDIA preferred).
- **Learning curve:** medium. Serial and OSC input, CHOP logic and video output are well covered in free tutorials (Interactive & Immersive HQ, bileamtschepe, Derivative docs).
- **Inputs:** Kinect TOP for depth, Serial DAT for the ESP32, Audio File In / Audio Spectrum CHOPs for sound.
- **Mapping:** Corner Pin TOP, Stoner or Kantan Mapper (free) for flat surfaces.

## Outputs: LEDs vs projection

| Output | Cost (€) | Robustness | Notes |
|---|---|---|---|
| Addressable LED strip WS2815 (12 V) in alu profile | 8–15/m + 3–8/m profile | Very good once in profiles | Cheap, bright, sits inside real objects |
| LED neon flex / pixel tube | 15–30/m | Very good | Soft even glow |
| DMX lights | Rent 10–25/day | Very good | Washing the space in one colour |
| Projector, rented 5,000–10,000 lm | 600–1,500 for the week | Good, but visitors cast shadows | Big wow effect, needs a dark wall |
| Projector, venue's standard beamers | €0 | Good | Became available after client feedback |

**Conclusion at the time:** LED strips won on cost and robustness, and projection only made sense with a dark wall and rental budget. After the client offered Transfo's own beamers and the team chose a forest, projection became the right choice.

## The four tech directions we pitched

1. **Projection mapping:** breath turns into moving images on the industrial walls. Big wow effect; needs a dark wall. Medium confidence.
2. **LED light:** every breath lights up the old pipes of the Transfo. Cheapest and most robust. High confidence.
3. **Light + sound:** lights breathe along with the spoken-word soundscape. Mainly for Option B. Medium confidence.
4. **Interactive projection:** a living animation that comes alive as visitors walk past, using a depth sensor. No touching or blowing needed, hygienic, works for groups. Medium confidence (most work and cost).

The final concept grew out of direction 4, combined with a simple physical input (floor pads).

## Budgets explored on 29 Oct

| Version | Approx. total |
|---|---|
| A lean (LED pipes + breath stations) | ~€410 |
| A full | ~€1,320 |
| B lean | ~€440 |
| B full | ~€1,190 |
| + rented projector | +€600–1,500 |

The final stack is far cheaper (about €115–280) because it borrows the venue's projectors. See [07-tech-stack.md](07-tech-stack.md).
