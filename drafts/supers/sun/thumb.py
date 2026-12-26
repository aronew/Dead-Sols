import sys; sys.path.insert(0,'.')
from lib import *
plate=np.array(Image.open('../plates/towers/01.png').convert('RGB')).astype(np.float32)
def crop(x0,y0,w,W,H):
    h=w*9/16; return cv2.resize(plate[int(y0):int(y0+h),int(x0):int(x0+w)],(W,H),interpolation=cv2.INTER_AREA)
def make(name,x0,y0,w,sun,R,tau,roll,hero,herocell,Z,dark=True,hflip=False,mode=0):
    p=Pic(960,540,1); s=960/w; T=lambda x,y:((x-x0)*s,(y-y0)*s)
    a=crop(x0,y0,w,960,540); l=lum(a)
    if mode==0: p.a=gmap(l,[(0,'#0b0914'),(.3,'#1b1732'),(.6,'#332a55'),(.85,'#4a3d6e'),(1,'#5a4a7c')])
    else: p.a=gmap(l,[(0,'#120d18'),(.3,'#4b3440'),(.6,'#a5715a'),(.85,'#dca36f'),(1,'#f6d79a')])
    sky=Polygon([T(1260,-5),T(1452,585),T(1566,1050),T(1720,1160),T(1950,1160),T(2076,760),T(2283,120),T(2335,-5)])
    X,Y=sun
    if mode==0:
        p.fill(sky,'#2a2147')
        # glow at the horizon as in a real eclipse
        hz=T(0,1060)[1]
        p.fill(sky.intersection(box(0,hz-150*s*1.2,960,540)),'#6b3b56'); p.fill(sky.intersection(box(0,hz-80*s*1.2,960,540)),'#d07a45')
    else: p.fill(sky,'#f2c77c')
    f=108*0.5
    e1=np.array([math.cos(roll),math.sin(roll),0]); e2=np.array([-math.sin(roll)*math.sin(tau),math.cos(roll)*math.sin(tau),-math.cos(tau)])
    F=herocell*16
    C=np.array([(X-480)*Z/F,(Y-200)*Z/F,Z]); Rc=R*Z/F
    def pr(r,th):
        q=C+Rc*r*(math.cos(th)*e1+math.sin(th)*e2); z=max(q[2],2); return np.array([480+F*q[0]/z,200+F*q[1]/z]),16/z
    def arm(t0,t1,r0,r1,wid,col,al=1,front=None):
        pts=[];ws=[]
        for u in np.linspace(0,1,90):
            th=t0+(t1-t0)*u; r=r0*(r1/r0)**u; c,k=pr(r,th); d,_=pr(r*(1+wid),th); pts.append(c); ws.append(np.linalg.norm(d-c)*min(1,u*3)*min(1,(1-u)*4))
        return ribbon(pts,ws)
    cols=['#3a2f63','#4b3a78'] if mode==0 else ['#e9a95a','#fbe3b0']
    for t,c in ((0.2,cols[0]),(2.2,cols[1]),(4.3,cols[0])): p.fill(arm(t,t+4.6,4.2,1.05,.42,c),c)
    rng=np.random.default_rng(3)
    for g0,h,b,c in ((.0,.55,.9,'#b5542a'),(1.3,.35,.7,'#b5542a'),(2.3,.7,1.1,'#b5542a'),(3.7,.4,.8,'#b5542a'),(4.8,.6,1.0,'#b5542a')):
        for q,cc in ((1,'#c8642c'),(.62,'#f6b436'),(.3,'#fff0c0')):
            P=[(g0,.97),(g0+.3*b,1+.35*h*q),(g0+.8*b,1+.8*h*q),(g0+1.45*b,1+h*q),(g0+1.05*b,1+.5*h*q),(g0+1.0*b,1+.2*h*q),(g0+1.3*b,.97)]
            pts=spline([(X+R*r*math.cos(t),Y+R*r*math.sin(t)) for t,r in P],10); p.fill(Polygon(pts).buffer(0),cc)
    p.fill(Point(X,Y).buffer(R*1.05,64),'#f6b436'); p.fill(Point(X,Y).buffer(R*1.025,64),'#fff3cf'); p.fill(Point(X,Y).buffer(R,64),'#050409')
    # people and slabs along the arms
    E=[('riot','stagger',0,.9,3.1),('tech','stagger',0,2.35,3.0),('press','stagger',0,.15,2.5),('archer','death',1,3.2,2.2),('wire','death',1,-1.2,1.9),('tech','hurt',0,3.9,1.6),('drone','stagger',0,1.6,1.55),('wire','death',0,5.4,1.5),('riot','death',0,4.5,1.35)]
    for n,c,i,t,r in E:
        q,k=pr(r,t); g=Fig(n,c,i,q[0],q[1],herocell*k,ang=float(rng.uniform(-70,70)),flip=q[0]>480,k=1,at='hips' if n!='drone' else 'feet'); 
        rgb=g.rgb*.35+hx('#1a1530')*.3; e=g.al*(1-shift(g.al,-(X-q[0])*.0+0,3.0*k+1)); 
        p.over(np.dstack([rgb,g.al]),*g.tlu())
        d=np.array([X,Y])-q; d/=np.linalg.norm(d)+1e-6; w=2+2*k; rm=np.clip(g.al-shift(g.al,-d[0]*w,-d[1]*w),0,1); p.over(np.dstack([np.broadcast_to(hx('#ffc85a'),rgb.shape),rm]),*g.tlu())
    for j in range(26):
        t=rng.uniform(0,6.28); r=rng.uniform(1.3,4); q,k=pr(r,t); z=rng.uniform(3,16)*k
        an=rng.uniform(0,3); P=[q+rot(v,an)*z for v in ((-1,-.35),(.9,-.5),(1.1,.3),(-.8,.5))]; p.inked(P,'#4a3d5c',1); p.fill(LineString([P[0],P[1]]).buffer(.8),'#ffc85a')
    hx_,hy=hero; g=Fig('hero','rush',4,hx_,hy,herocell,flip=hflip,k=1)
    p.over(g.rgba(),*g.tlu())
    p.out(f'w/t_{name}.png'); im=p.out(f'w/x.png',400); return im
ims=[]
# A in the middle, 1.3 closer.  B her large on the left, sun cut by the frame. C far back
def fl(x0,y0,w,x): s=960/w; return ((x-x0)*s,(1231-y0)*s)
for mode in (0,1):
    ims.append(make(f'A{mode}',615,165,2215,(480,170),160,.62,-.32,fl(615,165,2215,1690),124.6*960/2215,21,mode=mode))
    ims.append(make(f'B{mode}',700,420,1860,(600,120),215,.62,-.38,fl(700,420,1860,1350),124.6*960/1860,21,mode=mode))
    ims.append(make(f'C{mode}',200,0,2680,(545,185),205,.6,-.3,fl(200,0,2680,1640),124.6*960/2680,22,mode=mode))
o=Image.new('RGB',(1220,460)); 
for i,im in enumerate(ims): o.paste(im,((i%3)*405,(i//3)*230))
o.save('w/thumbs.png')
