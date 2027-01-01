"""ACwing ESC rev A (46 x 44 mm) - circuit description (single source for schematic, BoM and checks).

part(ref, kind, value, footprint, {pin: net}, mpn=..., note=...); a net of None is a no-connect pin.
Channel k drives motor Mk: M1 rear right, M2 front right, M3 rear left, M4 front left (motor order of the flight controller).
Part numbers of a channel start with its number: U11 = MCU of channel 1, U12 = its driver, Q21 = first MOSFET of channel 2.
"""
import json, os
G, V3, VG, VB, VI = 'GND', '3V3', 'V10', 'VBAT', 'VBAT_IN'
C04, C06, C08, R04 = 'C_0402_1005Metric', 'C_0603_1608Metric', 'C_0805_2012Metric', 'R_0402_1005Metric'
FET = 'PG-TDSON-8'
RA4 = 'R_Array_Convex_4x0402'
SHEETS, PARTS = [], {}
VAR = os.environ.get('VAR', '')                                                    # layout study: g = no resistors at the low-side gates, s = small capacitors 0201, t = programming pads outside the channel
C02 = 'C_0201_0603Metric' if 's' in VAR else 'C_0402_1005Metric'
_o = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'order.json'); ORDER = json.load(open(_o)) if os.path.exists(_o) else {'1': 'ABC-', '2': 'ABC-', '3': 'ABC-'}      # which element of the arrays 22k, 2.2k, 10k serves which phase (chosen by the layout)


def sheet(name): SHEETS.append((name, []))
def block(title): SHEETS[-1][1].append((title, []))


def part(ref, kind, value, fp, pins, mpn='', lcsc='', note='', names=None, dnp=False):
    assert ref not in PARTS, ref
    PARTS[ref] = dict(ref=ref, kind=kind, value=value, fp=fp, pins={str(k): v for k, v in pins.items()}, mpn=mpn, lcsc=lcsc, note=note, names=names or {}, dnp=dnp)
    SHEETS[-1][1][-1][1].append(PARTS[ref])


def R(ref, value, a, b=G, fp=R04, **kw): part(ref, 'R', value, fp, {1: a, 2: b}, **kw)
def C(ref, value, a, b=G, fp=C04, **kw): part(ref, 'C', value, fp, {1: a, 2: b}, **kw)
def ic(ref, value, fp, table, **kw): part(ref, 'IC', value, fp, {k: v[1] for k, v in table.items()}, names={str(k): v[0] for k, v in table.items()}, **kw)


def fet(ref, gate, source, drain, **kw):
    part(ref, 'FET', 'ISC009N06NM6', FET, {1: source, 2: source, 3: source, 4: gate, 5: drain}, mpn='ISC009N06NM6ATMA1', lcsc='C43317107', names={'1': 'S', '2': 'S', '3': 'S', '4': 'G', '5': 'D'}, **kw)


def buck(u, k, c0, l, lval, lfp, lmpn, out, rt, note):
    """LMR16006X, 700 kHz; SHDN open = on (pull-up inside); k = net suffix, c0 = first capacitor, l = 1 or 3"""
    n = lambda s: s + k
    ic(u, 'LMR16006XDDCR', 'SOT-23-6', {1: ('CB', n('CB_')), 2: ('GND', G), 3: ('FB', n('FB_')), 4: ('SHDN', None), 5: ('VIN', VB), 6: ('SW', n('SW_'))}, mpn='LMR16006XDDCR', lcsc='C87080', note=note)
    part('L%s' % (1 if l == '1' else 2), 'L', lval, lfp, {1: n('SW_'), 2: out}, mpn=lmpn); part('D%d' % (2 if l == '1' else 3), 'D', '60V 1A', 'D_SOD-123F', {1: n('SW_'), 2: G}, mpn='PMEG6010ER,115', lcsc='C456121', note='Schottky; second sources: any 60 V 1 A type in SOD-123F')
    C('C%d' % c0, '4.7uF 50V', VB, fp=C08, note='Input capacitor, directly at VIN and at the anode of the diode'); C('C%d' % (c0 + 1), '100nF 25V', n('CB_'), n('SW_'))
    C('C%d' % (c0 + 2), '22uF 25V' if out == VG else '22uF 10V', out, fp=C08)
    if out == VG: C('C%d' % (c0 + 3), '22uF 25V', out, fp=C08)
    i = c0; R('R%d' % i, rt, out, n('FB_')); R('R%d' % (i + 1), '10k', n('FB_'))


def array(k, a, order):
    """Pins of the arrays: element i = pins i and 9-i. 1: phase - divider, 2: divider - ground, 3: divider - neutral. Spare element: open, or shorted on the common net."""
    p = {}
    for i, x in enumerate(order, 1):
        b = 'B%s%d' % (x, k); p[i], p[9 - i] = (None, None) if x == '-' and a == '1' else ((G, G) if a == '2' else ('BN%d' % k,) * 2) if x == '-' else (('M%d%s' % (k, x), b) if a == '1' else (b, G) if a == '2' else (b, 'BN%d' % k))
    return p


