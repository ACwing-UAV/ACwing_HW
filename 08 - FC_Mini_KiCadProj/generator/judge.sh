# usage: judge.sh <work dir> <placement.json> <iterations>   routing probe of a placement in a private copy, without KiCad; leaves router.log and hot.txt in the work dir
S="$(cd "$(dirname "$0")/.." && pwd)"; D=$1; mkdir -p $D/g; cp "$S"/generator/*.py "$S"/generator/router.c $D/g/; ln -sfn "$S/ACwing.pretty" $D/ACwing.pretty; cp $2 $D/g/placement.json
cd $D/g; export FCW=$D HOT=$D/hot.txt; B=$D/p.kicad_pcb; python3 islands.py $ISL > $D/isl.log; printf '(kicad_pcb\n)\n' > $B; python3 prelayout.py $B > $D/pre.log
gcc -Ofast -march=native -DITER=$3 -o $D/router router.c -lm 2> /dev/null; python3 negotiate.py $B > $D/neg.log 2>&1
echo "$D $(tail -1 $D/router.log) $(grep FAIL $D/hot.txt | sort -u | cut -d' ' -f2 | tr '\n' ' ')"
