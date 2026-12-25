"""rings.py: measures the three rings of light in the picture and fits an ellipse to each, its middle at x 0 of the figure.
The reader (figures.py of the holograms) takes: flat = full height of the ellipse, below 0: the upper half is the near one; tilt above 0: right end higher."""
import cv2, numpy as np
from scipy.optimize import least_squares
H=340.3; X0,Y0=1143.3,391.5
I=cv2.imread('/tmp/claude-0/s/214224207069/scratchpad/loc/oldtown.png').astype(np.float32); G=I[:,:,1]*.6+I[:,:,0]*.25+I[:,:,2]*.15
GUESS=[[(614,186),(767,156),(860,147),(1017,129),(1200,110),(1411,96),(1430,97),(1549,104),(1646,127)],
       [(874,249),(980,235),(1100,223),(1311,209),(1455,207),(1599,214)],
       [(646,324),(736,299),(830,286),(880,285),(955,285),(1124,291)]]
def trace(g):
    g=np.array(g,float); xs=np.arange(g[0,0]+4,g[-1,0]-3,4); out=[]
    from scipy.interpolate import PchipInterpolator
    f=PchipInterpolator(g[:,0],g[:,1])
    for x in xs:
        y=float(f(x)); d=np.arange(-9,9.01,.25)
        p=np.mean([cv2.remap(G,np.full((1,len(d)),x+e-.5,np.float32),(y+d-.5).astype(np.float32)[None],cv2.INTER_LINEAR)[0] for e in (-1,0,1)],0)
        # a bright band 4 to 5 px high: inside against both sides
        c=np.convolve(p,np.ones(15)/15,'same'); s=(np.interp(d-4.2,d,c)+np.interp(d+4.2,d,c))/2; m=np.minimum(c-np.interp(d-4.2,d,c),c-np.interp(d+4.2,d,c)); m[abs(d)>4.5]=-9
        j=int(m.argmax())
        if m[j]>5: out.append((x,y+d[j],m[j]))
    return np.array(out)
def upper(p,x):                                                 # y of the upper half at x, for a tilted ellipse round X0
    cy,a,b,t=p; u=np.linspace(0,np.pi,1500); ex,ez=a*np.cos(u),b*np.sin(u); X=X0+ex*np.cos(t)-ez*np.sin(t); Y=cy-(ex*np.sin(t)+ez*np.cos(t)); o=np.argsort(X)
    return np.interp(x,X[o],Y[o])
if __name__=='__main__':
    R=[]
    for g in GUESS:
        P=trace(g); a0=516
        best=None
        for t0 in (-.05,0,.06):
            r=least_squares(lambda p:upper(p,P[:,0])-P[:,1],[np.mean(P[:,1])+30,a0,40,t0],bounds=([0,430,5,-.2],[400,640,120,.2]),loss='soft_l1',f_scale=2)
            if best is None or r.cost<best.cost: best=r
        cy,a,b,t=best.x; e=upper(best.x,P[:,0])-P[:,1]
        print(len(P),'places x %.0f..%.0f'%(P[0,0],P[-1,0]),'middle y %.1f a %.1f b %.1f tilt %.2f'%(cy,a,b,np.degrees(t)),'left over px median %.1f, 90%% %.1f'%(np.median(abs(e)),np.percentile(abs(e),90)))
        R.append(dict(z=round((Y0-cy)/H,4),wide=round(2*a/H,3),flat=round(-2*b/H,4),tilt=round(float(np.degrees(t)),2)))
    for r in R: print(r)
    J=cv2.imread('/tmp/claude-0/s/214224207069/scratchpad/loc/oldtown.png'); 
    for g,r in zip(GUESS,R):
        for x,y,_ in trace(g): cv2.circle(J,(int(x),int(y)),1,(0,0,255),-1)
        x=np.linspace(X0-r['wide']*H/2+2,X0+r['wide']*H/2-2,400); y=upper((Y0-r['z']*H,r['wide']*H/2,-r['flat']*H/2,np.radians(r['tilt'])),x)
        cv2.polylines(J,[np.round(np.stack([x,y],1)*16).astype(np.int32)],False,(255,0,255),1,cv2.LINE_AA,4)
    cv2.imwrite('/tmp/claude-0/s/214224207069/scratchpad/sw/figures/tiger/work/rings1.png',cv2.resize(J[30:440,580:1672],None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC))
