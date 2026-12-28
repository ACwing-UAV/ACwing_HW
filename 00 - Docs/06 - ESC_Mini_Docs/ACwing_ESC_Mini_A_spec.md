# ACwing ESC Mini rev A – Specification (draft 1, 2026-12-28)

Status: **components and floor plan only, no schematic, no board**. 4-in-1 brushless ESC in the class of the Flywoo GOKU G55M (owner, 2026-12-28: same specifications, free choice of components, size that fits our drone best). The ST-only rule does not apply to this board. The 55 × 55 mm ESC 4-in-1 rev A is on hold: do not order it.

## 1. Requirements

| Item | GOKU G55M (shop data) | ACwing ESC Mini |
|---|---|---|
| Battery | 3–6S | 3–6S |
| Current per motor | 55 A "continuous", 60 A for 10 s | same short-time class; real continuous current in section 4 |
| Signal | DShot300 / 600 / 1200, PWM, bidirectional DShot | same, from AM32; DShot600 is the target, 1200 a bench test |
| PWM | 24–128 kHz | same range; 24–48 kHz recommended |
| Firmware | AM32 on AT32F421 | same: pins of the AM32 target `AT32DEV_F421` (groups AT_B and AT_045) |
| Telemetry, current | serial telemetry, current output | same; 15 mV/A as in the FC firmware plan |
| Size, mass | 44 × 40 mm, 15 g | **46 × 40 mm, corners cut by 5 mm**, 15 g goal |
| Holes | 30.5 × 30.5 mm, M3 | 30.5 × 30.5 mm, 4.0 mm for M3 grommets |
| FC link | pads and connector | JST-SH 8, **our order: VBAT, GND, CUR, TLM, M1–M4** |

## 2. Components

| Function | Part | Why |
|---|---|---|
| MCU, 4 × | AT32F421G8U7, QFN28 4 × 4, 120 MHz, 105 °C | same as the GOKU, AM32 supports it, large stock |
| Gate driver, 4 × | TI DRV8300DRGER, 4 × 4, 100 V, 0.75 / 1.5 A | bootstrap diodes inside, 125 °C, very large stock |
| MOSFET, 24 × | **Infineon BSC016N06NS, 60 V, 1.6 mΩ, 71 nC**, 5 × 6 | margin for the spikes at 6S; same land takes BSC010N04LS6 (40 V, 1.0 mΩ, 67 nC) |
| Gate supply 10 V and 3.3 V | 2 × TI LMR16006X, 60 V, 0.6 A | withstands the 42 V clamp of the TVS |
| Current sense | 2 × 0.3 mΩ on the positive side + TI INA240A3 (100 V/V) | 15 mV/A; offset 25 µV = 0.2 A |
| Protection | SMBJ26A TVS, ceramics at every half-bridge, 470 µF 35 V on the leads | the battery input is not protected against reversal |

3S is the lower limit: below about 9 V the gate supply is too low for this MOSFET.

## 3. Board

![Floor plan](ACwing_ESC_Mini_A_floorplan.png)

- High-side MOSFETs on the top, low-side right below them: shortest switching loop.
- Controllers and drivers in the centre band, motor pads on the front and rear edges, battery on the right, FC link on the left at v +3 … +13 (the Bluetooth free zone of the FC ends at v +6; the cable must turn to the front).
- The cut corners clear the four stack standoffs on 45 × 45 mm by 1.7 mm.
- 6 layers, 1.2–1.6 mm, inner copper 2 oz, board rules as for the other ACwing boards.

## 4. Current, calculated (`thermal_model.py`, 40 °C air, all four motors)

| Case | BSC016N06NS | BSC010N04LS6 |
|---|---|---|
| continuous, 85 °C, wash / closed stack, 6S | 12 / 8 A | 14 / 9 A |
| continuous, 105 °C, wash / closed stack, 6S | 15 / 10 A | 17 / 12 A |
| full throttle from 40 to 110 °C, 45 A | 11 s | 13 s |
| 55 A / 60 A | 7 s / 6 s | 8 s / 7 s |

- Mech B1 needs 6.9 A at 90 % throttle, 8.5 A at full throttle. In a closed stack the margin at 85 °C is small.
- The 10 s at 60 A of the GOKU are its maker's figure without conditions; this model gives 6–7 s from a warm start. Copper resistance is taken from another board: solve it again on the real layout.

## 5. Open points

1. Mechanics: ESC adapter for 30.5 × 30.5 mm (today 20 × 20 mm, board 33 × 46 mm); room for 40 mm front to rear; gap to the microSD socket of the FC with parts on both sides.
2. Lands of all new parts against their data sheets; Qgd, Qgs and Qrr of the MOSFETs are estimates.
3. AM32: own target name, 15 mV/A, dead time.
4. Mass: calculate after the layout, goal 15 g.

## Fit on Mech B1 (checked on the 3D model, 2026-12-28)

Heights above the frame plate: low-side parts from 3.2 mm, board 4.3 to 5.9 mm, FC connector up to 8.8 mm. The lowest part of the FC is at about 11 mm.

| Neighbour | Result |
|---|---|
| Four stack standoffs, 45 x 45 mm | clear by 1.7 mm |
| Battery plug and capacitor | 4 mm or more to the right |
| **ELRS receiver, 20 x 13 mm** | **overlaps the front edge by 1.2 mm, its cable tie by 2.4 mm: move the receiver at least 2.5 mm forward, with a new tie slot in the plate** |
| ESC adapter (P7) | new part, 45 x 45 to 30.5 x 30.5 mm; no ring needed below the MOSFETs |

Nothing has been printed or measured.
