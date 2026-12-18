# ACwing GPS rev B: board from the netlist (KiCad 10 pcbnew). 40 x 40 mm, r 2 corners, centred on (150, 100) like the
# FC and the ESC, 20 x 20 M2 holes, 2 layers, 1.0 mm.
#   python3 gen_pcb_gps_b.py <project dir> <netlist.xml> [--place-only]
# Top: Taoglas AGGBP.SLS.18A active patch module (outline only, glued at the centre, rotated 45 deg so its corners
# clear the 20 x 20 holes), U.FL J2 south of it, Qwiic J1 on the right edge (above FC J3), PPS LED, logo.
# Bottom: Teseo module, 50 ohm coplanar line J2 -> via -> pin 11, LIV3FL bias choke L1 (DNP), compass far left,
# test pads. Bottom parts avoid the tall FC top parts (J3 / J4 / J2 / J6 / J5 2.9 mm, L3 4.0 mm, USB-C) with the
# 6 mm FC -> GPS gap.
import sys, json, math, uuid
import xml.etree.ElementTree as ET
import pcbnew

OUT, NETXML = sys.argv[1], sys.argv[2]
PROJECT = 'ACwing_GPS_B'
LIBDIR = OUT + '/ACwing_GPS.pretty'
OX, OY = 150.0, 100.0
HALF, RC = 20.0, 2.0
HOLES = [(10, 10), (-10, 10), (-10, -10), (10, -10)]       # H1..H4, board frame (u right, v up), mm
MM = pcbnew.FromMM
def P(u, v): return pcbnew.VECTOR2I(MM(OX + u), MM(OY - v))
def B(p): return (pcbnew.ToMM(p.x) - OX, OY - pcbnew.ToMM(p.y))
NS = uuid.UUID('6f1c2d1e-3b7a-4c55-9a0e-1d2c3b4a5f60')
def uid(*k): return str(uuid.uuid5(NS, '/'.join(map(str, k))))

board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
ds.SetBoardThickness(MM(1.0))
ds.SetAuxOrigin(P(-HALF, -HALF)); ds.SetGridOrigin(P(-HALF, -HALF))

# ---------------------------------------------------------------- outline
def seg(a, b_, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
    s.SetStart(P(*a)); s.SetEnd(P(*b_)); s.SetWidth(MM(w)); board.Add(s)
def arc(a, mid, b_):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetArcGeometry(P(*a), P(*mid), P(*b_)); s.SetWidth(MM(0.1)); board.Add(s)
h, r = HALF, RC
k = r * (1 - math.sqrt(0.5))
seg((-h + r, h), (h - r, h)); seg((h, h - r), (h, -h + r)); seg((h - r, -h), (-h + r, -h)); seg((-h, -h + r), (-h, h - r))
arc((h - r, h), (h - k, h - k), (h, h - r)); arc((h, -h + r), (h - k, -h + k), (h - r, -h))
arc((-h + r, -h), (-h + k, -h + k), (-h, -h + r)); arc((-h, h - r), (-h + k, h - k), (-h + r, h))

# ---------------------------------------------------------------- nets and footprints
root = ET.parse(NETXML).getroot()
nets, pin_net = {}, {}
for n in root.find('nets').findall('net'):
    full = n.get('name'); name = full.lstrip('/')
    if full.startswith('unconnected'):
        full = full.replace('/', '{slash}')         # as eeschema names it (pin name "ANTOFF/RES")
    ni = pcbnew.NETINFO_ITEM(board, full); board.Add(ni); nets[name] = ni
    for nd in n.findall('node'):
        pin_net[(nd.get('ref'), nd.get('pin'))] = ni
parts = json.load(open(OUT + '/%s.kicad_sch.parts.json' % PROJECT))
DSHEET = {c.get('ref'): (c.findtext('datasheet') or '') for c in root.find('components').findall('comp')}
DSHEET = {k_: ('' if v_ == '~' else v_) for k_, v_ in DSHEET.items()}
FPD = {}
def load(ref, lib_name, value):
    lib, name = lib_name.split(':')
    fp = pcbnew.FootprintLoad(LIBDIR, name)
    if fp is None:
        raise SystemExit('footprint not found ' + lib_name)
    fp.SetReference(ref); fp.SetValue(value); fp.SetFPID(pcbnew.LIB_ID('ACwing_GPS', name))
    board.Add(fp); FPD[ref] = fp
    return fp
for ref, info in sorted(parts.items()):
    fp = load(ref, info['fp'], info['value'])
    fp.SetPath(pcbnew.KIID_PATH('/' + uid('sym', ref, 1)))
    for pad in fp.Pads():
        ni = pin_net.get((ref, pad.GetNumber()))
        if ni is not None:
            pad.SetNet(ni)
    if ref in DSHEET:
        fp.SetField('Datasheet', DSHEET[ref]); fp.GetField('Datasheet').SetVisible(False)
    if ref.startswith('H'):
        fp.SetExcludedFromBOM(True)
    for k_, v_ in info.get('fields', {}).items():
        fp.SetField(k_, v_); fp.GetField(k_).SetVisible(False); fp.GetField(k_).SetLayer(pcbnew.F_Fab)
    fp.SetExcludedFromBOM(ref.startswith('H'))
    if info.get('dnp'):
        fp.SetDNP(True); fp.SetExcludedFromPosFiles(True)
for ref, name in (('LOGO1', 'ACwing_Logo_Full_5mm'),):
    fp = load(ref, 'ACwing_GPS:' + name, name)
    fp.SetBoardOnly(True); fp.SetExcludedFromPosFiles(True); fp.SetExcludedFromBOM(True)

def put(ref, u, v, rot, bottom=False):
    fp = FPD[ref]
    if fp.IsFlipped():
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot); fp.SetPosition(P(u, v))
    if bottom:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)

