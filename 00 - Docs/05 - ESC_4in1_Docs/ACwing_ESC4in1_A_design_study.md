# ACwing ESC 4-in-1 rev A – Design study (2026-12-25)

First study before the schematic. All figures are calculated from data sheets, nothing is measured. Scripts: `99 - Tools/esc4in1/`.
Requirements and decisions: [ACwing_ESC4in1_A_spec.md](ACwing_ESC4in1_A_spec.md).

## 1. One board, every frame

Owner, 2026-12-25: no platform constraint, the stack must serve flat and coaxial frames alike. Two identical 4-in-1 boards (link A + link B); the frame is chosen **only in the firmware** (mixer table and motor-to-output map).

Share of the healthy thrust left when one whole ESC stops (`motor_layouts.py`, motors numbered round the ring, neighbours turn opposite ways):

| Frame | Motors on ESC A / B | One ESC lost |
|---|---|---|
| X8 coaxial | upper ring / lower ring | 50 %, still controllable |
| Octo flat | **1, 2, 5, 6 / 3, 4, 7, 8** (two opposite pairs of neighbours) | 50 %, still controllable; weakest axis about 30 % of the healthy authority |
| Octo flat | 1, 3, 5, 7 / 2, 4, 6, 8 (alternate) | not controllable: all remaining motors turn the same way |
| Octo flat | 1–4 / 5–8 (half a ring) | not controllable: no thrust on one side |
| Hexa flat, Y6 | any split | no split survives the loss of either ESC; at best a Y6 split 4 + 2 survives the loss of the ESC with two motors |
| Quad | one ESC | aircraft lost |

- To fly on after the loss of one ESC the healthy thrust-to-weight ratio must be at least 3 (1.5 left). This is a property of the vehicle, not of the board.
- The FC takes its supply from link A only. A cut link A cable stops the FC and everything else.

## 2. MOSFET: the choice that sets the current rating

Whole board, 6S (25.2 V), 25 A per motor on all four channels, worst throttle, with shunt and copper:

| ST part (PowerFLAT 5 × 6) | VDS | RDS(on) max, 10 V | Qg | 2S gate drive | Loss at 24 / 48 kHz |
|---|---|---|---|---|---|
| STL220N6F7 | 60 V | 1.4 mΩ | 98 nC | no (threshold up to 4 V) | 19 / 26 W |
| **STL160N6LF7** | 60 V | 2.5 mΩ | 63 nC | yes (4.2 mΩ max at 4.5 V) | 23 / 26 W |
| STL140N6F7 | 60 V | 2.8 mΩ | 55 nC | no | 26 / 30 W |
| **STL320N4LF8** | 40 V | 0.8 mΩ | about 95 nC | yes (1.15 mΩ max at 4.5 V) | 11 / 14 W |

- The lowest on-resistance is not the best 60 V part: at 48 kHz its switching loss cancels the gain. **The earlier figure of 15 W (1.4 mΩ) was too low**, it had almost no switching loss.
- Continuous current per motor for a board 60 K above the air, all four channels at once:

| Cooling (assumed) | 60 V, STL160N6LF7 | 40 V, STL320N4LF8 |
|---|---|---|
| propeller wash, 45 W/m²K | 18 A (48 kHz), 20 A (24 kHz) | 26 A, 30 A |
| weak air, 25 W/m²K | 12 A, 14 A | 17 A, 21 A |

- **The 25 A continuous of the requirement is reached only with 40 V parts, or with a heat sink.** The 2 kg motor example needs 16 A at 6S and 23 A at 4S, at full throttle.
- 40 V on 6S leaves 14.8 V of margin over a full battery. A 26 V Transil limits at 42 V at its rated pulse current: it does not protect a 40 V part in the worst case.
- **Proposal:** both parts are logic level and in the same package family. Lay out one footprint for both. First boards with 60 V; measure the spikes at 6S; change to 40 V if they stay below 32 V. Check both package drawings first.

