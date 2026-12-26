"""beat 4: the click. Colour, rain and sound are back, and everybody comes apart where the key picture cut them"""
from scene import *
from b1 import tint,mirror,NIGHT,WARM
camera(1.36,742,908); f=Cam.FEET
BL,BD,BB='#a4141f','#6a0c17','#d2343a'; OL,OD,OG='#191b21','#0b0d11','#7f979c'
def lay4(o,m,cl): k=m[...,None]; o[...,:3]=o[...,:3]*(1-k)+rgb(cl)*k; o[...,3:]=o[...,3:]*(1-k)+255*k
def face4(o,line,u0,u1,kind,sgn=1,h=None):
    """the flat cut face of a piece, seen a little from the open side: a rim, the inside, nothing else"""
    ln=u1-u0; h=min(max(ln*.15,4),15) if h is None else h; t=np.linspace(0,np.pi,60); u=(u0+u1)/2+np.cos(t)*ln/2; v=np.sin(t)**.8*h
    q=np.vstack([line.at(u)+line.N*(sgn*v)[:,None],line.at(np.linspace(u0,u1,30))-line.N*(sgn*np.sin(np.linspace(0,np.pi,30))**.8*h*.18)[:,None]]); m=(q.min(0)+q.max(0))/2; g=np.zeros((H,W),np.uint8)
    cv2.polylines(g,[np.round(px(q)*16).astype(np.int32)],True,255,int(3.6*SS),cv2.LINE_AA,4); full=poly((W,H),[px(q)]); lay4(o,np.maximum(g/255.,full),'#0c1016')
    rim,ins,low={'man':('#ecd2b2',BL,BD),'machine':('#a9b0ab','#2b3037','#15181d'),'thing':('#efe2c6','#d8c6a2','#bfab86')}[kind]
    lay4(o,full,rim); sc=np.array([1-min(5.2/ln*2,.6),1-min(2.6/h*1.5,.62)]); D,N=line.D,line.N; loc=lambda p:np.stack([(p-m)@D,(p-m)@N],1); back=lambda l:m+l[:,:1]*D+l[:,1:]*N; i_=back(loc(q)*sc); im=poly((W,H),[px(i_)]); lay4(o,im,ins)
    lay4(o,im*poly((W,H),[px(back(loc(i_)*np.array([1.2,1])-np.array([0,sgn*h*.34])))]),low)
    if kind=='machine' and ln>60:
        for k,g_ in ((.22,1.5),(.47,.8),(.70,1.15)) if ln>130 else ((.38,1.1),(.66,.8)): z=line.at(np.array(u0+ln*k))+N*sgn*h*.46; e=np.linspace(0,2*np.pi,24); lay4(o,poly((W,H),[px(back(np.stack([np.cos(e)*h*.36*g_,np.sin(e)*h*.17*g_],1)+loc(z[None])))]),'#6f7d82' if g_>1 else '#8a5a3a')
def tidy4(p,least=700):
    n,cc,st,_=cv2.connectedComponentsWithStats((p[...,3]>100).astype(np.uint8),connectivity=8); k=np.isin(cc,[0]+[j for j in range(1,n) if st[j,4]>=least*SS*SS]); return p*k[...,None]