def pad(ref, num):
    return [B(p.GetPosition()) for p in FPD[ref].Pads() if p.GetNumber() == num][0]

# ---------------------------------------------------------------- fixed geometry
PATCH = (0.0, 0.0)             # antenna module centred on the board (symmetric pattern, cable either way)
PATCH_ROT = 45                 # rotated 45 deg: corners clear the 20 x 20 hardware
for i, (u, v) in enumerate(HOLES):
    put('H%d' % (i + 1), u, v, 0)
ANT = pcbnew.FootprintLoad(LIBDIR, 'Taoglas_AGGBP_SLS_18A_Outline')
ANT.SetReference('ANT1'); ANT.SetValue('AGGBP.SLS.18A'); board.Add(ANT); FPD['ANT1'] = ANT
ANT.SetBoardOnly(True); ANT.SetExcludedFromPosFiles(True); ANT.SetExcludedFromBOM(True)
put('ANT1', PATCH[0], PATCH[1], PATCH_ROT)
# Teseo module (bottom, 0 deg): pin 11 (RF_IN, left column) at v = Y11, outer pad end at u = XP (rev B placement kept)
XP = 1.85                      # right courtyard edge at XP + 11.55 = 13.4: clear of FC J3 / J4 (u >= 13.6)
Y11 = -5.5
put('U1', 0, 0, 0, bottom=True)
p11 = pad('U1', '11')
pad_len = 1.8
put('U1', XP + pad_len / 2 - p11[0], Y11 - p11[1], 0, bottom=True)
M = B(FPD['U1'].GetPosition())
# Qwiic J1 on the top, right edge near the front-right corner, mouth +u: 8 mm or more from the patch edge
for rot in (90, 270):
    put('J1', 0, 0, rot)
    mp = [B(p.GetPosition()) for p in FPD['J1'].Pads() if p.GetNumber() == 'MP']
    sig = [B(p.GetPosition()) for p in FPD['J1'].Pads() if p.GetNumber() == '1']
    if mp[0][0] > sig[0][0] + 1:
        break
u_j = HALF - 0.35 - 0.9 - mp[0][0]
put('J1', u_j, 14.0, rot)

print('module centre', [round(x, 3) for x in M])
for n in range(1, 19):
    q = pad('U1', str(n))
    print('  U1.%-2d %-10s (%.3f, %.3f)' % (n, FPD['U1'].FindPadByNumber(str(n)).GetNetname(), q[0], q[1]))
