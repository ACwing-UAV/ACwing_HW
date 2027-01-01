# ACwing ESC rev A against the Flywoo GOKU G55M

> **Correction, 1 Jan 2027, 01:45.** Product photos read afterwards show 24 MOSFETs in 5x6 mm marked GAC6A44 (type not identified), one shunt of **0.5 mOhm** directly behind the battery pads, battery pads on both faces and the FC connector on the opposite edge. The brackets below assumed 0.1 to 0.2 mOhm and are too good on the peaks. Newer comparison: `ACwing_ESC_revA_entry_study.md`, section 4.

Exercise of 1 Jan 2027, companion to `ACwing_ESC_current_study.md` (same model, same tools). Status: **calculation only on both sides.** No ACwing board has been built, and no GOKU has been opened or measured: its MOSFETs, copper and shunt are assumed, in three brackets.

## 1. What is known about the GOKU G55M

| Item | Value | Source |
| --- | --- | --- |
| Rating | 55 A x 4 continuous, 60 A x 4 for 10 s | maker, manual |
| Supply | 3S to 6S | maker |
| Size, mass | 44 x 40 mm, 15 g, 30.5 mm M3 pattern | maker |
| Board | 6 layers; "imported MOSFETs", ceramic capacitors | maker |
| Control | AT32F421, AM32 (or BLHeli_32), PWM 24 to 128 kHz | maker |
| FC connector | 8 pins: G, V, 1, 2, 3, 4, C (current), T (telemetry) | manual |
| Fitted by the user | battery lead (XT30 or XT60), external capacitor, mandatory | manual |
| Cooling | no airflow figure, no temperature limit, no protection described | manual |

**Not published anywhere found:** MOSFET type, voltage class, package and count; copper weight; shunt value; gate drive; board thickness; conditions of the two current figures (air, start temperature, limit). No teardown was found.

Sources: flywoo.net product page; manual at rotorama.com (`flywoo-goku-g55m-manual-en.pdf`); racedayquads.com and getfpv.com listings.

## 2. Method

No layout files exist, so the GOKU copper cannot be solved. The three GOKU boards below are the **former ACwing layout** (J1 between the battery pads, commit `134089b`) with other parts and copper, on 87 % of the area (44 x 40 against 46 x 44 mm) and with fast gates (about 1.5 A, no series resistance). They answer "what would our own board do with parts of that class", which brackets the GOKU; they are not the GOKU.

| Case | MOSFET (assumed) | Copper (assumed) | Shunt |
| --- | --- | --- | --- |
| GOKU low | 40 V, 0.89 mOhm (BSC010N04LS6 class) | as ACwing rev A | 0.2 mOhm |
| GOKU mid | 40 V, 0.89 mOhm | 2 oz on all six layers | 0.15 mOhm |
| GOKU high | 40 V, 0.57 mOhm (BSC007N04LS6 class) | 3 oz on all six layers | 0.1 mOhm |

Two sets of rules, because the maker states none:

| Rules | Air | Start | Continuous limit | Peak limit |
| --- | --- | --- | --- | --- |
| ACwing | 40 C | 40 C | board 85 C | 110 C |
| Loose | 25 C | 25 C | junction 125 C | 150 C |

**Mass as evidence.** ACwing rev A is 14.9 g on 20.2 cm2 (calculated); the GOKU is 15 g on 17.6 cm2. The difference, 0.12 g/cm2 or about 2 g, is what one more ounce of copper on six layers weighs (2.3 g at 70 % fill). Three ounces on six layers would add about 4.6 g. With the caveat that the part mix differs, **"mid" is the case the mass supports.**

## 3. Results

Current per motor, four motors together. Continuous: prop wash (h 45) / closed frame (h 25). Peaks: seconds to the limit.

