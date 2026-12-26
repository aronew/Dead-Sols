"""beat 2: everything stands still, and one red brush stroke runs through one after the other"""
from scene import *
import key as Q
camera(1.42,600,905); f=Cam.FEET
CREW=[('archer','draw_06',1186,-20,.97,-1,0),('tech','strike_00',410,-150,.98,1,2),('drone','dash_00',800,-520,1.0,1,8),
      ('press','slam_00',968,-5,1.02,-1,0),('wire','kick_02',716,-108,1.02,-1,-14),('riot','strike_00',182,17,1.08,1,0)]
HER=(1500,Cam.feet+18)
# her way: corner after corner; how wide in the middle, how much it bows, whether it passes before the bodies
G=[(486,934),(38,640),(1010,214),(560,884),(1392,430),(1046,944),(1352,884)]
WD=[(20,-.035,1,.52),(13,.02,0,.5),(28,.03,1,.36),(62,-.03,1,.52),(15,.02,0,.5),(42,-.05,1,.56)]
def run(i,c,mask=None):
    """one run of the brush: needle thin where it turns, heavy between, a few hairs of the brush that came loose"""
    w,bow,_,pk=WD[i]; p,q=np.array(G[i],float),np.array(G[i+1],float); d=q-p; L=np.linalg.norm(d); d/=L; n=np.array([-d[1],d[0]])
    p,q=p-d*10,q+d*10; t=np.linspace(0,1,200); a=np.where(t<pk,t/pk,(1-t)/(1-pk)); s=np.sin(np.clip(a,0,1)*np.pi/2)
    m=p+(q-p)*t[:,None]+n*(4*bow*L*t*(1-t))[:,None]; r=np.random.default_rng(40+i); h=w*.5*s**1.75*(1+.05*np.sin(t*23+i)*s)+.45
    lay=lambda b,cl: paint(c,poly((W,H),[px(b)])*(1 if mask is None else mask),cl)
    lay(band(m,h+2.0),INK)
    if w>30:                                                                                           # hairs that ran beside it
        for k in range(3):
            t0,t1=sorted(r.uniform(.18,.92,2)); t1=max(t1,t0+.26); t1=min(t1,.97); j=(t>=t0)&(t<=t1); u=np.linspace(0,1,j.sum()); sd=(-1,1,1)[k]; o=sd*(h[j]+w*(.09+.07*k)+2); lay(band(m[j]+n*o[:,None],w*.030*(1.2-.25*k)*np.sin(u*np.pi)+.2),RED)
    lay(band(m,h),RED)
    if w>30:                                                                                           # dry places in the stroke, where the bristles parted
        for k,(t0,t1,o,ww) in enumerate(((.50,.93,.34,.050),(.60,.97,-.10,.034),(.70,.90,.62,.028),(.10,.30,-.42,.03))):
            j=(t>=t0)&(t<=t1); u=np.linspace(0,1,j.sum()); lay(band(m[j]+n*(h[j]*o)[:,None],np.minimum(w*ww*np.sin(u**.7*np.pi)**1.0,h[j]*.4)),INK)
def main():
    b,X,Y=plate(calm=True); c=tones(b,X,Y,NEGB); del b,X,Y
    edge=int(f+46*Cam.Z/1.5*SS); top=int(f-25*Cam.Z/1.5*SS); c[top:edge]=c[top:edge]*.35+rgb('#131b20')*.65
    r=np.random.default_rng(21); dd=np.array([-0.135,1.0]); dd/=np.linalg.norm(dd)
    for i in range(78):
        big=i<10; q0=np.array([r.uniform(0,1920),r.uniform(-30,800)]); ln=r.uniform(80,125) if big else r.uniform(24,62); w=r.uniform(3,4.2) if big else r.uniform(1.5,2.4); t=np.linspace(0,1,14); paint(c,poly((W,H),[band(px(q0+dd*ln*t[:,None]),w*.5*SS*np.sin(t**1.6*np.pi)**.8)]),'#dfe6e2')
    for i in range(6):
        if not WD[i][2]: run(i,c)
    for (a,b,x,dy,*_),w in zip(CREW,(82,60,0,116,54,104)):
        if w: ground_shadow(c,x,Cam.feet+(5 if a in('wire','tech') else dy+6),w,5 if a in('wire','tech') else 7)
    for a,b,x,dy,s,ff,ro in CREW:
        p=dict(NEG)
        if a!='drone': p[5]=p[3] if a=='wire' else p[7]; p[6]=p[4]
        rg,A,_=figure(fig(a,b),mat(((x+MG)*SS,f+dy*SS),s*Cam.K,WIN[a],ff,ro),(W,H),p); rr=np.clip(A-shift(A,3.8*SS,3.8*SS),0,1)[...,None]; rg=rg*(1-rr)+rr*rgb(PAPER); c=c*(1-A[...,None])+rg*A[...,None]
    for i in range(6):
        if WD[i][2]: run(i,c)
    # the wet floor gives back what is red and what is pale
    Q.Cam=Cam; Q.wet(c,Cam.FEET+4*SS,edge,7,7,reach=.8,pale='#8d9892')
    c[edge:edge+3*SS]=rgb(PAPER); c[edge+3*SS:edge+7*SS]=rgb(INK)
    ground_shadow(c,HER[0]+10,Cam.feet+21,176,8); c,A=Q.her(c,'h_rush_02.npz',HER,1.32)
    return c
if __name__=='__main__': out(main(),'b2.png',(1280,720))
