"""Controller pins of the four channels against the AM32 source (target AT32DEV_F421), driver inputs and motor numbers. usage: check_pins.py [targets.h]"""
import re, sys
import design as d
t = open(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/am32-firmware/am32/Inc/targets.h').read()
def grp(name):
    i = t.index('#ifdef %s\n' % name); depth, out = 0, []
    for ln in t[i:].split('\n'):
        depth += ln.startswith('#if'); depth -= ln.startswith('#endif'); out.append(ln)
        if depth == 0: return '\n'.join(out)
T = grp('AT32DEV_F421'); g = lambda s, k: re.search(r'#define\s+%s\s+(\S+)' % k, s)[1]
AT = grp(re.search(r'HARDWARE_GROUP_AT_[A-Z]\b', T)[0]); CO = grp(re.search(r'HARDWARE_GROUP_AT_\d+', T)[0]); want = {}
for x in 'ABC':
    for s, h in (('LOW', 'L'), ('HIGH', 'H')): want['P%s%s' % (g(AT, 'PHASE_%s_GPIO_PORT_%s' % (x, s))[-1], g(AT, 'PHASE_%s_GPIO_%s' % (x, s)).split('_')[-1])] = h + x
    want[re.search(r'PHASE_%s_COMP\s+\S+\s*//\s*(pa\d+)' % x, CO)[1].upper()] = 'B' + x
want['PA1'] = 'BN'; want['P%s%s' % (g(AT, 'INPUT_PIN_PORT')[-1], g(AT, 'INPUT_PIN').split('_')[-1])] = 'M'; want['PA' + g(T, 'CURRENT_ADC_PIN').split('_')[-1]] = 'CUR'; want['PA' + g(T, 'VOLTAGE_ADC_PIN').split('_')[-1]] = 'VSNS'
want['PB6'] = 'TLM'; want['PA13'] = 'SWDIO'; want['PA14'] = 'SWCLK'                       # serial telemetry: Mcu/f421/Src/serial_telemetry.c, USART1 on PB6
bad = 0
for k in range(1, 5):
    p = d.PARTS['U%d1' % k]; have = {p['names'][q]: n for q, n in p['pins'].items() if n}
    for q, n in want.items():
        w = n if n in ('CUR', 'VSNS', 'TLM') else n + str(k)
        if have.get(q) != w: print('WRONG', p['ref'], q, have.get(q), w); bad += 1
    extra = {q: n for q, n in have.items() if q not in want and n not in ('GND', '3V3') and not n.startswith('NRST')}; bad += len(extra); print(p['ref'], 'compared', len(want), 'extra', extra)
    q = d.PARTS['U%d2' % k]; have = {q['names'][z]: n for z, n in q['pins'].items()}
    for x in 'ABC':
        for a, b in (('INH' + x, 'H'), ('INL' + x, 'L')): bad += have[a] != '%s%s%d' % (b, x, k)
        bad += have['SH' + x] != 'M%d%s' % (k, x) or have['GH' + x] != 'DH%s%d' % (x, k) or have['GL' + x] != 'DL%s%d' % (x, k)
    bad += d.PARTS['J1']['pins'][str(4 + k)] != 'M%d' % k
print('AM32 pin errors:', bad); sys.exit(bool(bad))