for j in ('J1',):
    print(j, [(p.GetNumber(), p.GetNetname(), tuple(round(x, 3) for x in B(p.GetPosition()))) for p in FPD[j].Pads()])

# ---------------------------------------------------------------- movable parts (explicit spots, see the route plan)
FU = -0.9                                        # RF line: vertical leg at u = FU (bottom), horizontal leg at v = Y11
JV = -16.2                                       # U.FL J2 (top) centre: below the module corner (v = -12.73)
CU = (-15.0, 15.0)                               # compass centre (front-left corner, bottom)
PLACE = [
    # U.FL on the top (signal pad toward the module, rot found below); LIV3FL bias choke (DNP) above the RF corner
    ('L1', FU, -3.6, 90, True),
    # module right column (bottom): 3V3 spine at u 15.0, decoupling, VCC_IO option, RESET pad
    ('R5', 14.455, M[1] - 2.2, 0, True), ('C4', 14.4, M[1] - 1.1 + 0.485, 90, True),
    ('C3', 16.2, M[1] - 3.3 + 0.48, 90, True), ('C2', 17.6, M[1] - 1.1 - 0.775, 270, True),
    ('TP2', 17.2, M[1] - 4.8, 0, True), ('TP3', 18.8, M[1] - 6.5, 0, True),
    # UART / PPS escape north of the right column: TX, RX (pull-up R6), PPS up to the LED
    ('TP4', 13.6, 5.0, 0, True), ('TP5', 14.4, 7.2, 0, True), ('R6', 14.4, 9.3, 270, True), ('TP1', 2.3, 5.0, 0, True),
    # compass in the front-left corner (bottom), C6 south of pin 5, C7 west of pins 9 / 10
    ('U3', CU[0], CU[1], 0, True), ('C6', CU[0] + 0.015, CU[1] - 1.9, 0, True), ('C7', CU[0] - 1.9, CU[1] + 0.25, 270, True),
    # bus bulk next to the J1 supply via (bottom); PPS LED cluster on the top, right of the patch keep-out; logo
    ('C1', 17.4, 13.5, 180, True), ('R2', 16.5, 8.5, 0, False), ('D2', 18.6, 8.5, 180, False),
    ('LOGO1', -15.6, -15.8, 0, False),
]
for ref, u, v, rot, bot in PLACE:
    put(ref, u, v, rot, bottom=bot)
for rj in (0, 90, 180, 270):                     # U.FL: signal pad 1 north (toward the module / the RF via)
    put('J2', FU, JV, rj)
    if pad('J2', '1')[1] > JV + 1.0:
        break
PLACE.append(('J2', FU, JV, rj, False))
if pad('L1', '2')[1] > pad('L1', '1')[1]:          # L1 pad 2 (RF side) at the bottom end
    put('L1', FU, -3.6, 270, bottom=True)
for ref, u, v, rot, bot in PLACE:
    print('%-5s' % ref, [(p.GetNumber(), p.GetNetname(), tuple(round(x, 3) for x in B(p.GetPosition()))) for p in FPD[ref].Pads()])
missing = [r_ for r_ in FPD if r_ not in [x[0] for x in PLACE] + ['U1', 'J1', 'ANT1', 'H1', 'H2', 'H3', 'H4']]
print('not placed:', missing)

if '--place-only' in sys.argv:
    pcbnew.SaveBoard(OUT + '/%s.kicad_pcb' % PROJECT, board); raise SystemExit

