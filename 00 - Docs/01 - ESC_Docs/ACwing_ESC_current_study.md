# ACwing ESC – more current and longer peaks: study for a rev B (2026-12-31)

**Author:** Andrea Cirillo (ACwing) · Rev A is frozen (ACwing_HW main `368a190`); **nothing here changes it.** All figures are calculated with the two models of the ESC generator (`dc_check.py`, `thermal.py`), corrected for this study (section 2) and checked by an independent reviewer. Nothing has been built or measured. [C] calculated, [S] from a source, [E] estimate.

- "A per motor" always means all four motors at that current together.
- **Continuous:** hottest place of the board at 85 °C in 40 °C air, PWM at 99 % duty or below.
- **Peak:** time at full throttle until the hottest place reaches 110 °C, from a board at 40 °C; in brackets from 60 °C, which is the more usual start.

## 1. Result

1. **Peaks are short because one place overheats, not because the board is small.** At 4 × 45 A rev A reaches the limit after 1.5 s, with about a fifth of the heat the board could take if it warmed evenly (6.5 s). The place is the battery entry at the right edge: BAT+ pad, vias, shunts.
2. **The move of J1 to the front of the pads halved the peaks:** 3.2 s before it, 1.5 s now. For a rev B the entry has to be drawn again, or J1 goes back between the pads.
3. **Order of the measures for peaks:** battery entry, more copper, added mass, and only then MOSFETs with less resistance. A better MOSFET or a heat sink on the MOSFETs alone gains nothing.
4. **Continuous current is set by the air and by the switching loss, not by resistance.** Near 10 A the MOSFETs lose 3.6 W by switching and 1.4 W by conduction. MOSFETs with less resistance have more charge and *lower* the continuous current.
5. **The figures of the rev A specification are optimistic:** 9.0 A instead of 11.9 A continuous, 1.5 s instead of 2.5 s at 45 A (section 2). The film coefficient behind them (45 W/m²K) needs about 6 m/s of air on both faces; at hover in the middle of the frame 12–25 is realistic [E]: 2.5–5.8 A per motor.
6. **Above about 4 s the battery leads limit before the board:** 180 A heats AWG14 from 40 to 110 °C in 1.5 s, AWG12 in 3.9 s, AWG10 in 9.9 s [C, copper alone].

| Step | What | Continuous, wash / closed stack | 4 × 45 A | 4 × 55 A | 4 × 30 A |
|---|---|---|---|---|---|
| Rev A | as built | 9.0 / 5.8 A | 1.5 s (0.8) | 0.8 s | 6.3 s |
| 1 | battery entry as good as before the move, shunts 2 × 0.2 mΩ | 9.5 / 6.0 A | 3.5 s (2.2) | 2.1 s | 11 s |
| 2 | + 2 oz on the outer layers | 10.0 / 6.3 A | 4.6 s (2.8) | 2.7 s | 15 s |
| 3 | + half as much inner copper again (upper bound for 8 layers) | 10.4 / 6.5 A | 6.2 s (3.8) | 3.6 s | 20 s |
| 4 | + 4.6 g of copper strips soldered on the battery copper | 10.4 / 6.5 A | 7.3 s (4.4) | 4.1 s | 24 s |
| 5 | + MOSFET ISC009N06NM6 | 9.9 / 5.8 A | 8.6 s (5.0) | 4.6 s | 31 s |
| 4 with 125 / 100 °C | TG155, connector that may be hotter | 12.6 / 8.2 A | 9.4 s (6.3) | 5.3 s | 31 s |
| 3 with 16 kHz and 3.3 Ω gates | needs snubbers or a measurement of the spikes | 12.2 / 8.2 A | 6.2 s | 3.6 s | 20 s |

Step 1 is a real layout (commit `134089b`); steps 2 and 3 need a new layout whose routing is not proven. The 55 A column is also an electrical question: the simulation gives 58 V at 60 A on a 60 V part.

## 2. Corrections to the model, valid for rev A as well

| Point | Specification | This study |
|---|---|---|
| Loss in the vias | not in the heat map: 0.79 of the 3.30 W of copper loss at 4 × 12 A were missing | added at the place of each via |
| Gate currents | 0.39 A on, 0.50 A off | **0.21 / 0.23 A** with the 10 Ω of the high side [E: DRV8300 0.75 / 1.5 A, 10 V, plateau 4.4 V] |
| Dead time | 300 ns | 500 ns, as the AM32 target |
| Duty | 100, 95, 90, 85 %; no switching loss at 100 % | 99 % added: PWM just below full throttle switches at full current |
| MOSFET limit in a peak | board below the MOSFETs | junction, 0.9 K/W above it |

