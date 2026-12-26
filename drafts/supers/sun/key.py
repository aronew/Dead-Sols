import sys; sys.path.insert(0,'.')
from lib import *; from world import *; from sunart import *; from figs import *; from her import *; import raise_, dolls
K=float(sys.argv[1]) if len(sys.argv)>1 else 1
SW=float(sys.argv[3]) if len(sys.argv)>3 and __name__=='__main__' else 1.6
SX,SY,R=1000,352,290; SUN=(SX,SY); C=124.6
NIGHTP=[(0,'#07080f'),(.10,'#0a0d1b'),(.3,'#141a33'),(.5,'#1f2849'),(.68,'#2b365d'),(.82,'#394770'),(.93,'#4b5a86'),(1,'#5f6f9a')]
GO=[(0,'#0d0a12'),(.3,'#3a1a1c'),(.55,'#8c3f20'),(.75,'#d9832f'),(.88,'#f7b244'),(.95,'#ffdf94'),(1,'#fff0c8')]
RU=[(0,'#0b0a14'),(.3,'#211a30'),(.6,'#4a2d3c'),(.8,'#7d4640'),(.93,'#a86247'),(1,'#c98254')]
G0=np.array([1030.,700.])
def ray(x,y,Y=972):
    """where the shadow of a foot at x, y leaves the walkway"""
    d=np.array([x,y])-G0; return G0+d*((Y-G0[1])/d[1])
def wedge(a,b,Y=972): return Polygon([a,b,ray(*b,Y),ray(*a,Y)])
def oval(w,r): return Polygon([w.pt(r,t) for t in np.linspace(0,2*math.pi,160,endpoint=False)])
def stream(p,w,t,turn,r0,wid,strands,cols,cut=None,r1=1.0):
    """an arm of dust and torn light: several strokes of one hand; nearer the rim others lie on top of them, and those burn"""
    for r,c,q in cols:
        g=[]
        for i,(dt,dr,wd,a) in enumerate(strands):
            rr=min(r0,r*(1+.10*((i*7)%5-2))); f=math.log(rr)/math.log(r0)
            g.append(w.stream(t+dt,r1,(turn+dr)*f,rr,wid*wd*q,a+(.12 if r<9 else 0),.95,80))
        p.fill(unary_union(g),c,clip=cut)
def back(p,wo,w):
    wide=wo.zone; l=wo.l
    a=gmap(l,NIGHTP); teal=step(wo.img[...,1]-wo.img[...,0],45,75)*step(l,.5,.6); a=a*(1-teal[...,None])+hx('#2a5767')*teal[...,None]
    p.a=a
    lp=sum((step(l,q-.006,q+.006)*h for q,h in ((.57,.10),(.66,.10),(.735,.10),(.80,.12),(.875,.1))),np.full_like(l,.46)); lp=np.where(l<.52,l,lp)
    # behind her the end of the sky burns, as it does in a real eclipse
    far=wide(P((600,410),(690,410),(745,752),(778,860),(1190,868),(1340,410),(1500,300),(1500,-20),(560,-20)))
    warm=gmap(lp,[(0,'#160f1f'),(.46,'#3a2546'),(.56,'#5f3449'),(.66,'#8f4a49'),(.76,'#bf6b45'),(.88,'#e59a4e'),(.98,'#ffd58a')])
    warm=warm*(1-teal[...,None])+hx('#a85a45')*teal[...,None]; p.put(far*step(l,.45,.5),warm)
    sky=wo.sky; p.put(sky,'#1a2145')
    for y0,b,c in ((560,34,'#2c2a55'),(612,30,'#57355a'),(664,26,'#94484f'),(716,20,'#d57a41'),(764,14,'#f7b456')):
        xs=np.linspace(380,1640,60); top=[(x,y0+b*math.sin((x-SX)*.0062+y0*.01)-.00016*(x-SX)**2) for x in xs]
        p.fill(Polygon(top+[(1640,1000),(380,1000)]),c,clip=sky)
    # the arms of the whirl: in the sky as colour, on the towers as one tone more or less
    above=1-step(wo.fy,850,851)
    for t,tu,wd,d in ((.35,4.4,.62,.72),(2.45,4.2,.55,1.24),(4.5,4.6,.58,.72)):
        g=w.stream(t,1.0,tu,4.8,wd,.62,.9); m=p.mask(g)*above; p.a=p.a*(1-m[...,None])+np.clip(p.a*d,0,255)*m[...,None]
    GOLDM=gmap(l,GO); RUST=gmap(l,RU)
    face_l=P((545,-20),(605,-20),(692,285),(732,450),(808,752),(730,752),(660,450),(622,285)); face_r=P((1476,-20),(1590,-20),(1545,120),(1425,470),(1240,872),(1192,872),(1336,410),(1400,110))
    z=wo.rho+.20*np.sin(wo.th*3+1.0); near=1-step(z,1.92,1.925); mid=1-step(z,2.75,2.757)
    fc=np.maximum(wide(face_l),wide(face_r))*(1-sky); p.put(fc*mid,RUST); p.put(fc*near,GOLDM)
    side=np.maximum(wide(P((440,-20),(545,-20),(730,752),(640,752))),wide(P((1590,-20),(1650,-20),(1420,872),(1240,872))))*(1-sky)
    p.put(side*near*step(l,.4,.45),RUST)
    tube=wide(P((40,280),(1512,280),(1512,408),(40,408))); p.put(tube*near*step(l,.48,.52),RUST)
    return dict(l=l,GOLD=GOLDM,RUST=RUST,sky=sky)
