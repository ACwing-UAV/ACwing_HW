"""ACwing Flow rev A - circuit description (single source for schematic, BoM and checks).

part(ref, kind, value, footprint, {pin: net}, mpn=..., lcsc=..., note=...); a net of None is a no-connect pin.
The pins of the bridge MCU are those of the firmware (01 - FLOW_FW/Core/Src/main.c).
"""
G, V3, VD, VR = 'GND', '3V3', 'PMW_VDD', 'PMW_VREG'
C04, C06, R04 = 'C_0402_1005Metric', 'C_0603_1608Metric', 'R_0402_1005Metric'
SH4 = 'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal'
SHEETS, PARTS = [], {}


def sheet(name): SHEETS.append((name, []))
def block(title): SHEETS[-1][1].append((title, []))


def part(ref, kind, value, fp, pins, mpn='', lcsc='', note='', names=None, dnp=False):
    assert ref not in PARTS, ref
    PARTS[ref] = dict(ref=ref, kind=kind, value=value, fp=fp, pins={str(k): v for k, v in pins.items()}, mpn=mpn, lcsc=lcsc, note=note, names=names or {}, dnp=dnp)
    SHEETS[-1][1][-1][1].append(PARTS[ref])


CODE = {'22uF': ('CL10A226MQ8NRNC', 'C59461'), '10uF': ('CL10A106KP8NNNC', 'C19702'), '4.7uF': ('CL10A475KO8NNNC', 'C19666'), '1uF': ('CL05A105KA5NQNC', 'C52923'), '100nF': ('CL05B104KO5NNNC', 'C1525'),
        '3R': ('0402WGF300KTCE', 'C423196'), '10k': ('0402WGF1002TCE', 'C25744'), '15k': ('0402WGF1502TCE', 'C25756'), '1k': ('0402WGF1001TCE', 'C11702'), '33R': ('0402WGF330JTCE', 'C25105')}
def R(ref, value, a, b, **kw): part(ref, 'R', value, R04, {1: a, 2: b}, *CODE[value], **kw)
def C(ref, value, a, b=G, fp=C04, **kw): part(ref, 'C', value, fp, {1: a, 2: b}, *CODE[value], **kw)
def ic(ref, value, fp, table, **kw): part(ref, 'IC', value, fp, {k: v[1] for k, v in table.items()}, names={str(k): v[0] for k, v in table.items()}, **kw)


sheet('Flow')
block('Qwiic, two equal connectors (I2C pull-ups on the flight controller). Do not plug under power')
QW = {1: G, 2: V3, 3: 'SDA', 4: 'SCL', 'MP': G}; QN = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL', 'MP': 'SHIELD'}
part('J1', 'CONN', 'Qwiic', SH4, dict(QW), mpn='SM04B-SRSS-TB(LF)(SN)', lcsc='C160404', names=QN)
part('J2', 'CONN', 'Qwiic', SH4, dict(QW), mpn='SM04B-SRSS-TB(LF)(SN)', lcsc='C160404', names=QN)
block('Bridge MCU STM32C011: SPI to the flow sensor, I2C target 0x3B')
ic('U4', 'STM32C011F4U6', 'ST_UFQFPN-20_3x3mm_P0.5mm', {
    1: ('PC15', None), 2: ('VDD', V3), 3: ('VSS', G), 4: ('NRST', 'NRST'), 5: ('PA0', 'TOF_XSHUT'), 6: ('PA1', None), 7: ('PA2', 'PMW_NRESET'), 8: ('PA3', None), 9: ('PA4', 'PMW_NCS'), 10: ('PA5', 'SCK_MCU'),
    11: ('PA6', 'SPI_MISO'), 12: ('PA7', 'SPI_MOSI'), 13: ('PA8', 'LED_DRV'), 14: ('PA11', None), 15: ('PA12', None), 16: ('PA13', 'SWDIO'), 17: ('PA14', 'SWCLK'), 18: ('PB6', 'SCL'), 19: ('PB7', 'SDA'), 20: ('PC14', None)},
   mpn='STM32C011F4U6TR', lcsc='C5456188')
