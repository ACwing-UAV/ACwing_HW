# FC Mini rev A - state of the layout work

- 46 x 46 mm, 4 layers: fully routed. `full.sh`: 0 open connections, 0 clearance errors; DRC keeps 2 courtyard notes (J1/J2 against the 4.0 mm grommet circle of H2/H1; the 3.4 mm keep-out is met).
- What made it possible: every supply/ground pad is a router object that finds its own via place; slow nets in short pieces of In2; local placement moves with warm-started routing (`local.py`).
- Tried and dropped: USB-C on the left (no gain), converter with its input towards the centre (long battery path), 0.1 mm grid as a quick estimate (no correlation).
- Continue: copy placement.json/islands.json/routes.txt to <dir>/best.json, best.isl, best.routes and run `local.py <dir> resume <seconds> <seed>`; copy the result back, then `full.sh`.
- Refinement: links of U1 (BOOT, FB, ILIM, SS, FSW), M1-M4 with series and pull-down resistors and the USB pair are drawn by hand in `prelayout.py` and depend on the places of these parts: keep them in FREEZE. FREEZE used: U1 Q3 F1 D1 FB1 Q1 U2 D6 C70 C71 R61 U12 U14 C59 C14 C10-C13 R3-R8 C6 R26-R31 R62-R65.
- `local.py` with score 0 also re-routes overlong nets (LW = price per mm).
- Not reached: TLM_A 55 mm, CUR_A 45 mm, VBAT_SNS 41 mm (slow nets that go round the motor lines; two other places for R14, R31, D7 were tried, no gain); 65 signal vias have no ground via within 1.2 mm (no room).
- U13 pad 86 is VSS in the ST pin table: its ground stub stays. ST's layout figure itself could not be opened here.
- STEP and DXF: `00 - Docs/07 - FC_Mini_Docs`. Gerber audit on trial files: no findings.
- Open: silkscreen and artwork, final production files, spec document, review by a person.
