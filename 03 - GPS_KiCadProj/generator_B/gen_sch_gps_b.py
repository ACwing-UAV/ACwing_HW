# ACwing GPS rev B: GNSS + compass expansion board, ST Teseo GNSS module with an active patch antenna module
# (schematic generator, kisch = KiCad 7 writer of the FC generator; the file is upgraded with kicad-cli 10).
#   python3 gen_sch_gps_b.py <out>.kicad_sch
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '01 - FC_KiCadProj', 'generator'))
sys.path.insert(0, '/home/claude/acwing_hw/01 - FC_KiCadProj/generator')
import kisch
from kisch import Schematic, POWER_LIB, flatten, rename_sym, set_prop
from sexp import find, find1, Sym

OUT = sys.argv[1]
PROJECT = 'ACwing_GPS_B'
LIB = 'ACwing_GPS'
POWER_LIB.update({'GND': 'power:GND'})       # +3V3 as net labels (the rail comes in from the Qwiic bus)
sch = Schematic(PROJECT, 'A4', title=dict(
    title='ACwing GPS rev B - GNSS (ST Teseo) + compass for ACwing FC',
    date='2026-12-02', rev='B', company='UAV Control - A. Cirillo',
    comments=['40 x 40 mm, 2 layers, 1.0 mm; same 20 x 20 hole pattern as the flight controller',
              'Expansion bus: Qwiic (JST SH 4-pin) from FC J3',
              'ST Teseo-LIV4F (fitted) or Teseo-LIV3FL (alternative) + Taoglas AGGBP.SLS.18A active patch on U.FL',
              'Generated automatically: run ERC before release']))

# ---------------------------------------------------------------- Teseo symbol (from the u-blox MAX symbol: same
# LCC-18 pin numbering), pin names and types for both modules
TESEO = {'2': ('TX', 'output'), '3': ('RX', 'input'), '4': ('PPS', 'output'), '5': ('WAKEUP', 'input'),
         '6': ('VBAT', 'power_in'), '7': ('VCC_IO/RES', 'passive'), '8': ('VCC', 'power_in'),
         '9': ('~{RESET}', 'input'), '11': ('RF_IN', 'input'), '13': ('ANTOFF/RES', 'passive'),
         '14': ('VCC_RF', 'power_out'), '15': ('RES', 'no_connect'), '16': ('SDA', 'bidirectional'),
         '17': ('SCL', 'bidirectional'), '18': ('PRG/RES', 'passive')}
ts = rename_sym(flatten('RF_GPS', 'MAX-M8Q'), 'MAX-M8Q', 'Teseo-LIV4F')
for sub in find(ts, 'symbol'):
    for e in sub:
        if isinstance(e, list) and e and e[0] == 'pin':
            num = find1(e, 'number')[1]
            if num in TESEO:
                find1(e, 'name')[1] = TESEO[num][0]
                e[1] = Sym(TESEO[num][1])
for k, v in {'Value': 'Teseo-LIV4F', 'Footprint': LIB + ':ST_Teseo_LCC-18_9.7x10.1mm_P1.1mm',
             'Datasheet': 'https://www.st.com/resource/en/datasheet/teseo-liv4f.pdf',
             'ki_keywords': 'GNSS GPS Galileo BeiDou GLONASS QZSS L1 L5 Teseo module',
             'ki_description': 'ST Teseo-LIV4F L1/L5 GNSS module (LNA + SAW inside), LCC-18 9.7 x 10.1 mm. '
                               'Alternative: Teseo-LIV3FL (L1, pin 7 = VCC_IO, 13 = ANTOFF, 18 reserved)'}.items():
    set_prop(ts, k, v)
sch.add_lib(LIB + ':Teseo-LIV4F', ts)

FP_R = LIB + ':R_0402_1005Metric'
FP_C = LIB + ':C_0402_1005Metric'
FP_C0603 = LIB + ':C_0603_1608Metric'

def _fpos(x, y, rot, side='right'):
    if rot in (0, 180):
        if side == 'left':
            return {'Reference': (x - 2.54, y - 1.27), 'Value': (x - 2.54, y + 1.27), 'just': 'right'}
        return {'Reference': (x + 2.54, y - 1.27), 'Value': (x + 2.54, y + 1.27), 'just': 'left'}
    return {'Reference': (x, y - 2.54), 'Value': (x, y + 3.81)}

