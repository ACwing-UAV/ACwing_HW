# sources to the board with hand-planned copper and split plane
set -e; cd "$(dirname "$0")"; B=../ACwing_FC_Mini_A.kicad_pcb; W=${FCW:-/tmp/fcm_build}; mkdir -p $W
if [ -z "$FAST" ]; then bash make.sh | grep -v "^<"; cp $B $W/bare.kicad_pcb; fi
python3 islands.py; cp $W/bare.kicad_pcb $B; python3 prelayout.py $B; cp $B $W/prelayout.kicad_pcb
