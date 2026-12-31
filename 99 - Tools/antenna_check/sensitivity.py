import re,numpy as np,types
S=open('link_model.py').read().split("if __name__=='__main__':")[0]
def mod(subs):
    s=S
    for a,b in subs:
        assert a in s,a; s=s.replace(a,b)
    m=types.ModuleType('m'); exec(s,m.__dict__); return m
flip=[("(-22.6,0,0),(-22.6,2.3,0)","(-22.6,4.3,0),(-22.6,2.0,0)"),("(-22.6,2.3,0),(-22.6,4.6,0)","(-22.6,2.0,0),(-22.6,-.3,0)"),("(-22.6,4.6,0),(-22.6,7,0)","(-22.6,-.3,0),(-22.6,-2.7,0)"),("(-20.4,0,0),(-22.6,0,0)","(-20.4,4.3,0),(-22.6,4.3,0)")]
V={'base':[], '2402 MHz':[('F=2442.','F=2402.')],'2480 MHz':[('F=2442.','F=2480.')],'antenna turned':flip,'all wires tied':[("kind='R' if k==1 else ''","kind=''")],
   'line 1 kOhm':[(',100.,0,0)',',1000.,0,0)')],'cable 5 mm wider':[('-27-s','-32-s'),('26+s','31+s'),('28+s','33+s'),('-26-s','-31-s')],'cable 4 mm tighter':[('-27-s','-24-s'),('28+s','26.5+s'),('26+s','25+s'),('-26-s','-24-s')],
   'no battery lead':[('bat=True','bat=False')],'gap 12 mm':[('zE=-13.5','zE=-12.')]}
C=('top level','top tucked','bottom','bottom tucked','right'); print('%-20s'%'dB: mean / weak 10 %',*['%14s'%c for c in C])
for n,s in V.items():
    m=mod(s); X=np.arange(100,1600,50); x=float(X[int(np.argmin([abs(m.build('none',float(q))[0].imag) for q in X]))])
    for _ in range(4): x-=m.build('none',x)[0].imag
    z0=m.build('none',x)[0]
    def ev(c):
        z,e,G=m.build(c,x); k=1-abs((z-z0.conjugate())/(z+z0))**2; return 10*np.log10(e*k),10*np.log10(np.percentile((G*k)[14:27],10))
    r=ev('none'); o=[]
    for c in C:
        try: a=ev(c); o.append('%+5.1f /%+5.1f'%(a[0]-r[0],a[1]-r[1]))
        except Exception as ex: o.append('crossing')
    print('%-20s'%n,*['%14s'%q for q in o])
