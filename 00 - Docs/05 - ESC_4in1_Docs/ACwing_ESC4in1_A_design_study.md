# ACwing ESC 4-in-1 rev A – Design study (2026-12-26)

Reasons behind the schematic and the board. All figures are calculated from data sheets and from the routed copper, nothing is measured. Scripts: `99 - Tools/esc4in1/`.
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

**Owner, 2026-12-25: 60 V.** Fitted: STL160N6LF7. The land also takes the STL320N4LF8 (40 V).

Whole board, 6S (25.2 V), 25 A per motor on all four channels, worst throttle, with shunt and the real copper of the board (`loss_model.py`, `dc_check.py`), dead time 0.31 µs:

| ST part (PowerFLAT 5 × 6) | VDS | RDS(on) max, 10 V | Qg | 2S gate drive | Loss at 24 / 48 kHz |
|---|---|---|---|---|---|
| STL220N6F7 | 60 V | 1.4 mΩ | 98 nC | no (threshold up to 4 V) | 33 / 41 W |
| **STL160N6LF7** | 60 V | 2.5 mΩ | 63 nC | yes (4.2 mΩ max at 4.5 V) | 37 / 41 W |
| STL140N6F7 | 60 V | 2.8 mΩ | 55 nC | no | 40 / 45 W |
| STL320N4LF8 | 40 V | 0.8 mΩ | about 95 nC | yes (1.15 mΩ max at 4.5 V) | 25 / 29 W |

- **These figures replace the first ones (23 / 26 W), which were too low.** The copper was taken as 2 W; solved on the routed board it is 16 W at 100 A. The dead time was taken as 0.1 µs; AM32 gives 0.3 to 0.9 µs.
- Continuous current per motor for a board 60 K above the air, all four channels at once, at 24 kHz / 48 kHz:

| Cooling (assumed) | 60 V, all layers 1 oz | 60 V, In2 and In3 2 oz | 40 V, 1 oz |
|---|---|---|---|
| propeller wash, 45 W/m²K | **16 / 14 A** | 17 / 15 A | 20 / 17 A |
| weak air, 25 W/m²K | 11 / 10 A | 12 / 10 A | 14 / 11 A |

- **These figures are too high for the board as drawn**: its 4.7 µF capacitors are X5R, rated 85 °C, and so is the link connector. With 85 °C as limit in 40 °C air: **12–14 A** in propeller wash, 8–10 A in a closed stack (section 9).
- **25 A continuous on all four motors needs a heat sink**, with any of these parts. It is not printed on the board. The 2 kg motor example needs 16 A at 6S at full throttle: just reached in propeller wash. 45 A for a short time: 117 W on the whole board, a few seconds at most; the thermal limit of AM32 must be set.
- A 26 V Transil limits at 42 V at its rated pulse current: it does not protect a 40 V part in the worst case.

### Switching spikes

`spike_model.c`: high side turns on at 25 A, 25.2 V, hard recovery of the diode, no avalanche. It is a pessimistic model, good for comparing, not for a guarantee.

| Loop inductance | no snubber, 10 Ω gate | with 2.2 Ω + 1 nF |
|---|---|---|
| 1.0 nH | 64 V | 48 V |
| 1.5 nH | 71 V | 51 V |
| 2.5 nH | 76 V | 53 V |

- So **every phase has a snubber** right below its low-side MOSFET (0.03 W each at 6S and 48 kHz), and the gate resistors are 10 Ω. Without the snubber even a 60 V part could reach its limit.
- 40 V parts at 6S are not supported by this model. Measure first: they are an option only if the spikes stay below 32 V.

## 3. Controller and gate driver

| | STM32G071 + STDRIVE101 | STSPIN32G4 (STM32G431 + driver) |
|---|---|---|
| Area per motor | 32 mm² (4 × 4 + 4 × 4) | 81 mm² (9 × 9), plus an inductor if its buck is used |
| Gate current | 0.6 A typical, 0.3 A over temperature | 1 A typical, 0.5 A over temperature |
| AM32 | 56 targets with STM32G071 | STM32G431 has 14 targets, none with this chip: bridge pins fixed on PE8–PE13 and an I²C set-up to write |
| 2S | needs the by-pass of section 4 | same limit (gate supply lock-out 5.5 V) |

**Chosen: STM32G071 + STDRIVE101.** Smaller, and the firmware exists. STSPIN32G0 is excluded: it starts at 6.7 V.

## 4. 2S operation

- The gate supply of the STDRIVE101 starts at 5.5 V, with 0.1 V of hysteresis, and follows the battery below 15 V minus the drop of its regulator (not given by ST). A 2S battery at 3.0 V per cell is 6.0 V before the leads: **a sag can switch the motors off in flight.**
- By-pass of the regulator, one for the board: a PNP (2STR2160) ties a common rail to the battery below about 11 V, one Schottky diode per driver (BAT30K) feeds REG12. The diodes keep the four regulators apart and let nothing flow back.
- Simulated (ngspice): gate supply 12.2 V at 25.2 V and never more, 9.6 V at 10.2 V, 5.8 V at 6.1 V. The lock-out of 5.5 V is reached at **5.85 V** at the board. With the cut-off at 6.6 V there are 0.75 V left for the sag.
- AM32 and the FC must stop pulling power at 3.3 V per cell on 2S. Bench test: 2S, full throttle step, at the lowest allowed voltage.
- The regulator of the STDRIVE101 stops when all inputs stay low for 0.3–1.2 ms (standby). **The MCUs must not be supplied from REG12**; they keep their own 3.3 V converter.

## 5. Current sense and grounds

