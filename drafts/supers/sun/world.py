"""The place while the sun is open: its light swallowed, bent towards the sun, lit again by the rim."""
from lib import *
OX,OY=762,306                                   # the frame's corner on the plate, 1 plate pixel = 1 frame pixel
CELL=124.6
def P(*q): return Polygon(q)
def sky_mask(big):
    """by colour, from two seeds, in the V between the towers"""
    H,W=big.shape[:2]; im=big.astype(np.uint8); m=np.zeros((H+2,W+2),np.uint8)
    for sx,sy in ((1722,200),(1722,740),(1560,738),(1990,738),(1900,760)):
        cv2.floodFill(im.copy(),m,(sx,sy),0,(2,2,2),(2,2,2),4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
    m=m[1:-1,1:-1]; return m
class World:
    def __init__(s,k,sun,R,x0=OX,y0=OY,w=1920,swirl=.34,pull=.16):
        s.k,s.sun,s.R=k,np.array(sun,float),R; s.x0,s.y0,s.sc=x0,y0,1920/w
        src=np.load('w/clean.npy').astype(np.float32); src[1148:1190,2214:2252]=src[1148:1190,2256:2294]; s.src=src
        W,H=int(1920*k),int(1080*k); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); fx=(xx+.5)/k; fy=(yy+.5)/k
        dx,dy=fx-sun[0],fy-sun[1]; r=np.hypot(dx,dy)/R; s.rho=r; s.th=np.arctan2(dy,dx)
        hold=np.clip((862-fy)/420,0,1); hold=hold*hold*(3-2*hold)      # the walkway itself stays straight
        f=np.exp(-np.clip(r-1,0,9)*1.15)*hold
        an=-swirl*f; pl=1+pull*f*1.6
        c,sn=np.cos(an),np.sin(an); ux=(dx*c-dy*sn)*pl; uy=(dx*sn+dy*c)*pl
        s.mx=((ux+sun[0])/s.sc+x0-.5).astype(np.float32); s.my=((uy+sun[1])/s.sc+y0-.5).astype(np.float32)
        s.img=s.warp(src); s.l=lum(s.img); s.sky=s.warp(sky_mask(src).astype(np.float32))/255
        s.fx,s.fy=fx,fy
    def warp(s,a,i=cv2.INTER_CUBIC): return cv2.remap(a,s.mx,s.my,i if a.ndim==3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    def zone(s,geom):
        """a shape given in the 1:1 frame of the plate (corner OX, OY), bent like the place"""
        H,W=s.src.shape[:2]; p=Pic(W,H,1); return s.warp(p.mask(affinity.translate(geom,OX,OY)))
