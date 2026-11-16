# Floor pad build

Source: FigJam board, page *05 · Tech stuff*, section *Floor pad build (13 Nov)*, and the concept doc ("How to build a strong pad").

One pad is a plywood sandwich with a lever microswitch inside. The person stands on wooden stops; the switch only feels the top plate move a few millimetres. **Make 4 pads + 1 spare.**

## Why a lever microswitch

The small tactile buttons from an Arduino kit are made for fingers; a jumping child crushes them. A lever microswitch is made for machines, lasts about a million presses, screws down flat and costs €0.50 to €2. We don't need a pressure sensor, because we only need to know *if* someone stands on the pad, not how hard. That makes about €5 per pad, against €10 to €15 for a bought switch mat.

| Button | Strong enough for feet? | Price each | Notes |
|---|---|---|---|
| Arduino kit tactile button (6 × 6 mm) | No | cents | Breaks under a foot |
| **Lever microswitch 5–15 A, roller or long lever ("V-type" / "KW11")** | **Yes, our choice** | €0.50–2 | ~1 million presses, screws down flat |
| Arcade push button, 30 mm | Yes | €1–2 | Tall, needs an exact height |
| DIY foam switch (copper tape + foam with holes) | Prototypes only | ~€1 | Flat, but the tape wears out |

## Layers (bottom to top)

| # | Layer |
|---|---|
| 8 | Anti-slip rubber underneath |
| 7 | Base, 9 mm plywood, 40 × 40 cm |
| 6 | Lever microswitch with roller, screwed to the base (+ 1 backup) |
| 5 | 4 wood stops: they carry the person, a bit lower than the lever |
| 4 | Firm foam strips along the edges (EVA, ~15 mm) = springs |
| 3 | Top plate, 6 mm plywood, 40 × 40 cm (the part that moves) |
| 2 | EVA foam top, 5–10 mm, soft to stand on |
| 1 | Felt or fake moss cover, wrapped over the edges and stapled under the base |

**At rest:** the foam holds the plate up, the switch is open (off).
**Stepped on:** the plate clicks the switch, then lands on the stops (on).

## Measurements

- Pad 40 × 40 cm, about 3 cm high in total.
- Stops: press the lever until it clicks, measure that height, cut the stops 1 to 2 mm lower.
- Foam strips: 3 to 5 mm taller than the top of the roller, so the switch is off at rest.
- Switch 1 in the middle, switch 2 near a corner as a backup, both wired in parallel to the same cable.

## Build steps

1. Cut a base (9 mm plywood) and a top plate (6 mm plywood), both ~40 × 40 cm. Round the corners.
2. Screw the microswitch to the middle of the base. Use the **COM** and **NO** (normally open) pins. Add a second switch in a corner, wired in parallel.
3. Glue 4 small wood blocks (the hard stops) around the switch, a few millimetres lower than the top of the lever. **Most important step:** the person's weight goes into the blocks, never into the switch.
4. Glue firm foam strips (closed-cell EVA or polyethylene, 10 to 15 mm) along the edges. This is the spring that pushes the top plate back up.
5. Lay the top plate on the foam. Cover the whole pad with EVA foam and felt or fake moss, wrap it over the edges and staple it under the base, so the plate can move but not slide off.
6. Glue anti-slip rubber under the base. Let the 2-core wire leave through a small groove, with a cable tie as strain relief.
7. In the code, ignore changes shorter than ~30 ms (debounce), so one step gives one press.

## Safety

- Bevel or tape the edges so nobody trips; tape or glue pads to the floor.
- All cables run along walls or under rubber cable protectors.
- The stiff top plate spreads the pressure, so nobody feels a bump.

## Testing

Jump on one finished pad about 1,000 times (a few minutes of kids at the test moment on 3 Dec) and check that it still clicks every time.

## Parts for 4 pads

- 9 lever microswitches (2 per pad + 1 spare)
- 9 mm and 6 mm plywood, foam strips, EVA foam
- Felt or fake moss
- ~40 m of 2-core wire, 4 two-pin plug + socket pairs
- Heat shrink, cable ties, staples, anti-slip rubber

Wiring to the controller: [07-tech-stack.md](07-tech-stack.md#wiring-plan).
