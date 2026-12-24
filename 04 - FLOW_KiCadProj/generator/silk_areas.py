"""Back side, seen from the top (u mirrored on the board): areas of the artwork. No via and no track there."""
LOGO = (0, -1.0, 7.0)                                                             # centre u, v and height
INK = [(-4.35, -4.7, 4.35, 2.7), (-6.2, -11.6, 6.2, -8.6)]                       # logo; title and data line
LABELS = [(u - .95, 6.55, u + .95, 7.7) for u in (5.08, 2.54, 0, -2.54, -5.08)] + [(-1.65, 9.55, 1.65, 12.0)]   # pad names, chevrons
TOP = [(-2.4, 10.6, 2.4, 12.0), (-1.3, -11.8, 1.3, -9.7)] + [(j * 6.3 + p - .5, 4.3, j * 6.3 + p + .5, 6.1) for j in (-1, 1) for p in (-1.5, -.5, .5, 1.5)]    # tag, chevrons, pin names
