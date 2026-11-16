# UX research: audience, insights and requirements

Source: FigJam board, page *02 · UX* (Discover, Define, Develop, Deliver). We follow the Double Diamond: Discover 28 Oct to 8 Nov, Define 9 to 15 Nov, Develop 16 Nov to 6 Dec, Deliver 7 to 19 Dec.

## Core UX problem

The client gives a theme and constraints, but no evidence on how visitors behave on this route: how they discover installations, how long they stay, how families and strangers share one interaction, and where bottlenecks form. Our research has to fill that gap.

**Problem statement (revised 9 Nov):** visitors aged 5 to 80 reach the Pompenzaal partway along a cold evening route, often as families, with only a few minutes. The room is never fully dark and is shared with another installation. They need to understand, without instructions, that the forest responds to them, and feel the theme of breath, without being held up or asked to breathe into anything.

**Main How Might We:** how might we help visitors of different ages share a moment of wonder, without needing instructions or feeling pressured to take part?

## Audience

Segments to validate:

- **Young families** (kids 5 to 10 and parents): short attention span, need physical, simple, robust interaction.
- **Older kids and teens** (10 to 15): drawn to tech and spectacle.
- **Adult couples and friends** (25 to 55): atmosphere and aesthetics, contemplation as much as play.
- **Older visitors** (55 to 80): slower pace, possible mobility or sensory limits.
- **Mixed community groups**: neighbours, local associations.

Behaviour modes we design for: the watcher, the explorer child, the contemplative, the social group, the passer-through (gives it 30 seconds) and visitors who need access (wheelchair, low vision, sensory-sensitive).

## Precedents

| Work | What it does | Lesson for us |
|---|---|---|
| Breath of Light, Preciosa (Milan 2018) | Visitors blow into sensors, crystal bubbles light up | Breath works usually need one person blowing |
| Prana, B-Reel Creative | Radar reads one visitor's breathing, drives 13,000+ LEDs | Breath sensing works for one person, not a group |
| Breath of Light, Pinxyao Liu (Shanghai 2021) | Two people's breaths sync into a ripple of light | Shared breath is a strong idea |
| The Room Holds Its Breath (Bauhaus-Universität Weimar, 2025) | A mechanical lung reacts to the crowd's CO₂ | The room itself can breathe |
| Sonic Light Bubble, Studio ENESS | Inflatable reacts to approach and touch | Instant response to the body |
| Lozano-Hemmer, Vicious Circular Breathing | Visitors breathe air others breathed | Breath as material, but a hygiene problem |
| Lichtfestival Gent, GLOW Eindhoven, Lumiere Durham | Free light-art walking routes | Route composition, crowd management, evaluation |
| teamLab | Light spreads from one person to all | Make one action visible to everyone |
| Squidsoup, Submergence | Walk-in volume of light; calm and social visitor modes | Keep spots where visitors see the wider forest |

**Insight:** comparable works succeed when the response is instant and tied to the body.

## Research that shapes the design

- **Müller 2012:** people recognise interactivity in 1.2 s with a mirror image, 2.8 s with abstract feedback. Late noticers walk back against the flow.
- **Hornecker & Stifter 2006:** the first ~10 seconds decide; several access points help sharing.
- **Brignull & Rogers 2003:** people interacting draw others in (the honeypot effect). Good for discovery, bad for corridors.
- **Gentile 2017:** with strangers watching, people engage ~7 s; alone ~25 s; with friends ~27 s.
- **vom Lehn 2001:** visitors learn by watching others.
- **Serrell 2016:** most visitors skip most exhibits.
- **Hecht:** eyes need 3 to 4 minutes to adapt to the dark, so visitors arrive with "day eyes".
- **WCAG 2.3.2:** max 3 flashes per second. Sensory-friendly guidance: 5 to 10 s fades.
- **Mirollo & Strogatz 1990:** fireflies naturally synchronise, which supports "breath as rhythm".
- **ToF in fog (2022):** fog confuses depth sensors.
- **Slater 2009:** plausibility comes from events that respond to you. A forest that only surrounds you is not enough.
- **Terrapin biophilic patterns:** mystery, prospect, refuge, dynamic and diffuse light.

