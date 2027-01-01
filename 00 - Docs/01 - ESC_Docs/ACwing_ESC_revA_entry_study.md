# ACwing ESC rev A: where to put battery pads, motor pads and FC connector

1 Jan 2027. The owner reopened rev A to raise the current before the first order. Sections 1 to 6: study on the copper model. Section 7: the routed board. **Nothing is built or measured.** Companion of `ACwing_ESC_current_study.md` and `ACwing_ESC_vs_GOKU_G55M.md`.

## 1. What the two commercial boards do (read from product photos)

| | Flywoo GOKU G55M | 65 A BLHeli_32, costruzionedroni.it (maker not stated) |
|---|---|---|
| Battery pads | side by side, middle of one edge, both faces, vias in the pads | the same, half holes on a tab |
| Shunt | directly behind the pads, one part marked 0m50 (0.5 mOhm) | two in parallel directly behind the pads, value not readable |
| Motor pads | the two edges beside the battery edge, half holes | the same two edges, flat pads over the edge |
| FC connector | opposite edge | opposite edge |
| MOSFETs | 24 in 5x6 mm, marked GAC6A44, 12 per face; type not identified | 24 in 5x6 mm, 12 per face |
| Special | | **plated metal bars soldered on the supply on both faces** |
| Published rating | 55 A, 60 A for 10 s | 65 A, no burst, duration, mass or cooling condition |

Shared principle: **battery, shunt and supply of both rows in one short line, connector out of the way.** Our rev A breaks it: J1 takes the middle of the strip and the current enters from one end.

## 2. Floor plans compared

Same model as before (6S, 24 kHz, air 40 C, limit 85 C continuous and 110 C peak, all four motors). Only the strip right of u 16.9 is redrawn; its signal tracks are left out. Check: rev A filled by the study tool gives 3.31 W and 1.5 s, the real board 3.30 W and 1.5 s.

| Plan | Copper at 4x12 A | Continuous wash / closed | 4x45 A | 4x60 A |
|---|---|---|---|---|
| rev A (main) | 3.30 W | 9.0 / 5.8 A | 1.5 s | 0.6 s |
| former rev A, J1 between the pads | 2.97 W | 9.4 / 6.0 A | 3.2 s | 1.5 s |
| G: J1 forward, BAT+ centre, BAT- behind, both on top | 3.08 W | 9.3 / 5.9 A | 2.6 s | 1.2 s |
| D: J1 off the strip, otherwise as G with longer pads | 2.98 W | 9.3 / 6.0 A | 2.8 s | 1.2 s |
| S2: R1, BAT+, R2, BAT- in one line on the top, J1 off the strip | 2.80 W | 9.6 / 6.1 A | 3.5 s | 1.5 s |
| **MJ: BAT+ and both shunts on the bottom, BAT- above it on the top, J1 on the top in front** | **2.19 W** | **10.1 / 6.3 A** | **6.0 s** | **2.9 s** |
| S / SJ: the same upside down (J1 on the left / on the bottom) | 2.17 W | 10.1 / 6.3 A | 6.0 s | 2.9 s |

![Floor plan MJ](ACwing_ESC_entry_floorplan.png)

Why MJ wins: no via between battery lead and shunts; each shunt ends at the height of its MOSFET row; the minus gets the whole strip on the other face.

- **J1 stays on the right edge**, about 2.7 mm further forward (centre v about 9.2), cable to the FC nearly unchanged. The left edge, as on the GOKU, gains nothing electrically and puts the cable in the antenna zone of the FC.
- **Motor pads stay.** They are on the edges next to the MOSFET rows, as on both commercial boards. Soldering the wires on the bottom instead changes nothing measurable in the model.

## 3. Steps on top of plan MJ

| Board | Continuous | 4x45 A | 4x60 A | 4x65 A |
|---|---|---|---|---|
| MJ | 10.1 / 6.3 A | 6.0 s | 2.9 s | not run |
| + shunts 2 x 0.2 mOhm | 10.2 / 6.4 A | 6.6 s | 3.2 s | 2.6 s |
| **+ outer layers 2 oz (proposed, 60 V)** | **10.6 / 6.6 A** | **8.1 s** | **4.0 s** | **3.2 s** |
| + MOSFET 40 V 0.89 mOhm | 12.7 / 8.1 A | 9.6 s | 4.6 s | 3.8 s |
| + bars 2 x 1 mm (with 40 V 0.89) | 12.8 / 8.1 A | 10.1 s | 4.8 s | 3.9 s |
| bars, 40 V 0.57 mOhm | 12.4 / 7.5 A | 11.5 s | 5.3 s | 4.3 s |
| bars, 60 V 0.74 mOhm | 10.2 / 5.9 A | 10.7 s | 5.0 s | 4.1 s |

**Bars are not worth it here:** about 5 % on the peaks, and the motor pads would have to move 2 mm towards the edge.

## 4. Against the two commercial boards

