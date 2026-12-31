# Photorealistic pictures of the boards for the documents. usage: render.sh <folder with STEP models, see models.sh> [work folder] [samples]
# Surfaces come from the Gerber files of the production packages, parts from the KiCad boards. About 3 minutes a picture on two processor cores.
set -e; T="$(cd "$(dirname "$0")" && pwd)"; R="$T/../.."; M="$(cd "$1" && pwd)"; W="${2:-/tmp/acwing_render}"; S="${3:-40}"
save() { python3 -c "import cv2, sys; cv2.imwrite(sys.argv[2], cv2.imread(sys.argv[1]), [cv2.IMWRITE_JPEG_QUALITY, 90])" "$1" "$2"; }
while IFS='|' read -r project docs name key thick option; do
    D="$R/00 - Docs/$docs"; mkdir -p "$W/$key"
    bash "$T/parts.sh" "$R/$project/ACwing_$name.kicad_pcb" "$M" "$W/$key/parts.glb" < /dev/null
    python3 "$T/maps.py" "$D/ACwing_${name}_production/ACwing_${name}_gerber.zip" "$W/$key" $option
    python3 "$T/marks.py" "$R/$project/generator" "$W/$key/marks.json"
    for view in hero:3D under:3D_bottom top:top bottom:bottom; do
        cad run "$T/shot.py" "$W/$key" "$thick" "${view%:*}" 1600 "$S" "$W/${key}_${view%:*}.png" > /dev/null 2>&1 < /dev/null
        save "$W/${key}_${view%:*}.png" "$D/ACwing_${name}_${view#*:}.jpg"
    done
done <<'L'
01 - FC_KiCadProj|00 - FC_Docs|FC|fc|1.0|
02 - ESC_KiCadProj|01 - ESC_Docs|ESC|esc|1.6|capped
03 - GPS_KiCadProj|02 - GPS_Docs|GPS|gps|1.0|
04 - FLOW_KiCadProj|03 - FLOW_Docs|Flow|flow|1.0|
L
for picture in family:2400 stack:1800; do
    cad run "$T/family.py" "$W" "${picture%:*}" "${picture#*:}" "$S" "$W/${picture%:*}.png" > /dev/null 2>&1
    save "$W/${picture%:*}.png" "$R/00 - Docs/04 - System_Docs/ACwing_${picture%:*}.jpg"
done
