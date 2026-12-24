import sys
from cad import kicad_pcb
with kicad_pcb.edit(sys.argv[1]) as b: b.refill_zones()
