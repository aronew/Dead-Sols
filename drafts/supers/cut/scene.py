"""What the key picture and the beats share: the harbour in ink, the bodies, the lines, bodies in pieces with true cut faces.
Everything in pictures of 1920 x 1080 with a margin MG; SS is how much larger it is worked on (DRAFT=1 python3 key.py for a quick one)."""
from heroine import *
from stark import *
import os
SS=1 if os.environ.get('DRAFT') else 2
MG=80; W,H=(1920+2*MG)*SS,(1080+2*MG)*SS
class Cam: Z=1.55; feet=880; x0=640; K=0; FEET=0
def camera(z,x0,feet):
    Cam.Z=z; Cam.x0=x0; Cam.feet=feet; Cam.K=83*z*SS/144; Cam.FEET=int((feet+MG)*SS)
def px(p): return (np.asarray(p,float)+MG)*SS
def plate(which='harbour/00',calm=False,far=0):
    """the painted place: colours, and where every pixel lies on the plate"""
    k=1.5/Cam.Z; cw,ch=int((1920+2*MG)*k),int((1080+2*MG)*k); X0=int(Cam.x0-MG*k); Y0=int(1231-(Cam.feet+MG)*k)
    im=load(S+f'super/plates/{which}.png')[...,:3]
    if calm:                                                                                          # rain of the photograph away, but not the sign
        raw=im.copy(); im=np.minimum(im,cv2.morphologyEx(im,cv2.MORPH_OPEN,np.ones((1,9),np.uint8))+5); im[60:640,1100:1262]=raw[60:640,1100:1262]
    pad=[max(0,-Y0),max(0,Y0+ch-1620),max(0,-X0),max(0,X0+cw-2880)]; im=cv2.copyMakeBorder(im,*pad,cv2.BORDER_REPLICATE); Y0+=pad[0]; X0+=pad[2]
    c=np.clip(cv2.resize(im[Y0:Y0+ch,X0:X0+cw],(W,H),interpolation=cv2.INTER_CUBIC),0,255)
    yy,xx=np.mgrid[0:ch,0:cw].astype(np.float32); return c,cv2.resize(xx+X0-pad[2],(W,H)),cv2.resize(yy+Y0-pad[0],(W,H))
def shapes(mask,eps,least):
    cs,h=cv2.findContours(mask.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[]
    for q in cs:
        if cv2.contourArea(q)<least: continue
        q=cv2.approxPolyDP(q,eps,True)[:,0]
        if len(q)>2: o.append(q)
    return o
def fill(qs):
    m=np.zeros((H,W),np.uint8)
    if qs: cv2.fillPoly(m,[q.astype(np.int32)*16 for q in qs],255,cv2.LINE_AA,4)
    return m.astype(np.float32)/255
def terminal(X,Y):
    """the two rows of windows of the terminal, set pane by pane: palms and rain in them only make crumbs"""
    m=np.zeros(X.shape,bool)
    for tx,ty,bx,by,x0,x1,bars,tr in (
        ([485,600,700,800,900,1000,1025],[515,517,526,540,566,602,617],[485,598,599,626,627,641,642,700,800,900,1000,1025],[562,562,585,585,608,608,630,634,646,667,702,712],485,1022,
         [(535,6),(598,4),(659,8),(708,4),(753,8),(795,4),(832,8),(862,4),(892,7),(925,5),(966,6),(996,4)],.24),
        ([448,600,700,800,900,1000,1093],[763,766,772,781,794,814,844],[448,600,700,800,900,1000,1093],[786,790,797,806,820,840,865],448,1091,
         [(478,3),(532,3),(582,3),(628,6),(664,3),(704,8),(765,3),(808,7),(862,3),(900,7),(930,3),(962,5),(990,3),(1016,5),(1044,3),(1068,4)],0),
        ([888,1015],[496,549],[888,1015],[508,562],888,1015,[(917,5),(946,5),(975,5),(998,4)],0)):
        t=np.interp(X,tx,ty); q=np.interp(X,bx,by); k=(X>x0)&(X<x1)&(Y>t)&(Y<q)
        for x,w in bars: k&=np.abs(X-x)>w*.5+.6
        if tr: k&=np.abs(Y-(t+(np.interp(X,[485,1025],[635,712])-t)*tr))>1.7
        m|=k
    return m
def tones(big,X,Y,col,lines=True):
    s=cv2.GaussianBlur(big,(0,0),.75*SS); l=s@np.array([.3,.59,.11],np.float32); r,g,b=s[...,0],s[...,1],s[...,2]
    slab=(X>1622)&(X<2436)&(Y<985); roof=(X>2030)&(Y>815-(X-2030)*0.155); holo=slab&~roof                # the tower behind the light picture
    holo|=(r>1.05*b)&(r>60)&(X>1540)&(X<1640)&(Y<985); holo|=(X>2430)&(X<2525)&(Y<700)&(r>1.0*b)&(r>60); holo|=(X<935)&(Y<470)
    l2=l.copy(); l2[holo]=50; n=6*SS+1; kk=np.ones((n,n),np.uint8); l3=cv2.morphologyEx(cv2.morphologyEx(l2,cv2.MORPH_OPEN,kk),cv2.MORPH_CLOSE,kk); l2=np.where(Y<1200,l3,l2)
    o=np.zeros((H,W,3),np.float32); o[:]=rgb(col[0]); ln=np.zeros((H,W),np.uint8)
    for i,t in enumerate((36,58,84,112)):
        qs=shapes(l2>t,3.0*SS,750*SS*SS); paint(o,fill(qs),col[i+1]); cv2.polylines(ln,[q.astype(np.int32) for q in qs],True,255,SS,cv2.LINE_AA)
    if lines: paint(o,ln/255.*.85,col[7])
    inside=(Y>500)&(Y<1170)&~((X>2500)&(Y<865)); warm=(((l>165)&(r>b*1.04))|(inside&(r>b*1.0)&(l>104)))&~holo&(Y<1180)&~((X>2480)&(Y<865)&(X<3000)&(Y>760))&~((X>2020)&(X<2335)&(Y>760)&(Y<1000))
    band_=(X<1110)&(Y>480)&(Y<840); warm=np.where(band_,terminal(X,Y),warm); cold=(l>172)&(r<=b*1.04)&~holo&(Y<1180)
    paint(o,fill(shapes(warm,.8*SS,12*SS*SS)),col[5]); paint(o,fill(shapes(cold,.8*SS,12*SS*SS)),col[6])
    return o
NEGB=['#06080a','#080b0e','#0b1014','#0f161a','#131b20','#7e8883','#3a474d','#1a2429']
POSB=['#e3decf','#ece6d8','#efe9dc','#f3ede0','#f6f1e6','#2c3336','#9d9e95','#b9b6a9']
POS={0:INK,1:'#262d32',3:'#fdfaf2',4:'#bdbbae',5:RED,6:REDD,7:'#636e6e'}
NEG={0:INK,1:'#1b2327',3:PAPER,4:'#a3aba4',5:RED,6:REDD,7:'#536163'}
HEX=lambda a:'#%02x%02x%02x'%tuple(int(v) for v in np.clip(a,0,255))
# ---------------------------------------------------------------- lines
class Line:
    """a cut: E where it ends (at her), ang how steep it comes down to her, L how far it reaches back, w widest, pk where (0 far end, 1 her)"""
    def __init__(s,E,ang,L,w,pk,far=.6,near=.6,p=1.2):
        s.E=np.array(E,float); s.D=np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))]); s.N=np.array([s.D[1],-s.D[0]]); s.L=L; s.w=w; s.pk=pk; s.far,s.near,s.p=far,near,p
    def half(s,u):
        """half width at u px back from the end"""
        t=1-np.asarray(u,float)/s.L; a=np.clip(np.where(t<s.pk,t/s.pk,(1-t)/(1-s.pk)),0,1); e=np.where(t<s.pk,s.far,s.near)
        return np.where((t<0)|(t>1),0,s.w*.5*(e/s.w+(1-e/s.w)*np.sin(a*np.pi/2)**s.p))
    def at(s,u): return s.E-s.D*np.asarray(u,float)[...,None]
    def dist(s):
        """above the line: more than 0. In pixels of the big sheet"""
        y,x=np.mgrid[0:H,0:W].astype(np.float32); e=px(s.E); return ((x-e[0])*s.N[0]+(y-e[1])*s.N[1]).astype(np.float32)
    def along(s):
        y,x=np.mgrid[0:H,0:W].astype(np.float32); e=px(s.E); return (-((x-e[0])*s.D[0]+(y-e[1])*s.D[1])/SS).astype(np.float32)
    def band(s,extra=0,u0=None,u1=None,off=0):
        u=np.linspace(s.L if u1 is None else u1,0 if u0 is None else u0,200); h=s.half(u); q=s.at(u)+s.N*off
        return poly((W,H),[band(px(q),np.maximum(h+extra,0)*SS)])
