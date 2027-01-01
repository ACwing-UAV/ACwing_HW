# ACwing ESC rev A – Specification (2026-12-31)

4-in-1 brushless ESC for Mech B1, class of the Flywoo GOKU G55M. Status: **schematic, routed board and artwork complete on 6 layers for JLCPCB, checked by calculation only; nothing has been built or measured. Production files: for quotation only.** The 55 × 55 mm ESC 4-in-1 is archived: do not order it.

![ACwing ESC, top](ACwing_ESC_3D.jpg)

![ACwing ESC, bottom](ACwing_ESC_3D_bottom.jpg)

## 1. Data

| Item | Value |
|---|---|
| Battery | 3–6S, 470 µF 35 V on the leads; **not protected against reversal** |
| Current per motor, all four | calculated, section 4; 55 A only for 1–3 s |
| Signal | DShot300 / 600, bidirectional; 1200 is a bench test |
| Firmware | AM32, pins of target `AT32DEV_F421` (groups AT_B, AT_045): 0 differences |
| Settings for AM32 | own target; list in section 6 |
| FC link J1 | JST-SH 8 to J1 of the board FC: 1 VBAT, 2 GND, 3 CUR, 4 TLM, 5–8 M1–M4. **Top, right edge, in front of BAT−** (away from the Bluetooth antenna of the FC), centre v +7.35, pin 1 towards the rear (v 3.85), plug to the right |
| Battery pads | **one above the other at the right edge (since 2027-01-01): BAT− on the top, centre (20.45, −3.45); BAT+ on the bottom, centre (20.45, 0)**; 3.1 × 7 mm each, 1 mm from the edge. Two leads, 1.6 mm of board between them: insulate the joints. Free between plug (10 mm wide) and an AWG12 wire (4.5 mm) at BAT−: about 3.5 mm; from the pad to the pins of the amplifier U1: 2.0 mm, mind the iron |
| Motors | M1 rear right, M2 front right, M3 rear left, M4 front left, as Betaflight and our FC |
| Motor pads | seen from the top, left to right: front M4 A-B-C, M2 A-B-C; rear M3 C-B-A, M1 C-B-A (rear = front turned by 180°). Printed as "A - M4 - C", B is the middle pad. The order of the wires is free: swapping any two, or the AM32 setting, reverses the motor |
| Size, holes | 46 × 44 mm, corner radius 3.5 mm as on the FC (since 2026-12-31); 30.5 × 30.5 mm, 4.0 mm for M3 grommets |
| Stack | **6 layers**, 1.6 mm, **2 oz outside (since 2027-01-01) and 2 oz inside** (0.070 and 0.061 mm finished). JLCPCB stack-up **JLC061622-1080** (table of the order page, 2027-01-01): prepreg 0.1375 (2 × 1080) / core 0.35 / prepreg 0.231 (1080 + 2116 + 1080) / core 0.35 / prepreg 0.1375 mm, sum with copper 1.59 mm |
| Vias | all resin-filled and capped, **every hole 0.30 mm** (since 2027-01-01, cheaper class at JLCPCB), diameter 0.45 mm and larger, ring at least 0.075 mm, no blind vias |
| Finish | **OSP**, for the price (owner, 2027-01-01). Battery, motor and test pads get paste and come tinned from reflow: bare OSP copper would oxidise before hand soldering and is poor for probes. The rim stays bare copper and turns brown with time: looks only |
| Mass | 15.4 g without leads and capacitor (calculated) |
| Heights | top 2.95 mm (J1, right edge), 2.44 mm (TVS, left edge), MOSFETs 1.2 mm; bottom **2.1 mm (shunts at the right edge: 1.9 nominal)**, 2.0 mm (inductors at the left edge), MOSFETs 1.2 mm |
| Legend | white, letters ≥ 1.0 mm, crosses filled vias; bare copper rim on ground, section 3 |

## 2. Components

