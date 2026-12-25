"""Propulsion estimate for Mech B1: T-Motor F1404 2900 KV on 4S, from the maker's bench table (about 16.8 V, no frame, no guards).

Below 50 % throttle the table has no data: power is extrapolated as P = k * T^b, with b fitted on the low rows (optimistic, "lo")
and with b = 1.25 for the growing share of the no-load losses (pessimistic, "hi").
"""
import math

TABLE = {   # throttle %: (current A, rpm, thrust g)
    'HQ 3520-3 (3.5")': {50: (1.96, 16954, 137.2), 55: (2.42, 18273, 158.88), 60: (2.92, 19408, 181.41), 65: (3.45, 20554, 201.38), 70: (4.10, 21611, 225.94),
                         75: (4.76, 22663, 250.33), 80: (5.48, 23645, 272.03), 85: (6.18, 24486, 291.77), 90: (6.90, 25303, 310.66), 100: (8.49, 26739, 350.22)},
    'GF 3028-3 (3")': {50: (1.49, 18626, 101.14), 55: (1.81, 20037, 116.37), 60: (2.16, 21386, 133.92), 65: (2.55, 22764, 152.76), 70: (3.0, 24257, 170.61),
                       75: (3.45, 25447, 188.96), 80: (3.93, 26608, 209.26), 85: (4.49, 27892, 230.6), 90: (5.10, 29113, 253.06), 100: (6.38, 31327, 294.98)}}
VOLT, PACK_WH, USED = 16.77, 0.55 * 14.8, 0.80
ELECTRONICS = (2.5, 4.0)                 # W, FC with sensors and radio
PACK_LOSS = 0.02                         # share of the energy lost in pack and leads at hover current

for name, t in TABLE.items():
    low = [t[k] for k in (50, 55, 60, 65)]
    x = [math.log(r[2]) for r in low]
    y = [math.log(r[0] * VOLT) for r in low]
    mx, my = sum(x) / 4, sum(y) / 4
    b = sum((p - mx) * (q - my) for p, q in zip(x, y)) / sum((p - mx) ** 2 for p in x)
    p50, t50, n50 = t[50][0] * VOLT, t[50][2], t[50][1]
    print('==', name, 'fitted exponent %.2f' % b)
    for mass, extra, label in ((243, 1.0, 'outdoor'), (244, 1.0, 'indoor'), (244, 1.10, 'indoor, guards +10 % power')):
        th = mass / 4
        lo, hi = p50 * (th / t50) ** b * extra, p50 * (th / t50) ** 1.25 * extra
        time = [60 * PACK_WH * USED * (1 - PACK_LOSS) / (4 * p + e) for p, e in ((lo, ELECTRONICS[0]), (hi, ELECTRONICS[1]))]
        n = n50 * math.sqrt(th / t50)
        print('  %-28s %d g: %.0f g/motor = %.0f %% | %.1f-%.1f W/motor, pack %.1f-%.1f A | %.0f rpm = %.0f Hz, blades %.0f Hz | T/W %.1f | %.1f-%.1f min' % (
            label, mass, th, 100 * th / t[100][2], lo, hi, (4 * lo + ELECTRONICS[0]) / 15.2, (4 * hi + ELECTRONICS[1]) / 15.2, n, n / 60, n / 20, 4 * t[100][2] / mass, time[1], time[0]))
    for thr in (70, 75, 80, 85, 90, 100):
        i = t[thr][0]
        loss = [4 * (2 * r * 1.5 * i * i + 0.5 * 16.8 * i * 60e-9 * 48e3 + 2 * 0.8 * i * 1e-6 * 48e3 * 0.5) + 0.25e-3 * (4 * i) ** 2 for r in (1.4e-3, 3e-3)]
        print('  throttle %3d %%: %.1f A/motor, pack %.1f A = %.0f C, thrust %.0f g, T/W %.1f, ESC loss %.1f-%.1f W' % (thr, i, 4 * i, 4 * i / .55, 4 * t[thr][2], 4 * t[thr][2] / 243, *loss))
print('corner: motor radius 85.5 - propeller 44.45 - board corner 37.4 = %.2f mm; between propellers %.1f mm' % (85.5 - 44.45 - 37.4, 85.5 * math.sqrt(2) - 88.9))
