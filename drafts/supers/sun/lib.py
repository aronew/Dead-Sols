"""Small drawing kit: everything in frame units (1920 wide), painted at K times that, scaled down once."""
import json, math, functools
import numpy as np, cv2
from PIL import Image
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
GA='/home/user/Dead-Sols/game/art/'
def hx(s): s=s.lstrip('#'); return np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)
def rot(v,a): c,s=math.cos(a),math.sin(a); return np.array([v[0]*c-v[1]*s, v[0]*s+v[1]*c])

class Pic:
    def __init__(s,w=1920,h=1080,k=2,bg='#000000'):
        s.w,s.h,s.k=w,h,k; s.W,s.H=int(w*k),int(h*k)
        s.a=np.empty((s.H,s.W,3),np.float32); s.a[:]=hx(bg)
    # -- masks
    def mask(s,geom):
        """shapely geometry, or a list of point lists -> 0..1 mask"""
        m=np.zeros((s.H,s.W),np.uint8)
        for g in polys(geom):
            rings=[g.exterior]+list(g.interiors)
            pts=[np.round(np.array(r.coords)[:,:2]*s.k*64).astype(np.int32) for r in rings]
            t=np.zeros_like(m) if len(rings)>1 or m.any() else m
            cv2.fillPoly(t,pts,255,cv2.LINE_AA,6)
            if t is not m: m=np.maximum(m,t)
        return m.astype(np.float32)/255
    def put(s,m,col,a=1.0):
        c=hx(col) if isinstance(col,str) else col
        ys,xs=np.where(m>0)
        if len(ys)==0: return
        y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        mm=(m[y0:y1,x0:x1]*a)[...,None]
        cc=c if np.ndim(c)==1 else c[y0:y1,x0:x1]
        s.a[y0:y1,x0:x1]=s.a[y0:y1,x0:x1]*(1-mm)+cc*mm
    def fill(s,geom,col,a=1.0,clip=None,cut=None):
        m=s.mask(geom)
        if clip is not None: m=m*clip
        if cut is not None: m=m*(1-cut)
        s.put(m,col,a); return m
    def inked(s,geom,col,lw=2.1,ink='#0d0b14',clip=None,cut=None):
        g=geom if hasattr(geom,'geom_type') else Polygon(geom).buffer(0)
        s.fill(g.buffer(lw/2,join_style=2,mitre_limit=2.5),ink,clip=clip,cut=cut)
        return s.fill(g.buffer(-lw/2,join_style=2,mitre_limit=2.5),col,clip=clip,cut=cut)
    def over(s,rgba,x,y):
        """premade picture at K scale, its top left corner at frame units x, y"""
        X,Y=int(round(x*s.k)),int(round(y*s.k)); h,w=rgba.shape[:2]
        x0,y0,x1,y1=max(X,0),max(Y,0),min(X+w,s.W),min(Y+h,s.H)
        if x1<=x0 or y1<=y0: return
        r=rgba[y0-Y:y1-Y,x0-X:x1-X]; a=r[...,3:4]
        s.a[y0:y1,x0:x1]=s.a[y0:y1,x0:x1]*(1-a)+r[...,:3]*a
    def out(s,path,w=None):
        im=Image.fromarray(np.clip(s.a+.5,0,255).astype(np.uint8))
        w=w or s.w; im=im.resize((w,round(w*s.h/s.w)),Image.LANCZOS) if w!=s.W else im
        im.save(path); return im

def polys(g):
    if isinstance(g,(list,tuple)) and len(g) and hasattr(g[0],'geom_type'): return [q for x in g for q in polys(x)]
    if hasattr(g,'geom_type'):
        if g.is_empty: return []
        if g.geom_type=='Polygon': return [g]
        return [q for x in getattr(g,'geoms',[]) for q in polys(x) ]
    if isinstance(g,np.ndarray) and g.ndim==2 or np.ndim(g[0])==1: return [Polygon(g)]
    return [q for x in g for q in polys(x)]

def spline(p,n=14,closed=False):
    """Catmull-Rom (centripetal enough) through the points"""
    p=np.array(p,float); N=len(p); o=[]
    rng=range(N) if closed else range(N-1)
    for i in rng:
        if closed: a,b,c,d=p[(i-1)%N],p[i],p[(i+1)%N],p[(i+2)%N]
        else: a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,N-1)]
        for t in np.linspace(0,1,n,endpoint=False):
            o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: o.append(p[-1])
    return np.array(o)
