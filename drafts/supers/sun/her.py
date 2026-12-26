from figs import *
HAIR,HAIR2='#283250','#46598c'
def head_px(f,X,Y):
    """a spot on the 6x drawing w/head.png -> frame"""
    h=f.f['head']; return f.joint((h[0]+(X-900)/864,h[1]+(Y-600)/864))
def bez(a,c,b,n=14):
    a,b,c=[np.array(v,float) for v in (a,b,c)]; t=np.linspace(0,1,n)[:,None]; return (1-t)**2*a+2*t*(1-t)*c+t*t*b
# her short hair torn up towards the sun, one outline: valley, (control, tip), (control, next valley) ...
UP=[(655,700),((545,705),(425,650)),((540,630),(600,590)),((500,540),(470,440)),((560,490),(640,480)),((640,390),(715,285)),((720,360),(775,375)),((790,215),(985,120)),((905,230),(925,325)),((965,285),(1085,215)),((1010,300),(1020,385)),((1085,360),(1215,365)),((1100,400),(1070,480))]
CAP=[(1010,560),(860,610),(700,655)]
IN=[((720,520),(690,430),(740,330)),((835,470),(840,330),(950,185)),((950,470),(960,370),(1050,265)),((620,600),(560,530),(520,490))]
GL=[((745,470),(745,330),(880,215),.055),((890,430),(890,340),(1000,240),.034),((660,560),(610,500),(600,450),.03)]
FLY=[((800,330),(850,150),(985,20),.022),((960,320),(1040,200),(1150,120),.018),((610,500),(560,380),(610,270),.016),((1040,420),(1130,330),(1260,300),.014)]
def wear(f,swing=0.):
    """the red gun on her back, where the game hangs it (worn.gd)"""
    im=np.array(Image.open(GA+'arms/smg.png').convert('RGBA')).astype(np.float32); px=288.; g=np.array([89.4,64.75]); hi=np.array(f.f['hips']); b=np.array(f.f['neck'])-hi; up=b/np.linalg.norm(b)
    le=math.atan2(b[0],-b[1]); a=math.radians(95)+le+(.10 if le>0 else -.55)*math.sin(le)*max(math.cos(le),0)+swing; at=hi+b*.62+np.array([up[1],-up[0]])*.34
    x=np.array([math.cos(a),math.sin(a)])/px; y=np.array([-math.sin(a),math.cos(a)])/px; o=at-x*(g[0]+.05*px)-y*g[1]
    P_=lambda u,v:(f.joint(o+x*u+y*v)*f.k-f.tl); h,w=im.shape[:2]; M=cv2.getAffineTransform(np.float32([[0,0],[w,0],[0,h]]),np.float32([P_(0,0),P_(w,0),P_(0,h)]))
    im[...,:3]*=im[...,3:]/255; im=cv2.GaussianBlur(im,(0,0),max(.01,.30*px/ (np.linalg.norm(M[:,0])*px))) if np.linalg.norm(M[:,0])<.7 else im
    r=cv2.warpAffine(im,M,(f.al.shape[1],f.al.shape[0]),flags=cv2.INTER_LINEAR); al=np.clip(r[...,3]/255,0,1); rgb=np.where(al[...,None]>.004,r[...,:3]/np.maximum(al,.004)[...,None],0).clip(0,255)
    na=f.al+al*(1-f.al); f.rgb=(f.rgb*f.al[...,None]+rgb*(al*(1-f.al))[...,None])/np.maximum(na,1e-4)[...,None]; f.al=na
def her(x,y,cell,k,which=('rush',4),flip=False,ang=0,up=UP,cap=CAP,swing=0.):
    f=Fig('hero',*which,x,y,cell,ang,flip,k); wear(f,swing)
    if up:
        q=[np.array([up[0]],float)]; at=up[0]
        for c,b in up[1:]: q.append(bez(at,c,b)[1:]); at=b
        g=Polygon([head_px(f,*v) for v in np.vstack(q+[np.array(cap,float)])]).buffer(0)
        f.add(g,HAIR,lw=2.0)
        for a,c,b,w in FLY: f.line([head_px(f,*v) for v in bez(a,c,b,24)],cell*(w+.012)*taper(24,.2,.7),'#10142a')
        for a,c,b,w in GL:
            z=bez(a,c,b,24); m=f._m(ribbon([head_px(f,*v) for v in z],cell*w*taper(24,.35,.8))); f.rgb=f.rgb*(1-m[...,None])+hx(HAIR2)*m[...,None]
        for a,c,b in IN: f.line([head_px(f,*v) for v in bez(a,c,b,24)],cell*.016*taper(24,.35,.7,.15),'#0d1120')
    return f
