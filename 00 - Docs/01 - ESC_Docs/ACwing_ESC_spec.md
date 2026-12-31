# ACwing ESC rev A – Specification (2026-12-30)

4-in-1 brushless ESC for Mech B1, class of the Flywoo GOKU G55M. Status: **schematic, routed board and artwork complete, checked by calculation only; nothing has been built or measured.** The 55 × 55 mm ESC 4-in-1 is archived: do not order it.

![Outer copper layers](ACwing_ESC_layout.png)

## 1. Data

| Item | Value |
|---|---|
| Battery | 3–6S, 470 µF 35 V on the leads; **not protected against reversal** |
| Current per motor, all four | calculated, section 4; 55 A only for 1–3 s |
| Signal | DShot300 / 600, bidirectional; 1200 is a bench test |
| Firmware | AM32, pins of target `AT32DEV_F421` (groups AT_B, AT_045): 0 differences |
| Settings for AM32 | own target name, 15 mV/A, offset 0, voltage divider 110, dead time at least 215 ns (inside the driver) |
| FC link J1 | JST-SH 8 to J1 of the board FC: 1 VBAT, 2 GND, 3 CUR, 4 TLM, 5–8 M1–M4 |
| Motors | M1 rear right, M2 front right, M3 rear left, M4 front left, as Betaflight and our FC |
| Size, holes | 46 × 40 mm, corners cut by 5 mm; 30.5 × 30.5 mm, 4.0 mm for M3 grommets |
| Stack | **8 layers**, 1.6 mm, 1 oz outside, 2 oz inside |
| Mass | 15.0 g without leads and capacitor (calculated) |
| Heights | top 2.95 mm (J1), 2.44 mm (TVS), MOSFETs 1.2 mm; bottom 1.8 mm (inductors at the left edge), shunts 1.3 mm, MOSFETs 1.2 mm |
| Legend | battery polarity, motors M1–M4, FC link with pin 1, programming pads, board name, flight direction |

## 2. Components

| Function | Part | Note |
|---|---|---|
| Controller, 4 × | AT32F421G8U7 | NRST open (pull-up inside, no copper on the pin) |
| Gate driver, 4 × | TI DRV8300DRGER | MODE and DT to ground; inputs pulled down inside: gates stay off while the controller is in reset or without 3.3 V |
| MOSFET, 24 × | Infineon BSC016N06NS, 60 V | same land for BSC010N04LS6 (40 V) |
| Gate resistors, 24 × | 3.3 Ω | the driver allows 2 V/ns at the phase; without resistor the turn-off is at about 1.9 V/ns, with it 1.2 V/ns |
| Bootstrap | 220 nF | ripple 0.5 V |
| Back-EMF | arrays 22k / 2.2k / 10k, 100 pF at the divider | 11:1, 2.29 V at 25.2 V, 3.8 V during a 42 V clamp |
| Supplies | 2 × TI LMR16006X, 33 µH | 10.0 V and 3.30 V; 82 mA gate current at 48 kHz, 218 mA at 128 kHz |
| Current | 2 × 0.3 mΩ, INA240A3 | 15 mV/A, 0 V at 0 A, range 210 A, offset 0.2 A |
| Protection | SMBJ26A | clamps at 42 V: below the limits of MOSFET (60 V), regulator (60 V), driver (85 V), amplifier (80 V); **not** safe for the 40 V MOSFET |

At 3S the gate supply follows the battery: about 7.5 V at the gate at 9 V. Below that do not fly.

**Stock, web pages seen on 2026-12-30** (the date is that of the stored page)

| Part | Stock |
|---|---|
| BSC016N06NS | LCSC 9 974 (28 Dec) |
| AT32F421G8U7 | LCSC 6 430 (29 Dec) |
| DRV8300DRGER | LCSC 64 223 (29 Dec) |
| LMR16006XDDCR | LCSC 55 773 (30 Dec) |
| **INA240A3PWR** | **LCSC 2 131 (14 Dec); DigiKey 0, next 8 Mar 2027** |
| **INA240A3PW**, approved alternative: same chip and package, in tubes instead of on a reel | Mouser 8 919 (page without a date; confirm with the order). TI lists the tube as last-time buy |
| CSS2H-2512R-L300F | DigiKey 11 730, active |
| SRN4018-330M | DigiKey 6 310, active |
| SMBJ26A Littelfuse | LCSC 8 705 (13 Nov) |
| PMEG6010CEH | LCSC 29 280 (15 Dec); DigiKey 0 |
| SM08B-SRSS-TB | LCSC 46 380 |
| 4.7 µF 50 V 0805, 22 µF 25 V 0805 | LCSC 42 665 (6 Nov), 238 220 (18 Dec) |
| YC124-FR 2.2k, 10k | LCSC 12 450, 7 140 (21 Dec) |
| YC124-FR 22k | listed, stock **not confirmed** |