# ================================================================ ROUTING (explicit, 0 / 45 / 90 deg segments only)
TOP, BOT = pcbnew.F_Cu, pcbnew.B_Cu
W = {'RF_IN': 1.0, '+3V3': 0.3, 'GND': 0.3}
def track(net, pts, layer=BOT, w=None):
    w = w or W.get(net, 0.15)
    sn = [tuple(pts[0])]
    for c in pts[1:]:                              # snap pad-centre noise (< 20 um) to exact 0 / 90 deg
        a = sn[-1]; c = list(c)
        if abs(c[1] - a[1]) < 0.03: c[1] = a[1]
        if abs(c[0] - a[0]) < 0.03: c[0] = a[0]
        sn.append(tuple(c))
    for a, c in zip(sn, sn[1:]):
        du, dv = c[0] - a[0], c[1] - a[1]
        if abs(du) < 1e-9 and abs(dv) < 1e-9:
            continue
        if not (abs(du) < 1e-6 or abs(dv) < 1e-6 or abs(abs(du) - abs(dv)) < 1e-6):
            raise SystemExit('off-45 segment %s %s %s' % (net, a, c))
        t = pcbnew.PCB_TRACK(board); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w))
        t.SetLayer(layer); t.SetNet(nets[net]); board.Add(t)
VIAS = []
def via(net, q, d=0.5, drill=0.3):
    v_ = pcbnew.PCB_VIA(board); v_.SetPosition(P(*q)); v_.SetWidth(MM(d)); v_.SetDrill(MM(drill))
    v_.SetViaType(pcbnew.VIATYPE_THROUGH); v_.SetNet(nets[net]); board.Add(v_); VIAS.append(q)
pd = lambda ref, n: pad(ref, n)
OUTER = 13.15                                    # right column outer pad end (u)
INNER = XP                                       # left column outer pad end (u)
Y = lambda n: pd('U1', n)[1]                     # module pin heights

# ---- RF: U.FL pad 1 (top) -> short 0.5 mm stub -> via -> 1.0 mm coplanar line (bottom, 0.2 mm gap) north along
# u = FU, east along v = Y11 into pin 11. GND vias on both sides of the line. L1 (DNP, LIV3FL only) taps the line
# from above with a 0.3 mm stub (open stub < 0.5 mm when not fitted).
j2s = pd('J2', '1')
V_RF = (FU, j2s[1] + 1.1)
track('RF_IN', [j2s, V_RF], layer=TOP, w=0.5); via('RF_IN', V_RF, d=0.6, drill=0.3)
track('RF_IN', [V_RF, (FU, Y11), pd('U1', '11')])
for vv in (V_RF[1] + 1.4, -11.0, -9.0, -7.0):
    for du in (-1.2, 1.2):
        via('GND', (FU + du, vv))
via('GND', (FU - 1.2, Y11 - 0.3)); via('GND', (0.3, Y11 + 1.2))
for n_ in ('2',):
    for q in [B(p_.GetPosition()) for p_ in FPD['J2'].Pads() if p_.GetNumber() == n_]:
        e = (q[0] + (1.6 if q[0] > FU else -1.6), q[1])
        track('GND', [q, e], layer=TOP); via('GND', e)
l1a, l1b = pd('L1', '1'), pd('L1', '2')
track('RF_IN', [l1b, (FU, Y11 + 0.5)], w=0.3)
p14 = pd('U1', '14')
track('VCC_RF', [p14, (FU, p14[1]), l1a], w=0.2)
for n_, s_ in (('10', -0.25), ('12', 0.25)):       # GND_RF pins: vias just outside the pad ends
    q = pd('U1', n_); e = (INNER - 0.45, q[1] + s_)
    track('GND', [q, (e[0], q[1]), e]); via('GND', e)

# ---- module left column (bottom): SDA / SCL north, then west to the compass corner; PRG to TP1
U_SDA, U_SCL, U_PRG = 0.6, 1.0, 1.4
B_SDA, B_SCL = 6.0, 6.6                          # westward lanes (between the module and the (-10, +10) hole)
X_SDA, X_SCL = -13.6, -13.0                      # northward columns east of the compass
c_sda, c_scl, c_cs = pd('U3', '4'), pd('U3', '1'), pd('U3', '3')
track('I2C_SDA', [pd('U1', '16'), (U_SDA, Y('16')), (U_SDA, B_SDA), (X_SDA, B_SDA), (X_SDA, c_sda[1]), c_sda])
V_SCLm = (X_SCL, 12.4)                           # SCL from the module hops over the J1 SDA lane on the top layer
track('I2C_SCL', [pd('U1', '17'), (U_SCL, Y('17')), (U_SCL, B_SCL), (X_SCL, B_SCL), V_SCLm]); via('I2C_SCL', V_SCLm)
tp1 = pd('TP1', '1')
track('PRG', [pd('U1', '18'), (U_PRG, Y('18')), (U_PRG, tp1[1] - (tp1[0] - U_PRG)), tp1])

