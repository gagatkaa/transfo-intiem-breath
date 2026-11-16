# Concept history and decisions

How the idea changed, and why. Source: FigJam board (pages *00 · Project hub*, *02 · UX* archive, *05 · Tech stuff*, *06 · Pitch*) and the concept doc. Superseded ideas are kept here for the record; they are not part of the final concept.

## Timeline

| Date | Decision | Why |
|---|---|---|
| 29 Oct | Double Diamond as our process | Industry-standard; maps onto the OLRs and our deadlines |
| 29 Oct | Tech inventory: LEDs vs projection, breath sensors | See [06-tech-research.md](06-tech-research.md) |
| 30 Oct | Peers prefer "breath as nature" | Pairs with the neighbouring "breath as machine" group; nature against industry |
| ~31 Oct | Option A: the Pompenzaal | See [02-ab-decision.md](02-ab-decision.md) |
| 1 Nov | "Breathing corner" (LED tubes) replaced by the **Firefly Forest** | Nature direction; projection works for groups |
| 1 Nov | Pitch and client feedback: no flowers on the floor | Kids could damage them or trip |
| After 1 Nov | Revised concept: flower canopy + plinths, two walls | Answer to the client's floor concern |
| 9 Nov | Problem statement revised: no breath input, no fog | UX research and flu season |
| 10 Nov | Webcam depth prototype works in TouchDesigner | Fireflies follow people live |
| 13 Nov | Stack agreed: forest projection + depth-sensor fireflies + 4 floor pads | Cheap, robust, few parts |
| After 13 Nov | **Final:** one projection wall, ESP32-S3, no flowers, no fog | See [05-final-concept.md](05-final-concept.md) |

## Superseded ideas

### Early idea: LED trail and breath sensor (Agata)

LED strips and a breath sensor: the more you breathe, the further the light travels. Reach the end of the trail and it starts blinking and the sound gets more intense.

*Dropped because:* breath sensing is unhygienic in flu season, works for one person at a time, and is unreliable in an echoing hall. Loud sound is not allowed.

### The breathing corner (until 1 Nov)

- **Ambient layer:** 3 m LED tubes at staggered heights, rising (inhale) and falling (exhale) at ~6 breaths per minute.
- **Touch layer:** a low rail with touch zones at kid and adult height. A hand on it makes you feel a heartbeat through a hidden bass shaker and your tube pulses. More hands sync into one collective heartbeat.
- **Tech:** WS2815 12 V LED strips in frosted tubes, ESP32 or Teensy + FastLED, MPR121 capacitive touch, bass shakers.

*Dropped because:* the team moved to "breath as nature" and a projected forest, which works for whole groups at once.

### The first Firefly Forest pitch (1 Nov)

A forest with fireflies projected on both walls, forming a forest corridor. A depth sensor makes fireflies gather around people. Flowers on the ground that light up when touched. A fog machine for atmosphere.

*Changed because:* the client was sceptical about flowers on the floor, and the research ruled out fog.

### Revised concept: flower canopy and plinths (after 1 Nov)

- **Hanging canopy:** 30 to 60 glowing Tyvek / polypropylene flowers hanging upside down at 2.4 m+, like a forest roof, pulsing slowly and lighting up when fireflies pass.
- **Plinths:** 4 to 6 sturdy "breath flowers" on rounded plinths at 60 to 90 cm, to touch.
- **Two projection walls** with 4 to 5 of Transfo's beamers.
- **"The forest holds its breath"** (UX addition): every few minutes the canopy and walls dim, the fireflies drift into one cluster, then everything brightens again.

Options scored at the time:

| Option | Verdict |
|---|---|
| A. Hanging canopy | Main element (wonder) |
| B. Raised plinths | Interaction points (touch) |
| C. Projected flowers on the floor | Fallback |
| D. Wall-mounted relief | No |

*Dropped because:* rigging, materials and fire-safety work for the canopy, crowding at plinths, and a tight timeline. Simple floor pads give the same "wake up the forest" interaction with fewer parts. The idea of a shared forest breath survives in the final concept as the 3-pad "big breath" and the slow breathing pulse.

### Two walls, 3 projectors (13 Nov stack)

The 13 Nov stack used two walls with 3 projectors (3 × 1280 × 720, edge blended) and a GPU with 3 outputs.

*Changed to one wall* in the final concept: simpler mapping, fewer projectors and cables, and a lower GPU requirement.

### Fog / haze

Considered in the first pitch (fog would make beams and firefly light visible in the air), pending approval from the venue.

*Dropped because:* fog confuses depth sensors (ToF in fog, 2022), haze irritates airways, and it risks triggering fire alarms. The UX requirements list "no fog" as a Must.

### Arduino vs ESP32

The concept doc first named an Arduino for the pads. The team switched to the ESP32 they already had, and the final choice is an **ESP32-S3**, wired over USB (no Wi-Fi), with Wi-Fi/OSC kept only as a plan B if cables can't reach the pads.