def floor(p,wo,m,shadows=(),shadows2=()):
    wide=wo.zone; l=m['l']; tl=step(l,.35,.45)
    top=wide(P((-20,860),(1122,860),(1172,972),(-20,972))); top2=wide(P((1326,856),(1940,856),(1940,972),(1362,972)))
    r1=wide(P((-20,970),(1174,970),(1186,990),(-20,990)))*step(l,.8,.86); r2=wide(P((1362,970),(1940,970),(1940,990),(1356,990)))*step(l,.8,.86)
    big=p.mask([wedge((330,858),(1500,858),992)]); hot=p.mask([wedge((655,858),(1400,858),992)]); far1=p.mask([wedge((40,858),(190,858),992),wedge((1640,858),(1800,858),992)])
    cut=p.mask([wedge((560,858),(600,858),992),wedge((452,858),(520,858),992)]); sh=p.mask(list(shadows)) if shadows else 0*big
    r=np.maximum(big*(1-cut),far1)
    for t in (top,top2): p.put(t*r,m['RUST']); p.put(t*hot*tl,m['GOLD'])
    for q in (r1,r2): p.put(q,hx('#6d6272')); p.put(q*r,hx('#c98a5a')); p.put(q*hot,hx('#ffe3a0'))
    dark=gmap(l,[(0,'#0b0914'),(.5,'#1a1630'),(.8,'#2c2442'),(1,'#3d3152')]); p.put(np.maximum(top,top2)*sh*tl,dark); p.put(np.maximum(r1,r2)*sh,hx('#6b4a4c'))
def crack(p,pts,w0,col=INK):
    q=[]; pts=np.array(pts,float)
    p.fill(ribbon(pts,np.linspace(w0,.8,len(pts))),col)