## Affinity map: six themes

1. **Is it alive, or just a video?** People decide in seconds, and abstract or subtle feedback is read last.
2. **Slow down, or keep moving?** The theme invites lingering; the route and the visitor numbers punish it.
3. **We learn from each other.** Watching comes before doing. Strangers watching holds people back; family does not.
4. **Where hands and feet go.** Safe, inclusive interaction sits at hand height on fixed objects, with the floor clear of trip hazards.
5. **Breath without breathing.** Breath cannot be the input, so it has to be the rhythm.
6. **Dark, but never black.** The forest has to read in half-light, in a space we don't fully control.

## Key insights

| Insight | Design implication | Confidence |
|---|---|---|
| **Notice in seconds**: visitors need proof the forest reacts to *them* in their first steps | Fireflies turn to each person within 1 to 2 s | Strong |
| **Stop without blocking**: reward stillness only where stopping blocks no one | Side pockets, a gentle release, a complete moment in ~2 min | Medium |
| **Join after watching**: every action should leave a trace others can see and join | Effects visible to everyone; it works with zero touch | Strong |
| **Hands, not feet**: nothing fragile on the floor | Robust, flat, fixed interaction points; clear path | Strong |
| **Breath as rhythm**: breath must be felt in how the forest moves, not asked of visitors | Slow 6 to 8 s pulse, a shared "forest breath", no breath input | Low (test it) |
| **Day eyes, half-light**: the forest must read in half-light, the floor and exit always visible | Bright fireflies on a dark forest; path light always on; slow fades | Medium |

The riskiest assumption: that visitors link a responsive forest to breath. Test it first.

## Requirements traced to insights

| Requirement | Priority | Strength |
|---|---|---|
| Fireflies turn to each person within ~2 s, no action needed | Must | Strong |
| Fireflies respond without touching (full experience with zero touch) | Must | Strong |
| Lane ≥1.5 m clear (aim 1.8 to 2 m); gathering only off the lane | Must | Strong |
| Feels complete at 2 minutes | Must | Promising |
| No blowing or breath input anywhere | Must | Strong |
| Path light always on; exit visible; max 3 flashes per second | Must | Strong |
| **No fog** | Must | Strong |
| Any failure falls back to a calm, self-running forest | Must | Strong |
| A visitor's action changes the forest beyond their own spot | Should | Promising |
| 6 to 8 s idle pulse; a shared "forest breath" every 90 to 120 s | Should | Hypothesis |

## Success criteria (our own)

Reliable · understandable · memorable · low barrier · prompts reflection · doesn't generate traffic.

Design principles: physical affordances before labels; the group is the default unit; whisper, don't shout; gentle light with slow fades and no strobes; every interaction has a graceful exit; robustness is child-friendliness.

## Test plan

| Round | When | Fidelity | Participants |
|---|---|---|---|
| 1 | ~20 Nov | Low-fi, light faked by hand (Wizard-of-Oz) | 5 to 8 families + 2 older adults |
| 2 | ~3 Dec | Working slice (campus test moment) | 8 to 12 mixed ages |
| 3 | 12 Dec | Final installation, live | Sample of all visitors, observed at 17:00, 19:00, 21:00 |

What we measure: time to notice (target ≤10 s), unprompted engagement, whether people say "breath" without being asked, where people bunch up, dwell time, how rough kids are with the hardware, and failures during the night.

Ethics with children: written guardian consent plus child assent, never interview a child alone, photos opt-in, anonymised data.

## Known gaps

- We have not met a visitor yet. Every claim about visitors is a hypothesis until the first test.
- Research comes from museums and labs, not a winter walk.
- Missing perspectives: children in their own words, older visitors, wheelchair users, sensory-sensitive visitors, the neighbouring group, the venue's safety officer, visitor numbers from past editions.
