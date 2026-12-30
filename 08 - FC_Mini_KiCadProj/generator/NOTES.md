# FC Mini rev A - state of the layout work

- 46 x 46 mm, 4 layers: fully routed. `full.sh`: 0 open connections, 0 clearance errors; DRC keeps 2 courtyard notes (J1/J2 against the 4.0 mm grommet circle of H2/H1; the 3.4 mm keep-out is met).
- What made it possible: every supply/ground pad is a router object that finds its own via place; slow nets in short pieces of In2; local placement moves with warm-started routing (`local.py`).
- Tried and dropped: USB-C on the left (no gain), converter with its input towards the centre (long battery path), 0.1 mm grid as a quick estimate (no correlation).
- Continue: copy placement.json/islands.json/routes.txt to <dir>/best.json, best.isl, best.routes and run `local.py <dir> resume <seconds> <seed>`; copy the result back, then `full.sh`.
- Refinement: links of U1 (BOOT, FB, ILIM, SS, FSW), M1-M8 with series and pull-down resistors and the USB pair are drawn by hand in `prelayout.py` and depend on the places of these parts: keep them in FREEZE. FREEZE used: U1 Q3 F1 D1 FB1 Q1 U2 D6 C70 C71 R61 U12 U14 C59 C14 C10-C13 R3-R8 C6 R26-R35 R62-R69 C18.
- `local.py` with score 0 also re-routes overlong nets (LW = price per mm).
- Not reached: TLM_A 64 mm, CUR_A 45 mm, VBAT_SNS 42 mm (slow nets round the motor lines; R31/R14/D7 on the left, on the right and D7 below the MCU were tried, no gain). CUR_A passes the BUCK_LX copper on the other outer layer, two planes between; on the same layer it is 1.75 mm away. 65 signal vias have no ground via within 1.2 mm (no room).
- `split.py -m`: the 3.3 V / 5 V areas of In2 keep away from the short bottom pieces of the motor lines (hard) and from SD, SPI and SENS tracks on the bottom (cost SPLIT_P 12, width SPLIT_D 1.2 mm, tuned).
- U13 pad 86 is VSS in the ST pin table: its ground stub stays. ST's layout figure itself could not be opened here.
- STEP and DXF: `00 - Docs/07 - FC_Mini_Docs`. Gerber audit on trial files: no findings.
- Buzzer pads on one line: TP11 (21.15, -15.2), TP12 (21.15, -19.0). Only BUZZ_N and two ground vias were changed in the saved board. `full.sh` gives the same routes, but a few ground stitching vias can come out 0.2-0.4 mm away from run to run: do not rebuild once artwork lies on the board.
- Artwork: `silk.py` (module in `99 - Tools/artwork`); run it after every change of the layout, it replaces the legend and reports what found no room.
- Room for a gold rim 0.31-0.51 mm from the edge, by hand in the saved board: C48 at (-18.99, -21.98), its ground via at (-17.85, -21.95), corner via at (21.13, -21.7). All four corners are free on both sides, mask web to C48 0.151 mm (at u = -19.27 it was only 0.109). U8/C48 courtyards overlap 0.13 mm. `rim_check.py` lists what still interrupts the straight edges: vias of LED_FAULT_A (11.0, -22.4) and LED_PWR_A (14.95, -22.4), connector tabs, antenna strip, compass slot, Q3 tab (bottom), C47 and C78.
- 12 ground stitching vias moved by up to 0.40 mm for the artwork (11 round the corners, one at the bottom logo) and two removed, (19.6, -6.6) and (-13.0, -8.0), with `99 - Tools/artwork/make_room.py` in the saved board; `copper_check`, `verify` and `emi_check` give the same figures as before.
- Open: final production files, spec document, review by a person.