PAL=[('0c0d12','0a0912'),('0d1120','0a0912'),('283250','2a3866'),('46598c','5f7cc4'),('141a30','171b3a'),('3d3d42','343754'),('21242b','191a30'),('e8dac4','fbecd2'),('a1967f','d9ad8c'),('eac0a0','f3c7a2'),('e8bd9e','f3c7a2'),('c98f72','bb7259'),('c98f72','bb7259'),('be4239','e03b31'),('7c302b','8a2427'),('f0ece4','fbfff8'),('735f3e','8a6a3c'),('fbf4ea','ffffff'),('1d2a4a','1b2550'),('7a3f3a','7a3f3a')]
def inlight(f,sun,rim=5.4):
    """her, at the raise: every flat of the drawing gets one flat of this light, then a hard gold rim on the side of the sun"""
    a=np.array([hx(x) for x,_ in PAL]); b=np.array([hx(y) for _,y in PAL]); c=f.rgb; best=np.full(c.shape[:2],1e9,np.float32); o=c.copy()
    for u,v in zip(a,b):
        d=((c-u)**2).sum(-1); m=d<best; best[m]=d[m]; o[m]=v
    keep=np.clip((best-900)/900,0,1)[...,None]; o=o*(1-keep)+c*np.array([.86,.72,.84])*keep; src=f.rgb; f.rgb=o.astype(np.float32)
    g=lightup(f,sun,rim=rim,rimcol='#ffb52e',hot='#ffe9a8',keep=1.,mul=(1,1,1),plane=0.01,red=False,inner=.42); f.rgb=src
    # the blade stays the whitest thing in the picture, one side teal
    h,t=f.joint('hand'),f.joint('tip'); bl=f._m(LineString([h+(t-h)*.10,t+(t-h)*.02]).buffer(11))*step(lum(src),.62,.74); g[...,:3]=g[...,:3]*(1-bl[...,None])+hx('#ffffff')*bl[...,None]
    n=np.array([-(t-h)[1],(t-h)[0]])/np.linalg.norm(t-h); b_=[h+(t-h)*v+n*(-6.2*4*v*(1-v)-0+3.2*(1-v**5)) for v in np.linspace(.11,.96,24)]; sh=f._m(ribbon(b_,np.full(24,2.7)))*bl; g[...,:3]=g[...,:3]*(1-sh[...,None])+hx('#7fd6cc')*sh[...,None]
    return g
def cast(p,f,sun,y0,squash=.40,spread=.85,top=None):
    """the shadow of a drawing on the floor, away from the sun: its own outline laid down, wider the further it runs"""
    k=p.k; h,w=f.al.shape; X0,Y0=f.tl/k; yb=y0; H=yb-Y0
    sx=lambda x: (x-sun[0])
    L=H*squash; q=lambda x,y: ((x+sx(x)*spread*(yb-y)/H-X0*0)*k,(yb+(yb-y)*squash)*k)
    a=np.float32([[0,0],[w,0],[w,(yb-Y0)*k],[0,(yb-Y0)*k]]); b=np.float32([q(X0,Y0),q(X0+w/k,Y0),q(X0+w/k,yb),q(X0,yb)])
    m=f.al.copy(); m[int((yb-Y0)*k):]=0
    if top: m[:int((top-Y0)*k)]=0
    r=cv2.warpPerspective(m,cv2.getPerspectiveTransform(a,b),(p.W,p.H),flags=cv2.INTER_LINEAR); e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(4*k)|1,int(2*k)|1))
    r=cv2.morphologyEx(r,cv2.MORPH_OPEN,e); return step(cv2.GaussianBlur(r,(0,0),.8*k),.40,.60)
GUST=('#151b3c','#40559a','#f0a63a')
def people(p,w,E,sun=None):
    for n,c,i,x,y,k,an,fl in E:
        f=Fig(n,c,i,x,y,C*k,an,fl,p.k,at='hips' if n!='drone' else 'feet',fine=True,src=getattr(dolls,n)() if c is None else None)
        p.over(lightup(f,sun or SUN,rim=2.4+3.8*k,plane=8+16*k),*f.tlu())
        if n=='archer': p.fill(LineString([f.joint('top'),f.joint('low')]).buffer(.8),'#ffd98a')
def swallowed(p,w,n,c,i,x,y,k,an,fl,src=None):
    """the one that is already going under: a black shape before the white rim, and inside the disc only its lit edge"""
    f=Fig(n,c,i,x,y,C*k,an,fl,p.k,at='hips',fine=True,src=src); it=max(1,int(round(1.5*p.k)))
    lb,m=cv2.connectedComponents((f.al<.5).astype(np.uint8)); sz=np.bincount(m.ravel()); f.al=np.where((m>0)&(sz[m]<160*p.k**2),1.,f.al).astype(np.float32); f.al=np.maximum(f.al,cv2.morphologyEx(f.al,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)))
    p.over(np.dstack([np.broadcast_to(hx('#040308'),f.rgb.shape),f.al]),*f.tlu())
    d=np.array([p.W/p.k,0]); e=np.clip(cv2.dilate(f.al,np.ones((2*it+1,2*it+1),np.uint8))-f.al,0,1); inside=f._m(w.disc(1.0)); p.over(np.dstack([np.broadcast_to(hx('#f2a127'),f.rgb.shape),e*inside]),*f.tlu())
