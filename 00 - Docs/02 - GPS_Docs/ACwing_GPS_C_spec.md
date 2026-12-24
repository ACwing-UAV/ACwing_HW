# ACwing GPS rev C – GNSS and compass board, 55 × 55 mm

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-24 · **State:** layout finished, never built · **Project:** `06 - GPS_C_KiCadProj`

**[C]** = calculated, **[E]** = estimate. Nothing has been measured.

## 1. What changes from rev B

| | Rev B | Rev C |
|---|---|---|
| Board | 40 × 40 mm, holes 20 × 20 | **55 × 55 mm, holes 45 × 45 mm Ø3.2**, corner radius 3.5 mm, 1.0 mm, 2 layers |
| Receiver | Teseo-LIV4F | **Teseo-LIV3FL** (Teseo III). The LIV4F fits the same pads |
| Antenna | active module on a cable, 8.6 mm high, 9–16 weeks | **passive patch 25 × 25 × 4 mm, soldered**, no cable |
| Bands | GPS, Galileo, GLONASS, BeiDou in L1 | GPS, Galileo and GLONASS in L1 |
| Qwiic | one connector | in and through |
| Mass | 12 g + 1–1.5 g adapter | **about 18 g** [C]: antenna 10, board 7, parts 1 |

The board screws straight on the arches of Mech B1: no adapter.

## 2. Why a passive antenna works here

- The maker tunes the antenna on a 50 × 50 mm ground plane and asks for at least that size. Rev B had 40 × 40 mm; this board has 55 × 55 mm.
- The antenna sits in the centre. The top layer is a ground plane; the few signal bridges on it are at least 14 mm from the centre.
- The LIV3FL has no amplifier and no filter inside. A low-noise amplifier (0.65 dB noise, 20 dB gain) sits 6 mm from the antenna pad, followed by a SAW filter, as in the ST reference design. The cable-free line behind them is no longer critical.

Order: patch → C10 → L1 → U2 BGA725L6 → FL1 B4327 → C11 → RF_IN. C12 is an empty place for tuning.

## 3. Parts

| Ref | Part | Note |
|---|---|---|
| ANT1 | Taoglas SGGP.25.4.A.02 | alternative on the same pads: DSGP.1575.25.4.A.02 (GPS and Galileo only) |
| U1 | ST Teseo-LIV3FL | I²C 0x3A. ST marks it *not recommended for new designs* |
| U2, FL1 | Infineon BGA725L6, Qualcomm B4327 | ST sells no discrete GNSS amplifier: exception to the ST rule |
| U3 | ST IIS2MDC | I²C 0x1E, axes aligned with the board, chevron = front |
| J1, J2 | JST-SH 4, Qwiic | bottom side, right and left edge |
| D1 | green LED | *FIX*: blinks once per second with a position fix |
| TP1–TP6 | PRG, RST, GND, TX, RX, 3V3 | bottom, for Teseo Suite |

**With the Teseo-LIV4F:** leave out R5 and R8. C11 blocks the supply voltage that the LIV4F puts on RF_IN. The antenna and the filter pass only L1, so L5 is not received.

## 4. Mechanics

- Outline and heights: `ACwing_GPS_C_mech_outline.dxf`, `ACwing_GPS_C.step`.
- Top: antenna 4.3 mm. Bottom: connectors 2.95 mm, module 2.5 mm.
- Screw heads up to Ø7.8 mm. **Nylon or brass, no steel**: the compass is 22.5 mm from the front holes.
- Keep 10 mm free beside each connector for the plug. Nothing above the antenna; a thin plastic cover needs a new check of the reception.
- Do not bend the board: the ceramic antenna is soldered over 25 × 25 mm.

## 5. Checks done

- KiCad DRC and ERC: no findings. 104 pads compared with the circuit description: no difference.
- PCBWay rules: gaps ≥ 0.106 mm also inside one net, holes 0.2 mm, no via in a pad.
- Antenna line 1.0 mm with 0.2 mm gaps: 50 Ω [C].
- Compass: with 0.3 A through the supply tracks, below 2 µT in the worst case, return current ignored [C].

## 6. Open points before the order

1. **Antenna pads.** The maker's drawing is a picture that I could not read. The pads come from two public KiCad footprints that agree with each other. Compare them with the Taoglas drawing.
2. L1 = 5.6 nH is the ST value. The amplifier data sheet uses 7.5 nH. Decide by measurement.
3. First board: antenna resonance with a network analyser, or signal strength against a known receiver. The 55 mm plane shifts the tuning slightly.
4. PCBWay: the antenna weighs 10 g and is soldered on the top, after the bottom side.
5. Firmware: a Teseo driver (I²C or NMEA) is needed; today there is only the u-blox one.

## 7. Files

`ACwing_GPS_C_production/` (Gerber, BoM, positions, assembly drawing), `ACwing_GPS_C_schematic.pdf`, `ACwing_GPS_C.step`, `ACwing_GPS_C_mech_outline.dxf`, `ACwing_GPS_C_top.png`, `ACwing_GPS_C_bottom.png`, `ACwing_GPS_C_3D.png`.

![Top](ACwing_GPS_C_3D.png)
![Bottom](ACwing_GPS_C_bottom.png)