# ============================================================================ 1. POWER AND INTERFACE
sheet('Power')
block('Battery input 3S-6S (NOT protected against reversal), current shunts, surge protection')
part('J2', 'PAD', 'BAT +', 'WirePad_3.1x7mm', {1: VI}, names={'1': 'BAT+'}, note='Solder the 470 uF 35 V low-ESR capacitor on the battery leads')
part('J3', 'PAD', 'BAT -', 'WirePad_3.1x7mm', {1: G}, names={'1': 'BAT-'})
for r in ('R1', 'R2'): part(r, 'R', '0.2mR 6W', 'R_Shunt_2512_CSS2H', {1: VI, 2: VB}, mpn='ASR-S-3-0.2F', lcsc='C695806', note='Two in parallel: 0.10 mOhm')
part('D1', 'TVS', 'SMBJ26A', 'D_SMB', {1: VB, 2: G}, mpn='SMBJ26A', lcsc='C315992', note='Unidirectional 26 V, clamp 42.1 V at 14 A')
for c in ('C1',): C(c, '4.7uF 50V', VB, fp=C08, note='At the battery input')
block('Current sense, 10 mV/A: 0.10 mOhm x 100')
for r, a, b in (('R3', VI, 'SNS_P'), ('R4', VB, 'SNS_N'), ('R5', VI, 'SNS_P'), ('R6', VB, 'SNS_N')): R(r, '2.2R', a, b, note='Kelvin tap at the inner edge of the shunt pad; the pairs average the two shunts')
ic('U1', 'INA240A3PWR', 'TSSOP-8_4.4x3mm_P0.65mm', {1: ('NC', None), 2: ('IN+', 'SNS_P'), 3: ('IN-', 'SNS_N'), 4: ('GND', G), 5: ('VS', V3), 6: ('REF2', G), 7: ('REF1', G), 8: ('OUT', 'CUR_AMP')}, mpn='INA240A3PWR', lcsc='C544538', note='Gain 100, one direction: 0 V at 0 A, 315 A full scale')
C('C3', '100nF 25V', V3); R('R7', '100R', 'CUR_AMP', 'CUR'); C('C4', '10nF', 'CUR')
block('10 V gate supply')
buck('U2', 'G', 81, '1', '33uH', 'L_Bourns-SRN4018', 'FNR4020S330MT', VG, '121k', '0.765 V x (1 + 121/10) = 10.0 V; at 3S it follows the battery')
block('3.3 V for controllers and current amplifier')
buck('U3', '3', 85, '3', '33uH', 'L_Bourns-SRN4018', 'FNR4020S330MT', V3, '33.2k', '0.765 V x (1 + 33.2/10) = 3.30 V')
block('Battery voltage 11:1 for the controllers')
R('R91', '100k', VB, 'VSNS'); R('R92', '10k', 'VSNS'); C('C91', '100nF 25V', 'VSNS')
block('Bleeder')
R('R8', '15k', VB, G, fp='R_0603_1608Metric', mpn='RC0603FR-0715KL', lcsc='C114661', note='Empties the bus below 2 V within 20 s after unplugging: a plug-in onto a half-full bus would pass the soft start of the FC. 42 mW at 25.2 V')
block('Link to the board FC, connector J1: 1 VBAT, 2 GND, 3 CUR, 4 TLM, 5-8 M1-M4')
part('J1', 'CONN', 'FC link', 'JST_SH_SM08B-SRSS-TB_1x08-1MP_P1.00mm_Horizontal', {1: VB, 2: G, 3: 'CUR', 4: 'TLM', 5: 'M1', 6: 'M2', 7: 'M3', 8: 'M4', 'MP': G}, mpn='SM08B-SRSS-TB(LF)(SN)', lcsc='C160407',
     names={'1': 'VBAT', '2': 'GND', '3': 'CUR', '4': 'TLM', '5': 'M1', '6': 'M2', '7': 'M3', '8': 'M4', 'MP': 'SHIELD'})
block('Programming pads')
for i in range(1, 5):
    part('TP%d1' % i, 'TP', 'DIO %d' % i, 'TestPoint_Pad_D1.0mm', {1: 'SWDIO%d' % i}); part('TP%d2' % i, 'TP', 'CLK %d' % i, 'TestPoint_Pad_D1.0mm', {1: 'SWCLK%d' % i})
