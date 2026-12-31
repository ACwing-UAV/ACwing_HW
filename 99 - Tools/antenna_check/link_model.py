# relative wire-grid model: FC plane, ESC plane 13.5 mm below, loaded short antenna at the left edge, FC link in several places
import numpy as np, PyNEC, sys
F=2442.; C=299.792458; mm=1e-3
def build(case, tune=None, notch=False, bat=True):
    W=[]   # (p,q,r,n,tag)
    def line(p,q,r,seg=4.5,kind=''):
        p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); n=max(1,int(round(L/seg))); W.append((p,q,r,n,kind))
    def grid(us,vs,z,skip=lambda u,v:False):
        for i,u in enumerate(us):
            for a,b in zip(vs,vs[1:]):
                if not(skip(u,a) or skip(u,b)): line((u,a,z),(u,b,z),.6,99)
        for v in vs:
            for a,b in zip(us,us[1:]):
                if not(skip(a,v) or skip(b,v)): line((a,v,z),(b,v,z),.6,99)
    vs=np.arange(-21.5,21.6,4.3); uf=np.linspace(-20.4,22.6,11); ue=np.array([-22.7,-20.4]+list(np.linspace(-20.4,22.6,11)[1:]))
    zE=-13.5
    grid(uf,vs,0.); 
    if case!='FC alone': grid(ue,vs,zE,(lambda u,v:u<-21 and -7<v<14) if notch else (lambda u,v:False))
    line((-20.4,0,0),(-22.6,0,0),.25,99,'feed'); line((-22.6,0,0),(-22.6,2.3,0),.25,99,'load'); line((-22.6,2.3,0),(-22.6,4.6,0),.25,99); line((-22.6,4.6,0),(-22.6,7,0),.25,99)
    if bat and case!='FC alone':
        for v in (-8.6,4.3): line((22.6,v,zE),(45,v,zE),.9); line((45,v,zE),(45,v-60,zE-15),.9)
    def cable(pts,esc,fc,kind):
        P=[esc]+pts+[fc]
        for i,(a,b) in enumerate(zip(P,P[1:])): line(a,b,.3,5.,'R' if (kind=='R' and i==0) else '')
    # three wires stand for the eight: two tied to the planes for RF (GND, VBAT), one line through 100 ohm
    V=[4.3,8.6,12.9]
    if case in('top level','top tucked','bottom','bottom tucked'):
        for k,v in enumerate(V):
            esc=(-20.4,v,zE); u0=uf[3+k] if case.startswith('top') else uf[5-k]          # bottom: order fits without twist
            fc=(u0,21.5,0); kind='R' if k==1 else ''; s=(2-k)*1.0
            if case=='top level': pts=[(-20.4,v,zE+2.5),(-27-s,v,zE+2.5),(-27-s,26+s,zE+2.5),(u0,28+s,2.5+s),(u0,24,2.5+s)]
            if case=='top tucked': pts=[(-20.4,v,zE+2.5),(-26-s,v,zE+2.5),(-26-s,v,zE-3.5-s),(-19-s,18+s,zE-3.5-s),(-19-s,26+s,zE-3.5-s),(u0,28+s,2.5+s),(u0,24,2.5+s)]
            if case=='bottom': pts=[(-20.4,v,zE-3.5-s),(-27-s,v,zE-3.5-s),(-27-s,26+s,zE-3.5-s),(u0,28+s,2.5+s),(u0,24,2.5+s)]
            if case=='bottom tucked': pts=[(-20.4,v,zE-3.-s),(-25.5-s,v,zE-3.-s),(-25.5-s,v,zE-5.-s),(-19+s,17,zE-5.-s),(-19+s,26+s,zE-5.-s),(u0,28+s,2.5+s),(u0,24,2.5+s)]
            cable(pts,esc,fc,kind)
    if case=='right':
        for k,v in enumerate((-4.3,0,4.3)):
            esc=(uf[-1],v if v!=4.3 else 0+8.6,zE); s=(2-k)*1.; u0=uf[3+k]
            cable([(uf[-1],esc[1],zE+2.5),(29+s,esc[1],zE+2.5),(29+s,26+s,zE+2.5),(u0,28+s,2.5+s),(u0,24,2.5+s)],esc,(u0,21.5,0),'R' if k==1 else '')
    n=PyNEC.nec_context(); g=n.get_geometry(); feed=load=None; Rs=[]
    for t,(p,q,r,ns,kind) in enumerate(W,1):
        g.wire(t,ns,*(p*mm),*(q*mm),r*mm,1,1)
        if kind=='feed': feed=t
        if kind=='load': load=t
        if kind=='R': Rs.append(t)
    n.geometry_complete(0)
    n.ld_card(5,0,0,0,3e7,0,0)
    if tune is not None: n.ld_card(4,load,1,1,float(abs(tune)/35.),float(tune),0.)            # tuning coil, Q = 35
    for t in Rs: n.ld_card(4,t,1,1,100.,0,0)
    n.gn_card(-1,0,0,0,0,0,0,0); n.fr_card(0,1,F,0); n.ex_card(0,feed,1,0,1.,0,0,0,0,0)
    n.rp_card(0,37,72,0,5,0,0,0,0,5,5,0,0)
    z=n.get_input_parameters(0).get_impedance(); z=complex(np.ravel(z)[0]); G=10**(np.array(n.get_radiation_pattern(0).get_gain())/10)
    th=np.radians(np.arange(0,181,5)); w=np.sin(th); eff=(G*w[:,None]).sum()/(w.sum()*72)
    return z,eff,G
if __name__=='__main__':
    # tune the coil in the state "ESC without link", then keep coil and matching
    X=np.arange(100,1600,50); zz=[build('none',x)[0] for x in X]; x0=X[int(np.argmin([abs(z.imag) for z in zz]))]
    for _ in range(4): x0-=build('none',x0)[0].imag
    z0=build('none',x0)[0]; print('coil X %.0f, Z %s'%(x0,z0)); print('%-26s %-18s %6s %6s %6s %6s %6s'%('case','Z','effdB','mism','total','p10hor','vs ref'))
    ref=None
    for notch in (False,True):
        for c in ('none','FC alone','top level','top tucked','bottom','bottom tucked','right'):
            if notch and c=='FC alone': continue
            z,e,G=build(c,x0,notch); m=1-abs((z-z0.conjugate())/(z+z0))**2; T=G*m; hor=T[14:27].ravel(); a=10*np.log10(e*m); h=10*np.log10(np.percentile(hor,10))
            if ref is None: ref=(a,h)
            print('%-26s %5.1f%+6.1fj   %6.1f %6.1f %6.1f %6.1f  %+5.1f %+5.1f'%(c+(' +cutout' if notch else ''),z.real,z.imag,10*np.log10(e),10*np.log10(m),a,h,a-ref[0],h-ref[1]))
