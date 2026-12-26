"""The key picture: the frame itself has been cut. Everything above the red line has slid down along it towards her."""
from scene import *
END=(1567.,789.2)                                                      # where her steel begins: every line runs home to her
RED_=Line(END,11.9,1612,32,.80,.2,1.5,1.5)
WHI=Line((1425,772),4.0,1560,15,.42,1.0,.8,1.2)
BLK=Line((1452,708),33.0,1800,14,.36,1.0,.8,1.2)
HA1=Line((1470,672),47,1500,3.2,.55,.6,.5)
HA2=Line((1400,838),-4.6,1520,3.4,.5,.6,.5)
SLIP=62
# who, pose, x, feet above or below the floor line, size, way, turn, people or machine
CREW=[('archer','draw_06',1204,-22,.97,-1,0,1),('tech','strike_00',411,-178,.98,1,2,0),('drone','dash_00',792,-577,1.0,1,8,0),
      ('press','slam_00',986,-5,1.02,-1,0,0),('wire','kick_02',730,-119,1.02,-1,-14,1),('riot','strike_00',160,17,1.08,1,0,1)]
# which lines cut whom, and how far the part above slides: along the line, extra room
CUTS={'archer':[(RED_,58,2)],'press':[(RED_,78,2)],'wire':[(RED_,62,4)],'tech':[(RED_,64,4),(WHI,10,0)],'drone':[(BLK,58,3)],'riot':[(WHI,50,3)]}
THINGS={'riot':[(0,0,0,0)]}
hw_=lambda L:float(L.half(np.array([700.]))[0])
def bodies(crew,neg=True):
    o={}
    for a,b,x,dy,s,f,rot,man in crew:
        p=dict(NEG if neg else POS)
        if a!='drone': p[5]=p[3] if a=='wire' else p[7]; p[6]=p[4] if a=='wire' else p[1]
        rg,A,_=figure(fig(a,b),mat(((x+MG)*SS,Cam.FEET+dy*SS),s*Cam.K,WIN[a],f,rot),(W,H),p)
        if neg: r=np.clip(A-shift(A,4*SS,4*SS),0,1)[...,None]; rg=rg*(1-r)+r*rgb(PAPER)
        o[a]=(rg,A)
    return o
def tidy(m,least=900):
    n,cc,st,_=cv2.connectedComponentsWithStats((m>.4).astype(np.uint8),connectivity=8); k=np.isin(cc,[0]+[j for j in range(1,n) if st[j,4]>=least*SS*SS]); return m*cv2.erode(k.astype(np.uint8),np.ones((3,3)))
def face(c,line,u0,u1,man,h=None,flip=False):
    """the flat cut face on the lower piece: seen a little from above. u0..u1: px back from her"""
    ln=u1-u0; h=min(ln*.17,15) if h is None else h; t=np.linspace(0,np.pi,60); u=(u0+u1)/2+np.cos(t)*ln/2; v=np.sin(t)**.8*h; 
    q=line.at(u)+line.N*v[:,None]; q=np.vstack([q,line.at(np.linspace(u0,u1,30))-line.N*(np.sin(np.linspace(0,np.pi,30))**.8*h*.16)[:,None]])
    m=(q.min(0)+q.max(0))/2; ins=lambda k:q+(m-q)*np.clip(np.array([k*2.2/ln*1.0,k/(h*1.16)*1.6]),0,.9)
    big=np.zeros((H,W),np.uint8); cv2.polylines(big,[np.round(px(q)*16).astype(np.int32)],True,255,int(4.2*SS),cv2.LINE_AA,4); paint(c,np.maximum(big/255.,poly((W,H),[px(q)])),INK)
    if man=='thing': paint(c,poly((W,H),[px(q)]),'#c9c6b8'); return
    paint(c,poly((W,H),[px(q)]),PAPER); paint(c,poly((W,H),[px(ins(2.4))]),REDD if man else '#1b2327')
    if not man and ln>40:
        for k in ((.3,.42,.55,.7) if ln>120 else (.36,.62)):
            z=line.at(np.array(u0+ln*k))+line.N*h*.42; e=np.linspace(0,2*np.pi,24); paint(c,poly((W,H),[px(z+np.stack([np.cos(e)*h*.30,np.sin(e)*h*.17],1)@np.array([[line.D[0],line.D[1]],[-line.D[1],line.D[0]]]))]),'#7e8883')
