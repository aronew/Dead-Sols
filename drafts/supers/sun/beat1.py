import sys; sys.path.insert(0,'.')
import key; from key import *
K=1.34 if len(sys.argv)<2 else float(sys.argv[1])
E=[('archer','draw',6,150,925,False),('riot','bash',2,342,925,False),('tech','windup',4,596,928,False),('tech','windup',3,1078,926,True),('wire','hop',1,1262,846,True),('press','windup',4,1560,930,True)]
def noon(f):
    c=f.rgb*np.array([.97,.955,1.0])+np.array([2,1,5]); return np.dstack([c.clip(0,255),f.al])
def lit(f,sun,rim=5.,plane=17,col='#f6a63a'):
    """still in daylight, but the new sun already burns on the side that looks at it"""
    g=noon(f); k=f.k; a=f.al; l=lum(f.rgb); d=np.array(sun,float)-(f.pos+np.array([0,-130.])); d/=np.linalg.norm(d)
    out=step(np.clip(a-shift(a,-d[0]*rim*k,-d[1]*rim*k),0,1),.35,.65)*step(l,.10,.17); w=np.clip(a-shift(a,-d[0]*plane*k,-d[1]*plane*k),0,1); w=step(cv2.GaussianBlur(w,(0,0),1.2*k),.45,.55)*step(l,.36,.44)*a
    c=g[...,:3]*(1-w[...,None])+(hx(col)*(.62+.5*l[...,None])).clip(0,255)*w[...,None]; c=c*(1-out[...,None])+hx('#ffd36b')*out[...,None]; return np.dstack([c,a])