def trans(m,v): return cv2.warpAffine(m,np.float32([[1,0,v[0]*SS],[0,1,v[1]*SS]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if m.ndim==3 and m.shape[2]==3 else cv2.BORDER_CONSTANT)
def stretches(mask,line,below=2.0,join=9,least=9):
    """where the line goes through a body: from u0 to u1, px back from her"""
    u=np.arange(0,line.L,1.0); q=px(line.at(u)-line.N*below); ix,iy=q[:,0].round().astype(int),q[:,1].round().astype(int); ok=(ix>=0)&(ix<W)&(iy>=0)&(iy<H)
    v=np.zeros(len(u),bool); v[ok]=mask[iy[ok],ix[ok]]>.5; e=np.diff(np.concatenate([[0],v.astype(int),[0]])); o=[]
    for a,b in zip(np.where(e==1)[0],np.where(e==-1)[0]):
        if o and a-o[-1][1]<join: o[-1][1]=b
        else: o.append([a,b])
    return [s for s in o if s[1]-s[0]>=least]
def rgba(rg,A): return np.dstack([rg*A[...,None],A*255]).astype(np.float32)
def turned(p,at,dx,dy,rot):
    r=np.deg2rad(rot); c,s=np.cos(r),np.sin(r); A=np.array([[c,-s],[s,c]]); at=np.array(at,float); t=at+np.array([dx,dy])*SS-A@at
    return np.clip(cv2.warpAffine(p,np.hstack([A,t[:,None]]),(W,H),flags=cv2.INTER_LINEAR),0,255)
def ground_shadow(c,x,y,w,h=6,a=1.,col=INK):
    m=np.zeros((H,W),np.uint8); q=px((x,y)); cv2.ellipse(m,(int(q[0]),int(q[1])),(int(w*SS),int(h*SS)),0,0,360,255,-1,cv2.LINE_AA); paint(c,m/255.*a,col)
def out(c,f,size):
    i=Image.fromarray(np.clip(c[MG*SS:-MG*SS,MG*SS:-MG*SS],0,255).astype(np.uint8)); i=i if i.size==size else i.resize(size,Image.BOX if i.size==(size[0]*2,size[1]*2) else Image.LANCZOS); i.save(f); i.resize((480,270),Image.LANCZOS).save(f.replace('.png','_s.png'))
camera(1.55,640,880)
