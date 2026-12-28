# usage: loop.sh <chain> <start.json> <start.hot> <rounds>   placement <-> routing probe; keeps the best in /tmp/fcm_best<chain>.json
C=$1; J=$2; HOT=$3; BEST=${5:-99999}; cp $J /tmp/fcm_best$C.json; cp $HOT /tmp/fcm_best$C.hot
for r in $(seq 1 $4); do S=$((C * 100 + r)); bash judge.sh $S $((26 + 6 * (r % 3))) /tmp/fcm_best$C.json /tmp/fcm_best$C.hot > /tmp/loop$C.$r.txt 2>&1; D=/tmp/fcm_j$S
  Q=$(tail -1 $D/w/router.log | sed 's/.*cells \([0-9]*\) unreachable \([0-9]*\)/\1 \2/' | awk '{print $1 + 150 * $2}'); K=$(grep -o "clashes [0-9]*" $D/w/pl.log | tail -1 | cut -d' ' -f2)
  echo "chain $C round $r score $Q clashes $K best $BEST"
  if [ "$Q" -lt "$BEST" ] && [ "$K" -le 3 ]; then BEST=$Q; cp "$D/08 - FC_Mini_KiCadProj/generator/placement.json" /tmp/fcm_best$C.json; cp $D/w/hot.txt /tmp/fcm_best$C.hot; cp $D/w/router.log /tmp/fcm_best$C.log; cp $D/w/b.log /tmp/fcm_best$C.b; fi; rm -rf $D; done