| Function | Part | Note |
|---|---|---|
| Controller, 4 × | AT32F421G8U7 | NRST open (pull-up inside, no copper on the pin) |
| Gate driver, 4 × | TI DRV8300DRGER | MODE and DT to ground; inputs pulled down inside: gates stay off while the controller is in reset or without 3.3 V |
| MOSFET, 24 × | Infineon **BSC016N06NS, 60 V, 1.4 mΩ typ.** | chosen for the first prototype (2027-01-01): about 15 to 20 USD per board against 130 USD. Later option with the same lands and paste: ISC009N06NM6, 0.74 mΩ, 8.4 instead of 7.0 s at 4 × 45 A, 10.0 instead of 10.5 A continuous; decide after measuring. One type per order |
| Gate resistors | **high side 10 Ω**, low side 3.3 Ω (12 each) | simulated with ngspice at 25.2 V, 2026-12-31: voltage peak at the low-side MOSFET 46 V instead of 60 V at 30 A, 58 V instead of avalanche at 60 A; costs 0.2 W at 4 × 7 A. A trend, not a measurement |
| Bleeder | R8 15 kΩ 0603 | empties the bus below 2 V within 20 s after unplugging; 42 mW at 25.2 V |
| Bootstrap | 220 nF | ripple 0.5 V |
| Back-EMF | arrays 22k / 2.2k / 10k, 100 pF at the divider | 11:1, 2.29 V at 25.2 V, 3.8 V during a 42 V clamp |
| Supplies | 2 × TI LMR16006X, 33 µH | 10.0 V and 3.30 V; 82 mA gate current at 48 kHz, 218 mA at 128 kHz |
| Current | 2 × 0.2 mΩ, INA240A3 | **10 mV/A**, 0 V at 0 A, range 315 A, offset 0.25 A (since 2027-01-01, before 15 mV/A) |
| Protection | SMBJ26A | clamps at 42 V: below the limits of MOSFET (60 V), regulator (60 V), driver (85 V), amplifier (80 V); **not** safe for the 40 V MOSFET |

At 3S the gate supply follows the battery: about 7.5 V at the gate at 9 V. Below that do not fly.

**Order codes for JLCPCB, web pages seen on 2026-12-31** (the date is that of the stored page; check again with the order)

| Part | LCSC | Stock |
|---|---|---|
| BSC016N06NSATMA1 | C454269 | 9 967 (1 Jan), 0.84 USD from 10, 0.62 USD from 100 |
| ISC009N06NM6ATMA1, later option, not in the BoM | C43317107 | 26, pre-order, about 5.4 USD (1 Jan) |
| AT32F421G8U7 | C2765098 | 6 430 (29 Dec) |
| DRV8300DRGER | C3655801 | 64 223 (29 Dec) |
| LMR16006XDDCR | C87080 | 55 773 (30 Dec) |
| INA240A3PWR | C544538 | **23 at JLCPCB** (22 Dec), 2 131 at LCSC (14 Dec): one per board, order early |
| SM08B-SRSS-TB | C160407 | 46 380 |
| SMBJ26A, Littelfuse | C315992 | 8 705 (13 Nov) |
| PMEG6010ER,115 (alternative PMEG6010CEH,115, C110797) | C456121 | 15 204 (22 Dec) |
| ASR-S-3-0.2F, 0.2 mΩ 6 W shunt, Yezhan; no alternative approved (another value changes the scale). Lands compared with its data sheet on 2027-01-01: equal (7.0 outside, 1.8 × 3.4, gap 3.4 mm) | C695806 | 1 228 (1 Jan) |
| FNR4020S330MT, 33 µH, Changjiang (alternative APV ANR4018T330M, C7427100) | C167840 | 19 154 (22 Dec) |
| GRM21BC71H475KE11L, 4.7 µF 50 V | C162320 | 42 665 (6 Nov) |
| GRM21BR61E226ME44L, 22 µF 25 V | C86816 | 238 220 (18 Dec) |
| GRM21BR61A226ME44L, 22 µF 10 V | C441864 | 3 370 (28 Nov) |
| GRM188R61E106MA73D, 10 µF 25 V 0603, driver supply | C91606 | 342 120 (31 Dec) |
| GRM155R71E104KE14D, 100 nF | C77014 | 1 357 000 |
| GRM155R71H103KA88D, 10 nF | C77019 | 70 000 |
| GRM155R61A105KE15D, 1 µF | C76999 | 325 800 |
| GRM155R61E224KE01D, 220 nF | C162177 | 2 296 |
| GRM1555C1H101JA01D, 100 pF | C77177 | 632 750 (28 Nov) |
| RC0402FR-07 10k, 100k, 100R | C60490, C60491, C106232 | above 6 million each |
| 0402WGF1213TCE, 121k | C11693 | 96 636 (22 Dec) |
| RC0402FR-0710RL, 10 Ω | C138066 | 927 948 (22 Dec) |
| RC0603FR-0715KL, bleeder | C114661 | in the catalogue (22 Dec) |
| RC0402FR-072R2L | C327251 | 502 800 (10 Oct) |
| CR0402J3R30Q10Z, 3.3 Ω 5 %, Ever Ohms | C2835759 | 9 800 |
| 0402WGF3322TCE, 33.2k, Uniroyal | C122548 | 296 544 (22 Dec) |
| YC124-FR 10k, 2.2k | C136853, C728724 | 7 140 (21 Dec), 12 450 |
| YC124-FR-0722KL, 4 × 22k | C728720 | 25 920 (22 Dec) |

