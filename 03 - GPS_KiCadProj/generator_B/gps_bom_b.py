# ACwing GPS rev B: assembly BoM (+ Costing sheet), JLCPCB BoM and JLCPCB pick-and-place (CPL).
#   python3 gps_bom_b.py <project dir> <position csv from kicad-cli pcb export pos>   (KiCad 10 pcbnew, openpyxl)
import sys, os, re, json, csv
import pcbnew
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

OUT, POS = sys.argv[1], sys.argv[2]
PROJECT = 'ACwing_GPS_B'
parts = json.load(open(os.path.join(OUT, PROJECT + '.kicad_sch.parts.json')))
b = pcbnew.LoadBoard(os.path.join(OUT, PROJECT + '.kicad_pcb'))
side = {f.GetReference(): ('Bottom' if f.IsFlipped() else 'Top') for f in b.GetFootprints()}
key = lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0))
Q, E = 'LCSC quote', 'Estimate'
# (value, footprint) -> MPN, manufacturer, LCSC/JLC #, package, description, note, JLC footprint label,
#                       unit price @10 boards, @100 boards (USD), price basis
TAB = {
 ('Teseo-LIV4F', 'ST_Teseo_LCC-18_9.7x10.1mm_P1.1mm'): ('TESEO-LIV4FTR', 'STMicroelectronics', 'C6284698', 'LCC-18 9.7 x 10.1 x 2.4 mm',
     'GNSS module L1/L5, GPS/Galileo/BeiDou/GLONASS/QZSS, LNA + SAW inside, UART + I2C',
     'Bottom side. LCSC stock is irregular: if out of stock, consign it (DigiKey 497-TESEO-LIV4FTRCT-ND, RS 275-1388). '
     'Alternative: TESEO-LIV3FL (NRND, until 12/2028) with R5 fitted. MSL 3', 'LCC-18', 11.5, 10.0, E),
 ('Patch 18x18x4 L1', 'Patch_18x18x4_Pin_Slot'): ('BWGNSCNX18-18W4', 'BAT WIRELESS', 'C784395', 'Ceramic patch 18 x 18 x 4 mm, pin',
     'Passive GNSS patch antenna, 1575.42 MHz, 50 ohm, pin feed', 'Top side, centre at (-3, 0), rotated 45 deg, on its own double-sided '
     'adhesive; feed pin soldered from the bottom (hand soldering / JLC THT). Check the feed-pin offset against the slot (1.1 ... 2.9 mm)',
     'Through hole 18x18', 0.54, 0.39, Q),
 ('IIS2MDC', 'LGA-12_2x2mm_P0.5mm'): ('IIS2MDCTR', 'STMicroelectronics', 'C2655002', 'LGA-12 (2x2)', '3-axis magnetometer, I2C 0x1E',
     'Bottom side, front edge, axes aligned with the board (same rotation matrix as rev A)', 'LGA-12 (2x2)', 3.69, 2.98, Q),
 ('Qwiic', 'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal'): ('SM04B-SRSS-TB(LF)(SN)', 'JST', 'C160404', 'JST SH 4P side entry, h 2.9 mm',
     'Connector, JST SH, 4 positions, 1.0 mm pitch, side entry', 'Top side, right edge at v = +3.85 (above FC J3), mouth +X',
     'SMD,P=1mm,Side entry (JST SH 4P)', 0.25, 0.18, E),
 ('10uF', 'C_0603_1608Metric'): ('CL10A106KP8NNNC', 'Samsung Electro-Mechanics', 'C19702', '0603 (1608 metric), h 0.9 mm', 'Capacitor, MLCC, 10 uF, 10 V, X5R', 'Bus input bulk next to J1 (top)', '0603', 0.0287, 0.0287, Q),
 ('4.7uF', 'C_0603_1608Metric'): ('CL10A475KO8NNNC', 'Samsung Electro-Mechanics', 'C19666', '0603 (1608 metric), h 0.9 mm', 'Capacitor, MLCC, 4.7 uF, 16 V, X5R', 'Module VCC bulk', '0603', 0.008, 0.006, E),
 ('100nF', 'C_0402_1005Metric'): ('CL05B104KO5NNNC', 'Samsung Electro-Mechanics', 'C1525', '0402 (1005 metric)', 'Capacitor, MLCC, 100 nF, 16 V, X7R', '', '0402', 0.0049, 0.0049, Q),
 ('220nF', 'C_0402_1005Metric'): ('CL05B224KO5NNNC', 'Samsung Electro-Mechanics', 'C16772', '0402 (1005 metric)', 'Capacitor, MLCC, 220 nF, 16 V, X7R', 'IIS2MDC C1 (ESR < 200 mOhm)', '0402', 0.0054, 0.0054, Q),
 ('33pF', 'C_0402_1005Metric'): ('0402CG330J500NT', 'FH (Guangdong Fenghua)', 'C1562', '0402 (1005 metric)', 'Capacitor, MLCC, 33 pF, 50 V, C0G', 'RF DC block in front of RF_IN', '0402', 0.002, 0.002, E),
 ('0R', 'R_0402_1005Metric'): ('0402WGF0000TCE', 'UNI-ROYAL', 'C17168', '0402 (1005 metric)', 'Resistor, 0 Ohm, 1/16 W', 'R20: series element of the antenna match (0R until a VNA check)', '0402', 0.001, 0.001, E),
 ('100k', 'R_0402_1005Metric'): ('0402WGF1003TCE', 'UNI-ROYAL', 'C25741', '0402 (1005 metric)', 'Resistor, 100 kOhm, 1 %, 1/16 W', 'UART RX idle pull-up', '0402', 0.001, 0.001, E),
 ('1k', 'R_0402_1005Metric'): ('0402WGF1001TCE', 'UNI-ROYAL', 'C11702', '0402 (1005 metric)', 'Resistor, 1 kOhm, 1 %, 1/16 W', 'PPS LED current about 1.3 mA', '0402', 0.001, 0.001, E),
 ('green', 'LED_0402_1005Metric'): ('XL-1005UGC', 'XINGLIGHT', 'C965793', '0402 (1005 metric)', 'LED, green, 0402', 'PPS indicator, top side', '0402', 0.012, 0.008, E),
}
DNP_INFO = {
 'C20': ('to be chosen (C0G 0402 or RF inductor)', 'Antenna match, shunt: fit only after a VNA check of the patch on this board'),
 'R5': ('0402WGF0000TCE (C17168)', 'Fit only with the Teseo-LIV3FL (pin 7 = VCC_IO). Leave open with the Teseo-LIV4F (pin 7 reserved)'),
}
NOT_ASSEMBLED = [
 ('H', 'M2', 'Mounting hole, M2, 20 x 20 pattern, plated, GND ring', 'Keep-out r 2.6 mm on both sides for the S2 spacer / screw head'),
 ('TP', 'Test pad', 'Test pads PRG, RESET_N, GND, GNSS TX, GNSS RX (bottom)', 'Teseo Suite over a 3.3 V USB-UART on TP4 / TP5; firmware update needs RESET_N (TP2) and, for the LIV4F, PRG (TP1)'),
]
groups, skipped, dnp = {}, [], []
for ref, v in parts.items():
    fpn = v['fp'].split(':')[1]
    if ref.startswith(('TP', 'H')):
        skipped.append(ref); continue
    if v.get('dnp'):
        dnp.append(ref); continue
    k = (v['value'], fpn)
    if k not in TAB:
        raise SystemExit('no MPN for %s %s' % (ref, k))
    groups.setdefault((k, side[ref]), []).append(ref)

