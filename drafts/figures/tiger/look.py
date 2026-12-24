"""look.py: curves laid over the enlarged picture, to check them. over(name, box, k, curves, colours)"""
import cv2, numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/s/214224207069/scratchpad/sw/figures/tiger'); sys.path.insert(0,'/tmp/claude-0/s/214224207069/scratchpad/sw/figures/tiger/work')
from pen import *
from tick import tick
OUT='/tmp/claude-0/s/214224207069/scratchpad/sw/figures/tiger/work/'
def over(name,box,k,items,m=34,dots=True):
    """items: [(Curve or points or polygon, colour BGR)]"""
    x0,y0,x1,y1=box; o=tick(IMG,x0,y0,x1,y1,k,m)
    to=lambda p:np.round(((np.asarray(p,float)-(x0,y0)+0.0)*k+m)*16).astype(np.int32)
    for it in items:
        c,col=it[:2]
        if isinstance(c,Curve):
            cv2.polylines(o,[to(c.line(.4))],c.closed,col,1,cv2.LINE_AA,4)
            if dots:
                for p,cc in zip(c.P,c.C): cv2.circle(o,tuple(int(v) for v in to([p])[0]),(3 if cc else 2)*16,(0,0,255) if cc else (255,255,255),-1,cv2.LINE_AA,4)
        elif isinstance(c,np.ndarray): cv2.polylines(o,[to(c)],False,col,1,cv2.LINE_AA,4)
        else:
            for g in (c.geoms if hasattr(c,'geoms') else [c]):
                if g.geom_type!='Polygon': continue
                for r in [g.exterior,*g.interiors]: cv2.polylines(o,[to(np.array(r.coords))],True,col,1,cv2.LINE_AA,4)
    cv2.imwrite(OUT+name,o)
