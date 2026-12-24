"""ACwing GPS rev C - circuit description (single source for schematic, BoM and checks).

part(ref, kind, value, footprint, {pin: net}, mpn=..., lcsc=..., note=...); a net of None is a no-connect pin.
"""
G, V3 = 'GND', '3V3'
C04, C06, R04, L04 = 'C_0402_1005Metric', 'C_0603_1608Metric', 'R_0402_1005Metric', 'L_0402_1005Metric'
SH4 = 'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal'
SHEETS, PARTS = [], {}


def sheet(name): SHEETS.append((name, []))
def block(title): SHEETS[-1][1].append((title, []))


def part(ref, kind, value, fp, pins, mpn='', lcsc='', note='', names=None, dnp=False):
    assert ref not in PARTS, ref
    PARTS[ref] = dict(ref=ref, kind=kind, value=value, fp=fp, pins={str(k): v for k, v in pins.items()}, mpn=mpn, lcsc=lcsc, note=note, names=names or {}, dnp=dnp)
    SHEETS[-1][1][-1][1].append(PARTS[ref])


def R(ref, value, a, b, fp=R04, **kw): part(ref, 'R', value, fp, {1: a, 2: b}, **kw)
def C(ref, value, a, b=G, fp=C04, **kw): part(ref, 'C', value, fp, {1: a, 2: b}, **kw)
def L(ref, value, a, b, fp=L04, **kw): part(ref, 'L', value, fp, {1: a, 2: b}, **kw)
def ic(ref, value, fp, table, **kw): part(ref, 'IC', value, fp, {k: v[1] for k, v in table.items()}, names={str(k): v[0] for k, v in table.items()}, **kw)


sheet('GPS')
block('Passive patch antenna, L1/E1 1575.42 MHz, on the 55 x 55 mm ground plane of the board')
part('ANT1', 'ANT', 'SGGP.25.4.A.02', 'Taoglas_Patch_25x25mm_SMD', {'1': 'RF_ANT', 'MP': G}, mpn='SGGP.25.4.A.02',
     names={'1': 'FEED', 'MP': 'GND'}, note='25 x 25 x 4 mm, tuned by the maker on 50 x 50 mm. Alternative on the same pads: DSGP.1575.25.4.A.02')
C('C12', 'DNP', 'RF_ANT', G, dnp=True, note='Tuning place: fit after the measurement on the first board')
C('C10', '120pF', 'RF_ANT', 'RF_LNA', mpn='GRM1555C1H121JA01D', note='C0G, series; place for tuning')
block('Low-noise amplifier and SAW filter, beside the antenna feed')
L('L1', '5.6nH', 'RF_LNA', 'LNA_IN', mpn='0402CS-5N6XJLU', note='LNA input match, ST reference design; start value')
ic('U2', 'BGA725L6', 'Infineon_TSLP-6-2_0.7x1.1mm_P0.4mm', {1: ('GND', G), 2: ('VCC', 'VLNA'), 3: ('AO', 'LNA_OUT'), 4: ('GNDRF', G), 5: ('AI', 'LNA_IN'), 6: ('PON', 'VLNA')},
   mpn='BGA725L6E6327FTSA1', note='ST makes no discrete GNSS LNA; part of the ST reference design')
