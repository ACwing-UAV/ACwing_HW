# usage: loop.sh <chain> <start.json> <rounds> [iterations]   placement <-> routing probe; the best stays in /tmp/fcl<chain>/best.json
cd "$(dirname "$0")"; C=$1; W=/tmp/fcl$C; mkdir -p $W; I=${4:-30}; export PROBE=1; cp $2 $W/best.json; bash judge.sh $W/j $W/best.json $I > $W/log; cp $W/j/hot.txt $W/best.hot
score() { tail -1 $W/j/router.log | awk '{print $9 + 12 * $7 + 100 * $11}'; }
BEST=$(score); echo "start $BEST" >> $W/log
for r in $(seq 1 $3); do S=$((C * 1000 + r)); python3 plan_place.py $((14 + 7 * (r % 4))) $S $W/try.json $W/best.json $W/best.hot > $W/pl.log 2>&1; K=$(grep -o "clashes [0-9]*" $W/pl.log | tail -1 | cut -d' ' -f2)
  bash judge.sh $W/j $W/try.json $I > $W/line; Q=$(score); echo "round $r score $Q clashes $K $(cut -d' ' -f6- $W/line)" >> $W/log
  if [ "$Q" -lt "$BEST" ] && [ "$K" -le 3 ]; then BEST=$Q; cp $W/try.json $W/best.json; cp $W/j/hot.txt $W/best.hot; cp $W/j/router.log $W/best.log; echo "  best $BEST" >> $W/log; fi; done
