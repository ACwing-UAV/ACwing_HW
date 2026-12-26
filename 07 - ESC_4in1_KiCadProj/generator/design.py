"""ACwing ESC 4-in-1 rev A - circuit description (single source for schematic, BoM and checks).

part(ref, kind, value, footprint, {pin: net}, mpn=..., note=...); a net of None is a no-connect pin.
Channel k drives motor Mk: M1 rear right, M2 front right, M3 rear left, M4 front left (motor order of the flight controller).
Part numbers of a channel start with its number: U11 = MCU of channel 1, Q21 = first MOSFET of channel 2.
"""
G, V3, VB, VI = 'GND', '3V3', 'VBAT', 'VBAT_IN'
C04, C06, C08, R04 = 'C_0402_1005Metric', 'C_0603_1608Metric', 'C_0805_2012Metric', 'R_0402_1005Metric'
FET = 'ST_PowerFLAT_5x6'
SHEETS, PARTS = [], {}


def sheet(name): SHEETS.append((name, []))
def block(title): SHEETS[-1][1].append((title, []))


def part(ref, kind, value, fp, pins, mpn='', lcsc='', note='', names=None, dnp=False):
    assert ref not in PARTS, ref
    PARTS[ref] = dict(ref=ref, kind=kind, value=value, fp=fp, pins={str(k): v for k, v in pins.items()}, mpn=mpn, lcsc=lcsc, note=note, names=names or {}, dnp=dnp)
    SHEETS[-1][1][-1][1].append(PARTS[ref])


def R(ref, value, a, b=G, fp=R04, **kw): part(ref, 'R', value, fp, {1: a, 2: b}, **kw)
def C(ref, value, a, b=G, fp=C04, **kw): part(ref, 'C', value, fp, {1: a, 2: b}, **kw)
def ic(ref, value, fp, table, **kw): part(ref, 'IC', value, fp, {k: v[1] for k, v in table.items()}, names={str(k): v[0] for k, v in table.items()}, **kw)


def fet(ref, gate, source, drain, value='STL160N6LF7', **kw):
    part(ref, 'FET', value, FET, {1: source, 2: source, 3: source, 4: gate, 5: drain}, mpn=value, names={'1': 'S', '2': 'S', '3': 'S', '4': 'G', '5': 'D'}, **kw)


def npn(ref, base, collector, value='2STR1160', **kw):
    part(ref, 'BJT', value, 'SOT-23', {1: base, 2: G, 3: collector}, mpn=value, names={'1': 'B', '2': 'E', '3': 'C'}, **kw)


# ============================================================================ 1. POWER AND INTERFACE
sheet('Power')
block('Battery input 2S-6S, current shunt on the positive side, surge protection')
part('J2', 'PAD', 'BAT +', 'WirePad_6x6.8mm', {1: VI}, names={'1': 'BAT+'})
part('J3', 'PAD', 'BAT -', 'WirePad_6x6.8mm', {1: G}, names={'1': 'BAT-'})
part('J4', 'PAD', 'CAP +', 'WirePad_6x3.4mm', {1: VB}, names={'1': 'CAP+'}, note='Low-ESR electrolytic capacitor, 35 V, 470 uF or more, on short leads')
part('J5', 'PAD', 'CAP -', 'WirePad_6x3.4mm', {1: G}, names={'1': 'CAP-'})
for r in ('R1', 'R2'): part(r, 'R', '0.3mR 6W', 'R_Shunt_2512_CSS2H', {1: VI, 2: VB}, mpn='CSS2H-2512R-L300F', note='Two in parallel: 0.15 mOhm')
part('D1', 'TVS', 'SMBJ26A-TR', 'D_SMB', {1: VB, 2: G}, mpn='SMBJ26A-TR', note='Unidirectional 26 V, clamp 42.1 V')
block('Current sense, 15 mV/A')
ic('U1', 'TSC2012IST', 'MSOP-8_3x3mm_P0.65mm', {1: ('IN-', 'SNS_N'), 2: ('GND', G), 3: ('VREF2', G), 4: ('SHDN', G), 5: ('OUT', 'CUR_AMP'), 6: ('VCC', V3), 7: ('VREF1', G), 8: ('IN+', 'SNS_P')}, mpn='TSC2012IST', note='Gain 100, -20 to +70 V common mode')
R('R3', '2.2R', VI, 'SNS_P', note='Kelvin tap between the pads of the shunts'); R('R4', '2.2R', VB, 'SNS_N', note='Kelvin tap between the pads of the shunts')
C('C1', '100nF', V3); R('R5', '100R', 'CUR_AMP', 'CUR'); C('C2', '10nF', 'CUR')
block('3.3 V for the four MCUs: L7983, 1 MHz, low-noise mode')
ic('U2', 'L7983PU33R', 'DFN-10-1EP_3x3mm_P0.5mm_EP1.65x2.38mm', {1: ('VOUT/FB', V3), 2: ('VBIAS', V3), 3: ('VCC', 'BUCK_VCC'), 4: ('FSW', G), 5: ('LNM/LCM', 'BUCK_VCC'), 6: ('RST', None), 7: ('EN', VB), 8: ('VIN', VB), 9: ('LX', 'BUCK_LX'), 10: ('GND', G), 11: ('EP', G)},
   mpn='L7983PU33R', note='60 V, 300 mA, synchronous')