def two(who,pose,x,dy,s,ff,ro,at,ang,kind,up,lo=(0,0,0),least=.45,parts=None,tid=700,under=False):
    """a finished drawing in two pieces. at: a point of the cut, from the feet. up, lo: how far each piece has gone: along the cut, away from it, turned"""
    p=tint(warp(fig(who,pose),mat(((x+MG)*SS,f+dy*SS),s*Cam.K,WIN[who],ff,ro),(W,H))); D=np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))]); E=np.array([x+at[0],Cam.feet+dy+at[1]])+D*500; L=Line(E,ang,1000,1,.5); ds=L.dist(); A=p[...,3]/255
    low=tidy4(p*np.clip(-ds+.5,0,1)[...,None],tid); upp=tidy4(p*np.clip(ds+.5,0,1)[...,None],tid); o=[]
    for q,sg,mv in ((low,1,lo),(upp,-1,up)):
        uu=stretches(q[...,3]/255,L,2.5*sg,join=12,least=10) if sg>0 or under else []
        if not uu: g=np.clip(1-np.abs(ds-1.2*SS)/(1.4*SS),0,1)*(q[...,3]/255); q[...,:3]=q[...,:3]*(1-g[...,None])+rgb('#0c1016')*g[...,None]
        bg=max([b-a for a,b in uu]+[1])
        if parts:                                                                                      # cut the stretch where one thing ends and the next begins (x from the feet)
            for x0,x1,kd in parts:
                ua,ub=sorted(((E-[x+x0,E[1]])@D/D[0]**2*1.0 if 0 else (E[0]-x-x0)/D[0],(E[0]-x-x1)/D[0])); cc=[(max(a,ua),min(b,ub)) for a,b in uu if min(b,ub)-max(a,ua)>8]
                if cc: face4(q,L,min(v[0] for v in cc),max(v[1] for v in cc),kd,sg)
        else:
            for a,b in uu:
                if b-a>least*bg: face4(q,L,a,b,kind,sg)
        ys,xs=np.where(q[::4,::4,3]>100); pv=(xs.mean()*4,ys.mean()*4); d=L.D*mv[0]+L.N*mv[1]; o.append(turned(q,pv,d[0],d[1],mv[2]))
    return o[0],o[1]
def blob(x,y,w,h,seed,n=40,amp=.16):
    r=np.random.default_rng(seed); t=np.linspace(0,2*np.pi,n,endpoint=False); a=sum(r.uniform(-1,1)*np.sin(k*t+r.uniform(0,6))/k**.7 for k in range(2,7))*amp; q=np.stack([np.cos(t)*w*(1+a),np.sin(t)*h*(1+a)],1); return px(smooth(np.vstack([q,q[:1]]),5)+[x,y])
def pool(c,x,y,w,h,sd,man):
    paint(c,poly((W,H),[blob(x,y,w+2,h+1.5,sd)]),'#2c0509' if man else '#05070a'); full=poly((W,H),[blob(x,y,w,h,sd)]); paint(c,full,BL if man else OL); paint(c,poly((W,H),[blob(x+w*.08,y+h*.28,w*.86,h*.55,sd+9)])*full,BD if man else OD)
    t=np.linspace(0,1,20); paint(c,poly((W,H),[band(px(np.stack([x-w*.62+w*.5*t,np.full(20,y-h*.46)],1)),np.sin(t*np.pi)*1.1*SS)]),BB if man else OG)
def ribbon_(c,pts,w,man,seed=1,drops=4,thin=0):
    """one thrown ribbon, flat: thin where it comes from, a belly, a pointed end, and a few drops that ran ahead"""
    q=smooth(np.array(pts,float),16); t=np.linspace(0,1,len(q)); h=w*.5*np.sin(np.clip(.04+t*.96,0,1)**1.5*np.pi)**.9+.4; L,Dk=(BL,BD) if man else (OL,OD); ink='#2c0509' if man else '#05070a'
    n=np.stack([-np.gradient(q[:,1]),np.gradient(q[:,0])],1); n/=np.linalg.norm(n,axis=1)[:,None]; n*=np.sign(n[:,1:]+1e-6); paint(c,poly((W,H),[band(px(q),(h+1.5)*SS)]),ink); paint(c,poly((W,H),[band(px(q),h*SS)]),L); paint(c,poly((W,H),[band(px(q+n*(h*.5)[:,None]),h*.42*SS)]),Dk)
    r=np.random.default_rng(seed); d=q[-1]-q[-6]; d/=np.linalg.norm(d)
    for i in range(drops):
        p=q[-1]+d*(12+i*17+r.uniform(0,8))+n[-1]*r.normal(0,4); R=max(w*.26*(1-.17*i),1.5); tt=np.linspace(-1,1,20); hh=R*np.sqrt(np.clip(1-tt**2,0,1))*(1+.45*tt)*.8; z=p+d*(tt*R*1.7)[:,None]; paint(c,poly((W,H),[band(px(z),(hh+1.2)*SS)]),ink); paint(c,poly((W,H),[band(px(z),hh*SS)]),L)
