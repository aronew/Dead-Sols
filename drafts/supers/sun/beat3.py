import sys; sys.path.insert(0,'.')
import key; from key import *
K=1.34 if len(sys.argv)<2 else float(sys.argv[1])
CX,CY=1030.,322.; CEN=np.array([CX,CY]); TILT=math.radians(-13)
RA,RB=980.,262.
def ringpt(t,a=RA,b=RB): return CEN+rot((a*math.cos(t),b*math.sin(t)),TILT)
def W_(t): return 13+76*((1+np.sin(t))/2)**1.9
LAY=((1.0,3.2,'#7a2c1c'),(1.0,0,'#c4531d'),(.80,0,'#f2a127'),(.58,0,'#ffd36b'),(.38,0,'#fffdf4'))
def band(t0,t1,f=1.,add=0.,off=0.,n=260,ends=(0,0)):
    """a piece of the ring: one width for the whole way round, so it swells through the turn without a step"""
    T=np.linspace(t0,t1,n); c=np.array([ringpt(t) for t in T]); d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.stack([-d[:,1],d[:,0]],1); w=W_(T)*f+add
    u=np.linspace(0,1,n); 
    if ends[0]: w=w*np.clip(u/ends[0],0,1)**.6
    if ends[1]: w=w*np.clip((1-u)/ends[1],0,1)**.6
    return ribbon(c+nn*off,w)
def spears(spec,r0,grow=1.,wd=1.,twist=.16):
    g=[]
    for an,L,w in spec:
        R=r0+(L-r0)*grow; u=np.linspace(0,1,26); c=[CEN+np.array([math.cos(an+twist*(v**1.4)),math.sin(an+twist*(v**1.4))*.94])*(r0*.55+(R-r0*.55)*v) for v in u]
        g.append(ribbon(c,w*wd*np.clip(np.where(u<.34,.55+.45*(u/.34),((1-u)/.66)**.85),0,1)))
    return unary_union(g)
#  angle, reach, width : in groups, long beside short
SP=[(-3.02,900,150),(-2.80,560,90),(-2.62,430,60),(-2.25,520,150),(-2.02,390,80),(-1.62,440,110),(-1.36,360,60),(-1.02,560,140),(-.80,420,70),(-.42,820,150),(-.22,560,80),(.02,420,60),(.30,640,130),(.55,400,70),(.86,470,110),(1.15,330,60),(1.52,360,120),(1.86,300,60),(2.22,420,120),(2.46,330,60),(2.80,620,130),(3.05,430,60)]
def split(p,f,g,ang,at,gap,spin,kind='flesh',blood=1.,seed=0,slide=0.,only=(-1,1)):
    """the finished drawing parted by one clean line; the two halves drift apart"""
    k=p.k; h,w=f.al.shape; c=(np.array(f.joint(at))-f.tl/k)*k; d=np.array([math.cos(ang),math.sin(ang)]); n=np.array([-d[1],d[0]])
    yy,xx=np.mgrid[0:h,0:w]; s=(xx-c[0])*n[0]+(yy-c[1])*n[1]; along=(xx-c[0])*d[0]+(yy-c[1])*d[1]
    on=(np.abs(s)<1.2)&(f.al>.5)&(np.abs(along)<.26*C*f.scale*k)
    if on.any():
        # only the piece of the line that runs through the body at that point
        av=np.sort(along[on]); j=np.searchsorted(av,0); lo=hi=min(max(j,0),len(av)-1); 
        while lo>0 and av[lo]-av[lo-1]<7*k: lo-=1
        while hi<len(av)-1 and av[hi+1]-av[hi]<7*k: hi+=1
        A,B=av[lo]/k,av[hi]/k
    else: A,B=-10,10
    out=f.pos-CEN; out=out/np.linalg.norm(out); col=dict(flesh=('#d23a30','#7c2225'),oil=('#2b2030','#120c18'))[kind]; rng=np.random.default_rng(seed)
    pc=f.tl/k+c/k
    for sg in only:
        m=np.clip(s*sg/1.0+.5,0,1)*f.al; r=np.dstack([g[...,:3],m]); mv=n*sg*gap+d*sg*slide; a=math.radians(spin*sg)
        M=cv2.getRotationMatrix2D((float(c[0]),float(c[1])),-spin*sg,1.); q=r.copy(); q[...,:3]*=m[...,None]; q=cv2.warpAffine(q.astype(np.float32),M,(w,h),flags=cv2.INTER_CUBIC); al=np.clip(q[...,3:],0,1); q=np.dstack([np.where(al>.004,q[...,:3]/np.maximum(al,.004),0).clip(0,255),al[...,0]])
        base=pc+mv; dd=rot(d,a); nn=rot(n,a)*sg
        # what flies off the cut
        sd=1 if dd@out>0 else -1; edge=base+dd*(B if sd>0 else A)*.9
        for j,(L,wd_,cv,off) in enumerate(((132,15,.20,0.),(84,9,-.16,-.35),(60,6,.05,-.7)) if sg>0 else ((96,11,-.14,0.),(56,6,.12,-.5))):
            if blood<=0: break
            L*=blood*f.scale; st=edge+dd*sd*off*(B-A)*.5; v=dd*sd+nn*-.22*(1-j*.8); v/=np.linalg.norm(v); side=np.array([-v[1],v[0]])*cv
            pts=[st+v*L*t+side*L*t*t for t in np.linspace(0,1,18)]; gg=ribbon(pts,wd_*f.scale*np.linspace(1,0.02,18)**.75); p.fill(gg.buffer(1.5),INK); p.fill(gg,col[0]); p.fill(affinity.translate(gg,1.2,2.6).intersection(gg.buffer(-.5)).difference(affinity.translate(gg,-.6,-1.6)),col[1])
            if j<2: z=pts[-1]+v*(13+9*j); rr=(4.6,2.8)[j]*f.scale; p.inked(Point(*z).buffer(rr),col[0],1.6); z=z+v*(15+4*j)+side*6; p.inked(Point(*z).buffer(rr*.55),col[0],1.4)
        p.over(q,*(f.tl/k+mv))
        # the flat cut surface, seen on the lower half only
        t=np.linspace(0,2*math.pi,40); fl=.13 if sg>0 else .04
        e=[base+dd*((A+B)/2+(B-A)/2*1.02*math.cos(x))-nn*((B-A)*fl*math.sin(x)) for x in t]; p.inked(Polygon(e).buffer(0),col[0],2.)
        if sg>0: e2=[base+dd*((A+B)/2+(B-A)/2*.62*math.cos(x)+(B-A)*.05)-nn*((B-A)*fl*.55*math.sin(x)) for x in t]; p.fill(Polygon(e2).buffer(0),col[1])
