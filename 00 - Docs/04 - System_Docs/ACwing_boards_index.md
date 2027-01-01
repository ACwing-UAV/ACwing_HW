# ACwing boards – what is current, what is archived (2026-12-31)

## Current family, all rev A

| Board | Size, holes | Layers | State | Specification |
|---|---|---|---|---|
| FC | 46 × 46 mm, 30.5 × 30.5 | 4 | ready for a prototype lot, not built | `ACwing_FC_spec.md` |
| ESC 4-in-1 | 46 × 44 mm, 30.5 × 30.5 | 6, for JLCPCB | ready for a quotation: JLCPCB must confirm the stack-up; not built | `ACwing_ESC_spec.md` |
| GPS and compass | 50 × 50 mm, 30.5 × 30.5 | 2 | ready for a prototype lot, not built | `ACwing_GPS_spec.md` |
| Optical flow | 21 × 25 mm | 2 | ready for a prototype lot, not built | `03 - FLOW_Docs/README.md` |

**Cross-check of electronics, mechanics and firmware:** [2026-12-31](ACwing_cross_check_2026-12-31.md): what to do before the first flight.

**Production review:** [2026-12-31](ACwing_production_review_2026-12-31.md): changes, choice of the maker, test plan.

**Production files:** folders `ACwing_…_production`, start with the order notes. ESC for JLCPCB; FC, GPS and Flow for PCBWay and JLCPCB. For quotation and a prototype lot; no production without a written release.

![The four boards](ACwing_family.jpg)

## Archived: do not order, do not design against them

| Board | Replaced by |
|---|---|
| FC rev A and rev B (55 × 55 mm) | FC 46 × 46 mm |
| ESC 4-in-1 55 × 55 mm (45 × 45 holes) | ESC 46 × 44 mm |
| ESC 1S | nothing: set aside, can be taken up again |
| GPS rev A, rev B, rev C at 55 × 55 mm | GPS 50 × 50 mm |

Files: `90 - Archive` in the hardware repository; commit [`9466735`](https://github.com/ACwing-UAV/ACwing_HW/tree/9466735) = state before the move.

## Still written for the old boards

- Frame handover and plan for Mech B1 (`ACwing_frame_B1_mechanical_handover.md`, `ACwing_B1_electronics_reply_and_plan.md`): FC 55 × 55 mm, holes 45 × 45 mm. The mechanics needs the new handover [`ACwing_revA_HANDOVER_MECH.md`](ACwing_revA_HANDOVER_MECH.md), an adapter 45 to 30.5 mm and GPS holes on 30.5 mm.
- Firmware: see [`ACwing_revA_HANDOVER_FW.md`](ACwing_revA_HANDOVER_FW.md).
