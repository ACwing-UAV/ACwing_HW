# sources to the board with hand-planned copper and split plane
set -e; cd "$(dirname "$0")"; B=../ACwing_FC_Mini_A.kicad_pcb; W=/tmp/fcm_build
rm -f islands.json ink.json; bash make.sh | grep -v "^<"; cp $B $W/bare.kicad_pcb; cp $B $W/s.kicad_pcb; python3 silk.py $W/s.kicad_pcb
python3 prelayout.py $B > /dev/null; cad run refill.py $B 2>&1 | grep -v "saved in" || true; python3 islands.py $B; cp $W/bare.kicad_pcb $B; python3 prelayout.py $B; cp $B $W/prelayout.kicad_pcb
cad run refill.py $B 2>&1 | grep -v "saved in the board" || true