def on_ring(t): 
    q=ringpt(t); d=ringpt(t+.01)-ringpt(t-.01); an=math.atan2(d[1],d[0]); an=(an+math.pi/2)%math.pi-math.pi/2; return q,an
def main(k=K):
    p=Pic(1920,1080,k); R0=236.; wo=World(k,(CX,CY),R0,swirl=.10,pull=-.14); l=wo.l; key.G0=np.array([CX,640.]); key.SUN=(CX,CY); w=Whirl(CX,CY,R0)
    G=gmap(l,GO); RUST=gmap(l,RU); PG=gmap(l,[(0,'#1a0e14'),(.3,'#6b2f1f'),(.55,'#d07c2c'),(.72,'#f8b84a'),(.85,'#ffe09a'),(1,'#fff8e2')])
    DK=gmap(l,[(0,'#08060f'),(.3,'#170f22'),(.6,'#38223c'),(.85,'#5e3a4c'),(1,'#7a4c58')])
    p.a=RUST.copy(); z=np.hypot((wo.fx-CX)/1.25,wo.fy-CY)+26*np.sin(wo.th*5+.7)+16*np.sin(wo.th*9+2); near=1-step(z,640,641.4); p.put(near,PG)
    far=step(z,900,901.4); p.put(far,DK)
    p.put(wo.sky*(1-near),'#c4602c'); p.put(wo.sky*near,'#ffcf62')
    figs=[('archer','death',1,4.21,.86,34,False,'flesh',-.34,20,34),('wire','death',1,(1474,182),.98,-42,True,'flesh',-.62,20,36),('drone','stagger',0,(742,84),.74,28,False,'oil',0,17,16),('riot','stagger',0,2.62,1.12,-20,False,'flesh',None,34,12),('tech','stagger',0,(176,196),1.0,-38,False,'oil',-.55,22,22),('tech','hurt',0,(1730,356),1.06,-14,True,'oil',-.42,42,20)]
    F=[]
    for n,c,j,t,s,an,fl_,kind,cut_,gap,sl in figs:
        if isinstance(t,tuple): q=np.array(t,float); cut=cut_
        else: q,cut=on_ring(t); cut=cut if cut_ is None else cut_
        at=(np.array(sheet(n)[0]['clips'][c]['frames'][j]['hips'])*.55+np.array(sheet(n)[0]['clips'][c]['frames'][j]['neck'])*.45) if n!='drone' else (0,0)
        f=Fig(n,c,j,q[0],q[1],C*s,an,fl_,k,at=tuple(at)); f.scale=s; F.append((f,at,cut,kind,s,t,n,gap,sl))
    # the shadow of everybody runs out over the place, away from the light
    sh=[]
    for f,at,cut,kind,s,t,n,_,_ in F:
        d=f.pos-CEN; L=np.linalg.norm(d); d/=L; nn=np.array([-d[1],d[0]]); a=62*s; sh.append(Polygon([f.pos+nn*a*.5+d*30,f.pos-nn*a*.7+d*30,f.pos-nn*a*2.6+d*1500,f.pos+nn*a*2.2+d*1500]))
    above=1-step(wo.fy,856,857); p.put(p.mask(sh)*above*(1-wo.sky),DK); p.put(p.mask(sh)*above*wo.sky,'#8f3f2c')
    fl=(wo.fy>858)&(wo.fy<990); tl=step(l,.35,.45)*fl*((wo.fx<1186)|(wo.fx>1326)); p.put(((wo.fy>858)&(wo.fy<1080)).astype(np.float32),DK); p.put(tl,PG)
    sh=[wedge((230,858),(420,858),1000),wedge((60,858),(110,858),1000),wedge((1440,858),(1482,858),1000),wedge((1850,858),(1900,858),1000)]
    p.put(p.mask(sh)*tl,gmap(l,[(0,'#0b0710'),(.6,'#3a1f34'),(1,'#5d3341')]))
    h=her(770,925,C,k,('iai',2),up=None); pw=Fig('press','hurt',0,1650,934,C,4,True,k); SK=gmap(l,[(0,'#0b0710'),(.6,'#3a1f34'),(1,'#5d3341')])
    for f_ in (h,pw): p.put(cast(p,f_,(CX,620),f_.pos[1]-6,squash=.36,spread=.8)*fl*((wo.fx<1186)|(wo.fx>1326)),SK)
    hole=P((997,862),(1120,862),(1166,964),(1017,964)); p.fill(hole,'#1d0f18'); p.fill(P((997,862),(1120,862),(1131,888),(1002,888)),'#f2a127'); p.fill(LineString(list(hole.exterior.coords)).buffer(1.05),INK)
    # the black sun, cut in two: light stands between its halves and runs out in the plane of the cut
    up=rot((0,-1.),TILT); GU,GD=74.,30.; q_=RB/RA; el=lambda r,t,o: CEN+rot((r*math.cos(t),r*q_*math.sin(t)),TILT)+up*o; ci=lambda r,t,o: CEN+rot((r*math.cos(t),r*math.sin(t)),TILT)+up*o
    S=np.linspace(0,math.pi,70); U=lambda r: Polygon([ci(r,-t,GU) for t in S]+[el(r,t,GU) for t in S[::-1]]).buffer(0); L=lambda r: Polygon([ci(r,t,-GD) for t in S]+[el(r,-t,-GD) for t in S[::-1]]).buffer(0)
    face=lambda r: Polygon([el(r,t,-GD) for t in np.linspace(0,2*math.pi,120)])
    def tongues(q):
        g=[]
        for t,W,h,b,ben in ((.10,-.16,2.9,.30,.0),(-.16,-.10,1.7,.20,.03),(.34,-.22,1.35,.24,.02),(3.02,-.14,2.9,.30,.0),(3.32,-.12,1.9,.22,.03),(2.74,-.24,1.5,.26,.02),(.62,-.3,.62,.2,.05),(2.40,-.3,.72,.2,.05),(-.50,-.3,.7,.2,.05),(3.75,-.3,.8,.2,.05)): g.append(ton(w,t+TILT*.0,W,h*q,b*(.5+.5*q),ben))
        for t,W,h,b in ((1.0,-.3,.34,.2),(1.75,-.3,.28,.18),(4.35,-.3,.40,.2),(5.1,-.3,.34,.2),(5.6,-.3,.46,.2)): g.append(ton(w,t,W,h*q,b*(.5+.5*q),.05))
        return unary_union(g)
    for f_,ad,c in LAY: p.fill(band(math.pi-.02,2*math.pi+.02,f_,ad),c)
    sh=lambda e: unary_union([U(R0+e),L(R0+e),face(R0+e),Polygon([ci(R0+e,0,GU),ci(R0+e,math.pi,GU),ci(R0+e,math.pi,-GD),ci(R0+e,0,-GD)])])
    t1=tongues(1.); p.fill(unary_union([t1,sh(24)]).buffer(1.1),'#7a2c1c'); p.fill(unary_union([t1,sh(24)]),'#c4531d'); p.fill(unary_union([tongues(.74),sh(17)]),'#f2a127'); p.fill(unary_union([tongues(.5),sh(10)]),'#ffd36b'); p.fill(unary_union([tongues(.28),sh(5)]),'#fffbee')
    p.fill(L(R0),'#050308'); p.fill(face(R0-1),'#ffd36b'); p.fill(affinity.scale(face(R0-1),.90,.82),'#fffbee'); p.fill(U(R0),'#050308')
    # crumbs of the shell where the cut went through
    for x,y,s_,n,tu in ((-150,18,20,'C',.2),(-60,40,13,'D',.5),(70,20,17,'B',1.),(160,-8,22,'C',.6),(20,2,9,'D',.2),(-215,30,12,'D',.9),(230,-30,14,'B',.4)):
        q=CEN+np.array([x,y]); p.fill(Polygon([q+rot(np.array(v)*s_,tu) for v in TILES[n]]).buffer(0),'#050308')
    TN=[(0,'#0a0610'),(.2,'#1c1124'),(.5,'#3b2338'),(.85,'#6b4250'),(1,'#8a5a60')]; lk=dict(plane=26,planecol='#f6ac45',hot='#fffdf2',rimcol='#ffd873',keep=.34,tone=TN)
    def body(i):
        f,at,cut,kind,s,t,n,gap,sl=F[i]; split(p,f,lightup(f,CEN,rim=5+3*s,**lk),cut,at,gap*s,8,kind,.95 if kind=='flesh' else .7,i+3,slide=sl*s)
    for i in (0,1,2): body(i)
    f=pw; p.over(lightup(f,CEN,rim=7,**lk),*f.tlu())
    for x,y,sz,n,th,an in ((1262,706,62,'A',.24,(-.95,.42,-.45)),(1352,800,36,'B',.32,(.85,.5,.4)),(330,96,34,'F',.35,(.7,-.5,.9)),(1716,64,30,'B',.4,(.6,.5,.4)),(1128,640,13,'D',.5,(.3,.5,.8)),(1450,812,14,'C',.5,(.6,.5,.4))):
        slab(p,x,y,sz,an,TILES[n],th,(CX,CY),cols=('#4a2c40','#2a182b','#160c1a'),lit=('#ffe09a','#e08a2f'),rim='#fffdf2',lw=max(1.4,min(2.1,.9+sz*.028)))
    # her cut: it leaves the tip of the blade as a thread, swells, and becomes the ring
    tip=np.array([1052.,762.])
    a=spline([tip,(1240,716),(1440,640),(1640,520),(1800,380),(1892,250),(1950,130)],30); u=np.linspace(0,1,len(a)); ww=4+46*np.clip(u/.8,0,1)**1.3
    for f_,ad,c in LAY: p.fill(ribbon(a,ww*f_*(1 if f_==1. else np.clip(.5+u*1.5,0,1))+ad),c)
    for i in (4,3,5): body(i)
    for f_,ad,c in LAY: p.fill(band(-.02,math.pi+.02,f_,ad),c)
    for t0,t1,o,w_,c in ((1.5,2.5,68,8,'#fff4d6'),(.75,1.6,-60,6,'#f2a127')):
        T=np.linspace(t0,t1,60); c_=[ringpt(t)+rot((math.cos(t),math.sin(t)*.42),TILT)*o for t in T]; p.fill(ribbon(c_,w_*taper(60,.4,.8)),c)
    sash(p,h,[([(-60,6),(-150,-26),(-236,-10),(-306,-58),(-372,-30)],.27,'long',[(.30,.14,1),(.60,.14,1)],-1),([(-46,14),(-112,30),(-176,20)],.16,'short',0,1)],C)
    p.over(inlight(h,(CX+60,CY)),*h.tlu())
    return p
def ton(w,t,W,h,b,bend):
    """a tongue thrown outwards, bent with the turn, nearly straight at its tip"""
    out=[(t+b*.5,.95),(t+b*.30-W*.10,1+.16*h),(t+b*.12-W*.42,1+(.46+bend)*h),(t-W*.80,1+.80*h),(t-W,1+h)]
    inn=[(t-W*.70,1+.62*h),(t-b*.10-W*.36,1+.30*h),(t-b*.30-W*.06,1+.10*h),(t-b*.5,.95)]
    f=lambda r,x: np.array([w.x,w.y])+rot((math.cos(x-TILT)*r*w.R,math.sin(x-TILT)*r*w.R*(1-.35*min(1,max(0,r-1)))),TILT)
    a=spline([f(r,x) for x,r in out],12); c=spline([f(r,x) for x,r in inn],12); return Polygon(np.vstack([a,c,[f(.95,x) for x in np.linspace(t-b*.5,t+b*.5,8)]])).buffer(0)
if __name__=='__main__': main().out('w/b3.png',1280)