# ---- J1 (top, front-right corner): short top stubs to vias; SDA / SCL lanes west along the front, 3V3 down the right side
j1g, j2, j3, j4 = pd('J1', '1'), pd('J1', '2'), pd('J1', '3'), pd('J1', '4')
V_JD, V_JC, V_J3 = (13.3, j3[1]), (13.3, j4[1]), (16.15, j2[1])
track('I2C_SDA', [j3, V_JD], layer=TOP); via('I2C_SDA', V_JD)
track('I2C_SCL', [j4, V_JC], layer=TOP); via('I2C_SCL', V_JC)
track('+3V3', [j2, V_J3], layer=TOP); via('+3V3', V_J3)
via('GND', (13.3, j1g[1])); track('GND', [j1g, (13.3, j1g[1])], layer=TOP)
L_SCL, L_3V3 = 16.4, 18.2
V_SCLt = (-12.75, L_SCL)
track('I2C_SDA', [V_JD, (X_SDA + 0.25, V_JD[1]), (X_SDA, c_sda[1])])
track('I2C_SCL', [V_JC, (V_JC[0], L_SCL), V_SCLt, (c_scl[0] + (L_SCL - c_scl[1]), L_SCL), c_scl])
track('I2C_SCL', [V_SCLm, (V_SCLt[0], V_SCLm[1] + (V_SCLt[0] - V_SCLm[0])), V_SCLt], layer=TOP); via('I2C_SCL', V_SCLt)

# ---- compass (bottom): C6 on C1, C7 on the supply, CS to 3V3 through a short top hop, 3V3 band along the front edge
c5, c6p = pd('U3', '5'), pd('C6', '1')
track('MAG_C1', [c5, (c5[0], c6p[1] + (c6p[0] - c5[0])), c6p], w=0.15)
g6, c6g = pd('U3', '6'), pd('C6', '2')
track('GND', [g6, (g6[0], c6g[1] + (g6[0] - c6g[0])), c6g], w=0.2)
p8, p9, p10 = pd('U3', '8'), pd('U3', '9'), pd('U3', '10')
c7v, c7g = pd('C7', '1'), pd('C7', '2')
track('GND', [p8, (c7g[0], p8[1])], w=0.2)
track('+3V3', [p9, p10], w=0.2); track('+3V3', [p10, (c7v[0], p10[1])], w=0.2)
V_CS = (c_cs[0] + 0.825, c_cs[1] + 0.3)
track('+3V3', [c_cs, (V_CS[0] - 0.3, c_cs[1]), V_CS], w=0.2); via('+3V3', V_CS)
V_CSn = (V_CS[0], L_3V3)
track('+3V3', [V_CS, V_CSn], layer=TOP, w=0.2); via('+3V3', V_CSn)
track('+3V3', [V_J3, (V_J3[0], L_3V3), (c7v[0], L_3V3), c7v])
via('GND', (c7g[0] - 0.75, c7g[1])); track('GND', [c7g, (c7g[0] - 0.75, c7g[1])])
via('GND', (c6g[0] - 0.8, c6g[1])); track('GND', [c6g, (c6g[0] - 0.8, c6g[1])])
for vv in ((V_JD[1] + L_SCL) / 2, (L_SCL + L_3V3) / 2):   # tie the pour strips between the front-edge lanes
    for k_ in range(12):
        via('GND', (-11.0 + 2.0 * k_, vv))