C('C12', '100nF', V3, note='VDD, pins 2-3')
C('C13', '4.7uF', V3, fp=C06, note='VDD bulk')
C('C14', '100nF', 'NRST')
R('R12', '33R', 'SCK_MCU', 'SPI_SCK', note='Series resistor in the clock')
part('D1', 'LED', 'green', 'LED_0402_1005Metric', {1: 'LED_K', 2: V3}, mpn='XL-1005UGC', lcsc='C965793', note='Low = on')
R('R11', '1k', 'LED_K', 'LED_DRV')
for r, n in (('TP1', 'SWCLK'), ('TP2', 'SWDIO'), ('TP3', G), ('TP4', 'NRST'), ('TP5', V3)): part(r, 'TP', n, 'TestPoint_Pad_D1.0mm', {1: n})
block('Optical flow sensor PMW3901MB')
P = {k: ('NC', None) for k in range(1, 30)}
P.update({1: ('GND', G), 2: ('VDD', VD), 3: ('VDDIO', V3), 4: ('VREG', VR), 7: ('NRESET', 'PMW_NRESET'), 15: ('MOTION', None), 16: ('MOSI', 'SPI_MOSI'), 17: ('SCLK', 'SPI_SCK'), 18: ('MISO', 'SPI_MISO'), 19: ('NCS', 'PMW_NCS'), 21: ('GND', G), 29: ('PAD', G)})
ic('U1', 'PMW3901MB-TXQT', 'PixArt_PMW3901MB_COB-28_6x6mm', P, mpn='PMW3901MB-TXQT', lcsc='C43496881', note='Lens LN03-ZSZ, fitted after reflow')
C('C3', '100nF', VD, note='VDD pin 2'); C('C1', '22uF', VD, fp=C06); C('C2', '22uF', VD, fp=C06)
C('C5', '100nF', V3, note='VDDIO pin 3'); C('C4', '10uF', V3, fp=C06, note='VDDIO')
C('C7', '100nF', VR, note='VREG pin 4'); C('C6', '4.7uF', VR, fp=C06, note='VREG')
R('R2', '10k', V3, 'PMW_NCS', note='Deselected while the MCU boots'); R('R4', '10k', V3, 'PMW_NRESET')
block('2.0 V supply of the flow sensor')
ic('U2', 'LDK130PU-R', 'DFN-6_1.3x1.2mm_P0.4mm', {1: ('OUT', 'V2V0'), 2: ('GND', G), 3: ('ADJ', 'VADJ'), 4: ('EN', V3), 5: ('NC', None), 6: ('IN', V3)}, mpn='LDK130PU-R', lcsc='C157446', note='0.8 V x (1 + R5/R6) = 2.0 V')
C('C8', '1uF', V3, note='U2 input'); C('C9', '1uF', 'V2V0', note='U2 output')
R('R5', '15k', 'V2V0', 'VADJ'); R('R6', '10k', 'VADJ', G)
R('R1', '3R', 'V2V0', VD, note='Data sheet filter: slows the rise of VDD')
block('Height sensor VL53L1X (I2C 0x29)')
ic('U3', 'VL53L1CXV0FY/1', 'ST_VL53L1x', {1: ('AVDDVCSEL', V3), 2: ('AVSSVCSEL', G), 3: ('GND', G), 4: ('GND2', G), 5: ('XSHUT', 'TOF_XSHUT'), 6: ('GND3', G), 7: ('GPIO1', None), 8: ('DNC', None), 9: ('SDA', 'SDA'), 10: ('SCL', 'SCL'),
   11: ('AVDD', V3), 12: ('GND4', G)}, mpn='VL53L1CXV0FY/1', lcsc='C190004')
C('C10', '100nF', V3, note='Pins 1-2'); C('C11', '4.7uF', V3, fp=C06, note='Laser supply')
R('R9', '10k', V3, 'TOF_XSHUT', note='Sensor on unless the MCU resets it')
block('Mounting and fiducials')
for i in (1, 2): part('H%d' % i, 'TP', 'M2', 'MountingHole_PTH_2.2mm_M2_Pad3.6mm', {1: G})
for i in (1, 2): part('FID%d' % i, 'HOLE', 'Fiducial', 'Fiducial_1mm_Mask2mm', {})