def R(ref, val, x, y, a, b, rot=0, fp=FP_R, side='right', **kw):
    return sch.part(ref, 'Device:R', val, x, y, rot, {'1': a, '2': b}, fp=fp, field_pos=_fpos(x, y, rot, side), **kw)

def C(ref, val, x, y, a='+3V3', b='GND', rot=0, fp=FP_C, side='right', **kw):
    return sch.part(ref, 'Device:C', val, x, y, rot, {'1': a, '2': b}, fp=fp, field_pos=_fpos(x, y, rot, side), **kw)

def block(title, a, b):
    sch.rect(a, b)
    sch.text(title, (a[0] + 1.27, a[1] + 1.27), size=1.8, bold=True)

def note(s, p, size=1.27):
    sch.text(s, p, size=size)

def flag_label(net, p, n):
    sch._instance('power:PWR_FLAG', '#FLG%02d' % n, 'PWR_FLAG', p[0], p[1], 0)
    sch.label(net, p, 0)

# ================================================================ A. EXPANSION BUS (QWIIC) x 2
block('A - Expansion bus (Qwiic / STEMMA QT), 3.3 V from the FC', (10.16, 10.16), (142.24, 78.74))
QW = {'1': 'GND', '2': '+3V3', '3': 'I2C_SDA', '4': 'I2C_SCL'}
sch.part('J1', 'Connector_Generic:Conn_01x04', 'Qwiic', 35.56, 38.1, 0, dict(QW),
         fp=LIB + ':JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal',
         fields={'Note': 'JST SH 1.0 mm 4-pin side entry, top side, right edge (mouth +u), right above FC J3. '
                         'Rev B: no J2 pass-through (the flow board has its own FC port J4)'},
         field_pos={'Reference': (30.48, 30.48), 'Value': (30.48, 46.99), 'just': 'left'})
note('Qwiic pinout:\n1 GND\n2 +3.3 V (FC expansion LDO, VEXP)\n3 SDA\n4 SCL\n'
     'Pull-ups on the FC (2.2 k), none here.\nStandard 1:1 Qwiic cable.', (12.7, 55.88))
C('C1', '10uF', 109.22, 39.37, '+3V3', 'GND', fp=FP_C0603, fields={'Note': 'Bus input bulk, next to J1, 10 V X5R'})
sch.pwr_flag('GND', (124.46, 40.64))
flag_label('+3V3', (104.14, 27.94), 10)
note('No LDO: 3.3 V from the FC expansion\nLDO (VEXP, 300 mA), shared with\nthe flow board. GNSS: about 49 mA\ntracking (LIV4F L1+L5), 36 mA (LIV3FL).', (93.98, 55.88))

# ================================================================ B. GNSS + RF
block('B - GNSS receiver ST Teseo-LIV4F (alt. Teseo-LIV3FL), active patch module on U.FL', (146.05, 10.16), (287.02, 110.49))
sch.part('U1', LIB + ':Teseo-LIV4F', 'Teseo-LIV4F', 236.22, 55.88, 0,
         {'8': ('W', '+3V3'), '6': ('W', '+3V3'), '7': ('W', 'VIO_OPT'), '2': 'GPS_TXD', '3': 'GPS_RXD', '4': 'PPS', '5': None,
          '9': 'RESET_N', '11': 'RF_IN', '13': None, '14': 'VCC_RF', '15': None, '16': 'I2C_SDA', '17': 'I2C_SCL',
          '18': 'PRG', '1': 'GND', '10': 'GND', '12': 'GND'},
         fields={'Note': 'Bottom side, under the antenna module. Fitted: TESEO-LIV4FTR (active, LNA + SAW inside). '
                         'Alternative: TESEO-LIV3FL (NRND, until 12/2028): fit R5. I2C 0x3A on the Qwiic bus'},
         field_pos={'Reference': (251.46, 36.83), 'Value': (251.46, 39.37), 'just': 'left'})
for num_, net_ in (('8', '+3V3'), ('7', 'VIO_OPT'), ('6', '+3V3')):
    pt_, out_, _ = sch.pin_end('U1', num_)
    q_ = (pt_[0], pt_[1] - 2.54)
    sch.wire(pt_, q_); sch.label(net_, q_, 90)