FONT = 'Arial'
thin = Side(style='thin', color='BFBFBF')
def style_header(ws, r):
    for c in ws[r]:
        c.font = Font(name=FONT, size=10, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='305496')
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
wb = Workbook(); ws = wb.active; ws.title = 'BoM'
hdr = ['Item', 'Quantity', 'Part Reference', 'Value', 'MPN', 'Manufacturer', 'LCSC / JLCPCB #', 'Package', 'Description', 'Side', 'Notes']
ws.append(['ACwing GPS rev B - assembly BoM (1 board)'])
ws.append(['Source: ACwing_GPS_B.kicad_sch / ACwing_GPS_B.kicad_pcb, 2026-12-02. LCSC numbers from the LCSC catalogue; '
           'U1 stock at LCSC is irregular (consign it if needed). AE1 is a through-hole part (hand soldering).'])
ws.append([]); ws.append(hdr); H = 4
rows = sorted(groups.items(), key=lambda kv: key(sorted(kv[1], key=key)[0]))
for i, ((k, sd), refs) in enumerate(rows, 1):
    t = TAB[k]; refs = sorted(refs, key=key)
    ws.append([i, len(refs), ', '.join(refs), k[0], t[0], t[1], t[2], t[3], t[4], sd, t[5]])
last = ws.max_row
ws.append([])
ws.append(['Total', '=SUM(B%d:B%d)' % (H + 1, last), 'Total placements (assembled parts)', '-', '=COUNTA(E%d:E%d)' % (H + 1, last),
           'line items', '-', '-', '-', '-', 'Not-assembled items listed below'])
