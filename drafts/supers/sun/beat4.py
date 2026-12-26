import sys; sys.path.insert(0,'.')
import key; from key import *; import beat3; from beat3 import split
K=1.34 if len(sys.argv)<2 else float(sys.argv[1])
X0,Y0,W=762,306,1920; Z=1920/W; CC=C*Z
def t(x,y): return ((x+762-X0)*Z,(y+306-Y0)*Z)
def TP(*q): return Polygon([t(*v) for v in q])
def noon(f): return np.dstack([(f.rgb*np.array([.97,.955,1.0])+np.array([2,1,5])).clip(0,255),f.al])
def pool(p,x,y,w,h,col,dark,seed,hi=None):
    r=np.random.default_rng(seed); q=[(x+math.cos(a)*w*(1+r.uniform(-.24,.24)),y+math.sin(a)*h*(1+r.uniform(-.2,.2))) for a in np.linspace(0,2*math.pi,13,endpoint=False)]
    g=Polygon(spline(q,8,True)).buffer(0); p.inked(g,col,1.8); p.fill(affinity.translate(g,0,-h*.38).intersection(g.buffer(-1)),dark)
    for dx,dy,s in ((-1.35,.3,.12),(1.3,-.35,.10),(1.55,.1,.05)): p.inked(affinity.scale(Point(x+dx*w,y+dy*h).buffer(w*s),1,.42),col,1.6)
SH=dict(a=[(-1,.05),(-.55,-.34),(.15,-.42),(1.1,-.1),(.55,-.02),(.75,.30),(-.05,.16),(-.45,.36)],b=[(-1.1,-.25),(-.2,-.30),(.95,-.55),(.45,-.05),(.62,.34),(-.35,.22)],c=[(-.7,-.4),(.5,-.5),(.9,.2),(.2,.05),(-.3,.45)],d=[(-1.2,.1),(-.3,-.16),(1.2,-.22),(.3,.12)])
def flake(p,x,y,s,a,n,hot=1):
    """a scrap of the black sun: ash, one flat of daylight on it, the last of the fire along one edge"""
    g=Polygon([np.array([x,y])+rot(np.array(v)*s,a) for v in SH[n]]).buffer(0); d=np.array([.35,.94])*max(1.5,s*.11)
    if hot: b=affinity.translate(g,*d); p.fill(unary_union([g,b]).buffer(1.1),'#7a2c1c'); p.fill(b,'#f2a127')
    p.fill(g,'#17121d')
    if s>13: p.fill(affinity.translate(g,-s*.10,-s*.30).intersection(g.buffer(-1.4)),'#40364d')
def ash(p,c,R,a0,a1,w0,peak,bites=(),nicks=(),hot=(.2,.8),mv=(0,0)):
    """a piece of the rim: thickest at `peak`, thin at its ends, torn from the inside in a few big bites (at, width, depth)"""
    n=max(40,int((a1-a0)*90)); A=np.linspace(a0,a1,n); u=(A-a0)/(a1-a0); k=np.where(u<peak,u/peak,(1-u)/(1-peak)); th=w0*(.10+.90*np.clip(k,0,1)**.75)
    dI=np.zeros(n); dO=np.zeros(n)
    tri=lambda at,w,d,lean: np.interp(u,[at-w,at+w*lean,at+w],[0,1,0])*d
    for at,w,d,lean in bites: dI=np.maximum(dI,tri(at,w,d,lean))
    for at,w,d,lean in nicks: dO=np.maximum(dO,tri(at,w,d,lean))
    e=lambda r: np.stack([c[0]+mv[0]+np.cos(A)*r,c[1]+mv[1]+np.sin(A)*r],1)
    ro=R+th*.42-th*dO; ri=np.minimum(R-th*.58+th*dI,ro-1.2); g=Polygon(np.vstack([e(ro),e(ri)[::-1]])).buffer(0)
    hu=np.clip(np.minimum((u-hot[0])/.12,(hot[1]-u)/.12),0,1)*(3.2+w0*.055); q=Polygon(np.vstack([e(ro-1),e(ri-hu)[::-1]])).buffer(0)
    p.fill(unary_union([g,q]).buffer(1.2),'#7a2c1c'); p.fill(q,'#f2a127'); p.fill(g,'#17121d')
    # daylight lies on the outer flat, breaking off where the ash is torn
    lo=ro-th*(.10+.22*np.interp(u,[0,.25,.5,.75,1],[.2,1,.55,1,.1])); p.fill(Polygon(np.vstack([e(ro-2.),e(np.minimum(lo,ro-2.2))[::-1]])).buffer(0).intersection(g.buffer(-1)),'#40364d')