Their parts are assumed: GOKU-like = short entry, 0.5 mOhm shunt (photo), 40 V 0.89 mOhm, 2 oz outside and inside, 87 % area. 65 A-like = short entry, 0.1 mOhm, 40 V 0.57 mOhm, bars, 2 oz, our area. Loose rules: air and start 25 C, junction 125 C continuous, 150 C peak.

| Board | Continuous | 4x45 A | 4x60 A | 4x60 A, loose | Continuous, loose |
|---|---|---|---|---|---|
| ACwing proposed, 60 V | 10.6 / 6.6 A | 8.1 s | 4.0 s | 7.9 s | 17.9 / 12.1 A |
| ACwing proposed, 40 V 0.89 | 12.7 / 8.1 A | 9.6 s | 4.6 s | **9.6 s** | 20.8 / 14.3 A |
| GOKU-like | 11.5 / 7.7 A | 3.2 s | 1.2 s | 3.2 s | 19.0 / 13.3 A |
| 65 A-like | 14.7 / 9.5 A | 11.5 s | 5.2 s | 11.4 s | 23.9 / 16.6 A |

- At 4x60 A a 0.5 mOhm shunt alone turns 29 W into heat: on the GOKU it is the weak point. This replaces the earlier brackets, which assumed 0.1 to 0.2 mOhm.
- No modelled board carries 55 or 65 A on four motors continuously. "Same performance" therefore needs a test condition, not a label.

## 5. 40 V MOSFETs: not released

The simulation in the specification (ngspice, a trend) gives 46 V at the low side at 30 A on 6S and 58 V at 60 A. **That is above 40 V.** BSC010N04LS6 is in the same package family as the fitted part, so the lands should serve both; check the drawing. Order the prototype with 60 V parts, measure the spikes, then decide.

## 6. Price and risks of plan MJ

1. **Mechanics:** the plus lead goes to the bottom face. 5.0 mm is specified below the ESC; an AWG12 lead with insulation is about 4.5 mm [E]. Raise to 6 to 7 mm or relieve the plate. Mech B1 changes again.
2. Plus and minus pads are 1.6 mm apart round the edge: keep copper 0.3 mm or more from it, insulate the joint, keep capacitor leads apart.
3. J1 comes close to the front right hole (body to v about 14.7): check against hardware of 6.8 mm diameter. Pad BAT- must leave room to J1 (v -4 to 3).
4. 2 oz outside needs 0.15 to 0.16 mm track and gap at JLCPCB: the 0.13 mm tracks must be redrawn, and the fine-pitch lands checked.
5. The amplifier and its Kelvin tracks need a new place; current scale and zero change with 0.1 mOhm (firmware and amplifier gain).
6. Model accuracy as before: continuous +-10 %, peaks +-20 %, not calibrated. The strip without signal tracks is somewhat optimistic.

## 7. Result on the routed board (1 Jan 2027)

Agreed with the owner: BAT+ below, BAT- above, 6 to 7 mm under the ESC, 60 V MOSFETs, target 4x45 A for 7 s and 10 A continuous. Plan MJ is routed; DRC, parity, ERC and the Gerber audit are clean. Differences from the plan: pads 3.1 x 7 mm with a second column of ground vias on the edge side, amplifier on the top at the rear, J1 centre v 8.35.

| Board | Continuous wash / closed | 4x45 A | 4x60 A | Copper at 4x12 A |
|---|---|---|---|---|
| before (main) | 9.0 / 5.8 A | 1.5 s | 0.6 s | 3.30 W |
| **routed, 1 oz outside** | **10.1 / 6.3 A** | **6.2 s** | **3.1 s** | **2.29 W** |
| the same copper with 2 oz outside | 10.5 / 6.5 A | 7.5 s | 3.7 s | 1.86 W |
| routed, 1 oz, ISC009N06NM6 (60 V, 0.74 mOhm) | 9.6 / 5.6 A | 7.2 s | 3.4 s | 2.29 W |

- **The target of 7 s is not met with 1 oz** (6.2 s, 11 % short); the continuous target is.
- **2 oz outside is not possible with these tracks:** with 0.15 mm track and gap the board has 199 tracks and 406 gaps too small. It means routing the channels again, on a layout that only just closed.
- Loose rules (air and start 25 C, 150 C peak): 12.8 s at 4x45 A, 6.2 s at 4x60 A, 17.0 A continuous.
- **Connector or battery pads on the left:** calculated on this board as an upper limit (J1 gone, its place filled with battery and ground vias): 6.4 s and 10.2 A, 3 % more. Battery pads on the left are a mirror image electrically, but put the battery current below the Bluetooth antenna and the compass of the FC. What limits now are MOSFETs (8.3 s), phases (0.95 W) and the shunts themselves.
- Field at the magnetometer of the FC at 48 A: 9 uT at 13.5 mm, before 14.
- Current scale 10 mV/A instead of 15: FC `BOARD_CUR_V_PER_A` 0.0098, AM32 target.

### Recalculated with the stack-up of JLCPCB (1 Jan 2027, 11:00)

