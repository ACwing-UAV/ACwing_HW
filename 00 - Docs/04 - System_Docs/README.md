# ACwing – system documents

**Project:** ACwing · **Author:** Andrea Cirillo · **Overview:** [repository README](../../Readme.md)

Documents that concern the whole drone rather than one board: the interface between the electronics and the frame,
and the stack check of the boards with all connectors mated.

![ACwing stack](ACwing_stack_3D.png)

| File | What |
|---|---|
| [`ACwing_boards_index.md`](ACwing_boards_index.md) | **which boards are current, which are archived** |
| [`ACwing_board_rules.md`](ACwing_board_rules.md) | **layout and artwork rules of all boards** for PCBWay, measured values, how to check them |
| [`ACwing_frame_B1_mechanical_handover.md`](ACwing_frame_B1_mechanical_handover.md) | **new brushless frame**: handover to the mechanical design (FC rev B, ESC 4-in-1, 45 × 45 mm stack, below 250 g) |
| [`ACwing_B1_electronics_reply_and_plan.md`](ACwing_B1_electronics_reply_and_plan.md) | reply to the first design of Mech B1, requests to the mechanics, plan to the first flight |
| [`ACwing_Indoor_Control_HANDOVER_APP_FW.md`](ACwing_Indoor_Control_HANDOVER_APP_FW.md) | **indoor flight over Bluetooth only**: requirements and tests for the app and the firmware |
| [`ACwing_mechanical_handoff.md`](ACwing_mechanical_handoff.md) | electronics → frame handoff: hole patterns, stack heights, board outlines, connectors, cables, keep-outs (started with FC draft E, updated through the rev A boards) |
| [`ACwing_frame_preliminary_draft_mechanical_answer.md`](ACwing_frame_preliminary_draft_mechanical_answer.md) | mechanical answer on the preliminary draft frame: stack hardware, cables wire by wire, flow board mounting, vibration, weight budget |
| [`ACwing_frame_preliminary_draft_electronics_reply.md`](ACwing_frame_preliminary_draft_electronics_reply.md) | electronics reply: checks confirmed, non-magnetic stack screws requested |
| `ACwing_stack_check.html` + `stack_data.js` | interactive 3D stack check (ESC 1S A + FC A + GPS, 6 mm FC → GPS gap): download both files and open the page in a browser. Board data of 2026-11-08 (KiCad 10.0.6): 1.0 mm boards, 45° routing, ESC A link at the front-left, ESC J1 at the FC J2 edge distance, ESC battery pads across the rear-left corner. Board models regenerated on 2026-11-12 with the silkscreen connector pin names (check rerun: same 195 objects and 20 findings). **2026-12-22:** 3D models replaced with the current ESC 1S A, FC A and GPS rev B (`step_mesh.py`, `build_page_data.py`); the clearance findings are still those of the 2026-11-12 check with GPS rev A (`stack_check.py` needs KiCad's pcbnew Python module, not available here) |
| `ACwing_stack_3D.png` | render of the stack, regenerated 2026-12-22 from the current boards: **ESC 1S A + FC A + GPS B** (blue mask, PCBWay spacing revision, vias out of SMD pads); Blender Cycles from the KiCad GLB exports (`99 - Tools/outputs/render_stack.py`, `compose_stack.py`), 1.0 mm boards: ESC A cable straight at the front-left, Qwiic FC J3 → GPS B J1 at the front-right corner |

> The handoff and the two preliminary-draft frame documents are design logs from before the release: their *draft*
> letters are internal iterations, never manufactured. All current boards are rev A. The released mechanics is
> **Mech A1** (frame A1 + battery trays) in [ACwing_Mechs](https://github.com/ACwing-UAV/ACwing_Mechs).

## Baseline configuration (2026-10-19)

The 1S mini drone flies indoor: **ESC 1S rev A + FC rev A + Flow rev A**, no GPS board. The GPS board is the outdoor
extension and can be fitted on the same 20 × 20 stack (6 mm above the FC). Larger drones replace the ESC 1S with
commercial 4-in-1 ESCs on the same FC cable.