part('L1', 'L', '47uH', 'L_Coilcraft_LPS4018', {1: 'BUCK_LX', 2: V3}, mpn='LPS4018-473MRC')
C('C3', '4.7uF 50V', VB, fp=C08); C('C4', '100nF 50V', VB); C('C5', '470nF', 'BUCK_VCC'); C('C6', '100nF', V3); C('C7', '10uF 10V', V3, fp=C06)
R('R6', '1k', V3, 'LED_A'); part('D2', 'LED', 'green', 'LED_0402_1005Metric', {1: G, 2: 'LED_A'}, mpn='LTST-C281KGKT', note='3.3 V present')
block('Battery voltage 11:1 for the MCUs')
R('R7', '100k', VB, 'VSNS'); R('R8', '10k', 'VSNS'); C('C8', '100nF', 'VSNS')
block('2S by-pass: VLOW = battery below about 11 V, else off')
R('R9', '100k', VB, 'BYP_B'); R('R91', '6.2k', 'BYP_B'); npn('Q1', 'BYP_B', 'BYP_ON', note='Conducts above about 11 V and holds Q2 off'); R('R92', '22k', V3, 'BYP_ON'); npn('Q2', 'BYP_ON', 'BYP_N', note='Pulls the base current of Q4')
part('Q4', 'BJT', '2STR2160', 'SOT-23', {1: 'BYP_B2', 2: VB, 3: 'VLOW'}, mpn='2STR2160', names={'1': 'B', '2': 'E', '3': 'C'}, note='Battery to the gate supplies below about 11 V'); R('R94', '4.7k', 'BYP_B2', 'BYP_N'); R('R95', '100k', VB, 'BYP_B2')
block('Link to the flight controller, reverse-polarity protection of its supply')
part('J1', 'CONN', 'FC link', 'JST_SH_SM08B-SRSS-TB_1x08-1MP_P1.00mm_Horizontal', {1: 'VBAT_FC', 2: G, 3: 'CUR', 4: 'TLM', 5: 'M1', 6: 'M2', 7: 'M3', 8: 'M4', 'MP': G}, mpn='SM08B-SRSS-TB(LF)(SN)',
     names={'1': 'VBAT', '2': 'GND', '3': 'CUR', '4': 'TLM', '5': 'M1', '6': 'M2', '7': 'M3', '8': 'M4', 'MP': 'SHIELD'})