Every line is in the assembly catalogue of JLCPCB (copy of 2026-12-22, github.com/yaqwsx/jlcparts). Changed against the 8-layer board, because LCSC does not have the old type:

- Gate resistor RC0402FR-073R3L (0 on stock) → CR0402J3R30Q10Z. 5 % instead of 1 % does not matter at a gate.
- 33.2k RC0402FR-0733K2L → 0402WGF3322TCE, same data.
- 4.7 µF 50 V GRM21BC71H475KE11**K** → …KE11**L**, only the reel differs.
- Inductor Bourns SRN4018-330M → Changjiang FNR4020S330MT, 4 × 4 × 2.0 mm, 0.68 A thermal, 0.93 A saturation, against a peak of 0.34 A.
- Shunt, diode and 121k changed on 2026-12-31 for the same reason. Shunt: ±175 ppm/°C, 1 % drift over 60 °C. The element stands 0.5 mm above the board and is 1.4 mm thick.

INA240A3PW (tube) stays the approved alternative for the amplifier: same chip and package; Mouser 8 919 (page without a date).

## 3. Layout

![All copper layers](ACwing_ESC_layout.png)

- High side on top, low side right below, both with the source towards the centre. The phase vias (7 per phase, 0.50 / 0.25 mm) stand between source land and tab, so no via is in a pad.
- Channel pattern of the controllers, drivers and small parts drawn once: the rear is turned by 180 degrees, the right half is moved by 17.1 mm.
- **MOSFET columns 5.60 mm apart** (±2.8, ±8.4, ±14.0 mm), not in step with the pattern: the drain bars of the TDSON-8 FL stick out of the body. The last 3 mm of the gate and phase tracks differ between the channels by up to 0.3 mm.
- **MOSFET lands and paste of the Infineon drawing** Z8B000193699 rev 03: one source land 3.2 mm wide. The lands end 0.1 mm earlier at both ends, for the grommets and the ceramics. As drawn they still cover all solderable metal except the drain bars.
- On the bottom there is no foreign copper below the drain bars.
- In1 ground. In2 battery, in the middle the common lines (3.3 V, 10 V, CUR, TLM, battery voltage, M1–M4). In3 battery strips and phases, signals in the middle. In4 phases, ground and signals.
- **Why 6 layers work now:** the MOSFET rows get the battery from the right edge (shunt R1 front, R2 rear), so the middle of In2 is free for the common lines. The ground plane right below the switching loops stays whole.
- **Battery entry (2027-01-01):** BAT+ and both shunts stand in one line on the bottom, no via between lead and shunt; each shunt ends at the height of its MOSFET row. BAT− lies above BAT+ and R2, 3.45 mm further to the rear, and reaches In1 through vias beside and behind the pad. The lines to the FC run on the top below the body of J1 and go inside at u 17–18.5, v 1.6–4.1; between v −6 and 6 the inner layers of the strip are free for them. The amplifier stands on the top at the rear.
- Inner tracks are 0.16 mm at narrow places and 0.20 mm elsewhere (about 60 % of the length).
- **Vias in the MOSFET pads: calculated, no gain.** The drain tab of the upper MOSFET (battery) lies exactly over that of the lower one (phase), the source pads as well. A through via would short them; it needs blind vias.
- **Legend:** on the top BAT+ / BAT−, logo 5.5 mm on the left strip, FC with a triangle at pin 1, V10, GND and 3V3 at the test pads; on the bottom "ESC 3-6S / REV A", the drone of the logo, C1–C4 at the SWCLK and D1–D4 at the SWDIO pads with the number of the motor, GND and 3V3; M1–M4 with the phases A and C and direction arrows on both sides at the front and rear edge; bare copper rim with white echo and one white rotor arc per hole (white since 2027-01-01). Vias are filled and capped and may be crossed.

