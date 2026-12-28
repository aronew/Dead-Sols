"""Where the light lives on every weapon: one small picture for each plate, 144 pixels to a cell, three distances in it.
R: from the outline of the part that can light up (inside it less than half). G: from its cutting edge. B: from its second line, or, of a gun, from
the outline of the light that stands beside it (inside it less than half)."""
import json, sys
import cv2, numpy as np
from paths import ROOT, POSES as P
sys.dont_write_bytecode=True
from katana import back, edge, poly
W=json.load(open(f'{P}/art/weapons/plates.json'))
PX=144; PAD=0.2; FAR=0.2            # cells
F=576
def plate(n):
    im=cv2.imread(f'{P}/art/weapons/{n}.png',-1); return im[...,3]>127, W[n]['plate']['grip']
def low(sol,x0,x1,top=False,step=12):
    """the lower (or upper) outline of what is there between two columns"""
    q=[]
    for x in list(range(x0,x1,step))+[x1]:
        ys=np.nonzero(sol[:,min(x,sol.shape[1]-1)])[0]
        if len(ys): q.append((x,ys[0] if top else ys[-1]))
    return q
def box(x0,x1,y0=-9,y1=9999): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def ring(cx,cy,r,n=40): return [(cx+r*np.cos(t),cy+r*np.sin(t)) for t in np.linspace(0,2*np.pi,n+1)]
# name: (part that lights up, nothing if none of it does: polygons the picture is cut with, the cutting edge, the second line, from where to where along it in pixels, in its scabbard?)
def on(q,more,back=None):
    """a cutting edge that runs on past the tip, the way the back of the blade points there: light may stand out over the end of the steel"""
    back=back or q; a,b=np.array(back[-5 if len(back)>5 else 0],float),np.array(back[-2],float); d=(b-a)/np.hypot(*(b-a)); e=np.array(q[-1],float); return list(q)+[tuple(e+d*more*F*i/4) for i in range(1,5)]
MORE=0.16
def leaf(q,more,back,short):
    """the same, but without the corner of the point: from so far before the tip one long curve leads out over it"""
    full=on(q,more,back); tip=np.array(q[-1],float); end=np.array(full[-1]); keep=[p for p in q[:-1] if tip[0]-p[0]>short*F]
    a=np.array(keep[-1],float); d=a-np.array(keep[-3 if len(keep)>2 else 0],float); d/=np.hypot(*d); k=np.hypot(*(end-a))*.45; m=a+d*k
    return keep+[tuple((1-t)**2*a+2*t*(1-t)*m+t*t*end) for t in np.linspace(0,1,24)[1:]]
def point(x0,x1,y,half,far):
    """light between x0 and x1 that runs out into one long point"""
    q=[(x0,half)]+[(x1+far*t,half*(1-t)**.85*(1-.15*t)) for t in np.linspace(0,1,16)]
    return [(x,y-h) for x,h in q]+[(x,y+h) for x,h in q[::-1]]
def curve(q,n=8):
    """a smooth line through these points"""
    q=np.array([q[0],*q,q[-1]],float); t=np.linspace(0,1,n,endpoint=False)[:,None]
    p=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(q,q[1:],q[2:],q[3:])]
    return [tuple(v) for v in np.vstack(p+[q[-1:]])]
