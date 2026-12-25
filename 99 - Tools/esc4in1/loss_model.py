"""Loss estimate of the ACwing ESC 4-in-1, six-step drive with complementary PWM. Nothing here is measured.

Motor current at part throttle: I_phase = I_full * d^2 (propeller load), battery current = d * I_phase.
MOSFET data: ST data sheets, maximum on-resistance, typical charges. Estimated, not read in a data sheet: Qoss of STL220N6F7,
Qoss and Qrr of STL140N6F7, Qgs and Qrr of STL130N6LF7, Qrr of STL320N4LF8 (they move the result by less than 1 W per board).
"""
HOT = 1.5                       # on-resistance at about 110 C against 25 C (typical curve value, to be checked per part)
T_DEAD, VF = 100e-9, 0.9        # dead time per edge, body diode
RSQ = 0.49e-3                   # one square of 1 oz copper at 20 C
R_SHUNT = 0.15e-3
# name: (Vds, Rds max mOhm, Qg nC, Qgd nC, Qgs nC, Qoss nC, Qrr nC)
FETS = {'STL220N6F7   60 V std': (60, 1.4, 98, 28, 38, 90, 103), 'STL160N6LF7  60 V logic': (60, 2.5, 63, 14, 12, 64, 40),
        'STL140N6F7   60 V std': (60, 2.8, 55, 18, 19, 60, 60), 'STL130N6LF7  60 V logic': (60, 4.8, 36, 9.2, 8, 37, 30),
        'STL320N4LF8  40 V logic': (40, 0.8, 95, 6.9, 20, 102, 60)}


def channel(fet, i_full, d, vbat, f, ig):
    _, r, qg, qgd, qgs, qoss, qrr = fet
    i = i_full * d * d
    cond = 2 * r * 1e-3 * HOT * i * i
    if d >= 0.999:
        return cond, 0.0
    t = (qgd + 0.4 * qgs) * 1e-9 / ig
    sw = vbat * i * t * f + vbat * (qoss + qrr) * 1e-9 * f + 2 * T_DEAD * VF * i * f + 2 * qg * 1e-9 * vbat * f
    return cond, sw


def copper(i_board, oz_layers):     # one net pair (VBAT and GND), about 0.35 square each with the current spreading to four channels
    return 2 * 0.35 * RSQ / oz_layers * 1.3 * i_board ** 2


def board(fet, i_full, vbat, f, ig=0.45, oz_layers=2):      # worst throttle for the whole board
    def at(d):
        i_batt = 4 * i_full * d ** 3
        return 4 * sum(channel(fet, i_full, d, vbat, f, ig)) + R_SHUNT * i_batt ** 2 + copper(i_batt, oz_layers)
    return max(at(d / 100) for d in range(30, 101, 2))


def current_for(fet, watts, vbat, f):
    lo, hi = 1.0, 80.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if board(fet, mid, vbat, f) < watts else (lo, mid)
    return lo


if __name__ == '__main__':
    for ig in (0.3, 0.6):
        print('== per channel, 6S 25.2 V, 48 kHz, gate current %.1f A: conduction + switching [W]' % ig)
        for name, fet in FETS.items():
            row = ['%s %4.2f+%4.2f' % (lab, *channel(fet, i, d, 25.2, 48e3, ig)) for lab, i, d in (('25A full', 25, 1), ('25A d=0.9', 25, .9), ('25A d=0.7', 25, .7), ('8.5A d=0.42', 8.5, .42), ('45A full', 45, 1))]
            print('  %-24s %s' % (name, ' | '.join(row)))
    print('== whole board, 25 A per motor, 6S: worst throttle, MOSFET + shunt + copper (2 oz: 4 oz per net; 1 oz: 2 oz per net)')
    for name, fet in FETS.items():
        for f in (24e3, 48e3):
            worst = max((4 * sum(channel(fet, 25, d / 100, 25.2, f, 0.45)) + R_SHUNT * (100 * (d / 100) ** 3) ** 2 + copper(100 * (d / 100) ** 3, 4), d) for d in range(30, 101, 2))
            full = 4 * channel(fet, 25, 1, 25.2, f, 0.45)[0]
            print('  %-24s %2.0f kHz: worst %.1f W at %d %% throttle | full throttle: MOSFET %.1f + shunt %.1f + copper %.1f (2 oz) or %.1f (1 oz)' % (name, f / 1e3, *worst, full, R_SHUNT * 1e4, copper(100, 4), copper(100, 2)))
    fet = FETS['STL160N6LF7  60 V logic']
    print('== Mech B1, 4S 16.8 V, 48 kHz, STL160N6LF7')
    for d, lab in ((1, '100 %'), (.9, '90 %'), (.8, '80 %'), (.42, 'hover')):
        print('  %-6s %.2f W' % (lab, 4 * sum(channel(fet, 8.49, d, 16.8, 48e3, 0.45)) + (R_SHUNT * (4 * 8.49 * d ** 3) ** 2)))
    print('== current sense, 0.15 mOhm (2 x 0.3 in parallel) and gain 100: %.0f mV/A, full scale %.0f A, offset 0.2 mV = %.1f A' % (0.15 * 100, 3300 / 15, 0.2 / 0.15))
    r_loop = 2 * (0.08 * 0.213 + 2 * 0.015)
    print('== ground loop through the FC: 0.2 mOhm of difference between the battery leads at 100 A = 20 mV over %.0f mOhm = %.2f A in the FC ground' % (r_loop * 1e3, 0.02 / r_loop))
    print('== continuous current per motor, all four channels, 6S, for a board 60 K above the air; both faces, 55 x 55 mm, h = 25 (weak air) and 45 W/m2K (propeller wash)')
    for name in ('STL160N6LF7  60 V logic', 'STL320N4LF8  40 V logic'):
        for h in (25, 45):
            w = h * 2 * 0.055 ** 2 * 60
            print('  %-24s h %d: %.1f W -> %.0f A at 48 kHz, %.0f A at 24 kHz' % (name, h, w, current_for(FETS[name], w, 25.2, 48e3), current_for(FETS[name], w, 25.2, 24e3)))
    for name in ('STL160N6LF7  60 V logic', 'STL320N4LF8  40 V logic'):
        print('  %-24s 25 A, 1 oz x 2 layers per net: %.1f W (48 kHz), %.1f W (24 kHz); 45 A full throttle: %.0f W' % (name, board(FETS[name], 25, 25.2, 48e3), board(FETS[name], 25, 25.2, 24e3),
              4 * channel(FETS[name], 45, 1, 25.2, 48e3, 0.45)[0] + R_SHUNT * 180 ** 2 + copper(180, 2)))