def ribbon(c,w,close=True):
    """a stroke with a width of its own at each point -> polygon"""
    c=np.array(c,float); w=np.array(w,float); t=np.gradient(c,axis=0); n=np.stack([-t[:,1],t[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    a,b=c+n*w[:,None]/2,c-n*w[:,None]/2
    qs=[]
    for i in range(len(c)-1):
        q=Polygon([a[i],a[i+1],b[i+1],b[i]])
        qs.append(q if q.is_valid else q.convex_hull)
    return unary_union([q for q in qs if q.area>1e-6]).buffer(.05)
def taper(n,a=.5,p=1.0,tail=0.0):
    """0 at both ends, 1 at a"""
    t=np.linspace(0,1,n); return np.where(t<a,(np.clip(t/a,0,1))**p,(np.clip((1-t)/(1-a),0,1))**p)*(1-tail)+tail

# -- figures
@functools.lru_cache(None)
def sheet(n): 
    d=json.load(open(GA+f'{n}/{n}.json')); return d,[np.array(Image.open(GA+f'{n}/{p}').convert('RGBA')).astype(np.float32) for p in d['pages']]
def frame(n,clip,i):
    d,pg=sheet(n); f=d['clips'][clip]['frames'][i]; x,y,w,h=f['r']; return pg[f['p']][y:y+h,x:x+w].copy(),np.array(f['o'],float),f
class Fig:
    """a finished drawing, turned, mirrored and scaled as a whole; keeps track of where its joints end up"""
    def __init__(s,n,clip,i,x,y,cell,ang=0,flip=False,k=2,at='feet',edit=None,src=None,fine=None):
        res=1.
        if src is not None: im,o,f=src; res=4.
        elif fine or (fine is None and cell*k/144.>.95):
            from raise_ import big
            im,o,f=big(n,clip,i); res=4.
        else: im,o,f=frame(n,clip,i)
        if edit: im,o=edit(im,o,f)
        sc=cell*k/144./res; h,w=im.shape[:2]
        piv={'feet':np.zeros(2),'hips':np.array(f['hips'])*144*res if 'hips' in f else np.array([0.,0.])}.get(at)
        if piv is None: piv=np.array(at)*144*res
        a=math.radians(ang); m=np.array([[-1 if flip else 1,0],[0,1.]])
        R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])@m*sc
        s.R,s.piv,s.pos,s.k,s.f,s.flip,s.res=R,piv,np.array([x,y],float),k,f,flip,res
        cs=np.array([[0,0],[w,0],[w,h],[0,h]],float)+o-piv; q=(R@cs.T).T
        lo=np.floor(q.min(0))-int(90*k); hi=np.ceil(q.max(0))+int(90*k); s.size=(hi-lo).astype(int)
        sub=(np.array([x,y])*k+lo); s.tl=np.floor(sub); fr=sub-s.tl
        M=np.hstack([R,(R@(o-piv)-lo+fr)[:,None]])
        pm=im.astype(np.float32).copy(); pm[...,:3]*=pm[...,3:]/255
        fl=cv2.INTER_CUBIC if sc>.8 else cv2.INTER_AREA
        if sc<.7:
            q=cv2.GaussianBlur(pm,(0,0),.36/sc) ; pm=q
        r=cv2.warpAffine(pm,M,tuple(int(v) for v in s.size),flags=cv2.INTER_CUBIC)
        al=np.clip(r[...,3:]/255,0,1); s.rgb=np.where(al>.004,r[...,:3]/np.maximum(al,.004),0).clip(0,255); s.al=al[...,0]
    def joint(s,name):
        """where a joint is, in frame units"""
        p=np.array(s.f[name] if isinstance(name,str) else name,float)*144*s.res
        return s.pos+(s.R@(p-s.piv))/s.k
    def _m(s,geom):
        q=Pic(s.al.shape[1]/s.k,s.al.shape[0]/s.k,s.k); t=s.tl/s.k
        q.W,q.H=s.al.shape[1],s.al.shape[0]; return q.mask([affinity.translate(g,-t[0],-t[1]) for g in polys(geom)])
    def add(s,geom,col,lw=2.1,ink='#0b0a14',clip=None):
        """more drawing on the figure: its ink goes behind the figure, its colour on top, so it grows out of it"""
        i=s._m(geom.buffer(lw/2)); m=s._m(geom.buffer(-lw/2))
        if clip is not None: i,m=i*clip,m*clip
        a=s.al+i*(1-s.al); aa=np.maximum(a,1e-4)[...,None]
        s.rgb=(s.rgb*s.al[...,None]+hx(ink)*(i*(1-s.al))[...,None])/aa; s.al=a
        s.rgb=s.rgb*(1-m[...,None])+hx(col)*m[...,None]; s.al=np.maximum(s.al,m)
    def line(s,pts,w,col='#0b0a14'):
        m=s._m(LineString(pts).buffer(w/2) if np.ndim(w)==0 else ribbon(pts,w)); s.rgb=s.rgb*(1-m[...,None])+hx(col)*m[...,None]; s.al=np.maximum(s.al,m)
    def tlu(s): return s.tl/s.k
    def rgba(s,rgb=None): return np.dstack([s.rgb if rgb is None else rgb,s.al])
    def full(s,pic,m=None):
        """its mask on the whole picture"""
        o=np.zeros((pic.H,pic.W),np.float32); X,Y=s.tl.astype(int); h,w=s.al.shape
        x0,y0,x1,y1=max(X,0),max(Y,0),min(X+w,pic.W),min(Y+h,pic.H)
        if x1>x0 and y1>y0: o[y0:y1,x0:x1]=(s.al if m is None else m)[y0-Y:y1-Y,x0-X:x1-X]
        return o
def lum(a): return (a[...,0]*.3+a[...,1]*.59+a[...,2]*.11)/255
def shift(a,dx,dy): return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1],a.shape[0]),flags=cv2.INTER_LINEAR)
def step(x,a,b): return np.clip((x-a)/(b-a),0,1)
def gmap(l,stops):
    """tone 0..1 to colours, straight between the stops"""
    xs=[s[0] for s in stops]; cs=np.array([hx(s[1]) for s in stops]); return np.dstack([np.interp(l,xs,cs[:,i]) for i in range(3)]).astype(np.float32)
