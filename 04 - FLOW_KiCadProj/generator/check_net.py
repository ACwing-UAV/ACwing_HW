"""Compares the netlist exported by KiCad with design.py, pin by pin."""
import sys, xml.etree.ElementTree as ET
import design as d
got = {}
for n in ET.parse(sys.argv[1]).getroot().find('nets'):
    for nd in n.findall('node'): got[nd.get('ref'), nd.get('pin')] = n.get('name').lstrip('/')
err = 0
for r, p in d.PARTS.items():
    for k, v in p['pins'].items():
        g = got.pop((r, k), None)
        if (v is None and not (g or 'unconnected').startswith('unconnected')) or (v is not None and g != v): print('MISMATCH', r, k, v, g); err += 1
print('pins checked, unexpected left:', len(got), 'errors:', err); sys.exit(bool(err or got))