C('C2', '4.7uF', 200.66, 25.4, '+3V3', 'GND', fp=FP_C0603, fields={'Note': 'VCC bulk at pin 8, 10 V X5R'})
C('C3', '100nF', 210.82, 25.4, '+3V3', 'GND', fields={'Note': 'VCC (pin 8)'})
C('C4', '100nF', 220.98, 25.4, '+3V3', 'GND', fields={'Note': 'VBAT (pin 6) / VCC_IO (pin 7)'})
R('R5', '0R', 271.78, 25.4, '+3V3', 'VIO_OPT', dnp=True,
  fields={'Note': 'Fit ONLY with Teseo-LIV3FL (pin 7 = VCC_IO). Pin 7 is reserved on the Teseo-LIV4F: leave open'})
R('R6', '100k', 271.78, 45.72, '+3V3', 'GPS_RXD', fields={'Note': 'Keeps the UART RX idle high when TP5 is not connected'})
# RF: active patch module (own LNA, ground and tuning) on a 60 mm coax -> U.FL J2 -> 50 ohm line -> RF_IN.
# No DC block: the Teseo-LIV4F puts VCC on RF_IN (short-circuit protected) and powers the antenna LNA through the coax.
sch.part('J2', 'Connector:Conn_Coaxial', 'U.FL', 170.18, 50.8, 180, {'1': ('W', 'RF_IN'), '2': 'GND'},
         fp=LIB + ':U.FL_Hirose_U.FL-R-SMT-1_Vertical',
         fields={'Note': 'Hirose U.FL-R-SMT-1(10), top side, south of the antenna module. Mates the I-PEX MHF I plug of '
                         'the Taoglas AGGBP.SLS.18A.07.0060A active patch (18 x 18 x 8.57 mm, 60 mm coax, LNA 13.8 dB, '
                         '1.8-5 V, 3-24.5 mA from the coax). Module glued at the board centre, rotated 45 deg'},
         field_pos={'Reference': (163.83, 41.91), 'Value': (163.83, 44.45), 'just': 'left'})
sch.part('L1', 'Device:L', 'DNP', 203.2, 66.04, 180, {'1': 'VCC_RF', '2': ('W', 'RF_IN')}, dnp=True,
         fp=LIB + ':L_0402_1005Metric',
         fields={'Note': 'Antenna bias choke, fit ONLY with the Teseo-LIV3FL (RF_IN DC-blocked inside, antenna supply '
                         'from VCC_RF pin 14): 0402 RF inductor, high impedance at 1.575 GHz (value per the ST LIV3FL '
                         'reference design). Leave open with the Teseo-LIV4F (bias on RF_IN)'},
         field_pos={'Reference': (205.74, 64.77), 'Value': (205.74, 67.31), 'just': 'left'})
j1 = sch.pin_end('J2', '1')[0]; l2 = sch.pin_end('L1', '2')[0]
sch.wire(j1, (l2[0], j1[1]), l2); sch.junction((l2[0], j1[1])); sch.label('RF_IN', (j1[0] + 5.08, j1[1]), 0)
note('RF: 50 ohm coplanar line (1.0 / 0.2 mm, bottom) J2 -> via -> pin 11, stitching vias along it.\n'
     'GND_RF pins 10 / 12 and J2 shield: solid to both pours. Antenna module tuned by the vendor\n'
     '(own ground plane): no matching network. Nothing above the module; route the coax away from it.', (149.86, 80.01))
note('Teseo-LIV4F (fitted): pin 7 / 13 / 15 reserved (open), 18 = PRG, RF_IN carries VCC (antenna LNA).\n'
     'Teseo-LIV3FL (alternative): fit R5 (VCC_IO), 13 = ANTOFF (open), 18 reserved (open), fit L1.\n'
     'VBAT on +3V3 (both modules need VBAT >= 3.0 V at 3.3 V I/O): no backup supercap;\n'
     'the receiver keeps its almanac / predicted ephemeris in its own flash.\n'
     'WAKEUP open (internal bias). RESET_N / PRG / UART on test pads (Teseo Suite).\n'
     'I2C slave 0x3A (default), open drain, pull-ups on the FC.', (149.86, 90.17))

