"""beat 1: surrounded. Her hand is on the hilt, and a slit without colour opens through her, across the whole height"""
from scene import *
import key as Q
camera(1.30,150,930); f=Cam.FEET
NIGHT=np.array([.84,.88,.95],np.float32); WARM=rgb('#ff9d7c')
def tint(p,rims=True,rimc=WARM,side=-1,night=NIGHT):
    p=p.copy(); p[...,:3]*=night; A=p[...,3]/255
    if rims:
        w=2.4*SS*Cam.Z/1.2; r=np.clip(A-shift(A,side*w,w*.55),0,1); l=(p[...,:3]@np.array([.3,.59,.11],np.float32))/np.maximum(A,1e-3); r=(r*(l>30))[...,None]; p[...,:3]=p[...,:3]*(1-r*.85)+rimc*r*.85*A[...,None]
    return p
def body(who,pose,x,dy,s,ff,r,**k): return tint(warp(fig(who,pose),mat(((x+MG)*SS,f+dy*SS),s*Cam.K,WIN[who],ff,r),(W,H)),**k)
def mirror(c,src,edge,strength=.7,seed=4,k=2.6):
    r=np.random.default_rng(seed); y=int(f+3*SS)
    while y<edge-2*SS:
        u=(y-f)/(edge-f); th=min(int(r.integers(2,5)*SS),edge-2*SS-y); row=int(f-(y-f)*k-4*SS)
        if r.uniform()<.92-.35*u: st=np.roll(src[row],int(r.normal(0,2+7*u)*SS),0)[None]; a=st[...,3:]/255*strength; c[y:y+th]=c[y:y+th]*(1-a)+st[...,:3]*strength*.72
        y+=th+int(r.integers(1,3)*SS)
CREW=[('archer','draw_05',1716,-20,.97,-1,0),('press','windup_04',1500,-6,1.02,-1,0),('tech','windup_05',592,-12,.98,1,0),('drone','charge_01',676,-476,1.0,1,24),
      ('wire','hop_02',1304,-96,1.02,-1,-8),('riot','windup_04',346,16,1.08,1,0)]
HX,HS=930,1.27
def dim_holo(c,X,Y):
    """the big light picture steps back: darker, bluer"""
    r,g,b=c[...,0],c[...,1],c[...,2]; h=np.clip((r-b*1.02-6)/26,0,1)*((X>1560)&(X<2520)&(Y<985)); h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.2*SS)[...,None]
    c*=(1-h)+h*np.array([.60,.56,.72],np.float32); t=((X>420)&(X<960)&(Y<470))*np.clip((g-r-30)/40,0,1); c*=1-.38*t[...,None]
    c*=np.array([.86,.88,.93],np.float32); return c
def main():
    c,X,Y=plate(); c=dim_holo(c,X,Y); n0,X,Y=plate(calm=True); neg=tones(n0,X,Y,NEGB); del n0,X,Y
    edge=int(f+46*Cam.Z/1.5*SS); top=int(f-25*Cam.Z/1.5*SS)
    # who is there, in colour
    src=np.zeros((H,W,4),np.float32)
    for (a,b,x,dy,*q),w in zip(CREW,(66,92,90,0,42,84)):
        if w: ground_shadow(c,x,Cam.feet+(4 if a=='wire' else dy+5),w,5,.75,'#0b1420')
        p=body(a,b,x,dy,*q); src*=1-p[...,3:]/255; src+=p
    mirror(c,src,edge); over(c,src); del src
    # the same place without colour
    neg[top:edge]=neg[top:edge]*.35+rgb('#131b20')*.65; neg[edge:edge+3*SS]=rgb(PAPER); neg[edge+3*SS:edge+7*SS]=rgb(INK)
    r=np.random.default_rng(5); d=np.array([-0.135,1.0]); d/=np.linalg.norm(d)
    for i in range(46):
        big=i<8; q0=np.array([r.uniform(760,1720),r.uniform(-30,840)]); ln=r.uniform(70,120) if big else r.uniform(24,60); w=r.uniform(3.4,4.6) if big else r.uniform(1.6,2.6); t=np.linspace(0,1,14)
        paint(neg,poly((W,H),[band(px(q0+d*ln*t[:,None]),w*.5*SS*np.sin(t**1.6*np.pi)**.8)]),'#ffffff')
    for a,b,x,dy,s,ff,ro in CREW:
        p=dict(NEG)
        if a!='drone': p[5]=p[3] if a=='wire' else p[7]; p[6]=p[4]
        rg,A,_=figure(fig(a,b),mat(((x+MG)*SS,f+dy*SS),s*Cam.K,WIN[a],ff,ro),(W,H),p); rr=np.clip(A-shift(A,3.4*SS,3.4*SS),0,1)[...,None]; rg=rg*(1-rr)+rr*rgb(PAPER); neg=neg*(1-A[...,None])+rg*A[...,None]
    # the slit
    L0,L1=(np.array([726.,1000.]),np.array([1010.,-70.])),(np.array([1118.,1000.]),np.array([1700.,-70.]))
    ext=lambda s,t:s[0]+(s[1]-s[0])*t; q=np.array([ext(L0,-.2),ext(L0,1.05),ext(L1,1.05),ext(L1,-.2)]); D=poly((W,H),[px(q)])
    # the lower end does not go under the floor's edge: there it runs out in two points
    c=c*(1-D[...,None])+neg*D[...,None]
    def edge_(s,t0,t1,w,pk,cl,off=0,back=1.5):
        t=np.linspace(0,1,160); p=ext(s,t0)+(ext(s,t1)-ext(s,t0))*t[:,None]; a=np.clip(np.where(t<pk,t/pk,(1-t)/(1-pk)),0,1); dd=(s[1]-s[0])/np.linalg.norm(s[1]-s[0]); n=np.array([-dd[1],dd[0]]); h=w*.5*np.sin(a*np.pi/2)**1.1
        if back: paint(c,poly((W,H),[band(px(p+n*off),(h+back)*SS)]),INK)
        paint(c,poly((W,H),[band(px(p+n*off),h*SS)]),cl)
    edge_(L0,-.13,1.08,17,.24,'#ffffff'); edge_(L1,-.13,1.08,12,.30,'#ffffff'); edge_(L1,.02,.80,5,.35,RED,-15)
    # she
    ground_shadow(c,HX+28,Cam.feet+21,132,8); z,A=Q.her(c,'h_atk1_00.npz',(HX+22,Cam.feet+18),HS); c=z
    return c
if __name__=='__main__': out(main(),'b1.png',(1280,720))