## 4. Calculated results

| Check | Result |
|---|---|
| DRC with schematic parity, all severities | 0 errors, 0 warnings, 0 open connections |
| ERC, netlist against the circuit source, AM32 pins | 0, 0, 0 |
| Gerber audit | no finding |
| Track angles | all 2 674 at 0, 45 or 90 degrees |
| MOSFET metal to foreign copper (`metal_check.py`, rev. 2.5 drawing) | as drawn 0.18 mm; largest and smallest table values: no overlap, 0.005 mm at the phase vias on the top |
| Copper loss at 4 × 12 A | 1.9 W (before 3.3 W) |
| Switching loop | about 2.1 nH in the copper, 2.9 nH with packages (rough formula, same geometry as before) |
| Field at the FC magnetometer, 48 A, twisted leads | **6 µT at 25 mm, 9 µT at 13.5 mm, 11 µT at 9 mm**, battery leads tied together from 14 mm outside the pads; 1 µT more than with BAT− 2.25 mm further forward; proportional to the current (before 8 / 14 / 17) |

| Smallest values against the JLCPCB list | Board | Limit |
|---|---|---|
| Inner track / gap, 2 oz | 0.160 / 0.200 mm | 0.16 / 0.20 |
| Outer track / gap, 2 oz | 0.150 / 0.150 mm | 0.15 / 0.15 (confirmed in the JLCPCB chat, 2027-01-01) |
| Via, ring | 0.45 / 0.30, 0.075 mm | 0.40 / 0.30 |
| Wall between holes | 0.235 mm | 0.20 |
| Hole to copper, inside / outside | 0.200 / 0.244 mm | 0.20 |
| Copper to edge | 0.30 mm | 0.20 |
| Pads of different nets, mask web | 0.20, 0.20 mm | 0.15, 0.20 for 2 oz (JLCPCB chat, 2027-01-01). Openings of the fine-pitch parts are as large as the pad, test pads open to 0.79 mm |
| Copper of the same net, separate pieces | **0.162 mm**, 5 places below 0.25, one of them inside (0.203 mm); narrow notches inside one piece of copper remain, harmless when they close | 0.15 for 2 oz; the page lists 0.25 for same-net tracks: accepted by JLCPCB, 2027-01-01 |
| Copper of mirrored layers | 4, 6 and 12 % apart | 30 % |
| Parts over the edge | none | only J1 allowed |

Current per motor, all four together, 6S, 40 °C air (corrected model of `ACwing_ESC_current_study.md`, BSC016N06NS, 2 oz outside):

| Case | 24 kHz | 48 kHz |
|---|---|---|
| 85 °C, propeller wash / closed stack | **10.5 / 6.5 A** | not run again |
| 125 °C at the junction, air 25 °C, wash / closed | 17.7 / 12.0 A (before the move of BAT−) | not run |

| Full throttle from 40 to 110 °C | 45 A | 55 A | 60 A |
|---|---|---|---|
| hottest place (shunts and BAT+) | **7.0 s** | 4.3 s | 3.4 s |
| MOSFETs | 9.4 s | not noted | not noted |

- Until 2026-12-31 (J1 in front of both pads on the top, same model): 9.0 / 5.8 A and 1.5 s at 45 A. Studies: `ACwing_ESC_revA_entry_study.md`.
- Mech B1 at 6.9 A: 72 °C, at 8.5 A: 82 °C (48 kHz, wash). "Closed stack" assumes slowly moving air (25 W/m²K). **In still air (10 W/m²K) only 3.1 A at 24 kHz and 1.1 A at 48 kHz: use 24 kHz and make sure of air flow, both.**
- The figures are lower than those of the first draft, which used the copper resistance of another board.

## 5. Open points

