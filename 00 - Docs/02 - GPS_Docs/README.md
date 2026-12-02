# ACwing GPS rev B – ST Teseo GNSS + compass expansion board for the ACwing FC

**Project:** ACwing · **Author:** Andrea Cirillo · **Overview:** [repository README](../../Readme.md)

![ACwing_GPS_B](ACwing_GPS_B_pcb.png)

> **Rev B (2026-12-02): new design, not built yet.** The u-blox SAM-M10Q of rev A is replaced by an **ST Teseo** module
> with a **passive 18 mm patch** (ST parts for supply and branding). The board grows to **40 × 40 mm**, as the FC and the
> ESC, to give the patch a ground plane and to clear the 20 × 20 holes. Rev A (below) stays in the repository unchanged.
> The new letter marks a different design (different GNSS module, outline and BoM), not a built-and-tested iteration.

## Rev B at a glance
| | Rev A | **Rev B** |
|---|---|---|
| GNSS | u-blox SAM-M10Q (antenna module, 15.5 mm) | **ST Teseo-LIV4F** (L1/L5, LNA + SAW inside), **Teseo-LIV3FL** fits too (see below) |
| Antenna | patch inside the module | **passive ceramic patch 18 × 18 × 4 mm**, L1 1575.42 MHz, pin feed (LCSC C784395) |
| Board | 30 × 30 mm | **40 × 40 mm**, same 20 × 20 M2 holes, 2 layers, 1.0 mm |
| Host link | Qwiic J1 + J2 pass-through, DDC 0x42 (UBX/NMEA) | **Qwiic J1 only**, I2C **0x3A**, NMEA + `$PSTM` commands |
| Backup supply | supercap 11 mF (consigned) | none: VBAT on 3.3 V (both Teseo modules need VBAT ≥ 3.0 V with 3.3 V I/O) |
| Stack top | 20.3 mm above the ESC bottom | **18.0 mm** (patch top 4.0 mm above the GPS top) |
| Patch position | — | **centred on the board**, rotated 45° |
| Components | 27.6 USD @10, 23.4 USD @100 | **about 16 USD @10, 13.6 USD @100** (estimate, U1 ≈ 72 %) |
| Mass (estimate) | ≈ 6 g | **≈ 9 g** (board +1.3 g, patch ≈ 5 g: to weigh) |

### Why the LIV4F is fitted and the LIV3FL is the alternative
ST lists the Teseo-LIV3FL as **NRND** (not for new designs, available until 12/2028). The Teseo-LIV4F is active, has the
same LCC-18 9.7 × 10.1 mm package and almost the same pinout. One footprint takes both:

| Pin | Teseo-LIV4F (fitted) | Teseo-LIV3FL (alternative) | On the board |
|---|---|---|---|
| 7 | reserved | VCC_IO | R5 0R to 3.3 V: **DNP**, fit it only with the LIV3FL |
| 11 | RF_IN, carries VCC (active-antenna feed) | RF_IN, DC-blocked inside | C22 33 pF DC block in front of the pin |
| 13 | reserved | ANTOFF | open |
| 18 | PRG (firmware update / deep-standby wake) | reserved | open, test pad TP1 |
| LNA / SAW | inside | none | the LIV3FL loses sensitivity and 2.4 GHz rejection with a passive patch (UM2980 allows a direct passive antenna) |

## Placement
- **Top:** patch AE1 **centred on the board** (0, 0), rotated 45° (axis-aligned, its corners would hit the M2 hardware),
  on its own double-sided adhesive over the top GND copper (the patch ground plane). The top layer within 5 mm of the
  patch outline is GND only (rule area `PATCH_TOP_KEEPOUT`). Qwiic J1 at the right edge near the front-right corner
  (+16.9, +14.0), mouth +u; C1, PPS LED D2 + R2 below it; logo, FRONT arrow, name. Nearest top part to the patch: 7.8 mm.
- **Bottom:** Teseo U1 at (+7.5, −2.2). The feed pin (2 mm off the patch centre) comes out under the board, so the
  module sits right of it, with the RF chain in between; its right courtyard edge stays at u = 13.4, clear of FC J3 / J4
  (2.9 mm tall) below. Compass U3 in the front-left corner (−15.0, +15.0), 0° as rev A, 22 mm from the module.
