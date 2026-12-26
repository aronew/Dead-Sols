"""The finished drawings made larger without going soft: every enlarged pixel takes one of the drawing's own flat colours."""
from lib import *
from scipy.cluster.vq import kmeans2
def crisp(im,o,S=4,n=22,tol=16.):
    """im RGBA float at 144 px per cell, o its offset -> the same at S times that"""
    im=np.pad(im,((6,6),(6,6),(0,0))); o=np.array(o,float)-6
    a=im[...,3]/255; rgb=im[...,:3]; h,w=a.shape
    # pinholes in a drawing are closed
    nl,lb,st,_=cv2.connectedComponentsWithStats((a<.6).astype(np.uint8),connectivity=4)
    for i in range(1,nl):
        if st[i,4]<90 and st[i,0]>0 and st[i,1]>0 and st[i,0]+st[i,2]<w and st[i,1]+st[i,3]<h:
            q=lb==i; e=cv2.dilate(q.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&(a>.95); a=np.where(q,1,a); rgb=np.where(q[...,None],np.median(rgb[e],0) if e.any() else rgb,rgb)
    pm=np.dstack([rgb*a[...,None],a]).astype(np.float32)
    # pure pixels: like their neighbours, and solid
    d=np.zeros((h,w),np.float32)
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)): d=np.maximum(d,np.abs(np.roll(rgb,(dy,dx),(0,1))-rgb).sum(-1))
    pure=(d<14)&(a>.98)
    px=rgb[pure]; rs=np.random.default_rng(3); q=px[rs.choice(len(px),min(len(px),9000),False)]
    c,_=kmeans2(q,n,seed=4,minit='++'); c=c[np.isfinite(c).all(1)]
    # colours that are nearly one
    keep=[]
    for v in c[np.argsort(-np.bincount(kmeans2(q,c,minit='matrix')[1],minlength=len(c)))]:
        if all(np.abs(v-k).max()>9 for k in keep): keep.append(v)
    c=np.array(keep+[np.array([12,13,18.])],np.float32)
    big=cv2.resize(pm,(w*S,h*S),interpolation=cv2.INTER_CUBIC); al=np.clip(big[...,3],0,1); col=big[...,:3]/np.maximum(al,.05)[...,None]
    best=np.full(al.shape,1e9,np.float32); out=np.zeros((h*S,w*S,3),np.float32)
    ke=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))
    for i,v in enumerate(c):
        dd=((col-v)**2).sum(-1)
        if i<len(c)-1:
            pu=(pure&(np.abs(rgb-v).max(-1)<tol)).astype(np.uint8); pu=cv2.dilate(pu,ke); pu=cv2.resize(pu,(w*S,h*S),interpolation=cv2.INTER_NEAREST); dd=dd+(1-pu)*9000.
        m=dd<best; best[m]=dd[m]; out[m]=v
    hard=(al>.5).astype(np.float32)
    # one step of smoothing at the large size, so that the edge is a clean line and not a stair
    f=np.dstack([out*hard[...,None],hard]); f=cv2.GaussianBlur(f,(0,0),S*.22); A=step(f[...,3],.30,.70); r=np.where(f[...,3:]>.02,f[...,:3]/np.maximum(f[...,3:],.02),0)
    return np.dstack([r.clip(0,255),A*255]).astype(np.float32),o*S
if __name__=='__main__':
    ims=[]
    for n,c,i in (('hero','atk2',4),('riot','bash',2)):
        im,o,f=frame(n,c,i); a,oo=crisp(im,o)
        b=cv2.resize(np.pad(im,((6,6),(6,6),(0,0))),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).clip(0,255)
        for q in (b,a):
            t=Image.new('RGB',(900,1000),'#7c8a86'); s=Image.fromarray(q.astype(np.uint8),'RGBA'); s=s.crop((max(0,s.width//2-450),0,s.width//2+450,1000)); t.paste(s,(0,0),s); ims.append(t)
    o=Image.new('RGB',(1800,2000)); [o.paste(t,((i%2)*900,(i//2)*1000)) for i,t in enumerate(ims)]; o.save('w/z.png')
