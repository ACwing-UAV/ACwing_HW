import sys
from boardfile import *
print(sys.argv[1][-30:], [round(min(a[0] for a in p)-150,1) for n,l,p in FILL if n=='GND' and l==LAST and max(a[0] for a in p)>167], 'zones GND B', len([1 for b in blocks('zone') if '"B.Cu"' in b and 'net "GND"' in b]))
