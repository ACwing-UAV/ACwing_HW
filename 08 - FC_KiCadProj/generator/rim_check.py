"""Edge strip 0.31-0.51 mm from the outline (place of a gold rim) against ground copper, foreign copper, pads and via drills, both sides. usage: rim_check.py <board>"""
import sys,math
from boardfile import *; from shapely.geometry import Polygon,LineString,box,Point; from shapely.ops import unary_union
import design as d
def ring(off):
    q=[]
    for cx,cy,a0 in ((19.5,19.5,0),(-19.5,19.5,90),(-19.5,-19.5,180),(19.5,-19.5,270)): q+=[(cx+(3.5-off)*math.cos(math.radians(a0+i)),cy+(3.5-off)*math.sin(math.radians(a0+i))) for i in range(91)]
    return Polygon(q)
rim=ring(.31).difference(ring(.51)); uv=lambda p:(p[0]-150,100-p[1])
where=lambda x:(round(x.centroid.x,2),round(x.centroid.y,2))
corner=lambda g:abs(g.centroid.x)>18.5 and abs(g.centroid.y)>18.5
for l,nm in ((0,'TOP'),(3,'BOTTOM')):
    pads=[(k,d.PARTS[k[0]]['pins'].get(k[1]),box(q[0]-q[2]/2,q[1]-q[3]/2,q[0]+q[2]/2,q[1]+q[3]/2)) for k,qs in PAD.items() for q in qs if l in q[4] and k[0][0]!='H']
    cu=[(n,Polygon([uv(q) for q in p]).buffer(0)) for n,k,p in FILL if k==l]+[(n,LineString([uv(a),uv(c)]).buffer(w/2)) for a,c,w,k,n in TR if k==l]+[(n,Point(uv(p)).buffer(.225)) for p,n in VI]+[(n or '%s-%s'%k,b) for k,n,b in pads]
    g=unary_union([x for n,x in cu if n=='GND']); miss=rim.difference(g); parts=[x for x in getattr(miss,'geoms',[miss]) if x.area>1e-4]
    print(nm,'rim on ground copper: %.4f'%(rim.intersection(g).area/rim.area),'| gaps in the corners:',[(where(x),round(x.area,3)) for x in parts if corner(x)],'| on the straight edges:',[(where(x),round(x.area,3)) for x in parts if not corner(x)])
    print('  foreign copper < 0.11 mm:',sorted({(n,where(x) if x.area<30 else '',round(x.distance(rim),3)) for n,x in cu if n!='GND' and x.distance(rim)<.1095}))
    print('  mask web to pads < 0.15 mm:',[(k,round(b.buffer(.035,join_style=2).distance(rim),3)) for k,n,b in pads if b.buffer(.035,join_style=2).distance(rim)<.1495],'| nearest corner pads:',sorted((round(b.buffer(.035,join_style=2).distance(rim),3),k) for k,n,b in pads if abs(b.centroid.x)>18.4 and abs(b.centroid.y)>18.4)[:3])
    print('  via drills in the rim:',[(n,tuple(round(z,2) for z in uv(p))) for p,n in VI if Point(uv(p)).buffer(.1).intersects(rim)],'| via copper in the corners of the rim:',[(n,tuple(round(z,2) for z in uv(p))) for p,n in VI if Point(uv(p)).buffer(.225).intersects(rim) and min(abs(uv(p)[0]),abs(uv(p)[1]))>18.5])