def torn(c,R0,floor_y,el,cuts,licks):
    """the edge of the night: a round hole in the day, frayed by the whirl; on the floor it lies flat"""
    w=Whirl(c[0],c[1],R0); circ=Point(*c).buffer(R0,160)
    def lick(t,W,h,b): return flame(w,t,W,h,b,lead=.30,curl=1.35,wave=.02,sink=b*1.15)
    def bite(t,W,d,b):
        """a streak of day drawn in, broad at the edge, thin where it ends, along the turn"""
        u=np.linspace(-.22,1,120); x=(u+.22)/1.22; pts=[c+np.array([math.cos(t+W*v),math.sin(t+W*v)])*R0*(1-d*max(v,0)**1.25+.05*min(v,0)) for v in u]; return ribbon(pts,R0*b*2*hump(x,.8,1.5))
    g=unary_union([circ]+[lick(*q) for q in licks]).difference(unary_union([bite(*q) for q in cuts])).buffer(0)
    g=max(polys(g),key=lambda z:z.area); q=Pic(1920,1080,2)
    m=cv2.GaussianBlur(q.mask(affinity.translate(g,0,40)),(0,0),18); cs,_=cv2.findContours((m>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c_=max(cs,key=len)[:,0,:]/2.; c_=np.stack([np.convolve(np.r_[c_[-9:,i],c_[:,i],c_[:9,i]],np.ones(9)/9,'same')[9:-9] for i in (0,1)],1)
    g=unary_union([affinity.translate(Polygon(c_).buffer(0),0,-40)]+[lick(*q_).difference(circ.buffer(16)) for q_ in licks]).buffer(.6).buffer(-.6); g=max(polys(g),key=lambda z:z.area)
    x,y,rx,ry=el; e=[]
    for i,t in enumerate(np.linspace(0,2*math.pi,220,endpoint=False)): 
        s=1+.05*math.sin(3*t+1.)+.035*math.sin(7*t); e.append((x+rx*s*math.cos(t),y+ry*s*math.sin(t)))
    return g.intersection(box(-50,-900,1970,floor_y)),Polygon(e).intersection(box(-50,floor_y,1970,1080))
def main(k=K):
    H=Fig('hero',None,None,812,925,C,0,False,k,src=raise_.raised(.62)); wear(H,0.); tip=H.joint('tip'); dot=np.array([tip[0]+6,tip[1]-62]); r=44.
    A=Pic(1920,1080,k); wo=World(k,(dot[0],dot[1]),r,swirl=0,pull=0); A.a=wo.img.copy(); key.G0=np.array([dot[0],690.])
    F=[Fig(n,c,i,x,y,C,0,fl,k) for n,c,i,x,y,fl in E]; D=Fig('drone','charge',1,1300,452,C,-8,True,k)
    inn=lambda f: f in (F[2],F[3],F[4])
    # the day, with the shadows of those outside already turned away from the new light
    deck=np.maximum(A.mask(P((-20,861),(1122,861),(1172,972),(-20,972))),A.mask(P((1326,858),(1940,858),(1940,972),(1362,972)))); l=wo.l
    for f in (F[0],F[1],F[5]): s=cast(A,f,(dot[0],690),f.pos[1]-5,squash=.30,spread=.8)*deck; A.a=A.a*(1-s[...,None]*.55)+hx('#4a4668')*s[...,None]*.55
    # the night
    B=Pic(1920,1080,k); key.SUN=tuple(dot); w=Whirl(dot[0],dot[1],r)
    a=gmap(l,NIGHTP); teal=step(wo.img[...,1]-wo.img[...,0],45,75)*step(l,.5,.6); B.a=a*(1-teal[...,None])+hx('#2f6274')*teal[...,None]
    B.put(wo.sky,'#1c2449'); GOLDM=gmap(l,GO); RUST=gmap(l,RU)
    B.put(B.mask(box(560,700,1500,870))*wo.sky,'#8f4a49'); B.put(B.mask(box(560,772,1500,870))*wo.sky,'#d57a41')
    tl=step(l,.35,.45); e1=B.mask(affinity.scale(Point(dot[0],916).buffer(1,64),236,37)); B.put(deck*tl,RUST); B.put(deck*tl*e1,GOLDM)
    lip=((wo.fy>971)&(wo.fy<989))*step(l,.8,.86); B.put(lip,hx('#ffd98a'))
    # the first gusts, all turning one way
    W2=Whirl(dot[0],dot[1],150.); up=1-step(wo.fy,853,854)
    crescent(B,W2,3.5,.42,1.5,3.6,.34,GUST,clip=up,edge=(.05,.4),b=1.5); crescent(B,W2,.75,.42,1.6,3.6,.34,GUST,clip=up,edge=(.05,.4),b=1.5); crescent(B,W2,-1.35,.42,1.35,3.2,.24,GUST,clip=up,edge=(.05,.4),b=1.5)
    for f in (F[2],F[3],H): B.put(cast(B,f,(dot[0],690),f.pos[1]-5,squash=.34,spread=.8,top=754 if f is H else None)*deck,'#2a1c3a')
    tear(B,[(748,916),(722,907),(696,908),(652,898),(690,914),(716,920),(730,928),(752,926)],2.4); tear(B,[(884,924),(906,930),(902,938),(944,950),(918,934),(912,926)],2.4)
    corona2(B,w,big=[(t,W,h*1.5,b*1.25) for t,W,h,b in BIG],small=[(t,W,h*1.4,b) for t,W,h,b in SMALL],rim=(1.11,1.08,1.055,1.03)); B.fill(w.disc(1.),'#040308')
    for x,y,sz,n,th,an in [(716,846,17,'D',.5,(.7,.5,.3)),(944,836,24,'F',.4,(.8,-.5,.5)),(972,742,13,'D',.6,(.5,.6,.2))]: slab(B,x,y,sz,an,TILES[n],th,tuple(dot),lw=1.6)
    air,pool=torn(dot,452.,861,(dot[0],917,392,49),
        [(t-.70*W,.62*W,d,b) for t,W,d,b in ((-2.10,.80,.17,.034),(-.42,.86,.20,.040),(.66,.56,.13,.028))],
        [(-2.10,.80,.17,.062),(-.42,.86,.20,.070),(.66,.56,.13,.046)])
    pool=pool.intersection(unary_union([P((-20,861),(1122,861),(1181,990),(-20,990)),P((1326,858),(1940,858),(1940,990),(1354,990))]))
    for g,ww in ((air,4.2),(pool,3.2)):
        A.fill(g.buffer(ww+1.8),INK); A.fill(g.buffer(ww),'#f2a127'); A.fill(g.buffer(1.4),'#fff0c4')
    m=np.maximum(A.mask(air),A.mask(pool))[...,None]; A.a=A.a*(1-m)+B.a*m
    if DEBUG: return A
    # orange light on what stands outside, night on what stands inside: nobody is cut by the edge
    def bow(p,f,c1,c2):
        t,lo,d,h=[f.joint(q) for q in ('top','low','draw','hand')]
        for q in ((t,d),(d,lo)): p.fill(LineString(q).buffer(.8),c1)
        v=(h-d)/np.linalg.norm(h-d); p.fill(LineString([d,h+v*20]).buffer(1.9),INK); p.fill(LineString([d,h+v*20]).buffer(1.0),c2); n=np.array([-v[1],v[0]]); e=h+v*20; p.inked(Polygon([e+v*15,e+n*4.5,e-n*4.5]),c2,1.6)
    A.over(lit(F[5],dot),*F[5].tlu()); A.over(lit(F[0],dot),*F[0].tlu()); bow(A,F[0],INK,'#ffd36b'); A.over(lit(F[1],dot,plane=24),*F[1].tlu())
    sash(A,H,[([(-38,26),(-92,26),(-128,-22),(-116,-92),(-60,-140),(-6,-186),(26,-240)],.27,'long',[(.32,.15,1),(.58,.15,1)],-1),([(-36,4),(-70,-22),(-78,-70)],.15,'short',0,-1)],C)
    for f in F[2:5]: A.over(lightup(f,dot,rim=5,plane=17),*f.tlu())
    A.over(lightup(D,dot,rim=5,plane=17),*D.tlu())
    A.over(inlight(H,dot,rim=4.8),*H.tlu())
    return A
DEBUG=0
if __name__=='__main__': main().out('w/b1.png',1280)
