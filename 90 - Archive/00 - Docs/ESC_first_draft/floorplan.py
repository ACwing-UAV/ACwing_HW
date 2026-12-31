# Floor plan check of the 46 x 40 mm ESC: top = high side + control, bottom = low side + passives. Overlaps by rectangles.
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, itertools, math
from matplotlib.patches import Polygon, Rectangle, Circle
W,H,C=46,40,5; HOLES=[(a*15.25,b*15.25) for a in (1,-1) for b in (1,-1)]
P={'T':[], 'B':[]}
def r(s,n,u,v,w,h,c): P[s].append((n,u,v,w,h,c))
X=[-15.0,-9.6,-4.2,4.2,9.6,15.0]; X=[-14.0,-8.55,-3.1,3.1,8.55,14.0]
for sy in (1,-1):
    for i,x in enumerate(X):
        r('T','HS',x,sy*8.75,5.2,6.2,'#444b58'); r('B','LS',x,sy*8.75,5.2,6.2,'#444b58')
    for i,x in enumerate((-9.75,-5.85,-1.95,1.95,5.85,9.75)):
        r('T','ABC'[i%3],x,sy*18.3,3.3,2.6,'#d9a520'); r('B','ABC'[i%3],x,sy*18.3,3.3,2.6,'#d9a520')
        r('B','4.7u',x,sy*14.2,3.3,1.7,'#a87b55')
        r('T','4.7u',x,sy*14.2,3.3,1.7,'#a87b55')
for k,(x,y) in enumerate(((-8.55,2.6),(8.55,2.6),(-8.55,-2.6),(8.55,-2.6))):
    r('T','MCU',x-2.75,y,4.4,4.6,'#2d6cdf'); r('T','DRV',x+2.75,y,4.4,4.6,'#7a3fc4')
    r('B','R, C',x,y,10,4.4,'#a87b55')
r('T','+',20.4,5.2,4.6,8.0,'#d9a520'); r('T','-',20.4,-5.2,4.6,8.0,'#d9a520'); r('B','+',20.4,5.2,4.6,8.0,'#d9a520'); r('B','-',20.4,-5.2,4.6,8.0,'#d9a520')
r('B','shunt',16.0,0,3.4,6.6,'#777777'); r('T','FC link',-20.6,8.2,4.6,10.2,'#eeeeee')
r('T','TVS',-20.4,-3.0,4.0,5.6,'#333333'); r('B','10 V, 3.3 V',-19.4,0,6.4,11,'#3a8f5a'); r('T','CUR',16.2,0,3.4,4.4,'#3a8f5a')
def oct(k): return [(k,-(H/2)),(W/2,0)]
poly=[(-W/2+C,-H/2),(W/2-C,-H/2),(W/2,-H/2+C),(W/2,H/2-C),(W/2-C,H/2),(-W/2+C,H/2),(-W/2,H/2-C),(-W/2,-H/2+C)]
for s in 'TB':
    bad=[(a[0],b[0],a[1:3],b[1:3]) for a,b in itertools.combinations(P[s],2) if abs(a[1]-b[1])<(a[3]+b[3])/2-.01 and abs(a[2]-b[2])<(a[4]+b[4])/2-.01]
    hol=[(a[0],a[1:3]) for a in P[s] for h in HOLES if math.hypot(max(abs(a[1]-h[0])-a[3]/2,0),max(abs(a[2]-h[1])-a[4]/2,0))<3.0]
    edge=[(a[0],a[1:3]) for a in P[s] if abs(a[1])+a[3]/2>W/2-.2 or abs(a[2])+a[4]/2>H/2-.2]
    print(s,'overlap',bad,'hole',hol,'edge',edge)
fig,ax=plt.subplots(1,2,figsize=(13,6.4))
for a,s,t in zip(ax,'TB',('Top: high-side MOSFETs, controllers, drivers','Bottom (seen through): low-side MOSFETs, supply, shunt')):
    a.add_patch(Polygon(poly,fc='#e9eefc',ec='#1f3fa8',lw=2))
    for h in HOLES: a.add_patch(Circle(h,2,fc='white',ec='#1f3fa8')); 
    for x in (22.5,-22.5):
        for y in (22.5,-22.5): a.add_patch(Circle((x,y),3.2,fc='none',ec='#c0392b',ls='--'))
    for n,u,v,w,h,c in P[s]:
        a.add_patch(Rectangle((u-w/2,v-h/2),w,h,fc=c,ec='white',lw=.8)); a.text(u,v,n,ha='center',va='center',fontsize=7.5,color='black' if c in('#eeeeee','#d9a520') else 'white')
    a.set_xlim(-27,27); a.set_ylim(-27,27); a.set_aspect('equal'); a.set_title(t,fontsize=11); a.set_xlabel('u, mm (front = up)')
plt.tight_layout(); plt.savefig('/tmp/esc_g_floor.png',dpi=110)
