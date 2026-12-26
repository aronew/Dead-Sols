import numpy as np, cv2, json, os
from PIL import Image
S='/tmp/claude-0/s/214224207069/scratchpad/'
ART='/home/user/Dead-Sols/art/'
cv2.setNumThreads(2)
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def load(path):
    a=np.asarray(Image.open(path).convert('RGBA')).astype(np.float32); return a
_c={}
def fig(char,pose):
    k=(char,pose)
    if k not in _c: _c[k]=load(f'{ART}paintover/{char}/{pose}.png')
    return _c[k]
def mat(at,scale,src_anchor,flip=1,rot=0.0):
    """source px -> canvas px. at: canvas point of the anchor. rot in degrees, clockwise on screen"""
    r=np.deg2rad(rot); c,s=np.cos(r),np.sin(r)
    A=np.array([[c,-s],[s,c]])@np.array([[flip*scale,0],[0,scale]])
    t=np.array(at,float)-A@np.array(src_anchor,float)
    return np.hstack([A,t[:,None]])
def warp(im,M,size):
    """premultiplied warp of an RGBA float picture"""
    p=im.copy(); p[...,:3]*=p[...,3:]/255
    f=cv2.INTER_CUBIC if abs(np.linalg.det(M[:,:2]))>0.45 else cv2.INTER_AREA
    if abs(np.linalg.det(M[:,:2]))<0.45:
        s=np.sqrt(abs(np.linalg.det(M[:,:2]))); k=cv2.GaussianBlur(p,(0,0),0.45/s); p=k
    o=cv2.warpAffine(p,M,size,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    return np.clip(o,0,255)
def over(dst,src,a=None):
    """src premultiplied RGBA 0..255 over an RGB float canvas, in place"""
    k=1-src[...,3:]/255; dst*=k; dst+=src[...,:3]; return dst
def paint(dst,mask,col):
    m=np.clip(mask,0,1)[...,None]; dst*=1-m; dst+=m*(rgb(col) if isinstance(col,str) else col); return dst
def poly(size,pts_list,sh=4):
    """hard edged antialiased polygon mask 0..1"""
    m=np.zeros((size[1],size[0]),np.uint8)
    for p in pts_list:
        cv2.fillPoly(m,[np.round(np.asarray(p,float)*16).astype(np.int32)],255,cv2.LINE_AA,sh)
    return m.astype(np.float32)/255
def smooth(p,n=8):
    p=np.asarray(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for k in range(n):
            t=k/n; a,b,c,d=q[i-1],q[i],q[i+1],q[i+2]
            o.append(0.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[-1]); return np.array(o)
def band(p,w):
    """closed outline of a band along p with half width w (array)"""
    d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; n=np.stack([d[:,1],-d[:,0]],1); w=np.asarray(w)[:,None]
    return np.vstack([p+n*w,(p-n*w)[::-1]])
# --- classes of a figure: 0 ink, 1 dark cloth lit, 2 dark in shade, 3 pale lit, 4 pale shade, 5 red, 6 red shade, 7 mid lit, 8 mid shade
def classes(im):
    r,g,b,a=[im[...,i] for i in range(4)]
    l=0.3*r+0.59*g+0.11*b
    red=(r>95)&(r>1.7*g)
    o=np.full(l.shape,1,np.int32)
    o[l<34]=0
    o[(l>=34)]=1
    o[(l>=88)]=7
    o[(l>=165)]=4
    o[(l>=205)]=3
    o[red]=5
    o[red&(r<150)]=6
    return o
def save(c,f,size=None):
    i=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); 
    if size: i=i.resize(size,Image.LANCZOS)
    i.save(f)