def tiles(p,Q):
    """x, y, size, which, thickness, turn"""
    for x,y,sz,n,th,an in Q: slab(p,x,y,sz,an,TILES[n],th,SUN,lw=max(1.25,min(2.1,.9+sz*.028)))
def arrow(p,w,t,r,L=.16,col='#2a2036',k=None):
    c=w.path(t,r,L,r*1.10,20); d=c[-1]-c[-3]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); k=k or w.size(r); 
    p.fill(LineString(c).buffer(1.7*k+1.1),INK); p.fill(LineString(c).buffer(1.7*k),'#ffcf6a'); h=c[-1]; p.inked(Polygon([h+d*13*k,h+n*5*k,h-n*5*k]),'#fff0c4',1.6)
    e=c[0]; d=c[2]-c[0]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); p.inked(Polygon([e+d*4*k,e+n*5*k-d*4*k,e+n*5*k-d*17*k,e-d*12*k,e-n*5*k-d*17*k,e-n*5*k-d*4*k]),'#d23a30',1.6)
def herlight(h,sun,**kw):
    g=lightup(h,sun,keep=.80,tone=[(0,'#0a0913'),(.2,'#1b1f3a'),(.5,'#565a80'),(.85,'#e0d3c0'),(1,'#fff6e6')],planecol='#fff1cf',mul=(.93,.84,.88),hot='#fffbe8',plane=15)
    # her blade stays the whitest thing in the picture
    a,b=h.joint('hand'),h.joint('tip'); bl=h._m(LineString([a+(b-a)*.09,b+(b-a)*.03]).buffer(9))*step(lum(h.rgb),.55,.65); g[...,:3]=g[...,:3]*(1-bl[...,None])+hx('#fbfff8')*bl[...,None]
    n=np.array([-(b-a)[1],(b-a)[0]])/np.linalg.norm(b-a); sh=h._m(ribbon([a+(b-a)*t-n*(3.4-2.4*t**4) for t in np.linspace(.1,.98,12)],np.full(12,2.4)))*bl; g[...,:3]=g[...,:3]*(1-sh[...,None])+hx('#8fd8cf')*sh[...,None]
    return g
def tear(p,q,lip=3.,col='#ffe3a0'):
    """the floor broken open: a wedge, dark inside, its near edge catching the light"""
    g=Polygon(q).buffer(0); p.fill(affinity.translate(g,0,lip).buffer(.8,join_style=2),col); p.fill(g.buffer(1.1,join_style=2),INK); p.fill(g,'#140e20')
