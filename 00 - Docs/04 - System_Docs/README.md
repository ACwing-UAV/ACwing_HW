# ACwing – system documents

**Project:** ACwing · **Author:** Andrea Cirillo · **Overview:** [repository README](../../Readme.md)

What concerns the whole drone rather than one board.

![ESC and FC as they are mounted](ACwing_stack.jpg)

*ESC and FC with 12 mm standoffs. The cable goes pin 1 to pin 1 from the right edge of the ESC to the front edge of the FC; the negative battery lead passes under its plug and is twisted with the positive one. The 470 µF capacitor and the plug locks are not drawn.*

## Current

| File | What |
|---|---|
| [`ACwing_boards_index.md`](ACwing_boards_index.md) | **which boards are current, which are archived** |
| [`ACwing_production_review_2026-12-31.md`](ACwing_production_review_2026-12-31.md) | **review before the order**: changes, where to order, wiring rules, test plan T1–T14 |
| [`ACwing_revA_HANDOVER_FW.md`](ACwing_revA_HANDOVER_FW.md) | handover to the firmware, with [`ACwing_FW_current_bias.patch`](ACwing_FW_current_bias.patch) |
| [`ACwing_revA_HANDOVER_MECH.md`](ACwing_revA_HANDOVER_MECH.md) | handover to the mechanics: stack, cable, zones to keep free |
| [`ACwing_cross_check_2026-12-31.md`](ACwing_cross_check_2026-12-31.md) | electronics, mechanics and firmware compared |
| [`ACwing_board_rules.md`](ACwing_board_rules.md) | layout and artwork rules of all boards, measured values, how to check them |
| [`ACwing_Indoor_Control_HANDOVER_APP_FW.md`](ACwing_Indoor_Control_HANDOVER_APP_FW.md) | indoor flight over Bluetooth only: requirements and tests for the app and the firmware |

## History

| File | What |
|---|---|
| [`ACwing_frame_B1_mechanical_handover.md`](ACwing_frame_B1_mechanical_handover.md) | first handover for the frame Mech B1. Still the source for motors, masses and limits; the boards in it are archived |
| [`ACwing_B1_electronics_reply_and_plan.md`](ACwing_B1_electronics_reply_and_plan.md) | reply to the first design of Mech B1 |
| [`ACwing_mechanical_handoff.md`](ACwing_mechanical_handoff.md) and the two [preliminary](ACwing_frame_preliminary_draft_mechanical_answer.md) [draft](ACwing_frame_preliminary_draft_electronics_reply.md) documents | design logs of the 1S drone (Mech A1) |

The 3D page and the picture of the 1S stack are in the [archive](../../90%20-%20Archive/README.md).