1. **Switching spikes are simulated, not measured.** ngspice with diode recovery gives 46 V at 30 A and 6S with the present gate resistors (not simulated for the ISC009N06NM6) (high side 10 Ω, low side 3.3 Ω: do not raise the low side), and a phase edge of 2–4 V/ns where TI recommends 2 V/ns for the driver. Measure both on the first board: the low-side drain must stay below 54 V. No snubbers are fitted.
2. **Closed on 2027-01-01, accepted by JLCPCB in the chat:** the 5 places with 0.16 to 0.20 mm between copper of the same net (the page lists 0.25 mm) and the 0.20 mm wide pads of the QFN28. Compared with the whole capability page on 2027-01-01: every other value is met; the 0.20 mm wide pads of the QFN28 (0.4 mm pitch) are below the listed smallest SMD pad of 0.25 mm and cannot be wider.
3. **Lands against the makers' data sheets (2026-12-31, tables read as text):** AT32F421 QFN28 (body 4.0, lead 0.20 × 0.40, pad 2.40 mm), DRV8300 RGE0024B (pads 0.25 × 0.60 on 3.8 mm, pad 2.45 mm), CSS2H-2512 (pads 1.80 × 3.40, gap 3.40 mm) and ANR4018 (terminals 1.1 × 3.3, gap 1.8 mm) **fit**. None of them has metal that sticks out of the body. For TVS, SOD-123F, SOT-23-6 and TSSOP-8 the KiCad lands are used; not compared with drawings.
   **BSC016N06NS: compared with the drawing and corrected.** Before, the drain bars of two phases were about 0.05 mm apart, battery vias lay below them, and phase vias reached below the source metal.
   **Closed on 2026-12-31 with data sheet rev. 2.6 (2024, PG-TDSON-8-U04):** the total width across the bars is dimensioned there, D3 = 4.80–5.15 mm. On 5.60 mm pitch at least 0.45 mm stay between the bars of neighbouring phases; the largest body (5.35 mm) leaves 0.25 mm. The older drawing (rev. 2.5) shows 5.40 mm, 0.2 mm gap, also acceptable. Lands and stencil are the same in both. Look at the gaps on the first boards.
4. The magnetometer of the FC cannot be corrected with the total current: the field per ampere differs from motor to motor. Use the compass of the GPS board for the heading.
5. Compact assembly: 0.20 mm between small parts at the drivers.
6. Mechanics: with the full corners nothing of the frame on 45 × 45 mm holes may reach up to this board. FC cable about 80 mm (measure on the stack), pin 1 to pin 1, from the right edge round the front right corner to the FC plug at u −9.4…−2.4; on the way it crosses the wires of M2: fix it so that it does not touch them. It no longer crosses the battery leads. The ESC keeps its direction (turned by 90° the field at the FC compass would be 45 instead of 14 µT at 48 A and 13.5 mm). The board is 4 mm longer than before (46 × 44 mm). Adapter 45 × 45 to 30.5 × 30.5 mm; ELRS receiver at least 2.5 mm forward; the bottom parts at the left edge are 2.0 mm high.
7. Artwork: done and in main since 2026-12-31.
8. Amplifier, other candidates checked on 2026-12-31: INA240A2 (gain 50) is not easier to get; ST TSC240 has the same pins but only gain 20 or 200; INA281A3 and INA293A3 (gain 100, SOT-23-5) need a new layout, and the offset of the INA281A3 is up to 250 µV = 1.7 A.
9. **Reverse polarity: not protected.** A reversed battery is shorted by the body diodes of the 24 MOSFETs and destroys the board; the FC should survive with fuse F1 blown (not tested). Calculated on 2026-12-31: four BSC016N06NS in parallel in the negative lead have 0.44 mΩ hot, 1.0 W at 48 A, 21 W at 220 A. There is no room for them on 46 × 44 mm, nor for a single 5 × 6 mm MOSFET on 46 × 46 mm (searched on 2026-12-31). **Decided by the owner on 2026-12-31: keyed battery connector only**, the XT30 of the Mech B1 parts list, no protection circuit. The plug does not help against leads soldered the wrong way round: check the polarity at the pads with a meter before the first battery.

## 6. Use: rules from the cross-check of 2026-12-31

**AM32 settings, to be written and read back on all four controllers before the first flight**