- **RF chain (bottom, 1.0 mm / 0.2 mm coplanar line on 0.91 mm FR-4 = 50 Ω):** feed pin (plated slot) → south: R20 0R
  series, C20 shunt (DNP, module side) → east: C22 33 pF → U1 pin 11. 6.3 mm of line, GND_RF pins 10 / 12 and stitching
  vias along it.
- **Feed slot:** the patch feed pin goes into a plated slot 1.2 × 3.0 mm centred 2.0 mm from the patch centre: it takes
  feed offsets from 1.1 to 2.9 mm, so the footprint does not depend on the exact patch drawing.
- **Bus routing:** all signals on the bottom. SDA / SCL leave the module west, run along the front edge to the compass and
  to J1; 3V3 comes down the right side from J1; two short top-layer hops next to the compass (front-left corner, 9 mm or
  more from the patch).

## RF on a 40 × 40 mm ground plane (design notes, 2026-12-02)
What the vendors' integration notes say, and what this board does about it:

| Finding | Source | On rev B |
|---|---|---|
| Put the patch in the centre of the ground plane: near an edge the polarization turns elliptical, gain and centre frequency move | Abracon patch app note; Taoglas APN-12-8-002; Würth ANR017 | patch centred |
| Ground plane at least 10 mm larger than the patch (5 mm per side); 18 × 18 mm is the smallest patch that works without complex re-optimization; 50 × 50 to 70 × 70 mm is the comfortable size | Würth ANR017; u-blox UBX-15030289 | 40 mm = patch + 22 mm. Expect about 1 dB less than on 50 × 50 mm (u-blox: 15 mm patch, 50 → 30 mm ground costs about 1.1 dB; polarization collapses only around 20 × 20 mm) |
| **A smaller ground plane detunes the patch downward**; 18 mm patches have only about 10 MHz of bandwidth, so a few MHz of shift costs gain and axial ratio | Würth ANR017; Maxtena patch app note; Taoglas APN-13-8-002 | **main risk**: catalogue patches are tuned on 50 × 50 mm (Yageo, Taoglas) or 70 × 70 mm (Linx). Order the patch tuned for this board (below) |
| Tuning is done on the patch (electrode trimming, feed position), not with the matching network; vendors sell the same patch in frequency steps or as tuning kits | Abracon; Taoglas; Maxtena; 2J (18 × 18 × 4 mm in 5 MHz steps) | R20 / C20 only correct the impedance. Tuning plan below |
| Keep components ≥ 5 mm from the patch and no signal lines under or near it | Würth ANR017; u-blox UBX-15030289 | top layer GND only within 5 mm (rule area); all signals on the bottom |
| CPU clock harmonics reach 1.5 GHz; Wi-Fi / BLE are out-of-band jammers: SAW filter, solid ground planes, many ground vias, ≤ 50 mV ripple | u-blox UBX-15030289 | LIV4F has LNA + SAW inside; two GND pours, 248 vias; the 40 × 40 ground also screens the whole FC below the patch |
| A bigger patch has more bandwidth (25 mm ≈ 20 MHz) and gain | Taoglas | a 25 mm patch does not fit: rotated or not, its corners reach the 20 × 20 hardware. 18 mm is the largest that fits (22 mm would leave < 1 mm to the spacers) |
| Acceptance: open sky, strongest satellites ≥ 44 dBHz, a good design about 50 dBHz; below 40 dBHz something is wrong | u-blox UBX-15030289 | test against rev A |

**Tuning plan.**
1. Buy the 18 × 18 × 4 mm patch in three centre frequencies, e.g. nominal, +5 and +10 MHz (or a vendor tuning kit), or
   ask BAT WIRELESS / Taoglas for a part tuned on a 40 × 40 mm ground plane with this stack.