tot = ws.max_row
ws.append([]); ws.append(['Not assembled (PCB features / DNP)']); na0 = ws.max_row
ws.append(hdr); NA_H = ws.max_row
n = 0
for pref, val, desc, note in NOT_ASSEMBLED:
    refs = sorted([r for r in skipped if re.match(pref + r'\d', r)], key=key)
    n += 1
    ws.append(['NA%d' % n, len(refs), ', '.join(refs), val, 'N/A (PCB feature)', 'N/A', 'N/A', '-', desc,
               ', '.join(sorted({side[r] for r in refs})), note])
for r in sorted(dnp, key=key):
    n += 1
    mpn, note = DNP_INFO[r]
    ws.append(['NA%d' % n, 1, r, 'DNP', mpn, '-', 'DNP', '0402 (1005 metric)', parts[r]['fields'].get('Note', ''), side[r], note])
end = ws.max_row
for row in ws.iter_rows(min_row=1, max_row=end):
    for c in row:
        c.font = Font(name=FONT, size=10); c.alignment = Alignment(wrap_text=True, vertical='top')
ws['A1'].font = Font(name=FONT, size=13, bold=True)
ws['A2'].font = Font(name=FONT, size=9, italic=True, color='595959')
style_header(ws, H); style_header(ws, NA_H)
ws.cell(na0, 1).font = Font(name=FONT, size=11, bold=True)
for r in list(range(H + 1, last + 1)) + list(range(NA_H + 1, end + 1)):
    for c in ws[r]:
        c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
for c in ws[tot]:
    c.font = Font(name=FONT, size=10, bold=True)
for col, w in zip('ABCDEFGHIJK', (6, 9, 22, 16, 24, 22, 20, 24, 40, 9, 60)):
    ws.column_dimensions[col].width = w
ws.freeze_panes = 'A5'

# ---------------------------------------------------------------- Costing
cs = wb.create_sheet('Costing')
cs.append(['ACwing GPS rev B - component costing (assembled parts, USD)'])
cs.append(['Blue = input prices; black = formulas. "Estimate" rows are typical distributor prices, not quotes. PCB, assembly fees and the cable are not included.'])
cs.append([])
ch = ['References', 'Qty / board', 'MPN', 'Source', 'Unit price @10 boards', 'Unit price @100 boards', 'Cost / board @10', 'Cost / board @100', 'Price basis']
cs.append(ch); CH = 4
for (k, sd), refs in rows:
    t = TAB[k]; r = cs.max_row + 1
    cs.append([', '.join(sorted(refs, key=key)), len(refs), t[0], t[2], t[7], t[8], '=B%d*E%d' % (r, r), '=B%d*F%d' % (r, r), t[9]])
cl = cs.max_row
cs.append([])
cs.append(['Total per board', '=SUM(B%d:B%d)' % (CH + 1, cl), '', '', '', '', '=SUM(G%d:G%d)' % (CH + 1, cl), '=SUM(H%d:H%d)' % (CH + 1, cl), ''])
ct = cs.max_row
u1 = next(r for r in range(CH + 1, cl + 1) if cs.cell(r, 1).value == 'U1')
cs.append(['Share of U1 (Teseo-LIV4F)', '', '', '', '', '', '=G%d/G%d' % (u1, ct), '=H%d/H%d' % (u1, ct), 'The GNSS module is most of the cost'])
for row in cs.iter_rows(min_row=1, max_row=cs.max_row):
    for c in row:
        c.font = Font(name=FONT, size=10); c.alignment = Alignment(wrap_text=True, vertical='top')