part('TP1', 'TP', '3V3', 'TestPoint_Pad_D1.0mm', {1: V3}); part('TP2', 'TP', 'GND', 'TestPoint_Pad_D1.0mm', {1: G}); part('TP3', 'TP', '10V', 'TestPoint_Pad_D1.0mm', {1: VG})
part('TP4', 'TP', '3V3', 'TestPoint_Pad_D1.0mm', {1: V3}); part('TP5', 'TP', 'GND', 'TestPoint_Pad_D1.0mm', {1: G})          # on the bottom with all SWDIO and SWCLK pads: the fixture touches one side only
block('Mounting holes and fiducials')
for i in range(1, 5): part('H%d' % i, 'HOLE', 'M3 grommet', 'MountingHole_4.0mm_M3_Grommet', {})
for i in range(1, 5): part('FID%d' % i, 'HOLE', 'Fiducial', 'Fiducial_1mm_Mask2mm', {})

# ============================================================================ 2-5. ONE SHEET PER MOTOR
WHERE = {1: 'rear right', 2: 'front right', 3: 'rear left', 4: 'front left'}
HALF = 'ABC'


def channel(k):
    n = lambda s: '%s%d' % (s, k)
    ph = ['M%d%s' % (k, x) for x in HALF]
    sheet('Motor_%d' % k)
    block('Motor M%d (%s): controller, pins of the AM32 target AT32DEV_F421 (groups AT_B and AT_045)' % (k, WHERE[k]))
    ic('U%d1' % k, 'AT32F421G8U7', 'QFN-28-1EP_4x4mm_P0.4mm', {
        1: ('BOOT0', G), 2: ('PF0', None), 3: ('PF1', None), 4: ('NRST', None), 5: ('VDDA', V3), 6: ('PA0', n('BA')), 7: ('PA1', n('BN')), 8: ('PA2', None), 9: ('PA3', 'CUR'), 10: ('PA4', n('BB')),
        11: ('PA5', n('BC')), 12: ('PA6', 'VSNS'), 13: ('PA7', n('LC')), 14: ('PB0', n('LB')), 15: ('PB1', n('LA')), 16: ('VSS', G), 17: ('VDD', V3), 18: ('PA8', n('HC')), 19: ('PA9', n('HB')), 20: ('PA10', n('HA')),
        21: ('PA13', n('SWDIO')), 22: ('PA14', n('SWCLK')), 23: ('PA15', None), 24: ('PB3', None), 25: ('PB4', 'M%d' % k), 26: ('PB5', None), 27: ('PB6', 'TLM'), 28: ('PB7', None), 29: ('EP', G)}, mpn='AT32F421G8U7', lcsc='C2765098')
    C('C%d1' % k, '100nF 25V', V3, fp=C02, note='VDD, pin 17'); C('C%d2' % k, '1uF 10V', V3, note='VDDA, pin 5; NRST stays open: pull-up inside, no copper on the pin')
    block('Gate driver: inputs pulled down inside (200 k), MODE low = not inverted, DT low = 215 ns dead time')
    ic('U%d2' % k, 'DRV8300DRGER', 'VQFN-24-1EP_4x4mm_P0.5mm', {
        1: ('INLA', n('LA')), 2: ('INLB', n('LB')), 3: ('INLC', n('LC')), 4: ('GVDD', VG), 5: ('MODE', G), 6: ('GND', G), 7: ('NC', G), 8: ('NC', G), 9: ('GLC', n(('G' if 'g' in VAR else 'D') + 'LC')), 10: ('GLB', n(('G' if 'g' in VAR else 'D') + 'LB')), 11: ('GLA', n(('G' if 'g' in VAR else 'D') + 'LA')), 12: ('SHC', ph[2]),
        13: ('GHC', n('DHC')), 14: ('BSTC', n('BSC')), 15: ('SHB', ph[1]), 16: ('GHB', n('DHB')), 17: ('BSTB', n('BSB')), 18: ('SHA', ph[0]), 19: ('GHA', n('DHA')), 20: ('BSTA', n('BSA')), 21: ('DT', G), 22: ('INHA', n('HA')), 23: ('INHB', n('HB')),
        24: ('INHC', n('HC')), 25: ('EP', G)}, mpn='DRV8300DRGER', lcsc='C3655801')
    C('C%d4' % k, '10uF 25V', VG, fp=C06, note='TI asks for at least 10 uF at GVDD')
    for i, x in enumerate(HALF): C('C%d%d' % (k, 5 + i), '220nF 25V', n('BS' + x), ph[i], note='Bootstrap')
    for i, x in enumerate(HALF): R('R%d%d' % (k, 1 + i), '10R', n('DH' + x), n('GH' + x), note='High side slower than low side: the simulated peak at the low-side MOSFET falls from 60 to 46 V at 30 A'); 'g' in VAR or R('R%d%d' % (k, 4 + i), '3.3R', n('DL' + x), n('GL' + x))
    block('Back-EMF dividers 11:1, virtual neutral, filters at the controller')
    for a, val in (('1', '22k'), ('2', '2.2k'), ('3', '10k')): part('RN%d%s' % (k, a), 'RA', '4x' + val, RA4, array(k, a, ORDER[a]), mpn={'22k': 'YC124-FR-0722KL', '2.2k': 'YC124-FR-072K2L', '10k': 'YC124-FR-0710KL'}[val], names={str(q): 'R%d.%d' % (min(q, 9 - q), 1 + (q > 4)) for q in range(1, 9)}, note='Array 4 x 0402, 1 %; one element spare')
    for i, x in enumerate(HALF): C('C%d%d' % (k, 21 + i), '100pF 50V', n('B' + x), fp=C02)
    for i, x in enumerate(HALF):
        block('Half-bridge %s' % x)
        fet('Q%d%d' % (k, 1 + 2 * i), n('GH' + x), ph[i], VB, note='60 V, 1.6 mOhm; same land for BSC010N04LS6 (40 V)'); fet('Q%d%d' % (k, 2 + 2 * i), n('GL' + x), G, ph[i], note='60 V, 1.6 mOhm; same land for BSC010N04LS6 (40 V)')
        part('J%d%d' % (k, 1 + i), 'PAD', 'M%d %s' % (k, x), 'WirePad_3.3x3.2mm', {1: ph[i]}, names={'1': x}); part('J%d%d' % (k, 4 + i), 'PAD', 'M%d %s back' % (k, x), 'WirePad_3.3x3.2mm', {1: ph[i]}, names={'1': x})
    block('Ceramic capacitors at the half-bridges')
    for i in range(6): C('C%d%d' % (k, 11 + i), '4.7uF 50V', VB, fp=C08)