2. First board: measure S11 at the feed (semi-rigid pigtail on R20's pads, R20 removed) with the GPS board in the stack
   (FC, cover); pick the variant whose return-loss minimum falls on 1575.42 MHz; then fit R20 / C20 only if the impedance
   needs it.
3. Outdoor C/N0 against rev A (u-center for rev A, Teseo Suite for rev B), same place and time.

Sources: Abracon "Passive Patch Antenna Application Note"; Taoglas APN-12-8-002 and APN-13-8-002; Würth Elektronik ANR017
"GNSS Antenna Selection"; Maxtena "GPS Passive Patch Antennas Application Note"; u-blox UBX-15030289 "GNSS antennas" and
UBX-16026689 "Design guide for small, high performance GNSS patch antenna applications"; Yageo ANT1818B00BT1516S and Linx
ANT-GNSSCP-TH18L1 datasheets; 2J 2JDK0101GA patch set.

## Circuit
- **J1 (Qwiic).** 1 GND, 2 3.3 V, 3 SDA, 4 SCL; pull-ups on the FC. No J2: the flow board has its own FC port (J4).
- **3.3 V.** From the FC expansion LDO (VEXP, 300 mA). Load: LIV4F 49 mA tracking (L1 + L5), LIV3FL about 36 mA.
  C1 10 µF next to the J1 supply via, C2 4.7 µF + C3 / C4 100 nF at the module.
- **U1 Teseo.** VCC (8) and VBAT (6) on 3.3 V; I2C on pins 16 / 17 (slave 0x3A); UART on TP4 TX / TP5 RX (R6 100 k keeps
  RX idle high); RESET_N on TP2; PRG on TP1; WAKEUP open; PPS → R2 1 k → D2 (about 1.3 mA, no driver needed:
  the Teseo PPS pin is not a boot strap).
- **Compass U3, IIS2MDCTR.** As rev A: I2C 0x1E, CS on 3.3 V, C6 220 nF, C7 100 nF. Same orientation (bottom, 0°), so the
  rotation matrix of rev A applies unchanged.
- **Bus map.** GNSS 0x3A, compass 0x1E, ToF 0x29, flow bridge 0x3B: no clash.

### Firmware notes (rev A → rev B)
- Replace the UBX / DDC driver: the Teseo sends NMEA over I2C at 0x3A. Read without a register address; 0xFF bytes mean
  "no data". Commands are plain writes of `$PSTM…*CS\r\n` sentences.
- 10 Hz fix rate: `$PSTMSETPAR,1303,0.1`, then `$PSTMSAVEPAR` and `$PSTMSRR` (from ST community examples: check against
  the Teseo software manual). Trim the NMEA message list to what the estimator uses.
- Constellations: the patch is centred on 1575.42 MHz (about 10 MHz wide): keep GPS + Galileo + QZSS; GLONASS (1602 MHz)
  and BeiDou B1I (1561 MHz) land on the skirts of the patch.
- The LIV4F antenna-status field reads OPEN (DC block, passive patch): ignore it.

## Mechanics
- 40 × 40 × 1.0 mm, R2 corners, centred on the FC, 4 × M2 plated holes on the 20 × 20 pattern, keep-out r 2.6 mm.
- Stack (6 mm FC → GPS, as rev A): GPS 13.0 … 14.0 mm from the ESC bottom, patch top **18.0 mm** (SAM-M10Q top was 20.3).
- Bottom parts vs FC rev A top parts: smallest vertical gap **2.2 mm** (C2 above FC J3 / J4); no clash with any plug
  (stack check: `generator_B/stack_check_b.py`).
- **For the mechanics:** the GPS board now covers the whole FC outline (40 × 40). J1 is near the front-right corner
  (v = +14.0, FC J3 at v = +3.6): the cable from FC J3 rises outside the right edge and runs 10 mm toward the front.
  Check the frame / cover of the GPS configuration again.

## PCB
- Netclasses: Default 0.2 / 0.15 mm, Power 0.3 mm, Fine (I2C, MAG_C1) 0.15 / 0.15 mm, **RF 1.0 mm** (clearance 0.15 mm,
  0.2 mm to the pours = CPWG gap). Vias 0.5 / 0.3 mm. Patch feed: 0.5 mm antipad in the top pour.
- Routed by script, every segment at 0 / 45 / 90°: 71 segments, 261 mm. GND pours on both layers, 248 vias
  (stitching grid + RF / pad vias), no via in an SMD pad. Top layer within 5 mm of the patch: GND only.

## Checks
- Netlist: 0 errors (`check_net.py`, 23 nets). ERC: 0 errors (library warnings only).
- KiCad 10.0.6 DRC with schematic parity, all severities: **0 violations, 0 unconnected pads, 0 footprint errors**.

## Fabrication (JLCPCB)
- 2 layers, 1.0 mm FR-4. Parts on both sides (top: AE1, J1, R2, D2).
- U1: LCSC C6284698, stock irregular: consign it if needed (DigiKey 497-TESEO-LIV4FTRCT-ND). MSL 3.
- AE1 is through-hole: solder the feed pin from the bottom after reflow; stick the patch with its adhesive first.
- CPL: check every rotation in the JLC preview (bottom side parts, U1 pin 1).

## To check before ordering
1. **Teseo land pattern.** Pads from the u-blox MAX land pattern (same LCC-18 outline, 1.1 mm pitch, same pin
   numbering). Compare with the ST package drawing of the LIV4F / LIV3FL.
2. **Patch tuning** (see "RF on a 40 × 40 mm ground plane"): on 40 × 40 mm the resonance moves **down** and the
   10 MHz band can miss 1575.42 MHz. Order frequency-stepped patches or a part tuned for this board, measure S11 on the
   first board, then compare C/N0 outdoors with rev A.
3. Patch feed-pin offset inside the slot range (1.1 … 2.9 mm), pin length ≥ 1.4 mm.
4. 2.4 GHz coexistence with the FC radio (Wi-Fi on FC rev B): the LIV4F has a SAW inside, the LIV3FL does not.
5. LIV4F pin 18 (PRG): the datasheet does not say "leave floating if unused" for it, unlike the other pins. Check
   with the ST hardware manual that an open PRG boots the normal firmware; if not, add a pull-down on TP1.
6. JLC CPL preview; compass rotation on the bench (as rev A).

## Contents (rev B)
| File | What |
|---|---|
| `ACwing_GPS_B_pcb.png`, `ACwing_GPS_B_3D.png` | top / bottom renders; 3D views (top, isometric, bottom) |
| [`ACwing_GPS_B_schematic.pdf`](ACwing_GPS_B_schematic.pdf) | schematic |
| `ACwing_GPS_B_BoM.xlsx` | assembly BoM (sheet `BoM`) and costing (sheet `Costing`) |
| `ACwing_GPS_B_BoM_JLCPCB.xlsx`, `ACwing_GPS_B_CPL.xlsx` | JLCPCB BoM (LCSC part numbers) and pick-and-place (15 parts) |
| `ACwing_GPS_B_gerber.zip` | Gerber (2 copper layers) + Excellon drill files, origin at the lower-left corner |
| `ACwing_GPS_B_DRC.rpt` | KiCad DRC report |
| `ACwing_GPS_B.step` | STEP of the assembled board |

KiCad sources in [`03 - GPS_KiCadProj/`](../../03%20-%20GPS_KiCadProj/): `ACwing_GPS_B.kicad_pro / .kicad_sch / .kicad_pcb / .kicad_dru`,
new footprints `ST_Teseo_LCC-18_9.7x10.1mm_P1.1mm` and `Patch_18x18x4_Pin_Slot` in `ACwing_GPS.pretty/`, their models in
`3d/`, generator in `generator_B/` (`build_all_gps_b.sh` rebuilds everything: schematic, board, routing, rules, DRC,
fabrication files, BoM, CPL, renders, stack check).

---

# ACwing GPS rev A – GNSS + compass expansion board for ACwing FC rev A (u-blox SAM-M10Q, previous design)

**Project:** ACwing · **Author:** Andrea Cirillo · **Overview:** [repository README](../../Readme.md)

![ACwing_GPS_A](ACwing_GPS_A_pcb.png)

> **Revisions.** Rev A is the first released revision. Earlier letters, marked *draft* in this document (drafts A–C), are internal design iterations that were never manufactured.

> **Silkscreen with connector pin names (2026-11-12, still rev A).** The connector labels now carry the pin names (commit 568e74d). Layout and copper unchanged. `ACwing_GPS_A_pcb.png` and `ACwing_GPS_A_3D.png` regenerated with the KiCad 10.0.6 raytracer (`99 - Tools/outputs/k10_renders.sh`, `compose_board_renders.py`).

> **45° routing (2026-11-08, still rev A).** Every track is now at 0 / 45 / 90° (house rule for all ACwing boards):
> 11 off-angle runs replaced by octilinear doglegs, same end points, pads and vias; 0 segments off 45° left; 8 duplicated segments removed.
> Checked and saved with KiCad 10.0.6: DRC 0 / 0, ERC 0 errors; Gerber, drill, STEP, schematic PDF, DRC report and renders regenerated.

> **Back to 1.0 mm (2026-11-07 evening, still rev A).** To save weight, all ACwing boards are **1.0 mm** again (the
> 1.6 mm step of the same morning is reverted): 2 layers, 0.91 mm core, KiCad 10 files, vias unchanged. Layout unchanged.
> The GPS board sits 1.2 mm lower than with the 1.6 mm boards; 6 mm standoffs unchanged. Board mass −1.0 g. DRC 0 / 0.

> **Layout update (2026-10-24, still rev A).** Qwiic J1 moved from v = 0 to v = +3.6, right above FC J3; re-routed,
> DRC 0. Nothing else changed.

> **Layout and routing update (2026-11-02, still rev A).**
> - **Both Qwiic connectors on the right edge:** J1 IN at (u, v) = (+11.9, +3.85), right above FC J3 (v = +3.6);
>   J2 OUT at (+11.9, −4.05), both mouth +u. Labels "QWIIC IN" / "QWIIC OUT" at the two ends of the connector column.
>   The pass-through cable to the flow board now leaves from the right edge too.
> - No via in an SMD pad; re-routed, DRC 0.
> - Compass U3 (IIS2MDC LGA-12) pads 0.35 × 0.30 mm (were 0.375 × 0.35): every pad gap ≥ 0.19 mm, the JLCPCB
>   minimum for a solder mask dam. Board mask expansion 0.05 mm, minimum web 0.09 mm.
> - Mounting-hole courtyard r 2.0 mm (was 2.45: it blocked the connector column).
> - Silkscreen: connector labels, FRONT arrow, TP1–TP5, logo and board name only.

KiCad 10 project (2026-11-07). A 30 × 30 mm board that stacks on top of the flight controller on the
same **20 × 20 mm** holes, on **6 mm** nylon standoffs. Circuit identical to drafts B/C (Qwiic expansion bus, GNSS on
DDC, compass).

## Changes from draft C
| Draft C | Rev A | Why |
|---|---|---|
| Qwiic J1 / J2 on the bottom side | **J1 / J2 on the top side**: J1 right edge (11.88, **+3.6**, right above FC J3), mouth +u; J2 rear edge (0, −11.88), mouth −v | stack check with mated plugs: on the bottom, the J1 plug sat right above FC rev A J3/J4 and hit them (−0.6 mm at 6 mm standoffs) |
| SAM-M10Q rotated 45° | **SAM-M10Q axis-aligned (0°)**, centred | the 45° module leaves only 4 mm at the edge midpoints; at 0° there are 7.25 mm strips for the connectors |
| 8 mm standoffs needed with FC rev A | **6 mm standoffs** (as designed): bottom side ≤ 1.1 mm (compass, backup, test pads) | stack check: 0 clashes, closest items 0.39 mm (mounting hardware, unchanged) |

Schematic: notes and title block only. Same LCSC parts, same firmware, same compass rotation matrix.

### Notes on the change
- The connectors (2.9 mm) sit 0.6 mm from the module side walls (6.3 mm). They are lower than the antenna top and
  outside the module footprint; GNSS performance should be checked outdoors (C/N0) against draft C.
- Cable: FC J3 (FC top, right edge) → GPS J1 (GPS top, right edge, aligned with FC J3), a short straight loop outside the right edge.
  GPS J2 is a pass-through only: the flow board now has its own FC port (J4).

## Changes from draft A (kept in draft B and C)
| Draft A | Draft B | Why |
|---|---|---|
| JST SH 6-pin link (UART + I2C + VIN) to FC J3 draft D | **two Qwiic ports** (JST SH 4-pin, pass-through): J1 in (right edge), J2 out (rear edge) | draft E has one shared expansion bus for GPS and flow boards; J2 continues the chain down to the flow board |
| GNSS on the FC UART (USART1) | GNSS on **DDC (I2C, 0x42)** on the bus | USART1 is the ELRS port on draft E; u-blox M10 DDC carries the same UBX/NMEA stream |
| UART to the FC | UART on test pads TP4 TXD / TP5 RXD | u-center and firmware updates with a 3.3 V USB-UART |
| AP2112K LDO from FC VSYS | **no LDO**: 3.3 V from the FC expansion LDO (VEXP, 300 mA) | the bus already carries a clean, dedicated 3.3 V rail |
| — | GND fan-out via for every small GND pad | keeps every ground pad tied to the plane when tracks cut the pour |

Unchanged from draft B: IIS2MDC compass at the board centre (bottom), supercap backup (R1, D1, C5),
PPS LED (D2/Q1/R2), safeboot/reset pads, M2 holes and the stack.

## Contents
| File | What |
|---|---|
| `ACwing_GPS_A_pcb.png` | top and bottom renders of the assembled board |
| [`ACwing_GPS_A_schematic.pdf`](ACwing_GPS_A_schematic.pdf) | schematic |
| `ACwing_GPS_A_BoM.xlsx` | assembly BoM (sheet `BoM`) and costing (sheet `Costing`) |
| `ACwing_GPS_A_BoM_JLCPCB.xlsx`, `ACwing_GPS_A_CPL.xlsx` | JLCPCB BoM (LCSC part numbers) and pick-and-place with rotation corrections (15 parts) |
| `ACwing_GPS_A_gerber.zip` | Gerber (2 copper layers) + Excellon drill files, origin at the lower-left corner: upload as is to JLCPCB |
| `ACwing_GPS_A_DRC.rpt` | KiCad DRC report (0 violations, 0 unconnected pads) |
| `ACwing_GPS_A.step`, `ACwing_GPS_A_3D.png` | STEP of the assembled board; 3D renders (top, isometric, bottom) |

KiCad sources in [`03 - GPS_KiCadProj/`](../../03%20-%20GPS_KiCadProj/):

| File | What |
|---|---|
| `ACwing_GPS_A.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 10 project, schematic, routed PCB |
| `ACwing_GPS.pretty/`, `3d/` | project library (symbols, footprints incl. the ACwing logos) and STEP models |
| `generator/` | scripts that generated and checked the design (see Regeneration) |

## Circuit
- **J1 / J2 (Qwiic).** JST SM04B-SRSS-TB on the top side (rev A), both on the right edge (mouth +X, since
  2026-11-02): J1 IN toward the front, J2 OUT toward the rear. Wired in parallel: 1 GND, 2 3.3 V, 3 SDA, 4 SCL. Standard 1:1 Qwiic cables.
- **3.3 V.** From the bus (FC U11, VEXP 3.31 V). C1 10 µF at the input covers the GNSS start-up inrush (up to 100 mA).
- **GNSS U1, SAM-M10Q-00B.** VCC/V_IO on 3.3 V (C3/C4 100 nF under the pins).
  - DDC (I2C) on the bus: SDA pin 9, SCL pin 12, address 0x42, up to 400 kHz. The FC polls the DDC stream (register
    0xFD/0xFE = bytes available, 0xFF = data).
  - UART TXD/RXD only on TP4/TP5. Default 9600 baud: u-center works directly on the pads.
  - Backup: 3.3 V → R1 1 k → D1 → V_BCKP with C5 CPH3225A (11 mF), about 10 min of hot-start backup.
  - Recovery: TP1 SAFEBOOT_N, TP2 RESET_N, TP3 GND.
- **PPS LED.** D2 (top) driven by Q1 from TIMEPULSE (gate only, no pull-down on the SAFEBOOT strap).
- **Compass U3, IIS2MDCTR.** Bottom side, board centre, on the bus at 0x1E. CS to 3.3 V, C6 220 nF, C7 100 nF.
  R3/R4 4.7 k are DNP (pull-ups are on the FC).
- **Bus map.** GPS 0x42, compass 0x1E, ToF 0x29, flow bridge 0x3B.

### Compass orientation (firmware)
Same as draft A (bottom side, 0°, FC compass top side at 45°):
```
m_fc = R · m_gps,   R = [  0.7071  -0.7071   0 ]
                        [ -0.7071  -0.7071   0 ]
                        [  0        0       -1 ]
```

## Mechanics
- 30 × 30 × 1.0 mm (1.6 mm on 2026-11-07 only), R2 corners, centred on the FC. 4 × M2 (Ø2.2 PTH, 3.6 mm copper ring on both sides tied to GND, since 2026-11-03) on the 20 × 20 pattern, keep-out r 2.6 mm.
- Stack: FC on its grommets → 6 mm gap → GPS board (Mech A1: printed S2 spacer on the M2 screw column, titanium or
  A4 stainless screws, see `04 - System_Docs`). Top of the module ≈ 13.3 mm above the FC top.
- Cables: FC rev A J3 (top, right edge, v = +3.6) → GPS J1 (top, right edge, v = +3.6): the two connectors are
  aligned, the cable goes straight up outside the right edge (layout update 2026-10-24; J1 was at v = 0).
  The flow board has its own FC port (rev A J4); GPS J2 is an optional pass-through.
- Stack check (ACwing ESC 1S A + FC A + GPS A, 6 mm standoffs, all plugs mated): no clash; wherever a GPS bottom part sits above an
  FC rev A top part the vertical gap is ≥ 3.0 mm.
- RF: as draft C, 30 mm ground plane; nothing conductive above the module. The top-side connectors stay lower than the
  module (2.9 vs 6.3 mm).

## PCB
- Rules (JLC 2-layer standard): Default 0.2/0.15 mm, Power (+3V3, GND) 0.4 mm, Fine (I2C, MAG_C1) 0.15 mm with
  0.15 mm clearance (draft B: the I2C runs are longer and pass vias). Vias 0.5/0.3 mm.
- GND pours on both layers, SAM-M10Q ground pads solid to the top pour. 127 GND vias (stitching grid + fan-out).
- Compass escape pre-routed and locked as draft A; the rest autorouted. 208 tracks, 123 vias (2026-11-02), no via in an SMD pad.

## Checks
- Netlist: 0 errors (`check_net.py`, 19 nets).
- KiCad DRC: 0 violations, 0 unconnected pads, 0 footprint errors.
- Silkscreen: QWIIC IN / QWIIC OUT, TP1–TP5, the FRONT arrow, logo and board name (no part references).
- Connectors: J1 at (u, v) = (+11.9, +3.85), J2 at (+11.9, −4.05), both top side, right edge, mouth +u.

## Fabrication (JLCPCB)
- 2 layers, **1.0 mm** FR-4 (0.91 mm core). Parts on both sides (top: U1, D2, J1, J2).
- Solder mask: expansion 0.05 mm, minimum web 0.09 mm, every pad gap ≥ 0.19 mm (JLCPCB dam rule for green / blue / red / purple mask).
- U1 SAM-M10Q and C5 CPH3225A are not stocked by LCSC: consigned parts or hand soldering (as draft A).
- CPL: SOT-23 +180° (Q1). Check U1 pin 1, J1/J2 (tabs toward the edges), C5 polarity and D1 in the JLC preview.
- Cost: about **27.6 USD per board at 10 boards, 23.4 USD at 100** (components only, the SAM-M10Q is ~80 %).

## To check before ordering
1. ERC: **done with KiCad 10.0.6 (2026-11-07): 0 errors** (library warnings only, from the KiCad setup).
2. SAM-M10Q land pattern. u-blox gives the SAM-M10Q as pin- and footprint-compatible with the SAM-M8Q. The
   footprint has 20 pads of 1.5 × 1.8 mm at 1.9 mm pitch on a 15.5 mm body, with the copper / paste keep-out pattern
   under the module, as the SAM-M8Q integration manual. DDC at 400 kHz with the flow board on the bus: bench test,
   issue #10.
3. CPH3225A on the 1210 (3225 metric) footprint: pads 1.15 × 2.7 mm, 2.95 mm apart. Check them against the Seiko
   land pattern in the JLC preview: the part has end terminals and needs no special pad.
4. JLC CPL preview.
5. Compass rotation on the bench.

## Regeneration
`generator/build_all_gps.sh` (uses `kisch.py`, `sexp.py`, `silk_refs.py`, `step_mesh.py` from the FC generator,
`gnd_bridge.py` from the flow generator and `make_3d_e.py`). Freerouting is not deterministic: `loop_route.sh` reruns
it until the DRC is clean.

> The generator scripts were run in the original build environment: absolute paths inside them (`/home/claude/...`) must be adapted before running them again. The ACwing logos and silkscreen labels were added afterwards with the tools in [`brand/tools`](https://github.com/ACwing-UAV/ACwing/tree/main/brand/tools) of the ACwing system repository.
