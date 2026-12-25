from PIL import Image, ImageDraw
import numpy as np, math
O='/tmp/claude-0/s/214224207069/scratchpad/sw/out/aquarium/'
P='/tmp/claude-0/s/214224207069/scratchpad/sw/aquarium/pics/'
S=3
def strip(im, kind, px):
    """replace the red stripe by another mark. px: pixels per cell"""
    a=np.array(im).astype(int); H,W,_=a.shape
    red=(a[:,:,0]-a[:,:,1]>NIGHT)&(a[:,:,0]-a[:,:,2]>NIGHT)&(a[:,:,0]>60)&(a[:,:,0]<175)
    big=im.resize((W*S,H*S),Image.LANCZOS); d=ImageDraw.Draw(big)
    # runs of red in every column with the right height
    lines={}
    cent=[]
    for x in range(W):
        ys=np.nonzero(red[:,x])[0]
        if not len(ys): cent.append([]); continue
        cut=np.split(ys,np.nonzero(np.diff(ys)>1)[0]+1)
        cent.append([(c[0],c[-1]) for c in cut if 0.10*px<len(c)<0.24*px])
    # chain
    chains=[]
    for x in range(W):
        for (y0,y1) in cent[x]:
            m=(y0+y1)/2
            for c in chains:
                if c[-1][0]>=x-3 and c[-1][0]<x and abs(c[-1][1]-m)<3: c.append((x,m)); break
            else: chains.append([(x,m)])
    chains=[c for c in chains if len(c)>40]
    for c in chains:
        for x,m in c:
            y0=int(m-0.14*px); y1=int(m+0.14*px)
            col=tuple(int(v) for v in a[min(H-1,y1+2),x])
            d.rectangle([x*S,y0*S,(x+1)*S,(y1+1)*S],fill=col)
    for c in chains:
        n=len(c)
        X=[q[0] for q in c]; M=np.convolve([q[1] for q in c],np.ones(9)/9,'same'); M[:5]=c[5][1]; M[-5:]=c[-6][1]
        w=lambda x,per,amp,k=0: amp*px*math.sin(2*math.pi*x/(per*px)+k)
        pts=lambda off,per,amp,k=0:[(x*S,(m+off*px+w(x,per,amp,k))*S) for x,m in zip(X,M)]
        flat=lambda off:[(x*S,(m+off*px)*S) for x,m in zip(X,M)]
        mid,top,teal=COL
        if kind==0:   # water strip: wavy top, flat foot, pale crest
            up=pts(-0.05,1.25,0.045)
            d.polygon(up+flat(0.11)[::-1],fill=mid); d.line(up,fill=top,width=int(0.05*px*S))
        if kind==1:   # one wave line
            d.line(pts(0,1.25,0.07),fill=mid,width=int(0.075*px*S))
        if kind==2:   # two wave lines
            d.line(pts(-0.06,1.25,0.055),fill=top,width=int(0.055*px*S)); d.line(pts(0.075,1.25,0.055),fill=mid,width=int(0.055*px*S))
        if kind==3:   # tiles
            x=X[0]; k=0
            while x<X[-1]-0.2*px:
                m=M[int(x-X[0])]
                col=[(228,219,195),top,(228,219,195),mid][k%4]
                d.rectangle([x*S,(m-0.1*px)*S,(x+0.2*px)*S,(m+0.1*px)*S],fill=col); x+=0.24*px; k+=1
    return big.resize((W,H),Image.LANCZOS)

rows=[]
im=Image.open(O+'night/01.png').convert('RGB'); print(im.size)
px=im.size[0]/23.1
NIGHT=12
r=[]
for col in (((43,145,171),(131,224,218),None),((26,102,132),(131,224,218),None),((61,101,98),(87,138,128),None),((26,102,132),(43,145,171),None)):
    COL=col
    r.append(strip(im,0,px).resize((1280,720),Image.LANCZOS))
o=Image.new('RGB',(2570,1450))
for i,q in enumerate(r): o.paste(q,((i%2)*1290,(i//2)*730))
o.save(P+'mock2.png')
