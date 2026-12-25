"""Back side, seen from the top (u mirrored on the board): areas of the artwork. No via and no track there."""
PADS_V = 5.65                                                                      # row of the test pads, names 1.4 mm below
LOGO = (0, -2.4, 7.0)                                                             # centre u, v and height
INK = [(-4.35, -6.1, 4.35, 1.3), (-6.2, -11.6, 6.2, -8.6)]                       # logo; title and data line
LABELS = [(u - .92, PADS_V - 1.85, u + .92, PADS_V - .95) for u in (5.08, 2.54, 0, -2.54, -5.08)] + [b for u in (-6.3, 6.3) for b in ((u - 2.25, 7.3, u + 2.25, 9.75), (u - 2.5, 9.95, u + 2.5, 11.5))] + [(-1.65, 9.3, 1.65, 12.0)]   # pad names, connector blocks, chevrons (last)
TOP = [(-2.4, 10.6, 2.4, 12.0), (-1.3, -11.8, 1.3, -9.7)] + [(j * 6.3 + p - .5, 4.3, j * 6.3 + p + .5, 6.1) for j in (-1, 1) for p in (-1.5, -.5, .5, 1.5)]    # tag, chevrons, pin names