| Setting | Value | Why |
|---|---|---|
| Current scale | **10 mV/A**, offset 0 | default of AM32 is 20 |
| Current limit | **off** | every controller measures the current of the whole battery: a limit acts on the sum of the four motors |
| Low-voltage cut-off | **off** | it stops the motors in flight; the FC handles the low battery |
| Telemetry at intervals | **off** | four outputs share the line TLM; the FC asks one at a time |
| 3D mode | off | |
| PWM | 24 kHz | losses, gate voltage at 3S |
| Dead time | at least 400 ns (target AT32DEV_F421: 500 ns) | covers gate resistors up to 10 Ω |
| Stuck rotor protection | **on** | the board has no short-circuit protection of its own |
| Voltage divider | 110 | |
| Direction | M1, M4 clockwise; M2, M3 counter-clockwise, seen from above | |
| Pole count | that of the motor fitted | |

**Programming pads: all on the bottom since 2026-12-31**, so that a fixture touches one side only. Ø 1.0 mm, tinned (finish OSP). Board centre = origin, u right, v front, **seen from the top** (seen from the bottom u is mirrored).

| Controller | SWDIO, printed D1–D4: u, v | SWCLK, printed C1–C4: u, v |
|---|---|---|
| M1 rear right | 15.75, −1.55 (TP11) | 16.4, −2.75 (TP12) |
| M2 front right | 1.45, 1.45 (TP21) | 0.5, 2.8 (TP22) |
| M3 rear left | −1.45, −1.45 (TP31) | −0.5, −2.8 (TP32) |
| M4 front left | −15.65, 1.45 (TP41) | −16.6, 2.8 (TP42) |

| Supply | u, v |
|---|---|
| 3.3 V, printed 3V3 (TP4) | 21.45, −15.45 |
| Ground, printed GND (TP5) | 21.9, 16.2 (moved 2027-01-01, before 21.6, 14.2) |

- Distance D to C 1.65 mm, at M1 1.47 mm: probes of the 1.27 mm class (P50, body 0.68 mm). Locate the board by the four holes. Highest part on this side 2.1 mm.
- No reset pad: the controllers are reached over SWD without it.
- Supply 3.3 V through TP4 **or** the battery input, never both. Without battery the gate drivers have no supply, so no motor can turn.
- V10, GND and 3V3 on the top are for a meter at the first power-up, not for the fixture. V10 is the supply of the gate drivers (10 V, made on the board): measure only, never feed it.
- Drawing for the fixture: layer `FIXTURE_PADS_BOTTOM` in `ACwing_ESC_mech_outline.dxf`.
- The pads face the frame plate: program before stacking.

**Assembly**

- **Holes: nylon hardware only, at most Ø 6.8 mm.** The MOSFET lands start 3.40 mm from the hole axis: battery on the top, a motor phase on the bottom. A metal standoff with metal washers can join them.
- **Cable to the FC: single silicone wires, pin 1 to pin 1.** From J1 at the right edge round the front right corner. Laid flat, a ribbon arrives **reversed**, as before from the left edge: pin 1 (battery) would meet pin 8 (M4) of the FC. Give it half a twist and check all eight wires with a meter before the first power-up. Never plug it live.
- **470 µF capacitor at the pads BAT+ / BAT−**, leads at most 20 mm, not at the battery plug. At 4 × 12 A it carries 8 A of ripple: above 6 A per motor for more than some seconds fit two in parallel.
- **Battery leads:** minus on the top, plus on the bottom, one above the other. Bring both straight out and tie them together right outside the board and twist them from there. Keep wires and solder 0.5 mm back from the edge between the pads and put heat-shrink or tape between them: a short here has no fuse.
- Secure the plug of J1 (clip or removable glue): a break of 0.3 ms resets the FC.
- After unplugging wait 20 s before plugging in again.
- Mount the ESC rigidly, the FC on grommets.

**Bench**

- Laboratory supply with current limit: only for the first power-up, **motors standing still**. A braking propeller gives back more energy than the capacitors and the TVS can take.
- Spinning motors: on a battery, with a fan if there is no propeller wash.

**Mechanical files:** `ACwing_ESC.step` (origin = board centre; MOSFETs, chips, coils, diodes and shunts are plain boxes of the body size) and `ACwing_ESC_mech_outline.dxf`.

Rebuild: `generator/NOTES.md`. `ACwing_ESC_production` (2026-12-31, JLCPCB format, with artwork) is **for quotation**: order only after the open points above and the owner's release.
