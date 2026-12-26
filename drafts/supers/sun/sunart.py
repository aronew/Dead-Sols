"""The black sun: disc, rim, tongues, the arms of the whirl. All flat shapes, turning clockwise into the rim."""
from lib import *
DEEP,RUST,GOLD,PALE,WHITE='#7a2c1c','#c4531d','#f2a127','#ffd36b','#fff4d6'
ROLL,ASP=-.30,.86
class Whirl:
    def __init__(s,x,y,R): s.x,s.y,s.R=x,y,R
    def pt(s,rho,th,asp=None):
        """a point of the whirl; near the rim it is a circle, further out a tilted oval"""
        a=1-(1-(asp or ASP))*min(1,max(0,(rho-1)/.8)); u=np.array([math.cos(th-ROLL),a*math.sin(th-ROLL)])*rho*s.R
        return np.array([s.x,s.y])+rot(u,ROLL)
    def size(s,rho): return .30*rho**1.25
    def path(s,t1,r1,turn,r0,n=70):
        """ends at angle t1, radius r1; came from r0, 'turn' radians earlier"""
        u=np.linspace(0,1,n); return np.array([s.pt(r0*(r1/r0)**(v**.9),t1-turn*(1-v)) for v in u])
    def stream(s,t1,r1,turn,r0,wid,a=.6,p=.8,n=70):
        c=s.path(t1,r1,turn,r0,n); u=np.linspace(0,1,n); rh=np.array([r0*(r1/r0)**(v**.9) for v in u])
        return ribbon(c,wid*rh*s.R*taper(n,a,p))
    def polar(s,q,n=12): return Polygon(spline([s.pt(r,t) for t,r in q],n)).buffer(0)
    def tongue(s,t,w,h,b=.45,bend=0.,q=1.0):
        """base ends at t, leans back against the turn; w how far back the tip lies, h how high"""
        H=h*q; B=b*(.55+.45*q); W=w*(.6+.4*q)
        out=[(t+.10,.955),(t-.02*w,1+.10*H),(t-.22*W,1+(.42+bend)*H),(t-.58*W,1+(.80+bend*.6)*H),(t-W,1+H)]
        inn=[(t-W*.70,1+(.60+bend*.8)*H),(t-W*.52-.1*B,1+(.30+bend*.5)*H),(t-W*.45-.45*B,1+.10*H),(t-W*.45-B,.955)]
        a=spline([s.pt(r,x) for x,r in out],12); c=spline([s.pt(r,x) for x,r in inn],12)
        rim=[s.pt(.955,x) for x in np.linspace(inn[-1][0],out[0][0],16)]
        return Polygon(np.vstack([a,c,rim])).buffer(0)
    def disc(s,f=1.,n=128): return Point(s.x,s.y).buffer(s.R*f,n)
    def loop(s,t0,t1,h,w0,w1,lean=0.):
        """a loop of fire that leaves the rim and falls back to it"""
        n=60; u=np.linspace(0,1,n); c=[s.pt(.97+h*math.sin(math.pi*v)**.8,t0+(t1-t0)*v+lean*math.sin(math.pi*v)) for v in u]
        w=s.R*(w0+(w1-w0)*np.abs(2*u-1)**1.6); return ribbon(c,w)
    def drop(s,t,r,L,w):
        c=s.path(t,r,L,r*(1+.35*L),24); return ribbon(c,s.R*w*taper(24,.72,.7))
def hump(x,a,b):
    """a smooth swelling from 0 to 0, 1 at its highest, which lies at a/(a+b)"""
    x=np.clip(x,0,1); m=a/(a+b); return (x**a*(1-x)**b)/(m**a*(1-m)**b)
def flame(w,t,W,h,b,s=1.,k=1.,lead=.34,curl=1.6,wave=.05,n=220,sink=0.):
    """one tongue: a crescent that hugs the rim, peels off it against the turn and ends in one point. s how far along it reaches, k how
    broad: the hotter tones are the same tongue, shorter and slimmer, so they always lie inside the colder one"""
    u=np.linspace(-lead,s,n); x=(u+lead)/(s+lead); wd=2*b*k*w.R*hump(x,.85,1.25); c=[]
    for v in u:
        q=max(v,0); r=1-sink*max(0,1-(v+lead)/(lead+.35))+h*q**curl*(1-.20*max(q-.55,0)**1.5/.45)+h*wave*math.sin(q*7.5)*q; c.append(w.pt(r-(1-k)*b*.16*(1-q),t-W*v))
    return ribbon(c,wd)
BIG=[(-1.98,1.42,.84,.27),(-.36,1.55,.95,.29),(.86,1.22,.72,.225),(2.42,1.42,.62,.235)]
SMALL=[(.10,.66,.32,.10),(3.06,.62,.30,.10)]
def corona2(p,w,big=BIG,small=SMALL,clip=None,cut=None,grow=1.,rim=(1.075,1.05,1.032,1.018)):
    """the rim and its few huge tongues, one point each"""
    al=[(t,W,h*grow,b) for t,W,h,b in big+small]
    for s,k,r,c in ((1.,1.,rim[0],None),(1.,1.,rim[0],RUST),(.86,.74,rim[1],GOLD),(.64,.50,rim[2],PALE),(.40,.30,rim[3],WHITE)):
        g=unary_union([flame(w,t,W,h,b,s,k) for t,W,h,b in al]+[w.disc(r)]).buffer(0)
        if c is None: p.fill(g.buffer(1.1),'#4a1a18',clip=clip,cut=cut)
        else: p.fill(g,c,clip=clip,cut=cut)