def rows():
    R={}
    g=np.array([60,60.]); c=lambda q:[tuple(g+np.array(v)*[F,-F]) for v in q]                  # the katana has no picture: its corners
    sol=np.zeros((140,860),np.uint8); cv2.fillPoly(sol,[np.round(np.array(c(poly))*16).astype(np.int32)],1,shift=4)
    R['katana']=dict(sol=sol>0,grip=tuple(g),lit=None,cut=[leaf(c(edge),MORE,c(back),.10)],two=[on(c(back),MORE)],span=(60+.09*F,60+1.24*F))
    def add(n,lit,cut,two,span,shut=0,like=None):
        s,gr=plate(like or n); R[n]=dict(sol=s,grip=gr,lit=lit,cut=cut,two=two,span=span,shut=shut)
    add('giant',[[(447,203),(758,201),(1376,200),(1412,240),(447,242)]],[on([(447,240),(1000,239),(1403,237)],MORE,[(447,240),(1000,239),(1403,238)])],[[(447,203),(1376,200),(1403,237)]],(447,1403))
    add('twin',[box(208,535)],[leaf([(212,55),(400,55),(440,55),(480,55),(522,12)],MORE*.7,[(212,41),(466,41),(522,12)],.05)],[on([(212,41),(466,41),(522,12)],MORE)],(208,525))
    for n,x1 in (('long',1426),('long_half',586),('long_last',459)):
        s,_=plate(n); m_=MORE if n=='long' else .001; add(n,[box(326,1500)],[leaf(low(s,328,x1-2),m_,low(s,328,x1-2,True),.10) if n=='long' else low(s,328,x1-2)],[on(low(s,328,x1-2,True),m_)],(326,x1))
    for n,x0,x1 in (('long_closed',330,1548),('long_sheath',8,1228),('katana_shut',196,878)):
        s,_=plate(n); m_=.001 if n=='long_sheath' else MORE*.8; b=low(s,x0+2,x1-6,True); add(n,[box(x0,2000)],[on(low(s,x0+2,x1-6),m_,b)],[on(b,m_)],(x0,x1),3 if n=='long_sheath' else 1)
    s,gr=plate('whip'); add('whip',[],[ring(259,113,50)],[ring(259,113,50)],(197,321))                  # a round guard: no light
    s,_=plate('whip_shut'); add('whip_shut',[box(322,2000)],[low(s,322,1144,step=3),low(s,322,1144,True,step=3)],[[(330,110),(1140,110)]],(300,1144),5)
    for n in ('whip_plate','whip_tip'):
        s,_=plate(n); w=s.shape[1]-1; add(n,[box(-9,999)],[low(s,2,w-3,step=3),low(s,2,w-3,True,step=3)],[[(40,63),(w-4,63)]],(0,w))
    for n in ('motor','motor_a','motor_b','motor_c'):
        nose=[(950+58*np.sin(t),203.5-54*np.cos(t)) for t in np.linspace(0,np.pi,16)]; inner=[(958+30*np.sin(t),203.5-29*np.cos(t)) for t in np.linspace(0,np.pi,16)]
        add(n,[box(452,1066,140,270)],[[(452,149)]+nose+[(452,258)]],[[(452,174)]+inner+[(452,233)]],(452,1012),4,like='motor')
    # a gun has no edge. cut: the lines on it that are lit. flame: the light that stands beside it (++), a shape of its own instead of the second line
    for n in ('laser','laser_1','laser_2','laser_3','laser_4','laser_5'):
        add(n,[box(452,880,20,57),box(462,880,97,125)],[[(566,55),(858,55)],[(552,99),(862,99)]],None,(560,866),2,like='laser')
        R[n].update(end=[1.153,.19],flame=[point(556,866,77,24,84)])
    for n in ('smg','smg_empty'):
        crest=curve([(100,30),(130,13),(200,-3),(262,-9),(318,8),(372,34),(436,56)])+[(357,64),(345,64),(345,55),(300,44),(270,30),(110,32)]
        add(n,[[(28,18),(312,18),(312,44),(357,44),(357,64),(286,64),(270,84),(170,80),(102,118),(80,98),(30,82)]],[[(104,24),(124,21),(284,21),(300,30)],[(316,55),(352,55)]],None,(30,355),2)
        R[n].update(end=[.344,.083],flame=[crest])
    add('double',[box(192,397,26,150)],[[(385,34),(385,144)],[(243,30),(243,146)],[(336,30),(336,146)]],None,(192,385),2)
    R['double'].update(end=[.563,.144],flame=[point(372,386,59,25,40),point(372,386,118,25,40)])
    add('double_open',[[(240,105),(310,30),(430,150),(430,254),(330,254),(240,175)]],[[(395,170),(345,240)],[(342,82),(256,171)],[(395,141),(301,227)]],None,(200,400),6)
    R['double_open'].update(end=[.537,-.058],flame=[])
    return R