The order page accepts 1 oz outside with 2 oz inside and offers one stack-up, JLC061612-1080. Its inner copper is 0.061 mm finished; all figures above assume 0.070 mm and are a little too good.

| Board | Continuous wash / closed | 4x45 A | 4x60 A | Copper at 4x12 A |
|---|---|---|---|---|
| **routed, 1 oz outside** | **10.0 / 6.3 A** | **5.8 s** | **2.8 s** | **2.41 W** |
| 2 oz outside, same copper | 10.4 / 6.5 A | 7.0 s | 3.4 s | 1.96 W |
| 1 oz, ISC009N06NM6 | 9.5 / 5.6 A | 6.6 s | 3.1 s | 2.41 W |

The target of 7 s is missed by 17 % with 1 oz, and just met with 2 oz. The other MOSFET no longer reaches it.

### All holes 0.30 mm (1 Jan 2027, noon)

The 0.20 mm holes drive the price at JLCPCB. Every via now has a 0.30 mm hole at the same outer diameter (0.45, 0.50 or 0.60 mm); vias and tracks of the channels moved by hundredths of a millimetre (`generator/relax.py`), five small parts by at most 0.1 mm, exposed pads have 5 vias instead of 9. DRC, ERC and audit are clean. Recalculated: 10.0 / 6.3 A, 5.8 s at 4x45 A, 2.9 s at 4x60 A, copper 2.34 W. With 2 oz outside: 10.5 / 6.5 A, 7.1 s, 3.5 s. Price of the change: the ring of the small vias is 0.075 mm instead of 0.125 mm.

### 2 oz outside (1 Jan 2027, afternoon)

The board is redrawn for 2 oz on all six layers: track and gap 0.15 mm outside (limit of the JLCPCB capability page for multilayer boards), all holes 0.30 mm. `generator/compact.py` moves tracks, vias and small parts together (linear program, topology and directions stay); 364 small gaps closed in a few rounds, parts moved by at most 0.1 mm. DRC, ERC and audit are clean.

| Board, real stack-up data | Continuous wash / closed | 4x45 A | 4x60 A | Copper at 4x12 A |
|---|---|---|---|---|
| **2 oz outside, BSC016N06NS (fitted)** | **10.5 / 6.5 A** | **7.2 s** | **3.5 s** | **1.86 W** |
| 2 oz outside, ISC009N06NM6 (60 V) | 10.0 / 5.8 A | 8.6 s | 4.0 s | 1.86 W |
| 2 oz outside, 40 V 0.89 mOhm, not released | 12.4 / 8.0 A | 8.2 s | 3.9 s | 1.86 W |

- **Both targets are met by calculation** (7 s and 10 A), without reserve: the model is good to +-20 % on the peaks.
- Loose rules: 17.7 A continuous, 14.9 s at 4x45 A, 7.1 s at 4x60 A.
- Answers of JLCPCB (chat, 1 Jan 2027): 0.15 mm track and gap accepted, 0.20 mm hole to copper on all layers accepted, solder mask web at least 0.20 mm. The board had webs of 0.13 to 0.15 mm; the openings of the fine-pitch parts now have the size of the pad and every web is 0.20 mm.

### BAT- and J1 further to the rear, ISC009N06NM6 (1 Jan 2027, 15:00)

Asked by the owner: both lower on the picture, more distance, without loss. BAT- moved 2.25 mm (centre v -3.45), J1 1.0 mm (centre v 7.35); plug and pad 1.8 mm apart instead of 0.55. The MOSFET ISC009N06NM6 was checked as well; the owner keeps BSC016N06NS for the first prototype (price 0.84 against 5.4 USD, stock 9 967 against 26 at JLCPCB).

| Board | Continuous wash / closed | 4x45 A | 4x60 A | Copper at 4x12 A | Field at 13.5 mm, leads included |
|---|---|---|---|---|---|
| before, BSC016N06NS / ISC009N06NM6 | 10.5 / 6.5, 10.0 / 5.8 A | 7.2, 8.6 s | 3.5, 4.0 s | 1.86 W | 8 uT |
| **moved, BSC016N06NS (fitted)** | **10.5 / 6.5 A** | **7.0 s** | **3.4 s** | **1.90 W** | **9 uT** |
| moved, ISC009N06NM6 (later option, same lands) | 10.0 / 5.8 A | 8.4 s | 3.9 s | 1.90 W | 9 uT |

- The position of BAT- itself changes nothing between v 0 and -3.45 (8.3 to 8.5 s with ISC009N06NM6, 7.0 to 7.1 s with BSC016N06NS). The 2 to 3 % come from three ground vias less and are far below the error of the model.
- Limit to the rear: the sense vias of the amplifier. Moving BAT+ as well costs 1.3 s (longer way to R1): it stays.
- The field of the board alone rises from 9 to 12 uT, the leads take most of it back. Tie them together right outside the pads.
- Lands and paste in the data sheet rev 2.1 (figure 2) are those already on the board. Spikes of the new part are not simulated; measure.

Tools: `/home/claude/esc_study_tools/entry` (`layouts.py`, `boardfile.py`, `run3.py`).