## 3. Layout

- High side on top, low side right below, both with the source towards the centre. The phase vias stand between source pads and tab, so no via is in a pad.
- Channel pattern drawn once: the rear is turned by 180 degrees, the right half is moved by 17.1 mm. All four channels have the same copper between controller, driver and MOSFETs.
- In1 ground, In2 battery, In3 battery below the MOSFETs and signals in the centre, In4 and In5 phases and signals, In6 ground and phases.
- **Why 8 layers:** on 6 layers the channel closes, but the common lines (3.3 V, 10 V, CUR, TLM, battery voltage, M1–M4) did not: 172 conflict cells were left and the search stood still. With In5 and In6 the board closes.
- Battery voltage line: 11 mm on In6, a gap in that ground plane. It is a slow signal.

## 4. Calculated results

| Check | Result |
|---|---|
| DRC with schematic parity, all severities | 0 errors, 0 warnings, 0 open connections |
| ERC, netlist against the circuit source | 0, 0 |
| Gerber audit | no finding: gap 0.119 mm outside, 0.200 mm inside; track 0.130 / 0.150 mm; via 0.45 / 0.20 mm; hole walls 0.28 mm |
| Track angles | all 1 888 at 0, 45 or 90 degrees |
| Copper loss at 4 × 12 A | 2.6 W; drop battery 12 mV, ground 14 mV, phases 7–13 mV; hottest via 2.8 A |
| Switching loop | about 2.1 nH in the copper, 2.9 nH with packages (rough formula) |
| Field at the FC magnetometer, 48 A, twisted leads | **11 µT at 25 mm, 22 µT at 9 mm**; proportional to the current |

Current per motor, all four together, 6S, 40 °C air (`thermal.py`, BSC016N06NS):

| Case | 24 kHz | 48 kHz |
|---|---|---|
| 85 °C, propeller wash / closed stack | 12.2 / 8.0 A | 9.8 / 5.6 A |
| 105 °C, propeller wash / closed stack | 15.2 / 10.3 A | 12.8 / 8.0 A |

| Full throttle from 40 to 110 °C | 45 A | 55 A | 60 A |
|---|---|---|---|
| hottest place (shunts, battery entry) | 4.9 s | 2.7 s | 2.1 s |
| MOSFETs | 9.0 s | 5.8 s | 4.8 s |

- Mech B1 at 6.9 A: 74 °C, at 8.5 A: 83 °C (48 kHz, wash). In a closed stack at 48 kHz the 85 °C limit is at 5.6 A: **use 24 kHz or make sure of air flow.**
- The figures are lower than those of the first draft, which used the copper resistance of another board.

## 5. Open points

1. **Switching spikes are not proven.** The simple model gives 62–83 V at 25.2 V, but it does not react plausibly to the gate resistor, so it proves nothing. Measure on the first board; the gate resistors can go to 10 Ω. No snubbers are fitted.
2. PCBWay must confirm: stack-up, 0.20 mm gap and 0.15 mm track on 2 oz inside, 0.2 mm hole to copper, 0.125 mm via ring, open vias in the exposed pads.
3. Compare the lands of BSC016N06NS (PG-TDSON-8 FL), QFN28 and shunt with the makers' drawings: the drawings could not be opened here. Pin tables were read from the data sheets.
4. The magnetometer needs a correction with the current, or the external one.
5. Compact assembly: 0.20 mm between small parts at the drivers.
6. Mechanics, unchanged: adapter 45 × 45 to 30.5 × 30.5 mm; ELRS receiver at least 2.5 mm forward; the bottom parts at the left edge are 1.8 mm high.
7. Artwork, done on 2026-12-30: no room for logo and rotors; nine ground vias moved by up to 0.25 mm, no track and no part changed. Ground runs from 0.30 mm at the corners and free edges. Vias stand in the 0.30–0.55 mm strip only at the battery pads and at two places on the left edge. Largest area without vias and pads: 4.5 × 3 mm; the wanted 7.5 × 3 mm is not possible.
8. Amplifier, other candidates checked on 2026-12-31: INA240A2 (gain 50) is not easier to get; ST TSC240 has the same pins but only gain 20 or 200; INA281A3 and INA293A3 (gain 100, SOT-23-5) need a new layout, and the offset of the INA281A3 is up to 250 µV = 1.7 A.
9. **Reverse polarity:** neither this board nor the FC is protected; a reversed battery can destroy both. Owner to decide: keyed connector and printed polarity only, or a protection for the branch that feeds the FC and the supplies.

Rebuild: `generator/NOTES.md`. `ACwing_ESC_production` (2026-12-31, with artwork, audit without findings) is **for quotation**: order only after the open points above and the owner's release.
