# Effect of the FC–ESC link on the Bluetooth antenna

Wire-grid model (NEC2, `pip install PyNEC`): ground planes of FC and ESC, 13.5 mm apart, a short loaded antenna at the left edge of the FC, battery leads, and three wires in place of the eight of the link. `python3 link_model.py` compares the places of the connector, `python3 sensitivity.py` varies the assumptions.

Loss against the same stack without the link, dB (2026-12-31):

| Place of J1 on the ESC | mean over all directions | weakest 10 % of the directions near the horizon |
|---|---|---|
| left edge, top (first layout), wires at the same level | 0.1 gain | −2.1 (−3.8 in the worst variation) |
| left edge, top, wires led below the ESC | 0.1 gain | −1.5 |
| left edge, bottom | −0.3 | −2.2 |
| **right edge, between the battery pads (chosen)** | −0.2 | +0.5 |

Cutting the ESC copper back in the antenna zone changes less than 0.3 dB.

**Limits:** the antenna is a stand-in for the one inside the STM32WB5MMG, whose geometry ST does not publish; motor wires, frame, battery and a person near the drone are missing. Differences between the places are usable, absolute values are not. One run without battery leads showed how much a long wire counts: 7 dB in the weak directions. Measure the signal strength on the first stack.
