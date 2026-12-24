"""zoom.py: python3 zoom.py OUT x0 y0 x1 y1 K [side]  draws a part of tiger.json at K times the picture's size (smooth edges), beside the picture if asked"""
import json, sys, cv2, numpy as np
H=340.3; X0,Y0=1143.3,391.5
S='/tmp/claude-0/s/214224207069/scratchpad/sw/figures/tiger/'
COL={'deep':'#3f8a78','mid':'#62ab84','light':'#8fd79c','line':'#d4ffd6'}
def hexc(h): return np.array([int(h[i:i+2],16) for i in (5,3,1)],float)
def draw(x0,y0,x1,y1,k,ground=None,col=COL,ss=3,file=S+'tiger.json',alpha=1.0):
    F=json.load(open(file)); w,h=int(round((x1-x0)*k)),int(round((y1-y0)*k))
    g=ground if ground is not None else np.full((h,w,3),(95,58,29),np.uint8)
    big=cv2.resize(g,(w*ss,h*ss),interpolation=cv2.INTER_NEAREST).astype(np.float64); lay=big.copy()
    for t in ('deep','mid','light','line'):
        for s in F['tones'][t]:
            m=np.zeros((h*ss,w*ss),np.uint8)
            P=[np.round(((np.array(r)*(1,-1)*H+(X0,Y0)-(x0,y0))*k*ss-.5)*16).astype(np.int32) for r in s]
            if max(p[:,0].max() for p in P)<0 or min(p[:,0].min() for p in P)>w*ss*16 or max(p[:,1].max() for p in P)<0 or min(p[:,1].min() for p in P)>h*ss*16: continue
            cv2.fillPoly(m,P,255,cv2.LINE_8,4); lay[m>0]=hexc(col[t])
    out=big+(lay-big)*alpha
    return cv2.resize(out,(w,h),interpolation=cv2.INTER_AREA).round().astype(np.uint8)
def crop(x0,y0,x1,y1,k,img=None):
    I=cv2.imread('/tmp/claude-0/s/214224207069/scratchpad/loc/oldtown.png') if img is None else img
    M=np.float32([[k,0,-x0*k+k/2-.5],[0,k,-y0*k+k/2-.5]])
    return cv2.warpAffine(I,M,(int(round((x1-x0)*k)),int(round((y1-y0)*k))),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__':
    o,x0,y0,x1,y1,k=sys.argv[1],*map(float,sys.argv[2:7]); a=draw(x0,y0,x1,y1,k)
    if len(sys.argv)>7:
        b=crop(x0,y0,x1,y1,k); bar=np.full((a.shape[0],6,3),255,np.uint8) if sys.argv[7]=='side' else np.full((6,a.shape[1],3),255,np.uint8)
        a=np.hstack([b,bar,a]) if sys.argv[7]=='side' else np.vstack([b,bar,a])
    cv2.imwrite(o,a)
