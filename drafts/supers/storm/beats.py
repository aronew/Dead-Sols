"""the four beats: python3 beats.py NUMBER WIDTH OUT"""
import sys; from stage import *
N=int(sys.argv[1]); W=int(sys.argv[2]) if len(sys.argv)>2 else 1280; OUT=sys.argv[3] if len(sys.argv)>3 else f'tmp/b{N}.png'
f=W/1280

def one():
    """in a bind: all of them round her, and her sash begins to rise"""
    s=Stage(W,(1440,890,1620),-2,16,bg=dusk((.74,.64,.88),violet=.30)); s.ax=(0,0)
    T=dict(tint=(.84,.76,.93))
    s.add(-9,lambda:redfloor(s,.0,.0,2.7,.46))
    stand(s,'press/windup_05',-4.72,-.30,sun=-22,dw=0,**T); stand(s,'riot/windup_03',-2.28,.12,sun=-25,**T)
    stand(s,'tech/windup_05',2.05,.10,True,sun=180,**T); stand(s,'wire/throw_01',3.75,-.25,True,sun=190,**T); stand(s,'archer/draw_05',5.45,.05,True,sun=190,**T)
    s.foe('drone/charge_01',.745,.20,.0,8,True,sun=175,dw=0,**T)
    stand(s,'hero/iai_00',0,.2,size=1.0,sun=-100,w=5,dw=0,lz=.2)
    fl=[(1.2,7,.62,.40,.05,.2,1,1),(4.5,13,.70,.52,-.06,.2,1,1),(6,12.5,.30,.24,.03,.10,1,.9),(12,20,.6,.4,.05,.2,1,1)]
    c=s.ribbon([(0,-.60,3.2,5.5,-.5,0),(1,-.30,2.4,4.3,-.1,0),(2,.10,1.7,3.1,0,0),(3,.45,1.2,2.1,0,0),(4,.68,.9,1.5,0,0)],([0,.05,.3,.6,.85,1],[.05,.7,1.15,.95,.45,.12]),([0,1],[.75,.45]),knot=s.knot(lift=-20),amp=.10,cut=(-.5,-.05),folds=[(4.2,1,.5,1.2,.3,.2,0),(9.5,0,.45,-1.2,.4,.22,0)],flows=fl)
    print('L',c.L[-1])
    hoop(s,0,.03,2.5,.43,-25,-165,.12,'b9a6dc',z=-.5); hoop(s,0,.0,2.7,.48,168,62,.15,'c9b8ea',z=.6)
    s.paint(); s.save(OUT,1280)


def two():
    """she turns on one foot: the sash snaps out flat and round like a blade, and everybody's feet leave the ground"""
    s=Stage(W,(1440,935,1560),3,11,bg=street(tiger=.62)); s.ax=(0,0)
    s.add(-9,lambda:redfloor(s,.05,-.02,3.1,.46))
    stand(s,'hero/atk3_05',0,.0,sun=95,w=7,dw=0,lz=.0); K,_=s.knot(back=(14,-14))
    fl=[(1.0,15,.70,.55,.05,.16,1,1),(8,31,.34,.44,-.05,.17,-1,1),(13,30,.80,.70,.02,.12,1,1),(27,42,.62,.45,.05,.2,1,1),(33,46,.2,.3,.0,.16,-1,.9)]
    c=s.ribbon([(0,-.70,5.9,2.0,0,0),(1,-.25,5.5,1.75,0,0),(2,.25,4.9,1.5,0,0),(3,.60,3.3,1.35,0,0),(4,.86,1.5,1.2,0,0),(5,1.0,.30,1.12,K[0],K[2])],([0,.03,.3,.62,.85,1],[.4,1.9,2.2,1.6,.7,.14]),([0,1],[1.40,1.40]),knot=None,amp=.03,flip=1,light=(.45,-.9,-.3),cut=(-9,-.05),nv=41,soft=4,flows=fl,folds=[],band=lambda q:.05+.03*np.sin(q*.5))
    edge(s,c,.10,.60,.62,lead=.42,out=.10)
    s.foe('press/stagger_01',.125,.44,-1.0,-24,size=1.0,sun=90,dw=0); s.foe('riot/death_00',.335,.315,-1.5,-44,sun=95)
    s.foe('drone/hurt_00',.500,.235,-2.0,30,True,sun=95,dw=0)
    s.foe('tech/stagger_00',.655,.20,-2.2,34,True,sun=100); s.foe('wire/death_01',.805,.150,-3.5,30,True,sun=105,tint=(.98,.9,1.02)); s.foe('archer/death_00',.930,.085,-5.5,48,True,sun=105,tint=(.98,.9,1.02))
    s.thing(.235,.13,-1.5,(60,20,-30),TILE,ROOF,1.0); s.lamp(.865,.42,-2.0,-24); s.thing(.735,.40,-2.0,(60,40,10),PLANK,WOOD,1.0)
    s.paint(); s.save(OUT,1280)