- With two ESCs, their grounds meet at the battery and again in the FC: a loop. A difference of 0.2 mΩ between the two negative leads at 100 A gives 20 mV and about 0.2 A through the FC ground, near its magnetometer.
- So: **shunt on the positive side**, so that the ground stays one node; battery leads of equal length, joined at one point.
- Shunt 0.15 mΩ (2 × 0.3 mΩ in parallel) with TSC2012 (gain 100, −20 to +70 V): 15 mV/A, 220 A full scale, 1.5 W at 100 A. The offset of the amplifier (0.2 mV) is 1.3 A: the FC must zero it before arming.

## 6. PCB

- **6 layers, 1 oz, 1.0 mm**, standard PCBWay class like the other boards: F.Cu parts and power areas, In1 GND, In2 and In3 VBAT with the phases below the low-side MOSFETs, In4 GND with some signals in the centre band, B.Cu capacitors and signals. Stack-up to be confirmed by PCBWay.
- Copper at full load (100 A from the battery, `dc_check.py`): 16 W, of which VBAT 7 W, GND 3 W, phases 5 W. Drop to the farthest motor 76 mV, hottest via 6 A in the first row after the shunt.
- **Option: In2 and In3 with 2 oz.** 11 W instead of 16 W. The smallest gap on these layers is 0.13 mm: ask PCBWay if its 2 oz class accepts it; if not, the via rows need a small change.
- The via rows of the ground leave a gap for the phase, those of the phase leave a gap for the return current of the ground: otherwise one cuts the other.
- The currents of this board give about 20 µT at the magnetometer of the FC, 9 mm above, at 100 A (Earth field 25 to 65 µT), wires not counted. It grows with the current: **the compass needs a current compensation** (CUR is measured) or an external compass on the GPS board.
- Motor pads on the front and rear edges, battery and capacitor on the right edge, link on the left edge clear of the FC antenna. With two boards stacked the pads are in the same places: solder the leads before stacking; 8 mm of air between the boards adds about 9 mm to the stack.
- Motor numbers of the firmware: M1 rear right, M2 front right, M3 rear left, M4 front left (first block floor plan: `floorplan.py`).

## 7. AM32 target

- The pins are those of the stock target `TBS_4IN1_G071`, so a stock build runs on the first board.
- Stock dead time: 60 counts at 64 MHz = 0.94 µs, about 6 W more on the whole board at 25 A and 48 kHz. An own target with about 20 counts (0.31 µs) is needed, checked with the oscilloscope for shoot-through with the 10 Ω gate resistors, and with the current scale of 15 mV/A.
- AM32 is GPL-3.0: publish any change with the binaries.

## 8. To do before and after ordering

1. Compare the land of the PowerFLAT 5 × 6 with the ST drawings of both MOSFETs.
2. Stock and price of the MOSFETs, of the L7983PU33R and of the shunts.
3. PCBWay: stack-up, 2 oz option, X-ray of the thermal pads.
4. First power-up with a current-limited supply and no propeller; spikes at 6S on every phase; 2S full throttle step at the lowest voltage; temperature at 10, 15 and 20 A.

## 9. More continuous current without a heat sink (review of 2026-12-26, proposal)

Review by a motor control and power electronics expert, checked with `99 - Tools/esc4in1/thermal_model.py` (losses and temperature of the plate solved together, turn-off gate current 0.22 A instead of 0.45 A). Calculated, not measured. A per motor, all four, 6S:

| Step (each adds to the one before) | 85 °C in 40 °C air, wash | 115 °C in 40 °C air, wash | 115 °C in 40 °C air, closed stack |
|---|---|---|---|
| board as drawn, 48 kHz | 12 | 16 (not allowed: 85 °C parts) | 11 |
| PWM 24 kHz | 14 | 17 | 13 |
| STL270N6LF7 (60 V, 1.3 mΩ, logic level) and STDRIVE102H (1 A / 2 A) | 16 | 20 | 15 |
| 6 layers, inner copper 2 oz | 18 | 23 | 16 |
| **8 layers, inner copper 2 oz** | **19** | **24** | **17** |
| the same with 40 V STL320N4LF8 | 21 | 27 | 20 |

The model of the expert, with more switching loss, gives 22 A instead of 24 A. **Expected: about 22 A in good propeller wash, 15 A in a closed stack.** The air is the largest unknown (± 4 A).

- **Not the MOSFET alone.** With the STDRIVE101 and 10 Ω the STL270N6LF7 turns off in about 0.36 µs, longer than the dead time: shoot-through.
- **115 °C needs other parts**: X7S capacitors (GRM21BC71H475KE11K, 1.45 mm), STM32G071 with suffix 3 (stock is a problem), laminate with Tg 170, the link connector in a cool place.
- PCBWay asks 0.15 mm track and 0.20 mm gap for 2 oz on inner layers; the board has 0.13 mm. The layout must be drawn again.
- STDRIVE102H: 6–50 V, own charge pump and 12 V regulator, 5 × 5 mm. The by-pass for 2S and the bootstrap capacitors go away; its start at 2S must be checked.
- FOC gives nothing for the board (three legs switch instead of one); AM32 has no FOC. PWM of 16 kHz gives less than 1 A and more ripple.
- No use: two MOSFETs in parallel, standard-level parts, dual-side cooling without a heat sink, copper without solder mask.
- The electrolytic carries most of the 24 kHz ripple: two or three low-ESR parts instead of one.
- **Thermal limit of AM32: a danger in flight.** One degree over the limit it cuts the duty to about 22 % in one step (`main.c`). The FC must reduce the thrust linearly before that, from 95 to 110 °C, and the limit of AM32 stays above.