for k in range(1, 5): channel(k)

# ============================================================================ ORDER CODES OF THE PASSIVES (equivalents allowed)
MPN = {('100nF 25V', C04): 'GRM155R71E104KE14D', ('10nF', C04): 'GRM155R71H103KA88D', ('1uF 10V', C04): 'GRM155R61A105KE15D', ('220nF 25V', C04): 'GRM155R61E224KE01D', ('100pF 50V', C04): 'GRM1555C1H101JA01D', ('100pF 50V', 'C_0201_0603Metric'): 'GRM0335C1H101JA01D', ('100nF 25V', 'C_0201_0603Metric'): 'GRM033R61E104KE14D',
       ('4.7uF 50V', C08): 'GRM21BC71H475KE11L', ('10uF 25V', C06): 'GRM188R61E106MA73D', ('22uF 10V', C08): 'GRM21BR61A226ME44L', ('22uF 25V', C08): 'GRM21BR61E226ME44L'}


def resistor(value):
    """Yageo RC series, 1 %: 4.7k -> RC0402FR-074K7L"""
    v = value.split()[0].upper(); u, n = v[-1], v[:-1]
    return 'RC0402FR-07%sL' % (n.replace('.', u) if '.' in n else n + u)


# LCSC numbers (JLCPCB assembles from this stock); looked up 31 Dec 2026, stock figures and dates in the specification
LCSC = {'GRM155R71E104KE14D': 'C77014', 'GRM155R71H103KA88D': 'C77019', 'GRM155R61A105KE15D': 'C76999', 'GRM155R61E224KE01D': 'C162177', 'GRM1555C1H101JA01D': 'C77177', 'GRM21BC71H475KE11L': 'C162320', 'GRM188R61E106MA73D': 'C91606', 'GRM21BR61A226ME44L': 'C441864', 'GRM21BR61E226ME44L': 'C86816',
        'RC0402FR-0710KL': 'C60490', 'RC0402FR-07100KL': 'C60491', 'RC0402FR-07100RL': 'C106232', 'RC0402FR-07121KL': 'C112303', 'RC0402FR-072R2L': 'C327251', 'CR0402J3R30Q10Z': 'C2835759', '0402WGF3322TCE': 'C122548',
        'YC124-FR-0710KL': 'C136853', 'YC124-FR-072K2L': 'C728724', 'YC124-FR-0722KL': 'C728720', 'FNR4020S330MT': 'C167840', 'RC0402FR-0710RL': 'C138066', '0402WGF1213TCE': 'C11693'}
OTHER = {'3.3R': 'CR0402J3R30Q10Z', '33.2k': '0402WGF3322TCE', '121k': '0402WGF1213TCE'}      # values not on stock at LCSC in the Yageo series: Ever Ohms 5 % (gate resistors), Uniroyal 1 %


for _p in PARTS.values():
    if not _p['mpn'] and _p['kind'] == 'R': _p['mpn'] = OTHER.get(_p['value']) or resistor(_p['value'])
    if not _p['mpn'] and _p['kind'] == 'C': _p['mpn'] = MPN[_p['value'], _p['fp']]
    _p['lcsc'] = _p['lcsc'] or LCSC.get(_p['mpn'], '')
