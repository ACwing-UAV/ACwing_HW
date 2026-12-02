# ACwing GPS rev B: board from the netlist (KiCad 10 pcbnew). 40 x 40 mm, r 2 corners, centred on (150, 100) like the
# FC and the ESC, 20 x 20 M2 holes, 2 layers, 1.0 mm.
#   python3 gen_pcb_gps_b.py <project dir> <netlist.xml> [--place-only]
# Top: 18 mm passive patch (rotated 45 deg, so its corners clear the 20 x 20 holes), Qwiic J1 / J2 on the right edge
# (J1 above FC J3), PPS LED, logo. Bottom: Teseo module right of the patch feed (the feed pin sticks out under the board,
# so the module cannot sit right under the patch centre), 50 ohm coplanar line feed -> pin 11, compass far left,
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
PATCH = (-3.0, 0.0)            # patch centre: shifted left to give the RF chain room before the module
PATCH_ROT = 135                # feed toward -u -v (diagonal)
for i, (u, v) in enumerate(HOLES):
    put('H%d' % (i + 1), u, v, 0)
put('AE1', PATCH[0], PATCH[1], PATCH_ROT)
FEED = pad('AE1', '1')
# module (bottom, 0 deg): pin 11 (RF_IN) on the left column, its outer pad end XP on the feed line
XP = 1.85                      # right courtyard edge at XP + 11.55 = 13.4: clear of FC J3 / J4 (u >= 13.6)
put('U1', 0, 0, 0, bottom=True)
p11 = pad('U1', '11')
pad_len = 1.8
put('U1', XP + pad_len / 2 - p11[0], FEED[1] - p11[1], 0, bottom=True)
M = B(FPD['U1'].GetPosition())
# Qwiic connectors on the top, right edge, mouth +u (as rev A, at the 40 mm edge)
for rot in (90, 270):
    put('J1', 0, 0, rot)
    mp = [B(p.GetPosition()) for p in FPD['J1'].Pads() if p.GetNumber() == 'MP']
    sig = [B(p.GetPosition()) for p in FPD['J1'].Pads() if p.GetNumber() == '1']
    if mp[0][0] > sig[0][0] + 1:
        break
u_j = HALF - 0.35 - 0.9 - mp[0][0]
put('J1', u_j, 3.85, rot)

print('feed', [round(x, 3) for x in FEED], 'module centre', [round(x, 3) for x in M])
for n in range(1, 19):
    q = pad('U1', str(n))
    print('  U1.%-2d %-10s (%.3f, %.3f)' % (n, FPD['U1'].FindPadByNumber(str(n)).GetNetname(), q[0], q[1]))
for j in ('J1',):
    print(j, [(p.GetNumber(), p.GetNetname(), tuple(round(x, 3) for x in B(p.GetPosition()))) for p in FPD[j].Pads()])

# ---------------------------------------------------------------- movable parts (explicit spots, see the route plan)
FY = FEED[1]                                     # RF line height
CU = (-3.0, 16.5)                                # compass centre (front edge, bottom)
PLACE = [
    # RF chain on the bottom along v = FY: C20 shunt (pad on the line), R20 series, C22 DC block, then pin 11
    ('C20', -2.75, FY - 0.485, 270, True), ('R20', -1.30, FY, 180, True), ('C22', 0.60, FY, 180, True),
    # module right column (bottom): 3V3 spine at u 15.0, decoupling, VCC_IO option, test pads
    ('R5', 14.455, -0.314, 0, True), ('C4', 16.2, 1.271, 90, True), ('C3', 16.2, -0.929, 90, True),
    ('C2', 17.6, 0.0, 270, True), ('R6', 17.6, 3.576, 90, True),
    ('TP4', 15.8, 6.0, 0, True), ('TP5', 19.2, 4.086, 0, True), ('TP2', 17.2, -2.9, 0, True),
    ('TP3', 18.8, -4.6, 0, True), ('TP1', 1.9, 8.4, 0, True),
    # compass at the front edge (bottom), C6 south of pin 5, C7 west of pins 9 / 10
    ('U3', CU[0], CU[1], 0, True), ('C6', CU[0] + 0.015, CU[1] - 1.9, 0, True), ('C7', CU[0] - 1.9, CU[1] + 0.25, 270, True),
    # top: bus bulk C1 under the 3V3 track, PPS LED cluster in the upper-right corner, logo
    ('C1', 12.8, 0.725, 270, False), ('R2', 17.2, 9.6, 90, False), ('D2', 17.2, 11.6, 270, False),
    ('LOGO1', -15.6, -15.8, 0, False),
]
for ref, u, v, rot, bot in PLACE:
    put(ref, u, v, rot, bottom=bot)