# ---- module right column (bottom): TX / RX / PPS north (nested), 3V3 down the right side, decoupling, VCC_IO option, RESET
SP = 15.0
tx, rx, pps = pd('U1', '2'), pd('U1', '3'), pd('U1', '4')
tp4, tp5 = pd('TP4', '1'), pd('TP5', '1')
track('GPS_TXD', [tx, (tp4[0], tx[1]), tp4], w=0.2)
track('GPS_RXD', [rx, (tp5[0], rx[1]), tp5, pd('R6', '2')], w=0.2)
V_PPS = (15.2, 8.5)
track('PPS', [pps, (V_PPS[0], pps[1]), V_PPS], w=0.2); via('PPS', V_PPS)
track('PPS', [V_PPS, pd('R2', '1')], layer=TOP, w=0.2)
track('Net-(D2-A)', [pd('R2', '2'), pd('D2', '2')], layer=TOP, w=0.2)
r6v = pd('R6', '1'); track('+3V3', [r6v, (V_J3[0], r6v[1])], w=0.2)
p6, p7, p8m, p9m = pd('U1', '6'), pd('U1', '7'), pd('U1', '8'), pd('U1', '9')
track('+3V3', [V_J3, (V_J3[0], p6[1])])                       # right-side supply
track('+3V3', [p6, pd('C2', '1')])                            # VBAT line: C4, spine, supply, C2
track('+3V3', [(SP, p6[1]), (SP, p8m[1])])                    # spine
track('+3V3', [p8m, pd('C3', '1')])                           # VCC line
track('+3V3', [V_J3, pd('C1', '1')], w=0.3)
track('VIO_OPT', [p7, pd('R5', '2')], w=0.2)
tp2 = pd('TP2', '1'); track('RESET_N', [p9m, (tp2[0] - (p9m[1] - tp2[1]), p9m[1]), tp2], w=0.2)
for ref, n_, d in (('C4', '2', (0, 0.55)), ('C3', '2', (0.7, 0)), ('C2', '2', (0, -0.6)), ('TP3', '1', (0, -0.9)),
                   ('C1', '2', (0.0, -0.75))):
    q = pd(ref, n_); e = (q[0] + d[0], q[1] + d[1])
    track('GND', [q, e]); via('GND', e)

# ================================================================ GND stitching: a via wherever one fits (both layers clear)
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
def item_poly(it, layer, grow):
    sp = pcbnew.SHAPE_POLY_SET()
    it.TransformShapeToPolygon(sp, layer, MM(grow), MM(0.005), pcbnew.ERROR_INSIDE)
    return unary_union([Polygon([B(sp.Outline(i).CPoint(j)) for j in range(sp.Outline(i).PointCount())])
                        for i in range(sp.OutlineCount())])
def foreign(layer, grow):
    g = []
    for f in board.GetFootprints():
        for p_ in f.Pads():
            if p_.IsOnLayer(layer) and p_.GetNetname() != 'GND':
                g.append(item_poly(p_, layer, grow))
    for t in board.GetTracks():
        if t.IsOnLayer(layer) and t.GetNetname() != 'GND':
            g.append(item_poly(t, layer, grow))
    return unary_union(g)
CLR = 0.2 + 0.25
fT, fB = foreign(TOP, CLR), foreign(BOT, CLR)
gnd_tr = unary_union([item_poly(t, t.GetLayer(), 0.15 + 0.25) for t in board.GetTracks() if t.GetNetname() == 'GND' and t.GetClass() == 'PCB_TRACK'])
court = []                                        # no stitching via under a part body (bottom courtyards, top antenna excepted)
for f in board.GetFootprints():
    if f.GetReference().startswith(('H', 'LOGO', 'ANT')):
        continue
    f.BuildCourtyardCaches()
    c = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    court.append(unary_union([Polygon([B(c.Outline(i).CPoint(j)) for j in range(c.Outline(i).PointCount())]) for i in range(c.OutlineCount())]))