cs['A1'].font = Font(name=FONT, size=13, bold=True)
cs['A2'].font = Font(name=FONT, size=9, italic=True, color='595959')
style_header(cs, CH)
for r in range(CH + 1, cl + 1):
    for col in (5, 6):
        cs.cell(r, col).font = Font(name=FONT, size=10, color='0000FF'); cs.cell(r, col).number_format = '$#,##0.000'
    for col in (7, 8):
        cs.cell(r, col).number_format = '$#,##0.000'
    for c in cs[r]:
        c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
for col in (7, 8):
    cs.cell(ct, col).number_format = '$#,##0.00'; cs.cell(ct + 1, col).number_format = '0.0%'
for c in cs[ct]:
    c.font = Font(name=FONT, size=10, bold=True)
for col, w in zip('ABCDEFGHI', (22, 10, 24, 24, 13, 13, 14, 14, 16)):
    cs.column_dimensions[col].width = w
wb.save(os.path.join(OUT, PROJECT + '_BoM.xlsx'))

# ---------------------------------------------------------------- JLCPCB BoM
jw = Workbook(); js = jw.active; js.title = 'Sheet1'
js.append(['Comment', 'Designator', 'Footprint', 'JLCPCB Part #'])
jg = {}
for (k, sd), refs in rows:
    t = TAB[k]
    g = jg.setdefault(t[0], [t, []]); g[1] += refs
for mpn, (t, refs) in sorted(jg.items(), key=lambda kv: key(sorted(kv[1][1], key=key)[0])):
    js.append([mpn, ','.join(sorted(refs, key=key)), t[6], t[2] if t[2].startswith('C') and t[2][1:].isdigit() else ''])
for row in js.iter_rows():
    for c in row:
        c.font = Font(name=FONT, size=10, bold=(c.row == 1))
for col, w in zip('ABCD', (26, 30, 34, 16)):
    js.column_dimensions[col].width = w
jw.save(os.path.join(OUT, PROJECT + '_BoM_JLCPCB.xlsx'))

# ---------------------------------------------------------------- JLCPCB CPL (KiCad position export, drill/place origin at
# the lower-left corner, mm). Assembled parts only: holes, test pads and DNP parts left out (AE1 = THT, hand soldered).
CORR = {'LGA-12_2x2mm_P0.5mm': 0}            # check every part in the JLC placement preview
def assembled(ref):
    p = parts.get(ref)
    return p is not None and not p.get('dnp') and not re.match(r'^(TP|H)\d', ref)
cpl = []
for r in csv.DictReader(open(POS)):
    if not assembled(r['Ref']):
        continue
    rot = (round(float(r['Rot'])) + CORR.get(r['Package'], 0)) % 360
    cpl.append((r['Ref'], '%.4fmm' % float(r['PosX']), '%.4fmm' % float(r['PosY']), 'Top' if r['Side'] == 'top' else 'Bottom', rot))
cpl.sort(key=lambda x: key(x[0]))
missing = sorted({r for r in parts if assembled(r)} - {x[0] for x in cpl}, key=key)
assert not missing, missing
cw = Workbook(); cws = cw.active; cws.title = 'Sheet1'
cws.append(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
for x in cpl:
    cws.append(list(x))
for row in cws.iter_rows():
    for c in row:
        c.font = Font(name='Arial', size=10, bold=(c.row == 1))
for col, w in zip('ABCDE', (13.56, 16.22, 14.44, 12.33, 14.11)):
    cws.column_dimensions[col].width = w
cw.save(os.path.join(OUT, PROJECT + '_CPL.xlsx'))
print('BoM lines', len(rows), 'placements', sum(len(v) for v in groups.values()), '| JLC lines', len(jg), '| not assembled', n,
      '| CPL rows', len(cpl), '(top %d, bottom %d)' % (sum(x[3] == 'Top' for x in cpl), sum(x[3] == 'Bottom' for x in cpl)))
