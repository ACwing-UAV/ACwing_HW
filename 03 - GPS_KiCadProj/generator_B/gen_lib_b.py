# ACwing GPS rev B: project footprints added for the Teseo GNSS module and the passive patch antenna.
#   python3 gen_lib_b.py <project dir>      (KiCad 10 pcbnew)
# - ST_Teseo_LCC-18_9.7x10.1mm_P1.1mm: Teseo-LIV4F / Teseo-LIV3FL (LCC-18, 9.7 x 10.1 mm, 1.1 mm pitch, pins 1-9 on
#   the left column top to bottom, 10-18 on the right column bottom to top). Pads from the KiCad u-blox MAX land
#   pattern, which has the same outline, pitch and pin numbering: check it against the ST package drawing.
# - Patch_18x18x4_Pin_Slot: 18 x 18 x 4 mm pin-type ceramic patch, origin at the patch centre, feed pin in a plated
#   slot 2.0 mm (nominal) from the centre along -Y. The slot (1.2 x 3.0 mm) takes a feed pin 1.1 ... 2.9 mm off centre,
#   so the footprint fits the usual 18 mm patches without knowing the exact feed offset of the chosen part.
import sys, os
import pcbnew

OUT = sys.argv[1]
LIB = os.path.join(OUT, 'ACwing_GPS.pretty')
K10 = '/usr/share/kicad/footprints'
MM = pcbnew.FromMM

def vec(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))

def model(fp, name, offset=(0, 0, 0), rot=(0, 0, 0)):
    fp.Models().clear()
    m = pcbnew.FP_3DMODEL()
    m.m_Filename = '${KIPRJMOD}/3d/%s.step' % name
    m.m_Offset = pcbnew.VECTOR3D(*offset); m.m_Rotation = pcbnew.VECTOR3D(*rot)
    fp.Models().push_back(m)

def line(fp, a, b, layer, w):
    s = pcbnew.PCB_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
    s.SetStart(vec(*a)); s.SetEnd(vec(*b)); s.SetWidth(MM(w)); fp.Add(s)

def rect(fp, a, b, layer, w):
    s = pcbnew.PCB_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(layer)
    s.SetStart(vec(*a)); s.SetEnd(vec(*b)); s.SetWidth(MM(w)); s.SetFilled(False); fp.Add(s)

# ---------------------------------------------------------------- Teseo LCC-18
src = pcbnew.FootprintLoad(K10 + '/RF_GPS.pretty', 'ublox_MAX')
NAME = 'ST_Teseo_LCC-18_9.7x10.1mm_P1.1mm'
src.SetFPID(pcbnew.LIB_ID('ACwing_GPS', NAME))
src.SetLibDescription('ST Teseo-LIV4F (L1/L5) / Teseo-LIV3FL (L1) GNSS module, LCC-18 9.7 x 10.1 mm, 1.1 mm pitch. '
                      'Pads from the u-blox MAX land pattern (same outline, pitch and pin numbering): '
                      'check against the ST package drawing before ordering')
src.SetKeywords('GNSS GPS Teseo LIV4F LIV3FL LCC-18')
src.Value().SetText(NAME)
model(src, 'ST_Teseo_LCC-18')
pcbnew.FootprintSave(LIB, src)

# ---------------------------------------------------------------- 18 mm patch, pin feed in a plated slot
PNAME = 'Patch_18x18x4_Pin_Slot'
FEED = 2.0                      # nominal feed offset from the patch centre (mm, toward -Y)
fp = pcbnew.FOOTPRINT(None)
fp.SetFPID(pcbnew.LIB_ID('ACwing_GPS', PNAME))
fp.SetLibDescription('Passive GNSS L1 ceramic patch 18 x 18 x 4 mm, pin feed (Ø0.9 mm). Origin = patch centre. '
                     'Feed pin in a plated slot 1.2 x 3.0 mm centred %.1f mm from the centre: accepts feed offsets '
                     '1.1 ... 2.9 mm. The patch sits on the top GND copper (double-sided adhesive), pin soldered '
                     'from the bottom' % FEED)
fp.SetKeywords('GNSS GPS patch antenna ceramic 18mm pin')
fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
fp.Reference().SetText('REF**'); fp.Reference().SetLayer(pcbnew.F_Fab); fp.Reference().SetPosition(vec(0, 3.0))
fp.Value().SetText(PNAME); fp.Value().SetLayer(pcbnew.F_Fab); fp.Value().SetPosition(vec(0, 5.0))
pad = pcbnew.PAD(fp)
pad.SetNumber('1'); pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH); pad.SetShape(pcbnew.PAD_SHAPE_OVAL)
pad.SetSize(vec(1.8, 3.6)); pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG); pad.SetDrillSize(vec(1.2, 3.0))
pad.SetPosition(vec(0, -FEED)); pad.SetFPRelativePosition(vec(0, -FEED))
ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); ls.AddLayer(pcbnew.B_Mask)
pad.SetLayerSet(ls)
pad.SetLocalClearance(MM(0.5))           # antipad in the top GND pour under the patch ground electrode
fp.Add(pad)
h = 9.0
rect(fp, (-h, -h), (h, h), pcbnew.F_Fab, 0.1)
line(fp, (-1.5, -h), (0, -h + 1.5), pcbnew.F_Fab, 0.1); line(fp, (0, -h + 1.5), (1.5, -h), pcbnew.F_Fab, 0.1)
rect(fp, (-h - 0.3, -h - 0.3), (h + 0.3, h + 0.3), pcbnew.F_CrtYd, 0.05)
c, k = h + 0.25, 2.5                    # silkscreen corner ticks just outside the ceramic
for sx in (-1, 1):
    for sy in (-1, 1):
        line(fp, (sx * c, sy * c), (sx * (c - k), sy * c), pcbnew.F_SilkS, 0.12)
        line(fp, (sx * c, sy * c), (sx * c, sy * (c - k)), pcbnew.F_SilkS, 0.12)
model(fp, 'Patch_18x18x4_Pin')
pcbnew.FootprintSave(LIB, fp)
print('saved', NAME, PNAME)