fet('Q3', 'RP_G', 'VBAT_FC', VB, 'STL42P4LLF6', note='P-channel, drain to the battery: blocks a reversed battery')
R('R93', '100k', 'RP_G'); part('D3', 'D', 'BZT52C12S', 'D_SOD-323', {1: 'VBAT_FC', 2: 'RP_G'}, mpn='BZT52C12S', note='12 V Zener, gate-source limit')
block('Programming pads')
for i in range(1, 5):
    part('TP%d1' % i, 'TP', 'DIO %d' % i, 'TestPoint_Pad_D1.5mm', {1: 'SWDIO%d' % i}); part('TP%d2' % i, 'TP', 'CLK %d' % i, 'TestPoint_Pad_D1.5mm', {1: 'SWCLK%d' % i})
part('TP1', 'TP', '3V3', 'TestPoint_Pad_D1.5mm', {1: V3}); part('TP2', 'TP', 'GND', 'TestPoint_Pad_D1.5mm', {1: G})
block('Mounting holes and fiducials')
for i in range(1, 5): part('H%d' % i, 'HOLE', 'M3 grommet', 'MountingHole_4.0mm_M3_Grommet', {})
for i in range(1, 7): part('FID%d' % i, 'HOLE', 'Fiducial', 'Fiducial_1mm_Mask2mm', {})

# ============================================================================ 2-5. ONE SHEET PER MOTOR
WHERE = {1: 'rear right', 2: 'front right', 3: 'rear left', 4: 'front left'}
HALF = 'ABC'


def channel(k):
    n = lambda s: '%s%d' % (s, k)
    ph = ['M%d%s' % (k, x) for x in HALF]
    sheet('Motor_%d' % k)
    block('Motor M%d (%s): controller, pins of the AM32 target TBS_4IN1_G071' % (k, WHERE[k]))
    ic('U%d1' % k, 'STM32G071G8U6', 'ST_UFQFPN-28_4x4mm_P0.5mm', {
        1: ('PC14', None), 2: ('PC15', None), 3: ('VDD', V3), 4: ('VSS', G), 5: ('NRST', n('NRST')), 6: ('PA0', None), 7: ('PA1', None), 8: ('PA2', n('BC')), 9: ('PA3', n('BN')), 10: ('PA4', None),
        11: ('PA5', 'CUR'), 12: ('PA6', 'VSNS'), 13: ('PA7', n('LC')), 14: ('PB0', n('LB')), 15: ('PB1', n('LA')), 16: ('PA8', n('HC')), 17: ('PC6', None), 18: ('PA9', n('HB')), 19: ('PA10', n('HA')), 20: ('PA13', n('SWDIO')),
        21: ('PA14', n('SWCLK')), 22: ('PA15', None), 23: ('PB3', n('BB')), 24: ('PB4', 'M%d' % k), 25: ('PB5', None), 26: ('PB6', 'TLM'), 27: ('PB7', n('BA')), 28: ('PB8', None)}, mpn='STM32G071G8U6')
    C('C%d1' % k, '100nF', V3); C('C%d2' % k, '4.7uF 10V', V3); C('C%d3' % k, '100nF', n('NRST'))
    block('Gate driver')
    ic('U%d2' % k, 'STDRIVE101', 'ST_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm', {
        1: ('CP', G), 2: ('DT/MODE', G), 3: ('SCREF', n('SCREF')), 4: ('VS', VB), 5: ('REG12', n('VG')), 6: ('nFAULT', None), 7: ('INH1', n('HA')), 8: ('INH2', n('HB')), 9: ('INH3', n('HC')), 10: ('INL1', n('LA')), 11: ('INL2', n('LB')),
        12: ('INL3', n('LC')), 13: ('BOOT3', n('BOOTC')), 14: ('GHS3', n('GHC')), 15: ('OUT3', ph[2]), 16: ('GLS3', n('GLC')), 17: ('BOOT2', n('BOOTB')), 18: ('GHS2', n('GHB')), 19: ('OUT2', ph[1]), 20: ('GLS2', n('GLB')),
        21: ('BOOT1', n('BOOTA')), 22: ('GHS1', n('GHA')), 23: ('OUT1', ph[0]), 24: ('GLS1', n('GLA')), 25: ('EP', G)}, mpn='STDRIVE101TR')
    C('C%d4' % k, '100nF 50V', VB); C('C%d5' % k, '4.7uF 25V', n('VG'), fp=C06); C('C%d6' % k, '100nF', n('VG'))
    for i, x in enumerate(HALF): C('C%d%d' % (k, 7 + i), '1uF 25V', n('BOOT' + x), ph[i], note='Bootstrap')
    R('R%d1' % k, '18k', V3, n('SCREF')); R('R%d2' % k, '3.9k', n('SCREF'), note='Short-circuit trip at 0.6 V across a MOSFET')
    block('2S by-pass of the 12 V regulator')
    part('D%d1' % k, 'D', 'BAT30KFILM', 'D_SOD-523', {1: n('VG'), 2: 'VLOW'}, mpn='BAT30KFILM', note='Schottky, 30 V')
    block('Back-EMF dividers and virtual neutral')
    for i, x in enumerate(HALF): R('R%d%d' % (k, 11 + i), '22k', ph[i], n('B' + x)); R('R%d%d' % (k, 14 + i), '2.2k', n('B' + x)); R('R%d%d' % (k, 17 + i), '10k', n('B' + x), n('BN'))
    block('Power stage')
    for i, x in enumerate(HALF):
        fet('Q%d%d' % (k, 1 + 2 * i), n('GH%sR' % x), ph[i], VB, note='60 V; same land for STL320N4LF8 (40 V)'); fet('Q%d%d' % (k, 2 + 2 * i), n('GL%sR' % x), G, ph[i], note='60 V; same land for STL320N4LF8 (40 V)')
        R('R%d%d' % (k, 21 + 2 * i), '10R', n('GH' + x), n('GH%sR' % x)); R('R%d%d' % (k, 22 + 2 * i), '10R', n('GL' + x), n('GL%sR' % x))
        part('J%d%d' % (k, 1 + i), 'PAD', 'M%d %s' % (k, x), 'WirePad_4.4x2.5mm', {1: ph[i]}, names={'1': x})
    block('Snubbers against the switching spikes')
    for i, x in enumerate(HALF): R('R%d%d' % (k, 31 + i), '2.2R', ph[i], n('SN' + x)); C('C%d%d' % (k, 31 + i), '1nF 50V', n('SN' + x), note='C0G')
    block('Ceramic capacitors at the half-bridges')
    for i in range(3):
        for j in range(3): C('C%d%d' % (k, 11 + 3 * i + j), '4.7uF 50V', VB, fp=C08)
        C('C%d%d' % (k, 21 + i), '100nF 50V', VB)