def dist(shape_mask):
    return cv2.distanceTransform((~shape_mask).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform(shape_mask.astype(np.uint8),cv2.DIST_L2,5)
def lines(ls,size,off):
    m=np.ones(size,np.uint8)
    for q in ls: cv2.polylines(m,[np.round((np.array(q)+off)*16).astype(np.int32)],False,0,1,shift=4)
    return cv2.distanceTransform(m,cv2.DIST_L2,5)
def flames(ls,size,off):
    """how far from the outline of a shape, less than half of all there is while within it"""
    m=np.zeros(size,np.uint8)
    for q in ls: cv2.fillPoly(m,[np.round((np.array(q)+off)*16).astype(np.int32)],1,shift=4)
    return (dist(m>0)+FAR*F)/2 if ls else np.full(size,FAR*F,np.float32)
def end_of(r):
    """its point, where a thread of light would leave it: cells from the grip, along it and up"""
    if 'end' in r: return r['end']
    l=np.array(sorted(r['two'][0])); p=np.array([r['span'][1],np.interp(r['span'][1],l[:,0],l[:,1])])
    return [round(float(p[0]-r['grip'][0])/F,3),round(float(r['grip'][1]-p[1])/F,3)]
def build():
    pad=int(PAD*F); out={}; k=F//PX
    for n,r in rows().items():
        h,w=r['sol'].shape; H,W_=((h+2*pad)//k+1)*k,((w+2*pad)//k+1)*k
        S=np.zeros((H,W_),bool); S[pad:pad+h,pad:pad+w]=r['sol']
        if r['lit'] is not None:
            m=np.zeros((H,W_),np.uint8)
            for q in r['lit']: cv2.fillPoly(m,[np.round((np.array(q)+pad)*16).astype(np.int32)],1,shift=4)
            S&=m>0
        a=dist(S)/F; b=lines(r['cut'],(H,W_),pad)/F; c=lines(r['two'],(H,W_),pad)/F if r['two'] else flames(r['flame'],(H,W_),pad)/F
        small=lambda v:cv2.resize(v,(W_//k,H//k),interpolation=cv2.INTER_AREA)
        img=np.dstack([np.clip(.5+small(a)/(2*FAR),0,1),np.clip(small(b)/FAR,0,1),np.clip(small(c)/FAR,0,1)])
        out[n]=dict(img=(img*255+.5).astype(np.uint8),grip=[(r['grip'][0]+pad)/k,(r['grip'][1]+pad)/k],span=[(r['span'][0]-r['grip'][0])/F,(r['span'][1]-r['grip'][0])/F],shut=r.get('shut',0),end=end_of(r))
    return out
def pack(o):
    names=sorted(o,key=lambda n:-o[n]['img'].shape[0]); same={}; x=y=hh=0; W_=1024; at={}
    for n in names:
        key=o[n]['img'].tobytes()
        if key in same: at[n]=at[same[key]]; continue
        same[key]=n; h,w=o[n]['img'].shape[:2]
        if x+w>W_: x=0;y+=hh;hh=0
        at[n]=(x,y); x+=w; hh=max(hh,h)
    sheet=np.zeros((y+hh,W_,3),np.uint8); sheet[...]=(255,255,255)
    for n in names:
        h,w=o[n]['img'].shape[:2]; sheet[at[n][1]:at[n][1]+h,at[n][0]:at[n][0]+w]=o[n]['img']
    js={n:dict(r=[*at[n],o[n]['img'].shape[1],o[n]['img'].shape[0]],g=[round(v,2) for v in o[n]['grip']],span=[round(v,3) for v in o[n]['span']],shut=o[n]['shut'],end=o[n]['end']) for n in o}
    return sheet,js