| Board | Continuous, ACwing rules | 4x45 A | 4x55 A | 4x60 A | Continuous, loose rules | 4x60 A, loose | Loss at 4x60 A |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACwing rev A | 9.0 / 5.8 A | 1.5 s | 0.8 s | 0.6 s | 15.6 / 10.7 A | 1.6 s | 160 W |
| ACwing rev B step 1 | 9.5 / 6.0 A | 3.5 s | 2.1 s | 1.6 s | 16.1 / 11.0 A | 3.6 s | 147 W |
| GOKU low | 10.6 / 7.2 A | 2.6 s | 1.5 s | 1.2 s | 17.6 / 12.4 A | 2.7 s | 133 W |
| GOKU mid | 11.5 / 7.7 A | 3.9 s | 2.2 s | 1.7 s | 18.8 / 13.2 A | 4.0 s | 115 W |
| GOKU high | 12.9 / 8.2 A | 7.9 s | 4.4 s | 3.4 s | 21.3 / 14.7 A | 8.0 s | 83 W |

Loss split at 4x45 A (MOSFET / copper / shunts, W): rev A 30 / 52 / 5; low 19 / 47 / 7; mid 19 / 38 / 5; high 12 / 30 / 3. Copper is the largest term in every case.

MOSFET-only time at 4x60 A under loose rules (board hot spots ignored): rev A 6.6 s, low 7.0 s, mid 8.4 s, high 12.9 s.

## 4. The maker's figures against the energy budget

- **55 A x 4 continuous is not a thermal rating.** The best case under loose rules gives 21 A in prop wash and 29 A with a strong forced flow (h 75). At 4x55 A the best case still loses about 70 W; to shed that from 35 cm2 of surface at 100 K above the air needs about 200 W/m2K, three to four times what prop wash gives. The figure is the current class of the output stage, not what the board carries for minutes.
- **60 A x 4 for 10 s is reachable only at the edge.** Independent of the model: 15 g of board holds 8 to 10 J/K. Ten seconds at 83 W (best case) heat it 80 to 100 K with nothing leaving; at 115 W (mid) 110 to 140 K. So from a cold start the best case ends near the silicon limit and the mid case beyond it. The model agrees: 8.0 s for "high", 4.0 s for "mid"; 10 s is matched only by the MOSFET-only figure, which ignores the copper hot spots.
- It cannot be checked in flight either: 240 A empties a 1500 mAh pack in about 22 s and no such pack holds its voltage at 160C.

## 5. Direct comparison

On equal rules, not label against specification:

- **Continuous:** rev A is 15 to 30 % below the GOKU brackets (9.0 A against 10.6 to 12.9 A in prop wash). Cause: 60 V MOSFETs at 1.4 mOhm with 10 ohm gates against (assumed) 40 V parts with fast gates, on a board that is otherwise 15 % larger.
- **Peaks:** rev A lasts 1.5 s at 4x45 A against 2.6 to 7.9 s. Most of the gap to "low" and "mid" is the battery entry moved in PR #41; step 1 of the study (former entry, two shunts in parallel) gives 3.5 s, level with "mid". Only heavy copper explains the rest.
- **What the exercise confirms:** copper weight and the battery entry set the peaks; MOSFET voltage class and gate speed set the continuous current. Rev A with a 40 V 0.89 mOhm MOSFET alone gives 10.1 / 6.7 A (+12 / +16 %) and unchanged peaks (study, variant "BSC010N04LS6").
- **What it does not show:** that the GOKU is better built. Its layout, parts and limits are unknown; the brackets are ours.

## 6. Limits of this comparison

- Both sides are calculated; the model has never been checked against a board. Absolute figures: continuous +-10 %, peaks +-20 %; the ranking between cases is more reliable than the values.
- The GOKU cases inherit the ACwing layout. A layout with the battery pads nearer the bridges, or with soldered copper bars, would do better than "high"; a worse entry would do worse than "low".
- 40 V MOSFETs on 6S (25.2 V) leave 1.6 times margin and depend on the external capacitor; ACwing chose 60 V parts for 2S to 6S. Changing class is a decision, not a correction.

## 7. What would settle it

One GOKU G55M on the bench (about 55 to 65 USD): mass, thickness, MOSFET marking and count, four-wire resistance battery pad to motor pad at 10 A, and one thermal run at a known current and airflow. That gives a measured reference of the class and calibrates the ACwing model before rev B is drawn.

## 8. Tools

`/home/claude/esc_study_tools/goku.py` (cases and rules), results in `goku.json`; `st.py` gained the parameters `ascale`, `ta`, `t0`, `junction` and the outputs `pk60`, `fet60`, `W60`, `cont75`. Run with cwd and `PYTHONPATH` set to the generator folder.