for ref, u, v, rot, bot in PLACE:
    print('%-5s' % ref, [(p.GetNumber(), p.GetNetname(), tuple(round(x, 3) for x in B(p.GetPosition()))) for p in FPD[ref].Pads()])
missing = [r_ for r_ in FPD if r_ not in [x[0] for x in PLACE] + ['U1', 'J1', 'AE1', 'H1', 'H2', 'H3', 'H4']]
print('not placed:', missing)

if '--place-only' in sys.argv:
    pcbnew.SaveBoard(OUT + '/%s.kicad_pcb' % PROJECT, board); raise SystemExit

# ================================================================ ROUTING (explicit, 0 / 45 / 90 deg segments only)
TOP, BOT = pcbnew.F_Cu, pcbnew.B_Cu
W = {'RF_ANT': 1.0, 'RF_M': 1.0, 'RF_IN': 1.0, '+3V3': 0.3, 'GND': 0.3}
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

# ---- RF: feed pad -> C20 -> R20 -> C22 -> pin 11 (bottom, 1.0 mm coplanar line, 0.2 mm gap)
track('RF_ANT', [FEED, pd('C20', '1'), pd('R20', '1')])
# series 0402 parts: the 1.0 mm line starts / ends at the outer pad edges, so the round ends keep 0.2 mm to the next pad
track('RF_M', [(pd('R20', '2')[0] + 0.27, FY), (pd('C22', '1')[0] - 0.27, FY)])
track('RF_IN', [(pd('C22', '2')[0] + 0.27, FY), pd('U1', '11')])
g20 = pd('C20', '2'); track('GND', [g20, (g20[0], g20[1] - 0.75)]); via('GND', (g20[0], g20[1] - 0.75))
for u in (-1.30, 0.60):
    via('GND', (u, FY + 1.0)); via('GND', (u, FY - 1.0))
for n_ in ('10', '12'):                            # GND_RF pins: vias just outside the pad ends
    q = pd('U1', n_); via('GND', (INNER - 0.45, q[1] + (-0.25 if n_ == '10' else 0.25)))
    track('GND', [q, (INNER - 0.45, q[1])]); track('GND', [(INNER - 0.45, q[1]), (INNER - 0.45, q[1] + (-0.25 if n_ == '10' else 0.25))])

# ---- module left column: SDA / SCL north to the compass, PRG to TP1 (bottom)
U_SDA, U_SCL = 0.4, 0.9
sda16, scl17, prg18 = pd('U1', '16'), pd('U1', '17'), pd('U1', '18')
c_sda, c_scl, c_cs = pd('U3', '4'), pd('U3', '1'), pd('U3', '3')
track('I2C_SDA', [sda16, (U_SDA, sda16[1]), (U_SDA, c_sda[1]), c_sda])
track('I2C_SCL', [scl17, (U_SCL, scl17[1]), (U_SCL, c_scl[1]), c_scl])
tp1 = pd('TP1', '1'); track('PRG', [prg18, (tp1[0], prg18[1]), tp1])
V_SDA, V_SCL = (-0.2, 13.9), (2.0, 14.5)
via('I2C_SDA', V_SDA); track('I2C_SDA', [V_SDA, (U_SDA, V_SDA[1])])
via('I2C_SCL', V_SCL); track('I2C_SCL', [V_SCL, (U_SCL, V_SCL[1])])