def knot(f):
    h=np.array(f.f['hips']); n=np.array(f.f['neck']); s=n-h; b=np.array([s[1],-s[0]]); b/=np.linalg.norm(b); return f.joint(h+s*.34+b*.15)
def scarf(p,c,w,folds,light,dark,lw=2.1,shade=.30,side=1,notch=0.):
    """a long flat cloth that turns over: where it turns, its dark back comes in from one edge along a slanting fold. folds: (from, how long, on/off)"""
    c=np.array(c,float); n=len(c); u=np.linspace(0,1,n); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nn=np.stack([-t[:,1],t[:,0]],1)*side; w=np.array(w,float)
    nar=np.ones(n)
    for a,b,_ in folds: nar*=1-.34*np.exp(-((u-a-b*.5)/(b*.55))**2)
    w=w*nar; strip=lambda e0,e1: unary_union([(lambda q:q if q.is_valid else q.buffer(0))(Polygon([c[i]+nn[i]*w[i]*e0[i],c[i+1]+nn[i+1]*w[i+1]*e0[i+1],c[i+1]+nn[i+1]*w[i+1]*e1[i+1],c[i]+nn[i]*w[i]*e1[i]])) for i in range(n-1)]).buffer(.12)
    one=np.ones(n); al=strip(-.5*one,.5*one)
    if notch: 
        E=c[-1]; d=t[-1]; g=w[-1]; al=unary_union([al,Polygon([E+nn[-1]*g*.5,E+nn[-1]*g*.56+d*notch,E+d*notch*.25,E-nn[-1]*g*.44+d*notch*.62,E-nn[-1]*g*.5]).buffer(0)])
    p.fill(al.buffer(lw*.85,join_style=2,mitre_limit=2),INK); p.fill(al,light)
    p.fill(strip(.5*one-shade*(.75+.35*np.sin(u*7+.6)),.5*one).intersection(al),dark)
    # the back: from the outer edge to the inner one along the first fold, and back again along the second
    lo=np.full(n,.5); hi=np.full(n,.5)
    if folds:
        (a,b,_),(a2,b2,_)=folds[0],folds[1]; f=lambda v,x,y: (lambda z: z*z*(3-2*z))(step(v,x,x+y))
        lo=.5-f(u,a,b); hi=.5-f(u,a2,b2); m=(u>=a-.01)&(u<=a2+b2+.01); lo=np.where(m,lo,hi); g=strip(lo,hi).intersection(al.buffer(-.1)); p.fill(g.buffer(lw*.42).intersection(al),INK); p.fill(g.buffer(-lw*.25),dark)
        p.fill(strip(np.minimum(hi,np.maximum(lo,hi-.26)),hi).intersection(g.buffer(-lw*.25)),'#5c1720')
    return al
def sash(p,f,ways,cell,sun=None,rim=0,light='#d23a30',dark='#7c2225'):
    """ways: lists of points from the knot (frame units, relative), width, turns; or for the long one: points, width, 'long', folds"""
    o=knot(f)
    for pts,wd,tu,*more in ways:
        c=spline([o+np.array(q) for q in [(0,0)]+list(pts)],22); n=len(c); u=np.linspace(0,1,n)
        if tu=='long': scarf(p,c,cell*wd*np.minimum(1,.40+4*u)**.8*(1-u**1.6)**.95+.5,more[0],light,dark,side=more[1] if len(more)>1 else 1)
        elif tu=='short': scarf(p,c,cell*wd*(.42+.58*np.minimum(1,2.4*u)),[],light,dark,side=more[1] if len(more)>1 else 1,notch=cell*wd*.9)
        else: t0,t1,ph=tu; cloth(p,c,cell*wd*(.34+.66*u**.7),t0+(t1-t0)*u+.35*np.sin(u*6.3+ph),light,dark,sun=sun,rim=rim)
