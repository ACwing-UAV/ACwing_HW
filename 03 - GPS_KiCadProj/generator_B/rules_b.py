# ACwing GPS rev B: design rules (project netclasses + custom DRC rules), based on the rev A project file.
#   python3 rules_b.py <project dir>
import sys, json
OUT = sys.argv[1]
PROJECT = 'ACwing_GPS_B'
pro = json.load(open(OUT + '/%s.kicad_pro' % PROJECT))
ns = pro['net_settings']
base = [c for c in ns['classes'] if c['name'] == 'Default'][0]
d = dict(base); d.update(clearance=0.15, track_width=0.2, via_diameter=0.5, via_drill=0.3)
pw = dict(d); pw.update(name='Power', track_width=0.3)
fi = dict(d); fi.update(name='Fine', track_width=0.15, clearance=0.15)
rf = dict(d); rf.update(name='RF', track_width=1.0, clearance=0.15)   # 1.0 / 0.2 mm CPWG on 0.91 mm FR-4: 50 ohm
ns['classes'] = [d, pw, fi, rf]
ns['netclass_patterns'] = [{'netclass': 'Power', 'pattern': n} for n in ('+3V3', 'GND')] + \
                          [{'netclass': 'Fine', 'pattern': n} for n in ('I2C_SCL', 'I2C_SDA', 'MAG_C1')] + \
                          [{'netclass': 'RF', 'pattern': n} for n in ('RF_ANT', 'RF_M', 'RF_IN')]
ns['netclass_assignments'] = None
rr = pro['board']['design_settings']['rules']
rr.update(min_clearance=0.1, min_track_width=0.15, min_via_diameter=0.45, min_via_annular_width=0.1,
          min_through_hole_diameter=0.3, min_hole_clearance=0.25, min_copper_edge_clearance=0.3, min_resolved_spokes=1)
pro['meta']['filename'] = PROJECT + '.kicad_pro'
json.dump(pro, open(OUT + '/%s.kicad_pro' % PROJECT, 'w'), indent=2)
open(OUT + '/%s.kicad_dru' % PROJECT, 'w').write('''(version 1)
(rule "IIS2MDC LGA-12 pad to pad (0.5 mm pitch)"
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && A.intersectsCourtyard('U3') && B.intersectsCourtyard('U3')")
  (constraint clearance (min 0.1mm)))
(rule "GND pads in the pours: 1 spoke"
  (condition "A.Type == 'Pad' && A.NetName == 'GND' && B.Type == 'Zone'")
  (constraint min_resolved_spokes 1))
(rule "Patch feed antipad in the top GND (patch ground electrode)"
  (condition "A.NetName == 'RF_ANT' && B.Type == 'Zone' && B.Layer == 'F.Cu'")
  (constraint clearance (min 0.5mm)))
''')
print('rules written')