# ---- compass (bottom): C6 on C1, C7 on the supply, CS to 3V3 through a top hop
c5, c6p = pd('U3', '5'), pd('C6', '1')
track('MAG_C1', [c5, (c5[0], c6p[1] + (c6p[0] - c5[0])), c6p], w=0.15)
g6, c6g = pd('U3', '6'), pd('C6', '2')
track('GND', [g6, (g6[0], c6g[1] + (g6[0] - c6g[0])), c6g], w=0.2)
p8, p9, p10 = pd('U3', '8'), pd('U3', '9'), pd('U3', '10')
c7v, c7g = pd('C7', '1'), pd('C7', '2')
track('GND', [p8, (c7g[0], p8[1])], w=0.2)
track('+3V3', [p9, p10], w=0.2); track('+3V3', [p10, (c7v[0], p10[1])], w=0.2)
V_CS = (c_cs[0] + 0.675, c_cs[1]); track('+3V3', [c_cs, V_CS], w=0.2); via('+3V3', V_CS)
V_3L = (c7v[0], 18.4); track('+3V3', [c7v, V_3L], w=0.3); via('+3V3', V_3L)
via('GND', (c7g[0] - 0.75, c7g[1])); track('GND', [c7g, (c7g[0] - 0.75, c7g[1])])
via('GND', (c6g[0] - 0.8, c6g[1])); track('GND', [c6g, (c6g[0] - 0.8, c6g[1])])

# ---- top: bus band along the front edge (3V3 13.3, SDA 13.9, SCL 14.5), columns down the right side to J1
B3, BD, BC = 13.3, 13.9, 14.5
X3, XD, XC = 12.8, 13.35, 13.85
j2, j3, j4 = pd('J1', '2'), pd('J1', '3'), pd('J1', '4')
V_3B = (15.0, 1.5)
track('+3V3', [V_CS, (V_CS[0], 18.4), V_3L], layer=TOP)
track('+3V3', [V_CS, (V_CS[0], B3), (X3, B3), (X3, V_3B[1]), V_3B], layer=TOP)
track('+3V3', [(X3, j2[1]), j2], layer=TOP)
track('I2C_SDA', [V_SDA, (V_SDA[0], BD), (XD, BD), (XD, j3[1]), j3], layer=TOP)
track('I2C_SCL', [V_SCL, (XC, BC), (XC, j4[1]), j4], layer=TOP)
via('+3V3', V_3B)
j1g = pd('J1', '1'); via('GND', (j1g[0] - 1.25, j1g[1] - 0.05))