def rain(pos,neg,n=70,top=-30):
    r=np.random.default_rng(11); d=np.array([-0.135,1.0]); d/=np.linalg.norm(d)
    for i in range(n):
        big=i<9; x=r.uniform(0,1920); y=r.uniform(top,790); ln=r.uniform(80,130) if big else r.uniform(26,70); w=r.uniform(3.2,4.4) if big else r.uniform(1.5,2.5)
        t=np.linspace(0,1,14); q=px(np.array([x,y])+d*ln*t[:,None]); k=poly((W,H),[band(q,w*.5*SS*np.sin(t**1.6*np.pi)**.8)]); paint(pos,k,INK); paint(neg,k,'#ffffff')
def cut_rain(c,line,us,slip,above,below):
    """drops that a line has caught: two halves, one of them slid along it"""
    d=np.array([-0.135,1.0]); d/=np.linalg.norm(d)
    for u,ln,w,k in us:
        p=line.at(np.array(float(u))); h=float(line.half(np.array(float(u))))+3; t=np.linspace(0,1,12)
        q=p+line.N*h+line.D*slip-d*(ln*k*(1-t))[:,None]; paint(c,poly((W,H),[band(px(q),w*.5*SS*np.clip(t*1.25,0,1)**.8)]),above)
        q=p-line.N*h+d*(ln*(1-k)*t)[:,None]; paint(c,poly((W,H),[band(px(q),w*.5*SS*np.clip((1-t)*1.6,0,1)**.8)]),below)
def wet(c,y0,y1,k=13.0,seed=3,pale='#cfd0c4',x0=0,x1=None,reach=1.):
    """the wet floor gives the cut back in broken flat strokes: the red line, the paper above it"""
    r=np.random.default_rng(seed); src=c.copy(); f=Cam.FEET; y=y0
    while y<y1-2*SS:
        u=(y-y0)/(y1-y0); th=min(int(r.integers(3,6)*SS),y1-2*SS-y); row=int(np.clip(f-(y-f)*k-6*SS,0,H-1)); l=np.roll(src[row],int(r.normal(0,5+7*u)*SS),0); R=(l[:,0]>150)&(l[:,1]<90); P=l@np.array([.3,.59,.11],np.float32)>200; W_=np.arange(W); ok=(W_>=x0)&(W_<(x1 or W)); R&=ok; P&=ok
        for m,cl,op,least in ((P,pale,7,20),(R,RED,3,8)):
            m=cv2.morphologyEx(m.astype(np.uint8)[None],cv2.MORPH_CLOSE,np.ones((1,10*SS+1),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((1,op*SS+1),np.uint8))[0]
            e=np.diff(np.concatenate([[0],m.astype(int),[0]]))
            for a,b in zip(np.where(e==1)[0],np.where(e==-1)[0]):
                x=a+int(r.uniform(0,20)*SS)
                while x<b:                                                                             # broken: long pieces, short breaks
                    ln=int(r.uniform(50,300)*SS*(1.1-.4*u)); z=min(x+ln,b)
                    if z-x>least*SS and ((cl==RED and reach==1) or r.uniform()<reach*(.97-.12*u)): q=np.array([[x,y+th/2],[x+4*SS,y],[z-3*SS,y],[z,y+th/2],[z-5*SS,y+th],[x+3*SS,y+th]],float); paint(c[y-1:y+th+2],poly((W,th+3),[q-[0,y-1]]),cl)
                    x=z+int(r.uniform(5,34)*SS)
        if reach==1:                                                                                   # the red line itself: one step of a stair in every row
            ys=(f-(y+th/2-f)*k)/SS-MG; x_=RED_.E[0]-(RED_.E[1]-ys)/np.tan(np.radians(11.9)); hl=(th/SS*k*.62+float(RED_.half(np.array([RED_.E[0]-x_]))[0])*1.3)/np.tan(np.radians(11.9)); a=x_-hl
            e_=min(x_+hl,1440)
            while a<e_ and x_>-200:
                b=min(a+r.uniform(90,210),e_); X=(np.array([a,a+5,b-4,b,b-6,a+3])+MG)*SS; Y_=np.array([.5,0,0,.5,1,1])*th; bad=np.mean(l[int(np.clip(X[0],0,W-1)):int(np.clip(X[3],1,W))]@np.array([.3,.59,.11],np.float32)>250)>.9
                if X[3]>X[0]+20*SS and X[0]>0 and not bad: paint(c[y-1:y+th+2],poly((W,th+3),[np.stack([X,Y_+1],1)]),RED)
                a=b+r.uniform(8,26)
        y+=th+int(r.integers(1,4)*SS)
def her(c,name,at,s,rot=0):
    z=np.load(name); o=z['s' if 's' in z else 'o'].astype(np.float32); M=mat(px(at),s*Cam.K/U,z['anchor'],1,rot); a=o[...,3:]/255; g=np.dstack([o[...,:3]/np.maximum(a,1e-3),o[...,3]])
    cl=classes(g); md=cv2.medianBlur(cl.astype(np.uint8),9).astype(np.int32); yy=np.arange(cl.shape[0])[:,None]; k_=(yy>z['anchor'][1]-108*U)&(cl<=1)&(md<=1)&(g[...,3]>110); cl[k_]=md[k_]; n_,cc,st,_=cv2.connectedComponentsWithStats(((cl==0)&k_).astype(np.uint8),connectivity=8); cl[np.isin(cc,[j for j in range(1,n_) if st[j,4]<420])]=1    # trousers without crumbs
    hn,A,win=figure(g,M,(W,H),{**NEG,1:'#2a343a',4:'#b9b8a9'},cl,soft=2.6); r=np.clip(A-shift(A,4.4*SS,4.4*SS),0,1); r=(r*(cv2.dilate(((win==5)|(win==6)).astype(np.uint8),np.ones((6*SS+1,6*SS+1)))==0))[...,None]; hn=hn*(1-r)+r*rgb(PAPER)
    g=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(6*SS+1,6*SS+1))); paint(c,g,INK); return c*(1-A[...,None])+hn*A[...,None],A
