# Archive

Boards that are no longer developed (owner's decision, 2026-12-30). None of them was ever built. The current family is in the main folder: FC, ESC, GPS, Flow, all rev A.

| Folder | Board | Replaced by |
|---|---|---|
| `FC_A_KiCadProj` | FC 40 × 40 mm, STM32WB55, 1S–6S | FC |
| `FC_B_KiCadProj` | FC 55 × 55 mm, STM32H743 | FC (same circuit, 46 × 46 mm) |
| `ESC_1S_KiCadProj` | ESC 1S 40 × 40 mm, four brushed motors | none; works with the FC 40 × 40 mm, the present FC starts at 2S |
| `ESC_4in1_KiCadProj` | ESC 4-in-1 55 × 55 mm. **Do not order: known defects** (no thermal vias below the drivers, wrong board thickness, driver out of stock) | ESC |
| `GPS_A_B_KiCadProj` | GPS rev A (30 × 30 mm, u-blox) and rev B (40 × 40 mm, Teseo) | GPS |

Documents: `00 - Docs`; there also `Stack_1S` (3D page and picture of ESC 1S, FC A and GPS B) and `ESC_first_draft` (floor plan of the present ESC before its layout). Boards and schematics open in KiCad as they are. The generator scripts expect the old folder places: to run one, check out the commit [`9466735`](https://github.com/ACwing-UAV/ACwing_HW/tree/9466735), the last one before the move. Two parts are still read by the current generators: the libraries of `FC_A`, `FC_B` and `GPS_A_B`, and the placement of `FC_B`.
