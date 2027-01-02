# ACwing FC rev A – handover to the mechanics

**Author:** Andrea Cirillo (ACwing) · **Date:** 2027-01-02 · Files: `ACwing_FC.step`, `ACwing_FC_mech_outline.dxf` · Board: [specification](ACwing_FC_spec.md)

**[D]** decided by the owner, **[M]** measured on the CAD model, **[E]** estimate. Origin = board centre, **u** = right, **v** = front, seen from above, in mm. Replaces the 55 × 55 mm board on 45 × 45 mm holes.

## 1. Outline and holes [M]

- **46.0 × 46.0 mm**, corner radius 3.5, thickness 1.0.
- 4 holes **Ø4.0, isolated**, at (±15.25, ±15.25) = **30.5 × 30.5 mm** [D], M3 through soft grommets.
- Washers, grommet flanges and standoffs within **Ø7.8 mm** on both sides; the nearest part body starts 4.3 mm from the hole axis.
- Mass about 11 g [E].

## 2. Heights [M]

| Above the top face | mm | Below the bottom face | mm |
|---|---|---|---|
| J5 ELRS connector | 4.25 | **L1 inductor at (−4.75, 4.3)** | **5.2** |
| J7 USB-C | 3.2 | J6 AUX connector | 4.35 |
| J1–J4 | 2.95 | L2 inductor at (4.2, 11.3) | 3.1 |
| D1 at (3.5, 12.0) | 2.2 | D2 | 2.3 |
| all others | ≤ 1.6 | Q3, card socket, capacitors | 1.8 |

**Standoffs of 12 mm below the board [D].** Free height to a flat plane 12 mm below: 6.8 mm under L1, 7.7 mm under J6. Subtract the parts of the ESC; the flange of a grommet adds to the 12 mm.

## 3. Connectors: face and direction [M]

| Edge | Connector | Side | Centre | Face | Leave free outside [E] |
|---|---|---|---|---|---|
| Front | J1 ESC A, J2 ESC B (JST-SH 8) | top | u −5.9 / +5.9 | 0.4 inside the edge | 10 |
| Right | J3, J4 Qwiic (JST-SH 4) | top | v +6.6 / −1.4 | 0.4 inside | 10 |
| Right | **microSD card** | bottom | v −3.25 | 0.3 inside | 20, reachable with a finger |
| Rear | J5 ELRS (JST-GH 4) | top | u −5.35 | 0.6 inside | 14 |
| Rear | J6 AUX (**JST-GH 6** since 2027-01-02, 2.5 mm longer) | **bottom** | u −6.6, housing u −12.0 to −1.2 | 0.6 inside | 14 |
| Rear | J7 USB-C | top | u +4.75 | 0.35 beyond the edge | 30, straight |

- **The card goes in from the right edge, below the Qwiic connectors.** Lead the Qwiic cables upwards or away, not down over the slot.
- USB: a plug body of 12.4 mm reaches u −1.45 and overlaps the plugs of J5 and J6. Use a slim plug, or unplug them.
- Buzzer pads on the top at (21.0, −14.95) and (21.0, −18.75), 1.75 × 2 mm: two wires.
- Programming and test pads on the bottom: DXF layer `FIXTURE_PADS_BOTTOM`. Two steps: supply at TP9, then through J1.
- LEDs at (11.0 / 13.0 / 15.0, −21.25), BOOT button at (18.9, −9.3), both on the top: a cover needs a window and a hole for a pin.

## 4. Free zones

- **Bluetooth antenna, left edge.** Module body u −22.95 … −11.95, v −0.25 … 7.05. No metal, carbon, battery or cable in the DXF layer `ANTENNA_KEEPOUT` (u −48 … −20.4, v −6.6 … 13.4, above and below): 25 mm outside the board [E], 60 mm is better.
- **Barometer** U7 at (−19.25, −9.0), top: closed cap of soft foam above it, no airflow, no pressure on the chip. Cooling openings of the cover only below the FC; a small static hole away from the arms.
- **Bare copper rim** at the corners, 0.31–0.51 mm from the edge on both sides, is ground: no conductive frame may touch it. The rotor arcs round the holes are white print on closed mask since 2027-01-01; the mask is thin, so still no metal washers on them.
- IMUs are on the bottom at (−2.0, −8.5) and (3.75, −13.25): nothing may press on them.

## 5. Compass (U8 at (−20.0, −20.0), top): distances to steel and currents [M]

| To | mm |
|---|---|
| **hole H3, rear left** | **6.7** |
| holes H4 rear right / H2 front left / H1 front right | 35.6 / 35.6 / 49.9 |
| USB-C shell | 24.8 |
| L1 / L2 | 28.7 / 39.6 |
| buzzer pads | 41.1 |

**Non-magnetic hardware at all four holes** (nylon, brass, titanium), H3 above all: screw, nut, washer and standoff. Keep battery leads, motor wires and a magnetic buzzer away from the rear-left corner.

## 6. To design

1. Stack on 30.5 × 30.5 mm: FC on grommets and 12 mm standoffs above the ACwing ESC (46 × 44 mm, holes 30.5 × 30.5 mm). Mech B1 has its posts on 45 × 45 mm: **an adapter or new posts are needed.**
2. Cover: openings at the front, right and rear edges as in section 3, windows for LEDs and BOOT, no metal at the antenna.
3. ESC cable: from J1 at the front edge to J1 of the ESC (right edge in front of BAT−, contacts v 3.85 … 10.85, pin 1 at the rear end, since 2027-01-01), **pin 1 to pin 1, single wires**. Laid flat it arrives reversed and puts the battery on M4: half a twist, meter check.
   Path round the front right corner, off the wires of M2, the propeller, the card slot and the Qwiic plugs; clip needed. **Lock the plugs at both ends:** an interruption of 0.3 ms resets the FC. Length after a mock-up, about 80 mm. The antenna zone stays free.
4. **At the ESC holes nylon only, at most Ø 6.8 mm** (battery and phase lands 3.40 mm from the axis). Our Ø 7.8 mm holds for the FC, not for the ESC.
5. Free air between ESC and FC: the parts list of Mech B1 leaves about 7 mm instead of 12.
6. Weigh the first board.