def settle(p,rot,x,y):
    """turn a piece and lay it down: its left end at x, its lowest point at y"""
    ys,xs=np.where(p[::4,::4,3]>100); q=turned(p,(xs.mean()*4,ys.mean()*4),0,(Cam.feet-240+MG)-ys.mean()*4/SS,rot); ys,xs=np.where(q[...,3]>100); return trans(q,(x-(xs.min()/SS-MG),y-(ys.max()/SS-MG)))
def main():
    edge=int(f+46*Cam.Z/1.5*SS); src=np.zeros((H,W,4),np.float32)
    def put(p): 
        k=1-p[...,3:]/255; src[...]=src*k+p
    # still upright, only just parting: the archer
    lo,up=two('archer','draw_06',1236,-18,1.0,-1,0,(0,-117),11.9,'man',(50,9,5)); put(lo); put(up)
    # the walker: its legs still stand, the upper half goes over to the side
    lo,up=two('press','slam_00',952,-4,1.03,-1,0,(0,-196),11.9,'machine',(104,16,15)); put(lo); put(up)
    # the wire jack is down, in two
    lo,up=two('wire','death_03',646,12,1.04,-1,0,(-4,-40),78,'man',(4,20,6),(0,-16,-4),under=True); put(lo); put(up)
    # the technician: the lower half still kneels, the upper one lies beside it
    lo,up=two('tech','strike_00',384,-8,1.0,1,0,(-10,-168),11.9,'machine',(0,0,0),under=True); put(lo)
    put(settle(up,58,318,Cam.feet+20))
    # the riot shell is on his way down
    lo,up=two('riot','death_00',170,12,1.08,1,0,(0,-176),8,'man',(56,9,11),(0,0,-3),parts=[(-200,28,'man'),(30,200,'thing')]); put(lo); put(up)
    c,X,Y=plate(); r_,g_,b_=c[...,0],c[...,1],c[...,2]; hm=(np.clip((r_-b_*1.02-6)/26,0,1)*((X>1560)&(X<2520)&(Y<985)))[...,None]; c*=1-hm*np.array([.12,.17,.10],np.float32); del X,Y,r_,g_,b_,hm
    for x,y,w,h,sd,man in [(160,928,112,12,1,1),(400,926,112,12,2,0),(652,934,140,12,3,1),(984,932,150,13,5,0),(1246,916,96,10,4,1)]: pool(c,x,y,w,h,sd,man)
    HX=1668
    for x,w,dy in ((HX,76,20),(170,84,18),(392,86,-2),(646,110,16),(952,100,2),(1236,80,-12)): ground_shadow(c,x,Cam.feet+dy,w,5.5,.7,'#0b1420')
    # the drone comes down in two halves, its oil still hangs above it
    dl,du=two('drone','dash_00',716,-468,1.04,1,22,(0,-6),40,'machine',(34,44,-6),(-26,-40,10)); 
    for pts,w,sd in (([(676,470),(672,410),(680,344),(668,276)],15,3),([(752,360),(757,300),(750,236),(758,176)],12,6),([(704,440),(700,392),(706,350)],7,8)): ribbon_(c,pts,w,False,sd)
    put(dl); put(du)
    z=np.load('h_atk4_05.npz'); o=z['o'].astype(np.float32); M=mat(px((HX,Cam.feet+17)),1.3*Cam.K/U,z['anchor']); sc=1.3*Cam.K/U; oo=cv2.GaussianBlur(o,(0,0),.42/sc) if sc<.8 else o; put(tint(np.clip(cv2.warpAffine(oo,M,(W,H),flags=cv2.INTER_LINEAR),0,255)))
    mirror(c,src,edge,.66); over(c,src)
    r=np.random.default_rng(8); dd=np.array([-0.135,1.0]); dd/=np.linalg.norm(dd)
    for i in range(44):
        x=r.uniform(0,1960); y=r.uniform(-60,860); ln=r.uniform(60,190); t=np.linspace(0,1,14); w=r.uniform(1.6,3.0); paint(c,poly((W,H),[band(px(np.array([x,y])+dd*ln*t[:,None]),w*.5*SS*np.sin(t*np.pi)**.5)])*.7,'#bfdbe6')
    return c
if __name__=='__main__': out(main(),'b4.png',(1280,720))