# ---- module right column (bottom): 3V3 spine, decoupling, VCC_IO option, UART / RESET to test pads, PPS up to the LED
SP = V_3B[0]
p6, p7, p8m = pd('U1', '6'), pd('U1', '7'), pd('U1', '8')
track('+3V3', [V_3B, (SP, p8m[1])])
track('+3V3', [p6, pd('C2', '1')]); track('+3V3', [p8m, pd('C3', '1')])
track('VIO_OPT', [p7, pd('R5', '2')], w=0.2)
r6v = pd('R6', '1'); track('+3V3', [r6v, (r6v[0], pd('C2', '1')[1])], w=0.2)
track('GPS_RXD', [pd('U1', '3'), pd('R6', '2'), pd('TP5', '1')], w=0.2)
tp4 = pd('TP4', '1'); track('GPS_TXD', [pd('U1', '2'), (tp4[0] - (tp4[1] - pd('U1', '2')[1]), pd('U1', '2')[1]), tp4], w=0.2)
tp2 = pd('TP2', '1'); track('RESET_N', [pd('U1', '9'), (tp2[0] - (pd('U1', '9')[1] - tp2[1]), pd('U1', '9')[1]), tp2], w=0.2)
V_PPS = (16.6, pd('U1', '4')[1])
track('PPS', [pd('U1', '4'), V_PPS], w=0.2); via('PPS', V_PPS)
r2p = pd('R2', '1'); track('PPS', [V_PPS, (V_PPS[0], r2p[1] - (r2p[0] - V_PPS[0])), r2p], layer=TOP, w=0.2)
track('Net-(D2-A)', [pd('R2', '2'), pd('D2', '2')], layer=TOP, w=0.2)
for ref, n_, d in (('C4', '2', (0, 0.6)), ('C3', '2', (0.7, 0)), ('C2', '2', (0, -0.6)), ('TP3', '1', (0, -0.9))):
    q = pd(ref, n_); e = (q[0] + d[0], q[1] + d[1])
    if ref == 'U1':
        q = (OUTER, q[1]); e = (OUTER + 0.3, q[1] + 0.3)
        track('GND', [pd('U1', '1'), q, e])
    else:
        track('GND', [q, e])
    via('GND', e)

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
court = []                                        # no stitching via under a part body (bottom courtyards, top patch excepted)
for f in board.GetFootprints():
    if f.GetReference().startswith(('H', 'LOGO', 'AE')):
        continue
    f.BuildCourtyardCaches()
    c = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    court.append(unary_union([Polygon([B(c.Outline(i).CPoint(j)) for j in range(c.Outline(i).PointCount())]) for i in range(c.OutlineCount())]))
court = unary_union(court)
holes_k = unary_union([Point(hh).buffer(2.6 + 0.3) for hh in HOLES])
inside = sbox(-HALF + 0.9, -HALF + 0.9, HALF - 0.9, HALF - 0.9)
slot = Point(FEED).buffer(2.6)
nst = 0
for i in range(-10, 11):
    for j in range(-10, 11):
        q = (i * 2.0 + 1.0 * (j % 2), j * 2.0)
        pt = Point(q)
        if not inside.contains(pt) or pt.intersects(holes_k) or pt.intersects(slot):
            continue
        pv = pt.buffer(0.25)
        if pv.intersects(fT) or pv.intersects(fB) or pv.intersects(court) or pv.intersects(gnd_tr):
            continue
        if any(math.dist(q, v_) < 1.2 for v_ in VIAS):
            continue
        via('GND', q); nst += 1
print('stitching vias', nst, 'total vias', len(VIAS))

# ================================================================ zones and rule areas
def zone(poly_pts, layer, net=None, name='', rule=False, prio=0):
    z = pcbnew.ZONE(board); z.SetLayer(layer)
    if rule:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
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
for f in (FPD['U1'], FPD['C20'], FPD['AE1']):    # RF / module grounds: solid to the pours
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
ax, ay = 13.6, 17.0
for a_, b_ in (((ax - 0.85, ay - 0.85), (ax + 0.85, ay + 0.85)), ((ax + 0.85, ay + 0.85), (ax + 0.85, ay + 0.1)),
               ((ax + 0.85, ay + 0.85), (ax + 0.1, ay + 0.85))):
    seg(a_, b_, pcbnew.F_SilkS, 0.15)
text('FRONT', ax - 1.2, ay + 0.3, just='right')
text('ACwing GPS rev B', 19.0, -18.4, just='right')
text('QWIIC', 17.4, -0.9)
text('PPS', 15.4, 11.6, rot=90)
for ref, lab, du, dv in (('TP1', 'PRG', 0, 1.2), ('TP2', 'RST', -1.9, -0.6), ('TP3', 'GND', 0, -1.3),
                         ('TP4', 'TX', 0, 1.2), ('TP5', 'RX', 0, 1.2)):
    q = pd(ref, '1'); text(lab, q[0] + du, q[1] + dv, layer=pcbnew.B_SilkS, size=0.8)

pcbnew.SaveBoard(OUT + '/%s.kicad_pcb' % PROJECT, board)
print('saved', PROJECT)
