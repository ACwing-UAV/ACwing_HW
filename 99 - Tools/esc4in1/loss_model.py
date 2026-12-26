"""Loss estimate of the ACwing ESC 4-in-1, six-step drive with complementary PWM. Nothing here is measured.

Motor current at part throttle: I_phase = I_full * d^2 (propeller load), battery current = d * I_phase.
MOSFET data: ST data sheets, maximum on-resistance, typical charges. Estimated, not read in a data sheet: Qoss of STL220N6F7,
Qoss and Qrr of STL140N6F7, Qgs and Qrr of STL130N6LF7, Qrr of STL320N4LF8 (they move the result by less than 1 W per board).
"""
HOT = 1.5                       # on-resistance at about 110 C against 25 C (typical curve value, to be checked per part)
T_DEAD, VF = 310e-9, 0.9        # dead time per edge with an own AM32 target (DEAD_TIME 20 at 64 MHz); stock targets: 60 = 0.94 us
R_SUPPLY = {1: 1.09e-3, 2: 0.80e-3}      # battery path of the routed board, solved by dc_check.py: all layers 1 oz, or In2 and In3 with 2 oz
R_PHASE = {1: 2.0e-3, 2: 1.33e-3}        # copper of two phases in series, per motor
R_SHUNT = 0.15e-3
# name: (Vds, Rds max mOhm, Qg nC, Qgd nC, Qgs nC, Qoss nC, Qrr nC)
FETS = {'STL220N6F7   60 V std': (60, 1.4, 98, 28, 38, 90, 103), 'STL160N6LF7  60 V logic': (60, 2.5, 63, 14, 12, 64, 40),
        'STL140N6F7   60 V std': (60, 2.8, 55, 18, 19, 60, 60), 'STL130N6LF7  60 V logic': (60, 4.8, 36, 9.2, 8, 37, 30),
        'STL320N4LF8  40 V logic': (40, 0.8, 95, 6.9, 20, 102, 60)}


def channel(fet, i_full, d, vbat, f, ig, oz=1):
    _, r, qg, qgd, qgs, qoss, qrr = fet
    i = i_full * d * d
    cond = (2 * r * 1e-3 * HOT + R_PHASE[oz]) * i * i
    if d >= 0.999:
        return cond, 0.0
    t = (qgd + 0.4 * qgs) * 1e-9 / ig
    sw = vbat * i * t * f + vbat * (qoss + qrr) * 1e-9 * f + 2 * T_DEAD * VF * i * f + 2 * qg * 1e-9 * vbat * f
    return cond, sw


def copper(i_board, oz=1):
    return R_SUPPLY[oz] * i_board ** 2


def board(fet, i_full, vbat, f, ig=0.45, oz=1):      # worst throttle for the whole board
    def at(d):
        i_batt = 4 * i_full * d ** 3
        return 4 * sum(channel(fet, i_full, d, vbat, f, ig, oz)) + R_SHUNT * i_batt ** 2 + copper(i_batt, oz)
    return max(at(d / 100) for d in range(30, 101, 2))


def current_for(fet, watts, vbat, f, oz=1):
    lo, hi = 1.0, 80.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if board(fet, mid, vbat, f, oz=oz) < watts else (lo, mid)
    return lo


if __name__ == '__main__':
    A, B = FETS['STL160N6LF7  60 V logic'], FETS['STL320N4LF8  40 V logic']
    print('== whole board, 25 A per motor, 6S, worst throttle: MOSFET + shunt + copper [W]')
    for name, fet in FETS.items():
        print('  %-24s' % name, ' | '.join('%s %2.0f kHz %.0f' % (lab, f / 1e3, board(fet, 25, 25.2, f, oz=oz)) for lab, oz in (('1 oz', 1), ('In2+In3 2 oz', 2)) for f in (24e3, 48e3)))
    print('== continuous current per motor, all four channels, 6S, board 60 K above the air, both faces: h 25 (weak air) and 45 W/m2K (propeller wash)')
    for name, fet in (('STL160N6LF7', A), ('STL320N4LF8', B)):
        for h in (25, 45):
            w = h * 2 * 0.055 ** 2 * 60
            print('  %-12s h %d, %.0f W:' % (name, h, w), ' | '.join('%s %2.0f kHz %.0f A' % (lab, f / 1e3, current_for(fet, w, 25.2, f, oz)) for lab, oz in (('1 oz', 1), ('2 oz', 2)) for f in (24e3, 48e3)))
    print('== 45 A full throttle, 1 oz: %.0f W (60 V), %.0f W (40 V)' % tuple(4 * channel(x, 45, 1, 25.2, 48e3, 0.45)[0] + R_SHUNT * 180 ** 2 + copper(180) for x in (A, B)))
    print('== Mech B1, 4S 16.8 V, 48 kHz, STL160N6LF7, 8.5 A at full throttle')
    for dead in (310e-9, 940e-9):
        T_DEAD = dead
        print('  dead time %.0f ns:' % (dead * 1e9), ' | '.join('%s %.1f W' % (lab, 4 * sum(channel(A, 8.49, d, 16.8, 48e3, 0.45)) + (R_SHUNT + R_SUPPLY[1]) * (4 * 8.49 * d ** 3) ** 2) for d, lab in ((.9, '90 %'), (.8, '80 %'), (.42, 'hover'))),
              '| 25 A per motor, 6S: %.0f W' % board(A, 25, 25.2, 48e3))
    r_loop = 2 * (0.08 * 0.213 + 2 * 0.015)
    print('== current sense 15 mV/A, full scale 220 A, offset 0.2 mV = 1.3 A; ground loop through the FC: 0.2 mOhm of difference between the battery leads at 100 A = 20 mV over %.0f mOhm = %.2f A' % (r_loop * 1e3, 0.02 / r_loop))
