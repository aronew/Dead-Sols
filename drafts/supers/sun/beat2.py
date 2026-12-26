import sys; sys.path.insert(0,'.')
import key; from key import *
K=1.34 if len(sys.argv)<2 else float(sys.argv[1])
PAPER,SHADE,MID,LINE,RED='#f7f0e1','#e4dad0','#cfc3c4','#1a1420','#d23a30'
def page(p,wo):
    """the place without its light: paper, one shade, ink"""
    l=wo.l; a=np.empty_like(p.a); a[:]=hx(PAPER)
    l0=l; l=cv2.medianBlur((l*255).astype(np.uint8),int(5*p.k)//2*2+1).astype(np.float32)/255
    s=step(l,.655,.675); a=a*s[...,None]+hx(SHADE)*(1-s[...,None]); s=step(l,.40,.42); a=a*s[...,None]+hx(MID)*(1-s[...,None])
    l=l0; bl=cv2.GaussianBlur(l,(0,0),3.2*p.k); ln=step(bl-l,.028,.06)*step(l,.18,.24); a=a*(1-ln[...,None]*.5)+hx('#6b5f70')*ln[...,None]*.5
    l=np.minimum(l,cv2.medianBlur((l*255).astype(np.uint8),int(7*p.k)//2*2+1).astype(np.float32)/255); s=1-step(l,.262,.285); a=a*(1-s[...,None])+hx(LINE)*s[...,None]; p.a=a
def stark(f,light='#fbf5e8',shade='#a79fb2',ink='#17121d',red=RED,hi=.60,lo=.26):
    c=f.rgb; l=lum(c); a=step(l,hi,hi+.05)[...,None]; b=step(l,lo,lo+.05)[...,None]; g=hx(ink)*(1-b)+(hx(shade)*(1-a)+hx(light)*a)*b
    r=((c[...,0]>107)&(c[...,0]>1.75*c[...,1])).astype(np.float32); r=(cv2.GaussianBlur(r,(0,0),.7)*f.al)[...,None]; g=g*(1-r)+hx(red)*r; return np.dstack([g,f.al])
def main(k=K):
    p=Pic(1920,1080,k); X,Y,R=1016.,322.,46.; wo=World(k,(X,Y),R,swirl=0,pull=0); page(p,wo)
    cen=np.array([X,Y])
    # what was near her hangs still in the air: the slab, two pieces, a few crumbs on one line up to the knot
    hang=[(1118,770,64,'A',.24,(-.95,.42,-.28)),(1232,816,32,'B',.32,(.85,.5,.4)),(560,806,24,'B',.4,(.8,-.4,.3)),(1176,668,15,'D',.4,(.9,-.5,.2)),(1128,612,10,'C',.5,(.6,.7,.6)),(1100,576,7,'D',.5,(.5,.6,1.3))]
    for x,y,sz,n,th,an in hang: 
        g=Polygon([(x-sz*1.1,916+(x%23)),(x+sz*1.1,916+(x%23)),(x+sz*.8,922+(x%23)),(x-sz*.8,922+(x%23))]); 
        if (x<1110 or x>1370) and sz>20: p.fill(g,MID)
        slab(p,x,y,sz,an,TILES[n],th,(X,Y),lw=1.8,cols=(PAPER,'#a79fb2','#4a4150'),lit=('#fffaf0','#fffaf0'),rim='#fffaf0')
    # the hole where the tile was
    hole=P((997,862),(1120,862),(1166,964),(1017,964)); p.fill(hole,LINE); p.fill(P((999,864),(1119,864),(1130,888),(1004,888)),'#a79fb2')
    # everyone, pressed into one point like the spokes of a wheel: feet in the middle, heads outwards, all turning one way;
    # a thin line of light only where one body crosses another
    #  who, drawing, angle of the head, how far he lags behind it, size, how far the feet are from the middle, mirrored
    WHO=[('drone','stagger',0,-40,-10,.62,150,False),('wire','hop',2,-8,-16,.84,22,False),('tech','windup',4,62,-20,.80,18,False),('tech','strike',0,134,-8,.80,14,False),('archer','shoot',0,-84,-14,.86,6,False),('riot','bash',2,197,-22,.86,16,False)]
    if len(sys.argv)>3: WHO=eval(sys.argv[3])
    done=np.zeros((p.H,p.W),np.float32); it=max(1,int(round(1.5*k))); ke=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*it+1,2*it+1))
    p.fill(Point(X,Y).buffer(58,64),'#17121d')
    for n,c,i,an,lag,s,d0,fl in WHO:
        a=math.radians(an); q=cen+np.array([math.cos(a),math.sin(a)])*d0; f=Fig(n,c,i,q[0],q[1],C*s,an+90+lag if n!='drone' else an+180,fl,k,fine=True); m=f.al
        line=np.clip(cv2.dilate(m,ke)-m,0,1); whole=f.full(p); on=f.full(p,line)*cv2.dilate(done,ke)
        p.put(on,'#ffc24a')
        l=lum(f.rgb); body=np.empty(f.rgb.shape,np.float32); body[:]=hx('#17121d'); s1=(step(l,.62,.68)*m)[...,None]; body=body*(1-s1)+hx('#5a4e62')*s1
        d=cen-(f.pos+(q-cen)*2.2); d/=np.linalg.norm(d); o=step(np.clip(m-shift(m,-d[0]*4.4*k,-d[1]*4.4*k),0,1),.35,.65)[...,None]*step(l,.12,.18)[...,None]; body=body*(1-o)+hx('#f2a127')*o; p.over(np.dstack([body,m]),*f.tlu())
        if n=='archer': p.fill(LineString([f.joint('top'),f.joint('low')]).buffer(1.1),'#17121d')
        done=np.maximum(done,whole)
    for r,c in ((R+17,'#17121d'),(R+12,'#f2a127'),(R+7,'#fff4d6'),(R,'#040308')): p.fill(Point(X,Y).buffer(r,96),c)
    p.fill(Polygon([(930,903),(1130,903),(1160,914),(1090,924),(960,924),(905,913)]).intersection(box(0,0,995,1080)),MID)
    f=Fig('press','stagger',1,1462,932,C,0,True,k); p.fill(P((1360,926),(1560,926),(1640,934),(1540,942),(1390,940)),MID); p.over(stark(f,red='#a79fb2'),*f.tlu())
    # she has already turned her blade
    h=her(800,925,C,k,('iai',0),up=None)
    p.fill(P((690,920),(905,920),(930,928),(880,936),(700,936),(672,928)),MID)
    sash(p,h,[([(-40,22),(-84,62),(-126,100),(-186,108),(-246,100)],.20,(0,.5,.4)),([(-30,34),(-62,78),(-92,112),(-146,122),(-190,118)],.16,(.4,2.6,1.))],C,light=RED)
    p.over(stark(h),*h.tlu())
    return p
if __name__=='__main__': main().out('w/b2.png',1280)