| Rev A | Specification | Corrected |
|---|---|---|
| Continuous, 24 kHz, 85 °C, wash / closed stack | 11.9 / 8.1 A | **9.0 / 5.8 A** (at exactly 100 % duty: 11.7 A) |
| 4 × 45 A, hottest place / MOSFETs | 2.5 / 8.2 s | **1.5 / 6.8 s** |
| 4 × 55 A | 1.4 s | **0.8 s** |

Continuous current against the film coefficient h on both faces [C]:

| h, W/m²K | 10 | 15 | 25 | 35 | 45 | 60 | 75 |
|---|---|---|---|---|---|---|---|
| Rev A, A per motor | 1.9 | 3.5 | 5.8 | 7.5 | 9.0 | 10.7 | 12.1 |
| Step 3 with 16 kHz and 3.3 Ω gates | 3.3 | 5.3 | 8.2 | 10.4 | 12.2 | 14.5 | 16.5 |

- Air speed for h [C, flat plate and channel]: 0.5 m/s gives 13–24, 2 m/s 26–33, 5 m/s 41–47, 10 m/s 58–63.
- Induced speed of a 3.5 inch propeller: 6.4 m/s at hover, 17.8 m/s at full thrust. In the middle of an X frame 0.3–1.5 m/s at hover [E, no measurement found].
- **Mech B1** needs 3.1 A at hover and 8.5 A at most. At h 12–15 the limit is 2.5–3.5 A in 40 °C air: hover in a closed stack is at the limit, long full throttle is not covered. Openings for air are needed, as the specification already says.

## 3. Where the power goes [C]

| | 4 × 10 A, 99 % duty | 4 × 45 A, full throttle |
|---|---|---|
| MOSFETs, conduction | 1.4 W | 30 W |
| MOSFETs, switching | 3.6 W | 0 |
| Copper, vias included | 2.5 W | 52 W |
| Shunts, 0.15 mΩ | 0.2 W | 4.9 W |
| Controllers, regulators | 0.6 W | 0.6 W |
| **Total** | **8.4 W** | **87 W** |

Copper at 4 × 12 A, 50 °C, 3.30 W: battery pad to shunts 0.68, shunts to MOSFETs 0.73, ground 0.93, phases 0.96. By place: right strip (13 % of the area) 1.46 W, MOSFET rows 1.43 W, centre 0.41 W. Vias: 0.79 W of it.

- At full throttle the copper loses more than the MOSFETs. The battery current of all four motors passes the same strip: 1 mΩ there counts like 4 mΩ in each motor path.
- Hottest cells at 4 × 12 A: 0.076 W/mm² at the front end of the BAT+ pad and 0.068 at the edge beside it (two edge vias give 56 % of that); the mean of the strip is 0.005.

## 4. Each measure alone, on rev A [C]

| Measure | Continuous, wash / closed | 4 × 45 A, hottest place / MOSFETs |
|---|---|---|
| Rev A | 9.0 / 5.8 A | 1.5 / 6.8 s |
| **Battery entry as before the move of J1** (real layout) | 9.4 / 6.0 | **3.2** / 7.2 |
| Battery entry, assumed (strip loss × 0.6, no cell above 0.012 W/mm²) | 9.7 / 6.1 | 3.8 / 7.7 |
| Outer copper 2 oz | 9.6 / 6.1 | 2.6 / 7.9 |
| Inner copper × 1.5 | 9.4 / 6.0 | 2.1 / 7.8 |
| Limits 125 °C for peaks, 100 °C continuous | **10.7 / 7.3** | 2.1 / 8.2 |
| Vias filled with solid copper (not offered by JLCPCB) | 9.3 / 6.0 | 1.9 / 7.5 |
| Shunts 0.1 mΩ | 9.0 / 5.8 | 1.6 / 6.9 |
| PWM 16 kHz instead of 24 | **9.9 / 6.7** | – |
| Gate resistors 3.3 Ω on both sides again | 9.5 / 6.3 | – |
| 16 kHz and 3.3 Ω together | **10.2 / 7.1** | – |
| MOSFET ISC007N06NM6, 0.63 mΩ | 7.9 / 4.7 | 1.6 / 8.9 |
| MOSFET ISC009N06NM6, 0.74 mΩ | 8.5 / 5.2 | 1.6 / 8.6 |
| MOSFET BSC012N06NS, 0.9 mΩ | 8.0 / 4.7 | 1.5 / 8.1 |
| MOSFET BSC010N04LS6, 40 V, 0.89 mΩ | 10.1 / 6.7 | 1.5 / 8.1 |
| Copper soldered on the battery copper of the rows, 1.8 J/K (4.6 g) | 9.0 / 5.8 | 1.6 / 8.6 |
| Aluminium plate 40 × 30 × 2 mm on a thermal pad over 12 MOSFETs (6.5 g) | no gain when flat | 1.5 / 8.5 (rough) |