def main(f='key.png'):
    edge=int(Cam.FEET+46*Cam.Z/1.5*SS); top=int(Cam.FEET-25*Cam.Z/1.5*SS)
    big,X,Y=plate(calm=True); neg=tones(big,X,Y,NEGB); pos=tones(big,X,Y,POSB); del big,X,Y
    neg[top:edge]=neg[top:edge]*.35+rgb('#131b20')*.65; rain(pos,neg)
    # paper: the slab above the red line, its right side cut off steeply behind her
    dr,db,dw=RED_.dist(),BLK.dist(),WHI.dist(); D=RED_.D
    wedge=trans(pos,D*SLIP+RED_.N*4); topp=trans(pos,D*8-BLK.D*30+BLK.N*6); up=np.clip(db+.5,0,1)[...,None]; P=wedge*(1-up)+topp*up; del wedge,topp
    e0=px((1329,728)); a=np.radians(-74); n=np.array([-np.sin(a),np.cos(a)]); y,x=np.mgrid[0:H,0:W].astype(np.float32); side=(x-e0[0])*n[0]+(y-e0[1])*n[1]; sg=1 if n[0]<0 else -1
    pap=np.clip(dr+.5,0,1)*np.clip(sg*side+.5,0,1); del x,y,side
    r_=int((1690+MG)*SS); neg[:top,r_:]=neg[:top,r_:]*.62+rgb('#0b1014')*.38
    low=np.clip(-dw+.5,0,1)[...,None]; neg=neg*(1-low)+trans(neg,-WHI.D*16)*low
    c=neg*(1-pap[...,None])+P*pap[...,None]; del P,neg,pos
    # lines behind the bodies
    paint(c,HA1.band(),INK); paint(c,HA2.band(),'#ffffff'); paint(c,BLK.band(),INK); paint(c,WHI.band(),'#ffffff'); paint(c,RED_.band(2.2),INK); paint(c,RED_.band(),RED)
    for x_,w_ in ((160,112),): ground_shadow(c,x_,Cam.feet+24,w_,7)
    ground_shadow(c,986,Cam.feet+3,124,7); ground_shadow(c,1204,Cam.feet-14,88,6)
    N_=bodies(CREW); P_=bodies(CREW,False)
    for a,_,_,_,_,_,_,man in CREW:
        A=N_[a][1]; rest=A; above=[]
        cuts=CUTS[a]
        for i,(L,sl,gap) in enumerate(cuts):
            ds={id(RED_):dr,id(BLK):db,id(WHI):dw}[id(L)]; uu=[s for s in stretches(tidy(A*np.clip(-ds-L.half(np.array([700.]))[0]*.5*SS+.5,0,1)),L,hw_(L)*1.2+2)]; mid=np.mean(uu[0]) if uu else 0
            hw=L.half(np.array([mid]))[0]; pu=np.clip(ds-.5*0+.5,0,1)*A; pd=np.clip(-ds-hw*.55*SS+.5,0,1)
            sty='pos' if L in (RED_,BLK) else 'neg'
            above.append((L,pu if i==0 else None,L.D*sl+L.N*(hw*.45+gap),sty,uu,hw)); 
            if i==0: rest=A*pd
            else:                                                                                      # a second, small one through what is left
                lo=np.clip(-ds+.5,0,1); r2=np.dstack([N_[a][0]*rest[...,None],rest*255]); hi=r2*(1-lo[...,None]); lw=trans(r2*lo[...,None],-L.D*sl); r2=lw*(1-hi[...,3:]/255)+hi; rest=None; over(c,r2)
        L,pu,v,sty,uu,hw=above[0]
        if rest is not None: rest=tidy(rest)
        if a=='drone': over(c,rgba(P_[a][0],A*np.clip(-db-hw*.55*SS+.5,0,1)))
        elif rest is not None: over(c,rgba(N_[a][0],rest))
        # the cut face, on the piece that stays
        big=max([s[1]-s[0] for s in uu]+[1])
        for u0,u1 in uu:
            if u1-u0<.8*big and a!='riot': continue
            kind=man
            if (a=='riot' and u1<1235 and u0<1235 and (u0+u1)/2<1215) or (a=='archer' and u1-u0<16): kind='thing'
            LL=L; E0=LL.E.copy(); LL.E=E0-LL.N*hw*.55; face(c,LL,u0,u1,kind); LL.E=E0
        src=P_[a][0] if sty=='pos' else N_[a][0]
        # an ink line along the cut of the piece that slid
        ln=np.clip(1-np.abs({id(RED_):dr,id(BLK):db,id(WHI):dw}[id(L)]-1.2*SS)/(1.3*SS),0,1)[...,None]; s2=src*(1-ln)+ln*rgb(INK)
        over(c,trans(rgba(s2,pu),v))
    del N_,P_
    cut_rain(c,RED_,[(1310,96,4,.5),(1010,84,3.6,.42),(640,110,4.4,.5),(438,74,3.4,.5)],22,INK,'#ffffff'); cut_rain(c,WHI,[(980,70,3.4,.5)],14,'#ffffff','#ffffff'); cut_rain(c,BLK,[(470,130,4.4,.5),(1000,90,3.4,.45),(1250,120,4,.5)],20,INK,INK)
    wet(c,Cam.FEET-14*SS,edge)
    c[edge:edge+3*SS]=rgb(PAPER); c[edge+3*SS:edge+7*SS]=rgb(INK)
    # the lower line has moved the edge of the floor too
    ground_shadow(c,1552,Cam.feet+37,176,8); c,A=her(c,'hero_key.npz',(1541,Cam.feet+35),1.40)
    g_=cv2.dilate(A,np.ones((8*SS+1,8*SS+1))); paint(c,RED_.band(1.8,0,235)*g_,INK); paint(c,RED_.band(0,0,235),RED)
    wet(c,Cam.FEET+40*SS,edge,9,9,x0=int((1330+MG)*SS),x1=int((1740+MG)*SS),reach=.55)
    out(c,f,(1920,1080))
if __name__=='__main__': main()
