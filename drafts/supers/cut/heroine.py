"""Her, ready to be placed: finished drawing at 4 times its size, with her own scabbard, the gun on her back and the sash's two tails."""
from lib import *
U=4
LINE_U=3.4*U*0.5            # half of the ink line at this size
def up(im,k=U):
    p=im.copy(); p[...,:3]*=p[...,3:]/255
    p=cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); p=np.clip(p,0,255)
    a=np.clip((p[...,3:]/255-0.5)*2.4+0.5,0,1); col=p[...,:3]/np.maximum(p[...,3:]/255,1e-3); col=np.clip(col,0,255)
    return np.dstack([col*a,a*255]).astype(np.float32)
def under(top,bot): return top+bot*(1-top[...,3:]/255)
def plate(name,at,ang,size,px=576,grip=(0,0),flip=1,x0=None,x1=None,ink=True):
    """a weapon's plate laid at a point (4x px). ang: where its tip points, degrees clockwise from right"""
    w=load(ART+f'weapons/{name}.png')
    if x0 is not None: w[:,:int(x0)]=0
    if x1 is not None: w[:,int(x1):]=0
    s=144*U/px; M=mat(at,s,grip,1,ang)
    if flip<0:
        r=np.deg2rad(ang); A=np.array([[np.cos(r),np.sin(r)],[np.sin(r),-np.cos(r)]])*s; t=np.array(at)-A@np.array(grip,float); M=np.hstack([A,t[:,None]])
    p=w.copy(); p[...,:3]*=p[...,3:]/255; o=np.clip(cv2.warpAffine(p,M,size,flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC),0,255)
    if ink:
        a=(o[...,3]>127).astype(np.uint8); r=int(3.4*U*0.75); d=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
        d=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.5); d=np.clip((d-.5)*3+.5,0,1)
        k=np.zeros_like(o); k[...,3]=d*255; k[...,:3]=rgb('#0c1016')*d[...,None]; o=under(o,k)
    return o
def ribbon(size,pts,w0,w1,light,dark,ink='#0c1016',phase=0.0,line=None,under_side=True):
    line=LINE_U if line is None else line
    p=smooth(pts,14); n=len(p); u=np.linspace(0,1,n); hw=(w0+(w1-w0)*u**0.75)*0.5
    d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nr=np.stack([d[:,1],-d[:,0]],1)
    # the side stays the same all along
    a=p+nr*hw[:,None]; b=p-nr*hw[:,None]; e=d[-1]*w1
    ta,tb,no=a[-1]+e*.95,b[-1]+e*.70,p[-1]-e*.30
    shape=np.vstack([a,ta,no,tb,b[::-1]])
    m=p-nr*(hw*(0.10+0.42*np.sin(u*5.2+phase)))[:,None]
    o=np.zeros((size[1],size[0],4),np.float32)
    def lay(mask,c): k=mask[...,None]; o[...,:3]=o[...,:3]*(1-k)+rgb(c)*k; o[...,3:]=o[...,3:]*(1-k)+255*k
    big=np.zeros((size[1],size[0]),np.uint8)
    cv2.polylines(big,[np.round(shape*16).astype(np.int32)],True,255,int(round(line*2)),cv2.LINE_AA,4); fill=poly(size,[shape])
    lay(np.maximum(big/255.,fill),ink); lay(fill,light)
    lay(poly(size,[np.vstack([m,m[-1]*.2+no*.8,tb,b[::-1]])])*fill,dark)
    return o

def scabbard(size,pts,w=13.2,ink='#0c1016'):
    """her own scabbard, with a true curve: lacquer in two tones, a brass end"""
    p=smooth(np.array(pts),14); n=len(p); hw=np.full(n,w*U*.5); hw[-9:]*=np.sqrt(np.clip(1-np.linspace(0,1,9)**2,.12,1)); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nr=np.stack([d[:,1],-d[:,0]],1)
    o=np.zeros((size[1],size[0],4),np.float32)
    def lay(m,c): k=m[...,None]; o[...,:3]=o[...,:3]*(1-k)+rgb(c)*k; o[...,3:]=o[...,3:]*(1-k)+255*k
    B=band(p,hw); big=np.zeros((size[1],size[0]),np.uint8); cv2.polylines(big,[np.round(B*16).astype(np.int32)],True,255,int(round(LINE_U*2)),cv2.LINE_AA,4); f=poly(size,[B]); lay(np.maximum(big/255.,f),ink); lay(f,'#23262f')
    s=1 if nr[0,1]<0 else -1; lay(poly(size,[band(p+nr*s*(hw*.52)[:,None],hw*.48)])*f,'#3d4152')
    c=poly(size,[band(p[-15:],hw[-15:]*1.02)]); lay(c,'#8a6a3a'); lay(poly(size,[band(p[-15:]+nr[-15:]*s*(hw[-15:]*.5)[:,None],hw[-15:]*.5)])*c,'#c39c58'); lay(poly(size,[band(p[-18:-14],hw[-18:-14])]),ink)
    return o

def curve(mouth,up,L=182,bend=17,n=7):
    """points of a scabbard that leaves the hip at an angle (degrees upwards, to the left) and curves up"""
    p=[np.array(mouth,float)]; 
    for i in range(n-1): a=np.radians(up+bend*(i+.5)/(n-1)); p.append(p[-1]+np.array([-np.cos(a),-np.sin(a)])*L/(n-1))
    return p
def lay_(o,m,c): z=m[...,None]; o[...,:3]=o[...,:3]*(1-z)+rgb(c)*z; o[...,3:]=o[...,3:]*(1-z)+255*z
def knot(like,at,X0,Y0,RED,RD):
    kn=np.zeros_like(like); size=(like.shape[1],like.shape[0]); k0=np.array(at,float)-[X0,Y0]; kq=smooth((np.array([[-8,-6],[-1,-6.5],[5.5,-3],[6.5,4],[2,8.5],[-6,8],[-10,2],[-8,-6]])+k0)*U,6)
    g=np.zeros(like.shape[:2],np.uint8); cv2.polylines(g,[np.round(kq*16).astype(np.int32)],True,255,int(LINE_U*2),cv2.LINE_AA,4); f=poly(size,[kq]); lay_(kn,np.maximum(g/255.,f),'#0c1016'); lay_(kn,f,RED); lay_(kn,poly(size,[(np.array([[-15,3],[-4,1.5],[9,-1],[11,16],[-19,16]])+k0)*U])*f,RD); return kn
def grey_gun(g):
    """her gun without its colours, for the frames in black, white and red"""
    gd=g.copy(); aa=gd[...,3:]/255; L=(gd[...,:3]@np.array([.3,.59,.11],np.float32))[...,None]; gd[...,:3]=np.where(L>185,rgb('#e8dcc4'),np.where(L>40,rgb('#3c3f48'),rgb('#0c1016')))*aa; return gd
