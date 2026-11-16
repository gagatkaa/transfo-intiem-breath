# Final concept: Breathing Forest

Source: concept doc "Breathing Forest: concept description" and the FigJam board (*05 · Tech stuff*, *02 · UX*), updated to the team's final decisions.

## In short

One wall of our zone becomes a living night forest, projection-mapped onto the wall, that breathes slowly. Fireflies drift between the trees and come to visitors who stand still, tracked by a depth sensor. Four soft pads on the floor let people "wake up" parts of the forest by stepping on them, so families can play together without instructions or queues.

Everything runs from one TouchDesigner file on one show PC. There are only two inputs (the depth sensor and the floor pads), so there is little that can go wrong.

**What is in:**

- One wall of forest projection mapping
- Fireflies in TouchDesigner that follow people, driven by a depth sensor
- 4 floor pads read by an ESP32-S3

**What is not in:**

- No breath sensors (hygiene in flu season, and the hall's echo makes them unreliable)
- No fog or haze machine
- No physical flowers, canopy or plinths, and no second projection wall (see [10-concept-history.md](10-concept-history.md))

## How "Breath" shows up

The forest itself breathes, so visitors never have to blow into anything.

- **Slow rhythm:** the whole forest pulses at a calm breathing pace, about 6 breaths per minute (5 s in, 5 s out). Firefly glow, leaf sway and light all follow this one rhythm.
- **Stillness is rewarded:** fireflies come close to people who slow down and stand still. Running or waving scatters them. The installation invites you to calm your own breathing without saying so.
- **Stepping = exhaling:** each floor pad sends a slow "exhale" through the forest, like a gust of wind or a wave of light. Gentle, never a fast flash.
- **Breathing together:** when 3 or more pads are pressed at once, the whole forest takes one big shared breath. This rewards groups and families acting together.

## What a visitor experiences

1. **Entering:** a dark space with a night forest on the wall. It moves very slowly, as if it is breathing. A few fireflies float between the trees.
2. **Noticing the fireflies:** stop and stand still near the wall, and fireflies drift towards you and gather around your position. Move fast and they scatter, then slowly come back.
3. **Finding a pad:** a few soft, round pads on the floor look like moss or stones. Children step on them naturally. Each pad changes something in the forest, for example a wave of wind through the trees, flowers or mushrooms glowing on the forest floor, a new swarm of fireflies, or the moon slowly appearing.
4. **Playing together:** 3 or more pads pressed at the same time make the forest take one big breath: all fireflies light up and the trees glow, then everything calms down again.
5. **Leaving:** the forest returns to its calm resting state for the next group.

There is no start, no end and no instructions, so people can join at any moment and many can play at once.

## Why it answers the research

| Research insight | How the concept answers it |
|---|---|
| Notice in seconds | Fireflies react to each person's position within 1 to 2 s |
| Join after watching | Every effect is on the big wall, visible to everyone |
| Breath as rhythm, not input | The forest breathes; nobody blows into anything |
| Day eyes, half-light | Bright fireflies on a dark forest read well without a full blackout |
| No fog | Fog confuses depth sensors, irritates airways and risks alarms |
| Reliable | If a sensor fails, the forest keeps breathing on its own |

## Is it possible? Yes

| Part | How hard | Why we are confident |
|---|---|---|
| Depth sensor to fireflies | Done in prototype | On 10 Nov our webcam depth prototype sent live depth into TouchDesigner and fireflies followed people. For the event we swap in a real depth sensor (Kinect v2, Kinect TOP) |
| Floor pads to TouchDesigner | Easy | A pad is a switch. The ESP32-S3 reads it and sends a line like `P3:1` over USB; TouchDesigner reads it with the Serial DAT |
| Mapping onto one wall | Medium | A flat wall only needs corner pinning, plus a soft blend if two projectors overlap |
| Forest visuals | Medium, most work | Layered 2D forest (Jan's cel animation) with slow movement. Design work, not a technical risk |

Technical details: [07-tech-stack.md](07-tech-stack.md). Pad build: [08-floor-pad-build.md](08-floor-pad-build.md).