def crescent(p,w,t1,r1,turn,r0,wid,cols,a=.35,b=1.35,edge=(.07,.42),clip=None,n=220,wave=0.,slit=.14,at=.06):
    """a gust: broad where it comes in at the edge of the picture, thin where it goes under the rim; flat, one lit edge towards the sun"""
    u=np.linspace(0,1,n); rh=r0*(r1/r0)**(u**.9); c=np.array([w.pt(r+wave*math.sin(v*6.5)*(1-v),t1-turn*(1-v)) for v,r in zip(u,rh)]); ww=wid*w.R*hump(u,a,b)
    g=ribbon(c,ww); t=np.gradient(c,axis=0); nn=np.stack([-t[:,1],t[:,0]],1); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    if slit: 
        p.fill(g,'#1e2750',clip=clip); q=c+nn*(ww*at)[:,None]; m=u<.62; g=g.difference(ribbon(q[m],(ww*slit*(1-u/.62)**.8)[m]+.01)).buffer(0)
    p.fill(g.buffer(1.),cols[0],clip=clip); p.fill(g,cols[1],clip=clip)
    if len(cols)>2:
        t=np.gradient(c,axis=0); nn=np.stack([-t[:,1],t[:,0]],1); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
        s=np.sign(((np.array([w.x,w.y])-c)*nn).sum(1))[:,None]; f=edge[0]+(edge[1]-edge[0])*u**1.6
        o=c+nn*s*(ww*.5)[:,None]; i=c+nn*s*(ww*(.5-f))[:,None]
        z=unary_union([(lambda q:q if q.is_valid else q.buffer(0))(Polygon([o[j],o[j+1],i[j+1],i[j]])) for j in range(n-1)]).buffer(.2); p.fill(z.intersection(g),cols[2],clip=clip)
    return g
T=[ # t, w, h, base, bend : a few huge ones, some small, no two alike
 (-2.05,1.05,.78,.55,.10),(-.55,1.25,1.02,.62,.06),(.95,.80,.46,.42,.12),(2.15,1.00,.66,.50,.05),(3.05,.62,.34,.34,.14)]
S=[(-1.28,.40,.26,.20,.1),(.28,.42,.24,.22,.1),(1.52,.34,.17,.18,.1),(2.62,.30,.16,.16,.1),(-2.75,.34,.20,.18,.1)]
def corona(p,w,clip=None,cut=None,grow=1.,loop=False):
    big=[w.tongue(t,a,h*grow,b,c) for t,a,h,b,c in T]; sm=[w.tongue(t,a,h*grow,b,c) for t,a,h,b,c in S]
    lp=w.loop(1.60,2.32,.42*grow,.028,.075,-.05) if loop else w.disc(1.02)
    out=unary_union(big+sm+[w.disc(1.075)])
    p.fill(unary_union([out,lp]).buffer(.9),'#4a1a18',clip=clip,cut=cut)
    p.fill(unary_union([out,lp]),RUST,clip=clip,cut=cut)
    mid=unary_union([w.tongue(t-.02,a,h*grow,b*.86,c-.03,.74) for t,a,h,b,c in T]+[w.tongue(t-.01,a,h*grow,b*.8,c-.02,.68) for t,a,h,b,c in S]+[w.disc(1.05),lp.buffer(-1.6)])
    p.fill(mid,GOLD,clip=clip,cut=cut)
    hot=unary_union([w.tongue(t-.03,a,h*grow,b*.66,c-.05,.46) for t,a,h,b,c in T]+[w.tongue(t-.02,a,h*grow,b*.6,c-.04,.38) for t,a,h,b,c in S]+[w.disc(1.032)])
    p.fill(hot,PALE,clip=clip,cut=cut)
    core=unary_union([w.tongue(t-.035,a,h*grow,b*.42,c-.06,.24) for t,a,h,b,c in T]+[w.disc(1.018)])
    p.fill(core,WHITE,clip=clip,cut=cut)
    for t,r,L,q in ((-1.95-1.15,1.92,.20,.030),(-.55-1.42,2.12,.26,.034),(-.55-1.62,2.22,.12,.016),(2.15-1.12,1.76,.18,.026),(.95-.95,1.56,.14,.02)):
        d=w.drop(t,r*(1 if grow==1 else 1+(r-1)*(grow-1)/r),L,q); p.fill(d.buffer(1),'#4a1a18',clip=clip,cut=cut); p.fill(d,GOLD,clip=clip,cut=cut)
def disc(p,w):
    p.fill(w.disc(1.0),'#040308')
if __name__=='__main__':
    p=Pic(1100,1000,1,'#1d2546'); w=Whirl(550,500,250)
    for t,c in ((0.3,'#28335a'),(2.3,'#2f3c68'),(4.4,'#28335a')): p.fill(w.stream(t,1.0,4.6,4.4,.62),c)
    corona(p,w); disc(p,w); p.out('w/corona.png')