def main():
    p=Pic(1920,1080,K); wo=World(K,SUN,R); w=Whirl(SX,SY,R)
    m=back(p,wo,w); air=1-step(wo.fy,853,854)
    crescent(p,w,1.12,1.04,1.62,4.8,.46,GUST,clip=air,edge=(.035,.40),b=1.7,slit=.11); crescent(p,w,.02,1.04,.86,4.0,.17,GUST,clip=air); crescent(p,w,-2.0,1.04,.86,4.2,.20,GUST,clip=air,edge=(.03,.40),b=1.6)
    corona2(p,w); disc(p,w)
    h=Fig('hero',None,None,862,925,C*1.15,0,False,p.k,src=raise_.raised()); W=Fig('press','stagger',0,1592,937,C*1.10,0,True,p.k)
    floor(p,wo,m)
    # their own shadows, laid down by the sun
    tl=step(m['l'],.35,.45); deck=np.maximum(p.mask(P((-20,861),(1122,861),(1172,972),(-20,972))),p.mask(P((1326,858),(1940,858),(1940,972),(1362,972)))); lip=((wo.fy>972)&(wo.fy<990)).astype(np.float32)
    for f,y in ((h,921),(W,930)):
        s=cast(p,f,SUN,y,top=728 if f is h else None); p.put(s*deck,'#33233f'); p.put(s*lip*step(m['l'],.6,.7),'#5d4150')
    hole=P((997,862),(1120,862),(1166,964),(1017,964)); p.fill(hole,'#0a0c1a'); p.fill(P((997,862),(1120,862),(1131,888),(1002,888)),'#7d4640'); p.fill(P((997,862),(1002,888),(1014,948),(1017,964),(1010,940)),'#c9702a'); p.fill(LineString(list(hole.exterior.coords)).buffer(1.05),INK)
    # who is on the way in: one near, two in the middle, two small, one going under
    swallowed(p,w,'tech','sweep',1,1238,186,.65,58,True)
    # the hook has gone ahead of him: his own wire pulls him in
    f=Fig('wire',None,None,1590,236,C*1.0,-34,True,p.k,at='hips',src=dolls.wire()); a=f.joint('tip'); q=spline([a+(4,-3),a+(-60,34),(1336,344),(1268,400),(1226,452)],20); p.fill(ribbon(q,np.linspace(5.2,2.4,len(q))),INK); p.fill(ribbon(q,np.linspace(2.8,.6,len(q))),'#fff0c4')
    people(p,w,[('drone','stagger',0,792,70,.50,20,False),('archer','death',1,540,160,.82,-24,False),('wire',None,None,1590,236,1.0,-34,True),('tech',None,None,452,716,1.0,-10,False)])
    people(p,w,[('riot',None,None,232,412,1.55,0,False)])
    crescent(p,w,3.27,1.05,.72,5.6,.42,GUST,clip=air,at=-.10,edge=(.035,.40),b=1.7,slit=.11)
    tiles(p,[(1118,756,80,'A',.24,(-.95,.42,-.28)),(1222,812,38,'B',.32,(.85,.5,.4)),(1700,470,44,'A',.3,(.85,-.5,1.05)),(1472,592,30,'F',.35,(.8,.5,-.6)),
      (1360,650,16,'D',.5,(.6,.7,.6)),(1296,676,11,'C',.5,(.9,-.5,.2)),(1244,690,8,'D',.5,(.5,.3,1.1))])
    # the heavy one is dragged along the floor and ploughs it up
    for x,y,sc in ((1516,922,1.),(1664,946,1.08)):
        for x0,L,d,oy in ((0,150,19,0),(128,120,14,-3),(232,96,9,-5)):
            a=x+x0*sc; b=y+oy; L=L*sc; tear(p,[(a-8,b-d*.45),(a+L*.22,b-d*.60),(a+L*.27,b-d*.34),(a+L*.60,b-d*.42),(a+L,b-d*.05),(a+L*.62,b+d*.10),(a+L*.36,b+d*.50),(a+L*.30,b+d*.34),(a-8,b+d*.55)],2.6,'#e8973a')
    tiles(p,[(1470,906,20,'B',.6,(.6,.5,.4)),(1438,890,11,'C',.6,(.8,.3,1)),(1604,948,17,'D',.7,(.5,.6,.2))])
    W.al=W.al*(1-W._m(P((1440,846),(1476,846),(1492,874),(1484,884),(1462,880))))
    p.over(lightup(W,SUN,rim=6.4,plane=24),*W.tlu())
    # the floor gives way under her feet
    tear(p,[(792,914),(758,901),(722,901),(652,888),(700,909),(728,917),(744,928),(780,928)]); tear(p,[(958,924),(946,938),(960,946),(944,966),(976,950),(970,938),(988,928)])
    wear(h,0.)
    sash(p,h,[([(-46,30),(-116,34),(-196,-14),(-226,-104),(-172,-186),(-80,-216),(10,-262),(70,-352)],.36,'long',[(.30,.14,1),(.56,.15,1)],-1),([(-40,4),(-88,-30),(-104,-92),(-74,-150)],.17,'short',0,-1)],C)
    p.over(inlight(h,SUN),*h.tlu())
    return p
if __name__=='__main__':
    p=main(); p.out(sys.argv[2] if len(sys.argv)>2 else 'w/key_1.png')