ic('FL1', 'B4327', 'Filter_1411-5_1.4x1.1mm', {1: ('IN', 'LNA_OUT'), 2: ('GND', G), 3: ('GND', G), 4: ('OUT', 'RF_SAW'), 5: ('GND', G)}, mpn='B39162B4327P810', note='1559-1606 MHz, part of the ST reference design')
C('C11', '120pF', 'RF_SAW', 'RF_IN', mpn='GRM1555C1H121JA01D', note='C0G. Needed with the LIV4F: its RF_IN carries the supply voltage')
part('FB1', 'FB', '600R@100MHz', L04, {1: V3, 2: 'VLNA'}, mpn='BLM15AG601SN1D')
C('C13', '100nF', 'VLNA', mpn='GRM155R71C104KA88D')
C('C14', '56pF', 'VLNA', mpn='GRM1555C1H560JA01D', note='C0G, at U2 pin 2')
block('GNSS receiver ST Teseo-LIV3FL (Teseo III); the Teseo-LIV4F fits the same pads')
ic('U1', 'Teseo-LIV3FL', 'ST_Teseo_LCC-18_9.7x10.1mm_P1.1mm', {
    1: ('GND', G), 2: ('TX', 'GPS_TX'), 3: ('RX', 'GPS_RX'), 4: ('PPS', 'PPS'), 5: ('WAKEUP', None), 6: ('VBAT', V3), 7: ('VCC_IO', 'VIO'), 8: ('VCC', V3), 9: ('RESETn', 'RESET_N'),
    10: ('GND_RF', G), 11: ('RF_IN', 'RF_IN'), 12: ('GND_RF', G), 13: ('ANTOFF', 'ANTOFF'), 14: ('VCC_RF', None), 15: ('RES', None), 16: ('SDA', 'SDA'), 17: ('SCL', 'SCL'), 18: ('GPIO/PRG', 'PRG')},
   mpn='TESEO-LIV3FL', note='I2C 0x3A. With the LIV4F: leave out R5 and R8')
R('R5', '0R', V3, 'VIO', mpn='RC0402JR-070RL', note='Fitted for the LIV3FL (VCC_IO). Leave open with the LIV4F (pin reserved)')
R('R8', '10k', 'ANTOFF', G, mpn='RC0402FR-0710KL', note='Fitted for the LIV3FL. Leave open with the LIV4F (pin reserved)')
C('C2', '4.7uF', V3, fp=C06, mpn='GRM188R61C475KAAJD')
C('C3', '100nF', V3, mpn='GRM155R71C104KA88D', note='VCC pin 8')
C('C4', '100nF', V3, mpn='GRM155R71C104KA88D', note='VBAT pin 6')
R('R6', '100k', V3, 'GPS_RX', mpn='RC0402FR-07100KL', note='Keeps the UART input high')
block('Compass (I2C 0x1E), front edge, 22 mm from every screw')
ic('U3', 'IIS2MDCTR', 'LGA-12_2x2mm_P0.5mm', {1: ('SCL', 'SCL'), 2: ('NC', None), 3: ('CS', V3), 4: ('SDA', 'SDA'), 5: ('C1', 'MAG_C1'), 6: ('GND', G), 7: ('DRDY', None), 8: ('GND', G),
   9: ('VDD', V3), 10: ('VDD_IO', V3), 11: ('NC', None), 12: ('NC', None)}, mpn='IIS2MDCTR')
C('C6', '220nF', 'MAG_C1', mpn='GRM155R71C224KA12D')
C('C7', '100nF', V3, mpn='GRM155R71C104KA88D')
block('Qwiic in and through (I2C pull-ups on the flight controller)')
QW = {1: G, 2: V3, 3: 'SDA', 4: 'SCL', 'MP': G}; QN = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL', 'MP': 'SHIELD'}
part('J1', 'CONN', 'Qwiic', SH4, dict(QW), mpn='SM04B-SRSS-TB(LF)(SN)', names=QN)
part('J2', 'CONN', 'Qwiic', SH4, dict(QW), mpn='SM04B-SRSS-TB(LF)(SN)', names=QN)
C('C1', '10uF', V3, fp=C06, mpn='GRM188R61A106KE69D')
block('Fix indicator (PPS) and test pads')
R('R2', '1k', 'PPS', 'LED_A', mpn='RC0402FR-071KL')
part('D1', 'LED', 'green', 'LED_0402_1005Metric', {1: G, 2: 'LED_A'}, mpn='LTST-C281KGKT', note='Top side: blinks once per second with a fix')
for r, n in (('TP1', 'PRG'), ('TP2', 'RESET_N'), ('TP3', G), ('TP4', 'GPS_TX'), ('TP5', 'GPS_RX'), ('TP6', V3)): part(r, 'TP', n, 'TestPoint_Pad_D1.5mm', {1: n})
block('Mounting and fiducials')
for i in range(1, 5): part('H%d' % i, 'HOLE', 'M3 nylon', 'MountingHole_3.2mm_Keepout', {})
for i in range(1, 6): part('FID%d' % i, 'HOLE', 'Fiducial', 'Fiducial_1mm_Mask2mm', {})