court = unary_union(court)
holes_k = unary_union([Point(hh).buffer(2.6 + 0.3) for hh in HOLES])
inside = sbox(-HALF + 0.9, -HALF + 0.9, HALF - 0.9, HALF - 0.9)
nst = 0
for i in range(-10, 11):
    for j in range(-10, 11):
        q = (i * 2.0 + 1.0 * (j % 2), j * 2.0)
        pt = Point(q)
        if not inside.contains(pt) or pt.intersects(holes_k):
            continue
        pv = pt.buffer(0.25)
        if pv.intersects(fT) or pv.intersects(fB) or pv.intersects(court) or pv.intersects(gnd_tr):
            continue
        if any(math.dist(q, v_) < 1.2 for v_ in VIAS):
            continue
        via('GND', q); nst += 1
print('stitching vias', nst, 'total vias', len(VIAS))

# ================================================================ zones and rule areas
def zone(poly_pts, layer, net=None, name='', rule=False, prio=0, vias_ok=False):
    z = pcbnew.ZONE(board); z.SetLayer(layer)
    if rule:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(not vias_ok)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(nets[net]); z.SetAssignedPriority(prio)
        z.SetLocalClearance(MM(0.2)); z.SetMinThickness(MM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    ol = z.Outline(); ol.NewOutline()
    for (u, v) in poly_pts:
        p_ = P(u, v); ol.Append(p_.x, p_.y)
    board.Add(z); return z
full = [(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]
zone(full, TOP, 'GND', 'GND_Top'); zone(full, BOT, 'GND', 'GND_Bot')
for i, hh in enumerate(HOLES):
    circ = [(hh[0] + 2.6 * math.cos(2 * math.pi * k_ / 32), hh[1] + 2.6 * math.sin(2 * math.pi * k_ / 32)) for k_ in range(32)]
    for L in (TOP, BOT):
        zone(circ, L, name='HOLE_KEEP_%d' % (i + 1), rule=True)
R_K = 9.0 * math.sqrt(2) + 1.0                    # module diamond (corner radius 12.73 mm) + 1 mm: solid top GND under it
zone([(PATCH[0] + R_K, PATCH[1]), (PATCH[0], PATCH[1] + R_K), (PATCH[0] - R_K, PATCH[1]), (PATCH[0], PATCH[1] - R_K)],
     TOP, name='ANT_TOP_KEEPOUT', rule=True, vias_ok=True)
for f in (FPD['U1'], FPD['J2']):                 # RF / module grounds: solid to the pours
    for p_ in f.Pads():
        if p_.GetNetname() == 'GND':
            p_.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
for f in FPD.values():                            # silkscreen: references off (labels added by the finish step)
    f.Reference().SetVisible(False)
for f in FPD.values():
    f.SetLocked(True)

# ================================================================ silkscreen: labels, front arrow, board name
def text(s_, u, v, layer=pcbnew.F_SilkS, size=0.8, just=None, rot=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(s_); t.SetLayer(layer); t.SetPosition(P(u, v))
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(0.15)); t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    if just == 'left':
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just == 'right':
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    board.Add(t)
# the FC is mounted at 45 deg: its front is the top-right corner (as rev A), arrow along +u +v
ax, ay = 6.0, 17.0
for a_, b_ in (((ax - 0.85, ay - 0.85), (ax + 0.85, ay + 0.85)), ((ax + 0.85, ay + 0.85), (ax + 0.85, ay + 0.1)),
               ((ax + 0.85, ay + 0.85), (ax + 0.1, ay + 0.85))):
    seg(a_, b_, pcbnew.F_SilkS, 0.15)
text('FRONT', ax - 1.2, ay + 0.3, just='right')
text('ACwing GPS rev B', 19.0, -18.4, just='right')
text('QWIIC', 11.6, 14.0, rot=90)
text('PPS', 17.6, 7.1)
text('ANT', FU + 2.3, JV, just='left')
for ref, lab, du, dv in (('TP1', 'PRG', 0, 1.2), ('TP2', 'RST', -1.9, -0.6), ('TP3', 'GND', 0, -1.3),
                         ('TP4', 'TX', -1.5, 0), ('TP5', 'RX', 1.5, 0)):
    q = pd(ref, '1'); text(lab, q[0] + du, q[1] + dv, layer=pcbnew.B_SilkS, size=0.8)

pcbnew.SaveBoard(OUT + '/%s.kicad_pcb' % PROJECT, board)
print('saved', PROJECT)
