"""Electrical figures of the specification (calculated, not measured)."""
qg, qgd, vpl, rg = 71e-9, 13e-9, 4.3, 1.9; vg = 10.02; vd = .85
print('gate supply %.2f V, 3.3 V rail %.3f V' % (.765 * (1 + 121 / 10), .765 * (1 + 33.2 / 10)))
for R in (0, 2.2, 3.3, 4.7):
    on = min(.75, (vg - vd - vpl) / (R + rg + (vg - vd) / .75 * .6)); off = min(1.5, vpl / (R + rg + vg / 1.5 * .5)); q = qgd * 25.2 / 30
    print('R %.1f: turn-on %.2f A, %.0f ns, %.2f V/ns | turn-off %.2f A, %.0f ns, %.2f V/ns (DRV8300D limit 2 V/ns)' % (R, on, q / on * 1e9, 25.2 / (q / on) / 1e9, off, q / off * 1e9, 25.2 / (q / off) / 1e9))
print('bootstrap 220 nF (about 150 nF at 9 V): ripple %.2f V typ, %.2f V max; GVDD 4.7 uF + 22 uF' % (71e-9 / 150e-9, 95e-9 / 150e-9))
for v in (9, 12.6, 25.2, 30, 42.1): x = v / 11; print('%.1f V -> divider %.2f V' % (v, x), end='; ')
print('\ncurrent: 10 mV/A, 3.15 V at 315 A, offset 25 uV = %.2f A, shunts at 48 / 100 / 200 A: %s W together' % (25e-6 / .10e-3, [round(.10e-3 * i * i, 2) for i in (48, 100, 200)]))
print('10 V load: 12 MOSFETs-pairs worst case, 24 x Qg x f = %.0f mA at 48 kHz, %.0f mA at 128 kHz' % (24 * qg * 48e3 * 1e3, 24 * qg * 128e3 * 1e3))
for vo, L in ((10.02, 33e-6), (3.3, 33e-6)): print('ripple at %.1f V: %.2f A' % (vo, (25.2 - vo) * vo / 25.2 / L / 700e3))
print('3S at 9 V: gate about %.1f V minus boot diode %.2f V' % (9 * .96 - .3, vd))
