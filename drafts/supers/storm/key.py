"""key.png: the storm is one ribbon that starts at her waist, goes once round the street and climbs out of the picture. She cuts in its eye."""
import sys; from stage import *
W=int(sys.argv[1]) if len(sys.argv)>1 else 1920; OUT=sys.argv[2] if len(sys.argv)>2 else 'tmp/key.png'; ONLY=sys.argv[3] if len(sys.argv)>3 else ''
s=Stage(W,(1480,805,2000),-6,11,bg=wetfloor(street(tiger=.62)))
if ONLY=='black': s.can[:]=235
f=W/1920
s.her('rush_02',.500,.425,3.0,30,rims=(),draw=False); tip,hips,hand=[s.px(s.J[k]) for k in ('tip','hips','hand')]
# ---- the ribbon, from its upper end down to her waist: (step, turns round the middle, radius, height, middle x, middle z)
flow=[(1.0,13,.25,.40,.05,.14,1,1),(5,17,.72,.60,-.08,.13,-1,1),(14,24,.40,.22,.05,.12,1,1),(19,25,.70,.72,.04,.12,-1,.9),
  (25,44,.62,.44,.14,.15,1,1),(27.5,40,.24,.16,.08,.09,1,1),(38.6,53.5,.90,.80,-.10,.10,-1,1),(43.5,54.2,.52,.60,-.10,.12,-1,1),(24.5,31,.46,.40,-.05,.08,-1,.9),(48,53,.5,.5,.10,.16,1,.9)]
C=s.ribbon([(0,1.30,5.6,11.4,.2,0),(1,1.05,5.6,10.2,.2,0),(2,.75,5.7,8.4,.2,0),(3,.5,5.6,6.9,.2,0),(4,.25,5.5,4.1,.2,0),(5,0,4.9,1.35,.2,0),(6,-.25,4.5,2.6,.2,.6),(7,-.335,3.6,4.0,.2,2.4)],
  ([0,.3,.6,.8,.90,.96,1],[2.0,1.7,2.0,1.6,.95,.55,.18]),([0,.905,.955,1],[.6,.6,.6+math.pi*.86,.6+math.pi]),knot=s.knot(lift=14),flip=1,lay={-1:2.6},soft=90,
  light=(-.25,-.80,-.55),cut=(.05,-.75),flows=flow,folds=[(6.5,1,.5,1.6,.4,.22,0),(20.5,0,.42,-1.8,.6,.25,0),(28,1,.42,2.2,-.4,.30,0),(34,0,.36,-1.9,.5,.28,0),(41,1,.5,1.3,.3,.2,0)],band=lambda q:.03+0*q,amp=.08)
print('L',C.L[-1],[round(float(C.L[int(a*(C.n-1))]),1) for a,_,_ in s.arc])
if ONLY!='black':
    e=lit(hero('rush_02')[0],30-6,False,(1,1,1),((95,'ff5b43',4.5),),(95,(.84,.78,.92),18)); M=s.M; s.add(3.05,lambda:put(s.can,e,M))
    # ---- the way of the blade: a point at the tip, opening up behind her
    n=300; q=np.linspace(0,1,n); O=ell(tip/f+[-478,20],492,420,8,-9,-186,n)*f; s.OUT=O=O+(tip-O[0])*(1-q)[:,None]**2
    T=tip/f; s.INN=bez(T,T+[-150,75],T+[-520,190],T+[-810,-70],n)*f
    P1,P2,C1='a9dccd','7cc2b8','fffaea'
    s.add(2.4,lambda:sweep(s.can,s.cam.line,s.OUT,s.INN,[(0,.13,.64,.34,.9,P2),(.05,.22,.78,.34,.8,P1),(.16,.34,.72,.30,.8,P1),(.28,.46,.92,.34,.7,P1),(.42,.60,.82,.3,.8,P1),(.56,.70,1.0,.3,.8,P1),(.66,.86,.90,.3,.8,C1),(.78,1,1.0,.45,.9,C1)],
        [(.60,.50,.05,.27,.026),(.76,.74,.18,.80,.022),(.38,.34,.36,.66,.018)]))
    # ---- the others
    s.foe('press/stagger_00',.905,.905,3.0,-58,size=1.32,lz=9,sun=200,dw=0,w=13)
    s.foe('riot/death_00',.088,.42,.9,-150,sun=75,extra=((-5,'9fdccb',5),))
    s.split('tech/stagger_00',.752,.50,2.0,-14,(240,328),(450,445),(.02,.42,-20),(.10,-.42,30),5.2,stuff='metal',up=(0,1),sun=100,seed=3,cables=2)
    s.foe('archer/death_01',.612,.070,-9.0,-95,sun=100); s.foe('wire/death_01',.835,.135,-2.2,-35,sun=110)
    s.split('drone/idle_00',.225,.135,1.0,-30,(150,95),(230,240),(-.42,.10,-20),(.40,-.10,14),1.95,size=1.1,stuff='metal',up=(0,1),sun=100,cables=2,dw=0)
    s.add(5.3,lambda:contact(s.can,tip,26,W*.11))
    s.lamp(.35,.70,2.0,-24)
    s.thing(.735,.055,-5,(50,-30,-15),TILE,ROOF,1.1); s.thing(.095,.72,2.6,(40,25,52),PLANK,WOOD,1.0)
    s.wind(-4.0,[(.62,.33,6.9,9.4,7.0,.20)],'8f7fc4',ink=.6); s.wind(5.5,[(-.36,-.06,6.3,2.6,.2,.20)],'a99ad8',ink=.6)
s.paint(); s.save(OUT,1920 if W>=1920 else W)