TS=1
def mask():
    """the head of an empty one alone, with the stump of its neck"""
    from raise_ import Cel,big,PO
    c_=Cel(300,-1100,640,-700); g=PO((320,-1080),(620,-1080),(620,-800),(470,-752),(420,-752),(330,-820)); c_.drawing('tech','strike',1,g); f=big('tech','strike',1)[2]
    return np.dstack([c_.rgb,c_.a*255]).astype(np.float32),np.array([c_.x0+0.,c_.y0+0.])-np.array([455,-900]),dict(f)
#  the scraps: two trains drawn out by the wind, big to small
FL=[(1196,96,34,.35,'a'),(1282,150,26,.62,'b'),(1330,118,12,.2,'d'),(1392,196,20,.30,'a'),(1476,214,13,.05,'c'),(1560,206,15,-.12,'d'),(1668,188,9,-.2,'b'),(1330,404,38,-.42,'b'),(1290,300,17,1.1,'c'),(1424,396,24,-.05,'a'),(1408,470,12,.3,'d'),(1520,424,17,.12,'d'),(1612,452,11,.2,'c'),(1722,448,8,0.,'d')]
def main(k=K):
    p=Pic(1920,1080,k); wo=World(k,(900,300),100.,x0=X0,y0=Y0,w=W,swirl=0,pull=0); p.a=wo.img.copy(); beat3.CEN=np.array([900.,0.]); l=wo.l
    # the walkway still shows it: the lifted tile lies broken, a burnt ring runs across the floor
    hole=TP((997,862),(1120,862),(1166,964),(1017,964)); p.fill(hole,'#1c2130'); p.fill(TP((997,862),(1120,862),(1131,888),(1002,888)),'#8d8290'); p.fill(LineString(list(hole.exterior.coords)).buffer(1.05),INK)
    fl=((wo.fy>t(0,861)[1])&(wo.fy<t(0,970)[1])).astype(np.float32); on=fl*np.maximum(p.mask(TP((-300,860),(1122,860),(1172,972),(-300,972))),p.mask(TP((1326,856),(1960,856),(1960,972),(1362,972))))
    c=t(1030,900); el=lambda a,b: Polygon([(c[0]+a*math.cos(x),c[1]+b*math.sin(x)) for x in np.linspace(0,2*math.pi,160)])
    # floor marks: a big flat ring of soot with a hot inner line, and cracks
    ring=unary_union([el(640,58).difference(el(566,46)),el(520,41).difference(el(505,39))]); p.put(p.mask(ring)*on*step(l,.35,.45),gmap(l,[(0,INK),(.6,'#4d4558'),(1,'#7d7284')]))
    q=lambda *v: [t(*z) for z in v]
    tear(p,q((748,916),(722,907),(696,908),(652,898),(690,914),(716,920),(730,928),(752,926)),2.2,'#f6efe9'); tear(p,q((876,926),(898,932),(894,940),(930,952),(908,937),(904,929)),2.2,'#f6efe9')
    S=(np.array([.40,.40,.58]),)
    def shade(g): m=p.mask(g)*on; p.a=p.a*(1-m[...,None]*(1-S[0]))
    figs=[]
    def lie(n,c_,i,x,y,an,fl_,cut,kind,at=None,gap=9,seed=1,spin=3):
        X,Y=t(x,y); f=Fig(n,c_,i,X,Y,CC,an,fl_,k); f.scale=.55; b=f.f; a=at if at is not None else tuple(np.array(b['hips'])*.6+np.array(b['neck'])*.4); jx=f.joint(a)
        pool(p,jx[0],Y-3*Z,88,13,*(('#c2362e','#7c2225') if kind=='flesh' else ('#2b2733','#17141d')),seed); g=noon(f); split(p,f,g,cut,a,gap,spin,kind,0,seed)
    lie('archer','death',3,112,918,0,False,math.radians(82),'flesh',seed=4)
    lie('riot','death',3,420,930,0,False,math.radians(100),'flesh',seed=9,gap=10)
    lie('wire','death',3,1476,924,0,True,math.radians(80),'flesh',seed=6)
    # the two empty ones: of one the upper half on its back, of the other the mask; one blade stands in the floor
    def blade(x,y,a,s=1.):
        o=np.array(t(x,y)); L=88*Z*s; w=17*Z*s; f=lambda *v:[o+rot(np.array(z)*np.array([w,-L]),a) for z in v]
        shade(Polygon([o+(-4,-3),o+(6,3),o+(-92,12),o+(-96,4)]))
        p.inked(Polygon(f((-.5,-.02),(.5,.03),(.5,.86),(-.5,.98))),'#dfe4e8',2.); p.fill(Polygon(f((.12,.04),(.44,.05),(.44,.84),(.12,.88))),'#9fa9b8'); p.inked(Polygon(f((-.62,.92),(.62,.92),(.62,1.0),(-.62,1.0))),'#6a5a50',1.8); p.inked(Polygon(f((-.22,1.0),(.22,1.0),(.22,1.32),(-.22,1.32))),'#2c2a38',1.8)
        p.fill(Polygon([o+(-14,1),o+(-6,-5),o+(3,-2),o+(12,-4),o+(16,3),o+(2,6)]),INK)
    X,Y=t(676,925); pool(p,X+34,Y+8,74,12,'#2b2733','#17141d',12)
    f=Fig('tech','hurt',1,X,Y-26,CC,-86,False,k,at=tuple(sheet('tech')[0]['clips']['hurt']['frames'][1]['neck'])); f.scale=.55; b=f.f; a=tuple(np.array(b['hips'])*.80+np.array(b['neck'])*.20); split(p,f,noon(f),math.radians(97),a,0,0,'oil',0,3,only=(TS,))
    blade(560,941,-.16,.9)
    for x,y,sz,n,th,an in ((1186,956,34,'F',.35,(-1.15,.2,.1)),(1100,980,0,'D',.5,(0,0,0)),(560,958,17,'D',.5,(-1.1,.3,.2)),(330,946,15,'B',.5,(-1.2,.2,.3)),(1690,952,14,'D',.6,(-1.1,.4,.4)),(248,960,9,'C',.6,(-1.1,.4,.4))):
        if sz: X,Y=t(x,y); shade(Polygon([(X-sz,Y+2),(X+sz*.9,Y+3),(X+sz*.4,Y+sz*.42),(X-sz*1.5,Y+sz*.40)])); slab(p,X,Y,sz,an,TILES[n],th,(X+300,Y-600),lw=1.8,cols=('#b8adb4','#8b8292','#5c5668'),lit=('#e9deda','#cfc4c8'),rim='#fffaf4')
    # the heavy one is still there, on its knees
    X,Y=t(1806,934); f=Fig('press','stunned',1,X,Y,CC,0,True,k); shade(Polygon([(X-120,Y-8),(X+90,Y-10),(X+110,Y+2),(X-30,Y+12),(X-150,Y+6)])); 
    g=noon(f); p.over(g,*f.tlu())
    
    # she stands; the cloth sinks
    X,Y=t(846,925); h=her(X,Y,CC,k,('idle',0),up=None); shade(Polygon([(X-52,Y-9),(X+60,Y-8),(X+66,Y+3),(X-60,Y+9),(X-190,Y+7),(X-196,Y-1)]))
    z=Z; sash(p,h,[([(-20*z,26*z),(-44*z,52*z),(-80*z,62*z),(-122*z,46*z)],.20,(0,.6,.4)),([(-14*z,30*z),(-30*z,64*z),(-54*z,84*z),(-80*z,84*z)],.15,(.4,2.6,1.))],CC,light='#c93a30')
    g=noon(h); p.over(g,*h.tlu())
    X,Y=t(976,952); pool(p,X+10,Y+3,40,7,'#2b2733','#17141d',21); shade(Polygon([(X-26,Y-3),(X+26,Y-3),(X+20,Y+7),(X-44,Y+7)])); m=Fig(None,None,None,X,Y-19,CC,-74,False,k,src=mask()); p.over(noon(m),*m.tlu())
    # the ring of ash: heavy at the lower left where the wind has not reached, torn open to the right, its scraps going with the wind
    c=np.array(t(1030,345)); R=276*Z
    ash(p,c,R,1.02,3.62,66,.50,bites=((.13,.05,.55,.3),(.30,.09,.62,-.4),(.47,.04,.35,.5),(.63,.10,.58,.5),(.84,.05,.6,-.3)),nicks=((.21,.03,.4,0),(.74,.05,.42,.4)),hot=(.16,.90))
    ash(p,c,R,3.80,4.62,30,.30,bites=((.42,.10,.55,.4),(.72,.07,.6,-.2)),nicks=((.56,.05,.4,.2),),hot=(.1,.6),mv=(3,-4))
    ash(p,c,R,4.80,5.06,15,.45,bites=((.6,.2,.5,.3),),hot=(.2,.8),mv=(16,-8))
    for x,y,s,a,n in FL: flake(p,x*Z,y*Z,s,a,n)
    return p
if __name__=='__main__': main().out('w/b4.png',1280)