GOLD=('fff1bf','f3b84f','b5612a')
def three():
    """the last cut: down through the eye of the storm, and all of them fall apart at once"""
    s=Stage(W,(1440,811,1820),3,11,bg=street(tiger=.62)*.88); s.ax=(.2,0)
    s.add(-9,lambda:redfloor(s,.35,-.02,3.6,.44))
    stand(s,'hero/atk4_05',-.6,.6,sun=-60,red='ffe3a0',w=5,dw=0,lz=7); tip=s.px(s.J['tip'])
    s.ribbon([(0,2.10,5.4,12.6,.3,-.8),(1,1.60,4.3,10.0,.3,-.8),(2,1.10,3.4,7.6,.2,-.7),(3,.60,2.6,5.0,.1,-.6),(4,.10,2.1,3.0,-.3,-.4),(5,-.21,2.25,2.3,-.85,-.2)],([0,.2,.45,.7,.86,.95,1],[2.4,2.1,1.7,1.35,1.1,.85,.18]),([0,.88,.96,1],[.6,.6,-.3,-.6]),knot=s.knot(lift=24),bow=(.5,.7),amp=.10,flip=1,light=(-.25,-.80,-.55),cut=(.05,-.6),lay={-1:3.0})
    # the cut: from high above down to the tip of her blade
    T=tip/f; n=300; P0,P1,D=GOLD; s.OUT=bez(T,T+[270,-120],T+[455,-520],T+[-40,-850],n)*f; s.INN=bez(T,T+[165,-160],T+[290,-470],T+[-95,-790],n)*f
    s.add(6,lambda:sweep(s.can,s.cam.line,s.OUT,s.INN,[(-.62,-.50,.60,.42,.9,P0),(-.34,-.12,.74,.45,.9,P1),(0,.26,.84,.4,.9,P1),(.14,.52,1,.4,.8,P1),(.42,1,1,.3,.9,P0)],[(.52,.66,.16,.80,.030),(.30,.40,.22,.60,.022)],'f3b84f'))
    g=dict(red='ffd98a',w=12); m=dict(g)
    s.foe('press/stagger_00',.090,.205,-1.6,150,sun=0,dw=0,**g)
    s.split('riot/death_00',.158,.585,1.8,-34,(150,420),(505,300),(-.16,.42,-14),(.16,-.42,16),3.5,deep=.16,sun=0,up=(0,1),parts=[(0,.60,'flesh'),(.60,1,'shield')],**g)
    s.split('archer/death_00',.920,.655,2.2,28,(200,392),(440,368),(.05,.46,-16),(-.10,-.46,18),3.5,deep=.16,sun=180,up=(0,1),**g)
    s.split('wire/death_01',.880,.335,-1.2,-30,(180,330),(420,270),(-.05,.34,-12),(.16,-.30,14),3.5,deep=.16,sun=180,up=(0,1),**g)
    s.split('tech/hurt2_00',.945,.115,-2.4,-60,(300,420),(520,350),(.1,.44,-14),(-.1,-.44,16),3.5,stuff='metal',cables=2,sun=180,up=(0,1),**g)
    s.split('drone/dash_00',.300,.105,-.8,24,(205,90),(190,250),(-.36,.06,-16),(.36,-.02,18),3.5,stuff='metal',cables=2,sun=0,dw=0,up=(0,1),**g)
    s.add(7.1,lambda:contact(s.can,tip,14,W*.095))
    s.lamp(.300,.845,-.4,-24)
    s.paint(); s.save(OUT,1280)


def four():
    """quiet: what is left"""
    s=Stage(W,(1440,860,1900),0,16,bg=dusk((.96,.91,1.03))); s.ax=(0,0)
    n=dict(tint=(.92,.87,.98))
    stand(s,'press/rise_01',-6.3,-.20,**n)
    for x,z,rx,rz,c,sd in ((-3.75,.22,1.05,.17,'8f1620',1),(4.6,-.25,1.0,.15,'8f1620',2),(5.55,.22,.9,.15,'8f1620',3),(-6.3,.10,.9,.13,'15171d',4),(2.9,-.22,.8,.12,'15171d',5),(-2.2,-.40,.7,.11,'15171d',6)): s.add(-8.5,lambda x=x,z=z,rx=rx,rz=rz,c=c,sd=sd:pool(s,x,z,rx,rz,c,1,.35,sd))
    fallen(s,'riot/death_03',-4.25,.15,.70,.34,deep=.18,**n); fallen(s,'wire/death_03',5.35,-.30,.46,.30,True,deep=.18,**n); fallen(s,'archer/death_03',6.35,.18,.46,.30,True,deep=.18,**n)
    fallen(s,'tech/hurt_01',3.75,.05,.45,.72,False,slant=.1,horizontal=True,stuff='metal',turn=(-86,-93),up=(0,1),**n)
    fallen(s,'drone/idle_00',-3.0,-.42,.5,.5,slant=.3,stuff='metal',turn=(-24,30),up=(0,1),**n)
    s.add(-8.6,lambda:pool(s,-1.72,-.42,.9,.14,'f2a65a',.42)); s.lamp(.384,.787,-.5,78,.8,lz=-.5)
    stand(s,'hero/land_02',.35,.15,sun=-60,red='fffaea',w=4,dw=0); K,_=s.knot()
    path(s,[(-2.3,.06,.5),(-1.7,.10,.4),(-1.15,.42,.25),(-.7,.62,.1),K-np.array([.35,.16,0]),K],([0,.1,.5,.85,1],[.10,.34,.36,.22,.10]),([0,.35,1],[1.2,.5,.2]),z=.1,amp=.05,tail=.35)
    path(s,[K+np.array([-.55,-1.0,0]),K+np.array([-.42,-.6,0]),K+np.array([-.16,-.15,0]),K],([0,.2,1],[.24,.26,.09]),([0,1],[.2,.2]),z=.09,amp=.03,tail=.25)
    s.paint(); s.save(OUT,1280)
{1:one,2:two,3:three,4:four}[N]()