for k in range(1, 5): channel(k)

# ============================================================================ ORDER CODES OF THE PASSIVES (equivalents allowed)
MPN = {('C', '1nF 50V', C04): 'GRM1555C1H102JA01D', ('C', '100nF 50V', C04): 'GRM155R71H104KE14D', ('C', '100nF', C04): 'GRM155R71C104KA88D', ('C', '10nF', C04): 'GRM155R71H103KA88D', ('C', '470nF', C04): 'GRM155R61A474KE15D', ('C', '4.7uF 10V', C04): 'CL05A475MP5NRNC',
       ('C', '10uF 10V', C06): 'CL10A106KP8NNNC', ('C', '4.7uF 50V', C08): 'CL21A475KBQNNNE', ('C', '4.7uF 25V', C06): 'GRM188R61E475KE11D', ('C', '1uF 25V', C04): 'GRM155R61E105KA12D'}


def resistor(value):
    """Yageo RC series, 1 %: 4.7k -> RC0402FR-074K7L"""
    v = value.split()[0].upper(); u, n = v[-1], v[:-1]
    return 'RC0402FR-07%sL' % (n.replace('.', u) if '.' in n else n + u)


for _p in PARTS.values():
    if not _p['mpn'] and _p['kind'] == 'R': _p['mpn'] = resistor(_p['value'])
    if not _p['mpn'] and _p['kind'] == 'C': _p['mpn'] = MPN[_p['kind'], _p['value'], _p['fp']]