- **Larger MOSFETs lower the continuous current** by 6–12 % in wash and up to 19 % in a closed stack, because their charges are 1.5–2 times higher. Only at exactly 100 % duty they gain (12.6 against 11.7 A). They pay in peaks, and only when the entry no longer limits.
- The 40 V part is better in both, but the TVS clamps at 42 V and the simulation gives 46 V at 30 A: excluded unless the spikes are measured far lower.
- A plate on a pad is coupled with about 2 K/W and has a time constant of 5–15 s: useful for bursts of 10 s once the MOSFETs limit, useless for the entry. Flat, it covers as much area as it adds; only fins in an air stream remove heat.
- MOSFET figures used (typical, 10 V): BSC016N06NS 1.4 mΩ, Qgd 13, Qgs 22, Qoss 81, Qrr 78 nC; BSC012N06NS 0.9, 21, 35, 122, 170; ISC009N06NM6 0.74, 20, 28, 137, 66; ISC007N06NM6 0.63, 25, 35, 171, 77; BSC010N04LS6 0.89, 8.1, 12, 73, 97.

## 5. Battery entry

| Rev A, 4 × 12 A | J1 between the pads (`134089b`) | J1 in front (frozen) |
|---|---|---|
| Copper between BAT+ pad and shunts | 0.39 W | 0.68 W |
| Whole right strip | 1.13 W | 1.46 W |
| 4 × 45 A | 3.2 s | 1.5 s |

