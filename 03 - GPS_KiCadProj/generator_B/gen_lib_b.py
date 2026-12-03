# ACwing GPS rev B: project footprints added for the Teseo GNSS module, the U.FL receptacle and the active patch module.
#   python3 gen_lib_b.py <project dir>      (KiCad 10 pcbnew)
# - ST_Teseo_LCC-18_9.7x10.1mm_P1.1mm: Teseo-LIV4F / Teseo-LIV3FL (LCC-18, 9.7 x 10.1 mm, 1.1 mm pitch, pins 1-9 on
#   the left column top to bottom, 10-18 on the right column bottom to top). Pads from the KiCad u-blox MAX land
#   pattern, which has the same outline, pitch and pin numbering: check it against the ST package drawing.
# - Taoglas_AGGBP_SLS_18A_Outline: board-only outline of the active patch module (glued, coax to the U.FL).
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

# ---------------------------------------------------------------- U.FL receptacle and 0402 inductor (KiCad library pads,
# project 3D model for the U.FL: the chroot has no KiCad 3D library)
for lib_, name_, mdl in (('Connector_Coaxial', 'U.FL_Hirose_U.FL-R-SMT-1_Vertical', 'U.FL_Hirose_U.FL-R-SMT-1'),
                         ('Inductor_SMD', 'L_0402_1005Metric', None)):
    f_ = pcbnew.FootprintLoad(K10 + '/%s.pretty' % lib_, name_)
    f_.SetFPID(pcbnew.LIB_ID('ACwing_GPS', name_))
    if mdl:
        model(f_, mdl)
    pcbnew.FootprintSave(LIB, f_)

# ---------------------------------------------------------------- active patch module outline (board only)
# Taoglas AGGBP.SLS.18A.07.0060A: 18 x 18 mm ceramic on a shielded LNA board, 8.57 mm high, own ground plane,
# 60 mm Ø1.13 coax to an I-PEX MHF I (U.FL) plug. No pads: it is glued (double-sided foam tape) on the top GND and
# plugged into J2. Origin = module centre.
PNAME = 'Taoglas_AGGBP_SLS_18A_Outline'
fp = pcbnew.FOOTPRINT(None)
fp.SetFPID(pcbnew.LIB_ID('ACwing_GPS', PNAME))
fp.SetLibDescription('Taoglas AGGBP.SLS.18A.07.0060A active GNSS patch module 18 x 18 x 8.57 mm (outline only, '
                     'no pads). Glued on the top GND copper, coax to the U.FL receptacle')
fp.SetKeywords('GNSS GPS active patch antenna Taoglas 18mm outline')
fp.SetAttributes(pcbnew.FP_SMD)
fp.Reference().SetText('REF**'); fp.Reference().SetLayer(pcbnew.F_Fab); fp.Reference().SetPosition(vec(0, 3.0))
fp.Value().SetText(PNAME); fp.Value().SetLayer(pcbnew.F_Fab); fp.Value().SetPosition(vec(0, 5.0))
h = 9.0
rect(fp, (-h, -h), (h, h), pcbnew.F_Fab, 0.1)
rect(fp, (-h - 0.3, -h - 0.3), (h + 0.3, h + 0.3), pcbnew.F_CrtYd, 0.05)
c, k = h + 0.25, 2.5                    # silkscreen corner ticks just outside the module
for sx in (-1, 1):
    for sy in (-1, 1):
        line(fp, (sx * c, sy * c), (sx * (c - k), sy * c), pcbnew.F_SilkS, 0.12)
        line(fp, (sx * c, sy * c), (sx * c, sy * (c - k)), pcbnew.F_SilkS, 0.12)
model(fp, 'Taoglas_AGGBP_SLS_18A')
pcbnew.FootprintSave(LIB, fp)
print('saved', NAME, PNAME, 'U.FL', 'L_0402')