# ================================================================ C. COMPASS
block('C - Compass IIS2MDC on the Qwiic bus (address 0x1E)', (10.16, 82.55), (142.24, 160.02))
sch.part('U3', 'Sensor_Magnetic:LIS2MDL', 'IIS2MDC', 60.96, 119.38, 0,
         {'1': 'I2C_SCL', '3': '+3V3', '4': 'I2C_SDA', '5': 'MAG_C1', '6': 'GND', '7': None,
          '9': ('W', '+3V3'), '10': ('W', '+3V3')},
         fp=LIB + ':LGA-12_2x2mm_P0.5mm',
         fields={'Note': 'IIS2MDCTR, bottom side, front edge, axes aligned with the board axes, 18 mm from the GNSS module. '
                         'CS high = I2C. DRDY not used (polled)'},
         field_pos={'Reference': (66.04, 104.14), 'Value': (66.04, 134.62), 'just': 'left'})
sch.tie('U3', ['9', '10'], '+3V3', sym_at=0)
C('C6', '220nF', 88.9, 132.08, 'MAG_C1', 'GND', fields={'Note': 'IIS2MDC C1: 220 nF, ESR < 200 mOhm, close to pins 5-6'})
C('C7', '100nF', 101.6, 132.08, '+3V3', 'GND', fields={'Note': 'IIS2MDC Vdd'})
note('Qwiic bus (FC I2C1): GNSS 0x3A, compass 0x1E, ToF 0x29, flow bridge 0x3B: no address clash.\n'
     'Same orientation as rev A (bottom side, 0 deg): same rotation matrix in the firmware.', (12.7, 147.32))

# ================================================================ D. PPS LED, TEST PADS, MOUNTING
block('D - PPS indicator, test pads, mounting', (146.05, 114.3), (287.02, 160.02))
R('R2', '1k', 167.64, 124.46, 'PPS', ('W', 'LED_A'), side='left',
  fields={'Note': 'LED current about 1.3 mA from the PPS output (no strap on the Teseo PPS pin, no driver needed)'})
sch.part('D2', 'Device:LED', 'green', 167.64, 132.08, 90, {'2': ('W', 'LED_A'), '1': 'GND'},
         fp=LIB + ':LED_0402_1005Metric', fields={'Note': 'PPS LED, top side: blinks once per second with a fix'},
         field_pos={'Reference': (170.18, 130.81), 'Value': (170.18, 133.35), 'just': 'left'})
for k, (tp, net, nt) in enumerate([('TP1', 'PRG', 'Teseo-LIV4F PRG (pin 18): firmware update with Teseo Suite'),
                                   ('TP2', 'RESET_N', 'RESET_N, active low (Teseo Suite needs it for a firmware update)'),
                                   ('TP3', 'GND', 'GND'),
                                   ('TP4', 'GPS_TXD', 'GNSS UART TX (module output, 3.3 V)'),
                                   ('TP5', 'GPS_RXD', 'GNSS UART RX (module input, 3.3 V)')]):
    x = 190.5 + 10.16 * k
    sch.part(tp, 'Connector:TestPoint', net, x, 127.0, 0, {'1': net}, fp=LIB + ':TestPoint_Pad_D1.0mm',
             fields={'Note': nt}, stub=2.54,
             field_pos={'Reference': (x + 1.27, 120.65), 'Value': (x + 1.27, 118.11), 'just': 'left'})
for k in range(4):
    x = 213.36 + 10.16 * k
    sch.part('H%d' % (k + 1), 'Mechanical:MountingHole_Pad', 'M2', x, 142.24, 0, {'1': 'GND'},
             fp=LIB + ':MountingHole_PTH_2.2mm_M2_Pad3.6mm',
             fields={'Note': 'M2 hole, 20 x 20 pattern (as the FC). Spacer S2 to the FC stack'},
             field_pos={'Reference': (x, 135.89), 'Value': (x, 138.43)}, in_bom=False)
note('Stack: FC on its grommets, spacers S2, GNSS board on top (6 mm FC -> GPS).\n'
     'Keep-out r 2.6 mm around each hole on both sides.', (205.74, 151.13))

sch.write(OUT)
json.dump({'%s.%s' % k: v for k, v in sch.expected.items()}, open(OUT + '.expected.json', 'w'), indent=0)
json.dump(sorted('%s.%s' % k for k in sch.nc), open(OUT + '.nc.json', 'w'))
parts = {}
for ref, P in sch.parts.items():
    parts[ref] = dict(lib_id=P['lib_id'], value=P['value'], fp=P['fp'], fields=P['fields'], dnp=P['dnp'])
json.dump(parts, open(OUT + '.parts.json', 'w'), indent=1)
print('ok', len(sch.parts), 'parts')
