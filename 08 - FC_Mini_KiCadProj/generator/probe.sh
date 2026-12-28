# quick congestion probe of the saved board: conflicts per net and place
cd "$(dirname "$0")"; cp ../ACwing_FC_Mini_A.kicad_pcb /tmp/fcm_build/p.kicad_pcb; sed 's#/router'"'"'#/router_probe'"'"'#' negotiate.py > /tmp/fcm_build/neg_probe.py; cp /tmp/fcm_build/neg_probe.py ./_probe.py; PROBE=1 timeout 400 python3 _probe.py /tmp/fcm_build/p.kicad_pcb > /dev/null; rm -f _probe.py
tail -1 /tmp/fcm_build/router.log; grep "no cells" /tmp/fcm_build/router.log
python3 - <<'P'
from collections import Counter
L=[l.split() for l in open('/tmp/fcm_build/hot.txt')]; print('FAIL',[l[1] for l in L if l[0]=='FAIL']); L=[l for l in L if l[0]!='FAIL']
print('conflict cells',len(L),Counter(l[0] for l in L).most_common(24))
for ly in '01':
    c=Counter((round(float(l[2])/4),round(float(l[3])/4)) for l in L if l[1]==ly); print('top' if ly=='0' else 'bottom, seen from the top')
    for j in range(5,-6,-1): print('%4d '%(j*4)+' '.join('%4s'%(c.get((i,j)) or '.') for i in range(-5,6)))
P