On the frozen board the BAT+ pad hands all the current to the inner layers through its front end and 25 vias. A floor for this piece is about 0.14 W [C: 3 mm on three layers 6.8 mm wide, 0.049 mΩ, and 40 vias, 0.013 mΩ], so most of the 0.68 W is a matter of the drawing. Entered into the model alone, that floor gives 2.6 s (reviewer's run): the shunts and the copper behind them have to improve with it.

Two ways for a rev B:

1. **J1 back between the pads:** proven, 3.2 s (3.5 s with the new shunts). BAT− then passes under the plug again.
2. **J1 stays in front and the entry is drawn again:** current into both ends of the BAT+ pad, one shunt in front of it and one behind it, the amplifier below the pad; BAT+ copper on In2 and In3 from shunt land to shunt land; about 60 vias instead of 25, in rows right beside the shunt lands. The lines of J1 lose their lane and must enter the centre at the contacts. **Not drawn, routing not proven;** it should reach the figure of way 1, the assumption of section 4 gives 3.8 s.

**Owner's decision for both ways:** vias inside the two wire pads. They are no component pads and all vias are filled and capped, so soldering is not affected, and it is the shortest way into the inner layers. It needs an exception to the rule "no via in a pad".

## 6. Parts and manufacturing [S, pages read 2026-12-31]

| Item | Finding |
|---|---|
| Shunt | Yezhan ASR-S-3-0.2F, 2512, 0.2 mΩ, 6 W, ±175 ppm/K, LCSC C695806, 1 295 pcs. Two in parallel: 0.1 mΩ. No 0.15 or 0.1 mΩ in 2512 at LCSC |
| Amplifier | keep INA240A3: **10 mV/A**, range 320 A, offset 0.25 A. The INA240A4 (gain 200) would give 20 mV/A, ends at 160 A, 63 in stock |
| MOSFET 60 V | ISC007N06NM6 0.63 / 0.75 mΩ, ISC009N06NM6 0.74 / 0.90 mΩ: availability at LCSC unknown, specified at 8 and 10 V gate. BSC012N06NS 0.9 / 1.2 mΩ: C6471337, 4 989 pcs, 1.97 $. Same land not confirmed by a drawing |
| MOSFET cooled from the top | ISC009N06NM6SC, BSC014N06NSSC: 0.36–0.72 K/W to the top instead of 20 K/W. Only with a heat sink |
| Outer 2 oz at JLCPCB | track and gap 0.15–0.16 mm (rev A has 0.13 / 0.12 on the outer layers), ring of the vias possibly larger; price only from the quotation |
| Inner copper | 2 oz is the maximum at JLCPCB; 3 oz needs another maker. 8 layers with 2 oz inside: not confirmed |
| Vias | "copper paste filled": 8 W/mK, no electrical figure: no credit taken |
| Material | TG155 offered for 6 layers, recommended up to 130 °C continuous |
| Copper strips | Milliohm HoT jumpers, e.g. 1 × 4 × 13 mm, in the JLCPCB catalogue as a family; exact sizes to be searched |
| Other products | Hobbywing XRotor Micro 60A: 6 layers, 3 oz, 15 g. Holybro Tekko32 F4 65A: 3 oz. SpeedyBee BLS 55A: aluminium sink, 23.5 g, "70 A up to 10 s". Flywoo GOKU G55M: 6 layers, 15 g, "60 A for 10 s". No maker states the air flow, the temperature or whether all four motors are loaded |

Limits [S]: JST-SH −25 to +85 °C including its own heating: **it is the part behind the 85 °C limit**, and J1 stands beside the hottest place. MOSFET junction 175 °C, shunt 170 °C, capacitors 125 °C, FR4 TG155 130 °C.

## 7. Continuous current

| Measure | Gain on rev A |
|---|---|
| Air led through both gaps (scoop from the propeller wash): h 40–50 at hover, 60–90 at full thrust [E] | from 2.5–5.8 A to 8–10 A at hover, 11–13 A at full thrust |
| Limit 100 °C instead of 85 °C (connector rated for it, or kept away from the heat) | +19 % |
| PWM 16 kHz | +10 % in wash, +16 % closed; more ripple in the motor, audible |
| Gate resistors 3.3 Ω again, with snubbers or after measured spikes | +6 to +9 % |
| Copper and shunts (steps 1 to 3) | +16 % |
| MOSFET with less resistance | −6 to −19 % |

Everything together (step 4, 125 / 100 °C, h 75): 17.3 A per motor [C]. More is not in a 46 × 44 mm board without a real heat sink in the air stream.

## 8. Recommendation

1. **Now, without hardware:** correct the figures of the specification (section 2). In the flight controller add a limiter of the battery current that lets short peaks pass and limits long ones (a reserve that drains above the continuous limit, as in INAV, with I² instead of I): the current input exists. Set the temperature protection of AM32.
2. **Measure on the first rev A boards before deciding on a rev B:** temperature at the BAT+ entry, at J1 and on a MOSFET at 4 × 8 A and in a burst of 2 s, air speed in the gaps, voltage spikes. The model is not validated; h and the switching loss decide more than any part.
3. **Rev B at the same price:** battery entry (section 5), shunts 2 × 0.2 mΩ with 10 mV/A, TG155, a thermistor at the entry if a controller pin is free. Peaks 2.3 times longer.
4. **Only if peaks beyond 4 s at 45 A are wanted:** more copper (2 oz outside if the centre can be routed at 0.16 mm, else 8 layers or a maker with 3 oz), soldered copper strips, then the MOSFET; **and battery leads of AWG10 with a plug for that current**, or the leads limit first.
5. **For continuous current:** air first; then 16 kHz; then faster gates with snubbers.

## 9. Not covered, uncertain

- **Absolute figures:** the 1.5 s case lies between 1.2 and 1.6 s by the reviewer's checks (time step, 0.5 mm grid, FR4 that needs about 1.7 s to take part at the hot cell). Via barrels may be 18 % worse than assumed. Continuous figures move by about ±10 % with the gate currents, which are estimated, not simulated. The ranking holds.
- **Battery leads, plug, capacitor:** not in the model. An XT30 is made for 15 A continuous and 30 A peak. At 4 × 45 A the 470 µF capacitor carries about 30 A of ripple.
- **Voltage:** larger MOSFETs have more recovery charge in the same loop; the spikes were not simulated again. Qrr rises with the edge speed (ISC007N06NM6: 77 nC at 100 A/µs, 312 nC at 1000 A/µs).
- **3S:** ISC007 and ISC009 are specified at 8 V gate; at 9 V battery the gate has about 7.5 V.
- Bursts below full throttle add switching loss: MOSFET time 6.8 → about 5.9 s on rev A.
- Sensing in the ground lead would move the same heat to BAT−: no gain. A current sensor without shunt (coreless Hall) would remove 3–5 W at the entry: not studied.
- "Inner × 1.5" assumes the two added layers repeat the best use of the present four: an upper bound.
- Braking energy, motor wires as heat paths, radiation at low h.

## 10. Reproduce

Work folder `/tmp/v/study2` of the session of 2026-12-31, not in the repository: `mk.py` (makes `dc2.py` and `th2.py` from the two models), `st.py` (one variant), `run.py` (all variants), `results.json`. The former layout is the work tree of commit `134089b`.