## 3. Controller and gate driver

| | STM32G071 + STDRIVE101 | STSPIN32G4 (STM32G431 + driver) |
|---|---|---|
| Area per motor | about 41 mm² (5 × 5 + 4 × 4) | 81 mm² (9 × 9), plus an inductor if its buck is used |
| Gate current | 0.6 A typical, 0.3 A over temperature | 1 A typical, 0.5 A over temperature |
| AM32 | 56 targets with STM32G071 | STM32G431 has 14 targets, none with this chip: bridge pins fixed on PE8–PE13 and an I²C set-up to write |
| 2S | needs the by-pass of section 4 | same limit (gate supply lock-out 5.5 V) |

**Proposal: STM32G071 + STDRIVE101.** Smaller, and the firmware exists. "4 chips instead of 8" does not save area. STSPIN32G0 is excluded: it starts at 6.7 V.

## 4. 2S operation

- The gate supply of the STDRIVE101 starts at 5.5 V, with 0.1 V of hysteresis, and follows the battery below 15 V minus the drop of its regulator (not given by ST). A 2S battery at 3.0 V per cell is 6.0 V before the leads: **a sag can switch the motors off in flight.**
- By-pass: a P-MOSFET ties REG12 to the battery below about 12 V and opens above it (ST describes the same method for the STSPIN32G4 in AN5953). It removes the regulator drop. It must never close above 15 V: verify by simulation with battery steps.
- AM32 and the FC must stop pulling power at 3.3 V per cell on 2S. Bench test: 2S, full throttle step, at the lowest allowed voltage.
- The regulator of the STDRIVE101 stops when all inputs stay low for 0.3–1.2 ms (standby). **The MCUs must not be supplied from REG12**; they keep their own 3.3 V converter.

## 5. Current sense and grounds

- With two ESCs, their grounds meet at the battery and again in the FC: a loop. A difference of 0.2 mΩ between the two negative leads at 100 A gives 20 mV and about 0.2 A through the FC ground, near its magnetometer.
- So: **shunt on the positive side**, so that the ground stays one node; battery leads of equal length, joined at one point.
- Shunt 0.15 mΩ (2 × 0.3 mΩ in parallel) with TSC2012 (gain 100, −20 to +70 V): 15 mV/A, 220 A full scale, 1.5 W at 100 A. The offset of the amplifier (0.2 mV) is 1.3 A: the FC must zero it before arming.

## 6. PCB

| | 4 layers, 2 oz | 6 layers, 1 oz |
|---|---|---|
| Copper loss at 100 A | about 1.1 W | about 2.2 W (two layers per supply net) |
| PCBWay class | 2 oz class, ≥ 0.15 mm | **standard class, same rules as the other boards** |
| Supply loop | one plane pair | VBAT and GND planes next to each other, lower inductance |

**Proposal: 6 layers, 1 oz.** 1 W more against 11–26 W, and no exception to the board rules. Ask PCBWay for both quotations.

Block floor plan (`floorplan.py`, checks overlaps, holes, antenna area): everything fits on the top side with 58 % used, passives below.

![Block floor plan](ACwing_ESC4in1_A_floorplan.png)

- Motor pads on the front and rear edges, battery and capacitor on the right edge, link on the left edge clear of the FC antenna.
- With two boards stacked the pads are in the same places: solder the leads before stacking; 8 mm of air between the boards adds about 9 mm to the stack.

## 7. To do before the schematic

1. Owner: 60 V first with one footprint for 40 V (section 2), or 40 V at once.
2. Package drawings of the two MOSFETs, stock, price.
3. Simulation: gate drive at 6 V and 25.2 V, by-pass P-MOSFET, switching spike with 1–2 nH of loop.
4. AM32 target: pins of an existing STM32G071 target, so that a stock build runs on the first board. AM32 is GPL-3.0: publish any change with the binaries.
