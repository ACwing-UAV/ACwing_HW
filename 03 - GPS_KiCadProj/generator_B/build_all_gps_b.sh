#!/bin/bash
# ACwing GPS rev B - full regeneration: footprints, 3D models, schematic, board (placement, routing, pours), rules,
# DRC / ERC, fabrication files, BoM / CPL, renders.
# Host: python3 with the KiCad symbol libraries in /usr/share/kicad/symbols (schematic writer kisch.py of the FC
# generator), cadquery (3D models), Pillow. KiCad 10.0.6 in a chroot (/opt/k10) with this repository bound at
# /work/acwing_hw (pcbnew Python module, kicad-cli). Adapt H, K, CH and PY3D to your setup.
set -e
H=/home/claude/acwing_hw                 # repository on the host
K=/work/acwing_hw                        # the same repository inside the KiCad 10 chroot
CH=/opt/k10                              # KiCad 10 chroot
PY3D=/home/claude/ocpenv/bin/python      # python with cadquery
P="03 - GPS_KiCadProj"; D="00 - Docs/02 - GPS_Docs"; G="$P/generator_B"; N=ACwing_GPS_B
k10() { chroot $CH sh -c "cd '$K' && $1"; }
k10py() { chroot $CH env PYTHONWARNINGS=ignore python3 -c "import pcbnew,sys,runpy; pcbnew.SwigPyIterator.next=pcbnew.SwigPyIterator.__next__; sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')" "$@" 2>&1 | grep -v "Debug: Adding duplicate"; }

[ -f "$H/$P/$N.kicad_pro" ] || sed 's/ACwing_GPS_A/ACwing_GPS_B/g' "$H/$P/ACwing_GPS_A.kicad_pro" > "$H/$P/$N.kicad_pro"
k10py "$K/$G/gen_lib_b.py" "$K/$P"                                         # Teseo + patch footprints
$PY3D "$H/$G/make_3d_gps_b.py" "$H/$P/3d" 2>/dev/null                      # their STEP models
python3 "$H/$G/gen_sch_gps_b.py" "$H/$P/$N.kicad_sch"                       # schematic (KiCad 7 writer) ...
k10 "kicad-cli sch upgrade '$P/$N.kicad_sch' >/dev/null 2>&1; kicad-cli sch export netlist --format kicadxml -o /tmp/${N}_net.xml '$P/$N.kicad_sch' >/dev/null 2>&1"
cp $CH/tmp/${N}_net.xml /tmp/${N}_net.xml
python3 "$H/$P/generator/check_net.py" /tmp/${N}_net.xml "$H/$P/$N.kicad_sch.expected.json" "$H/$P/$N.kicad_sch.nc.json"
k10py "$K/$G/gen_pcb_gps_b.py" "$K/$P" /tmp/${N}_net.xml                    # board: placement, routing, vias, pours
python3 "$H/$G/rules_b.py" "$H/$P"                                         # netclasses + custom DRC rules
k10 "kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all -o '$D/${N}_DRC.rpt' '$P/$N.kicad_pcb' >/dev/null 2>&1; true"
grep "^\*\* Found" "$H/$D/${N}_DRC.rpt"
k10 "kicad-cli sch erc --severity-all -o /tmp/$N.erc.rpt '$P/$N.kicad_sch' >/dev/null 2>&1; true"; grep "ERC messages" $CH/tmp/$N.erc.rpt
# fabrication files (same options as tools/outputs/k10_outputs.sh)
k10 "rm -rf /tmp/g_$N && mkdir /tmp/g_$N && kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --use-drill-file-origin -o /tmp/g_$N/ '$P/$N.kicad_pcb' >/dev/null && kicad-cli pcb export drill --drill-origin plot --excellon-separate-th -u mm -o /tmp/g_$N/ '$P/$N.kicad_pcb' >/dev/null && cd /tmp/g_$N && rm -f '$K/$D/${N}_gerber.zip' && zip -q '$K/$D/${N}_gerber.zip' * && ls | wc -l"
k10 "kicad-cli pcb export step -f -o '$D/$N.step' '$P/$N.kicad_pcb' 2>&1 | tail -1"
k10 "kicad-cli sch export pdf -o '$D/${N}_schematic.pdf' '$P/$N.kicad_sch' >/dev/null 2>&1"
k10 "kicad-cli pcb export pos --format csv --units mm --side both --use-drill-file-origin -o /tmp/$N.pos.csv '$P/$N.kicad_pcb' >/dev/null 2>&1"
k10py "$K/$G/gps_bom_b.py" "$K/$P" /tmp/$N.pos.csv
for f in BoM BoM_JLCPCB CPL; do mv "$H/$P/${N}_$f.xlsx" "$H/$D/"; done
# renders (KiCad 10 raytracer) and board views
k10 "mkdir -p /tmp/rend_$N && cd '$P' && R='xvfb-run -a -s \"-screen 0 1920x1080x24\" kicad-cli pcb render --quality high --floor' && \
 eval \$R --side top -w 1000 -h 1000 --zoom 0.97 -o /tmp/rend_$N/${N}_top.png $N.kicad_pcb >/dev/null 2>&1; \
 eval \$R --side bottom -w 1000 -h 1000 --zoom 0.97 -o /tmp/rend_$N/${N}_bot.png $N.kicad_pcb >/dev/null 2>&1; \
 eval \$R --side top --perspective --rotate -50,0,-30 --zoom 0.75 -w 1000 -h 1000 -o /tmp/rend_$N/${N}_iso.png $N.kicad_pcb >/dev/null 2>&1; ls /tmp/rend_$N | wc -l"
python3 "$H/$G/compose_b.py" $CH/tmp/rend_$N "$H/$D"
# stack interference check with the FC rev A and the ESC 1S rev A (needs /work/stack/old_heights.json)
k10py "$K/$G/stack_check_b.py" 6.0 B "$K/$P/$N.kicad_pcb" /tmp/${N}_stack.json | tail -1
chroot $CH python3 "$K/$G/stack_clear_b.py" /tmp/${N}_stack.json | tail -4
