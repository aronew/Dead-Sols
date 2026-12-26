"""beat 3, the cut-in: the last of the steel above the mouth of the scabbard, and all of them in it, already in two"""
import key as Q
from scene import *
FW,FH=3840,2160; F=1.5; TH=np.deg2rad(9.0); CO,SI=np.cos(TH),np.sin(TH); C0=np.array([1322.,748.])
def T(p):
    p=np.asarray(p,float); return (np.stack([p[...,0]*CO-p[...,1]*SI,p[...,0]*SI+p[...,1]*CO],-1)+C0)*F
def pm(q): return poly((FW,FH),[q])
def ell(cx,cy,rx,ry,a0=0,a1=360,n=140): t=np.radians(np.linspace(a0,a1,n)); return np.stack([cx+rx*np.cos(t),cy+ry*np.sin(t)],1)
c=np.zeros((FH,FW,3),np.float32); c[:]=rgb(INK); LW=6.2
def line(q,w=LW,col=INK,closed=False,m=None):
    b=np.zeros((FH,FW),np.uint8); cv2.polylines(b,[np.round(T(q)*16).astype(np.int32)],closed,255,max(1,int(round(w))),cv2.LINE_AA,4); k=b/255.; paint(c,k if m is None else k*m,col)
def shape(q,col,ink=True,w=LW,clip=None):
    m=pm(T(q)); m=m if clip is None else m*clip; paint(c,m,col)
    if ink: line(q,w,INK,True)
    return m
def sliv(p,q,w,col='#ffffff',peak=.6,m=None):
    p,q=np.array(p,float),np.array(q,float); t=np.linspace(0,1,70); a=np.where(t<peak,t/peak,(1-t)/(1-peak)); h=w*.5*np.sin(a*np.pi/2)**1.2; k=pm(T(band(p+(q-p)*t[:,None],h))); paint(c,k if m is None else k*m,col)
def path(pts,closed=True,n=12):
    """a drawn contour: smooth from corner to corner. A point with a third number is a corner"""
    P=[np.array(p[:2],float) for p in pts]; C=[len(p)>2 for p in pts]
    if closed and any(C): k=C.index(True); P=P[k:]+P[:k]+[P[k]]; C=C[k:]+C[:k]+[True]
    elif closed: return smooth(np.vstack([P,P[:1]]),n)
    o=[]; s=0
    for i in range(1,len(P)):
        if C[i] or i==len(P)-1: g=np.array(P[s:i+1]); o.append(smooth(g,n) if len(g)>2 else g); s=i
    return np.vstack(o)
def stroke(pts,w,col=INK,m=None,p=.8):
    """a pen stroke, thin at both ends"""
    q=smooth(np.array(pts,float),14); t=np.linspace(0,1,len(q)); k=pm(T(band(q,w*.5*np.sin(np.clip(t,0.02,.98)*np.pi)**p))); paint(c,k if m is None else k*m,col)
# ---------------------------------------------------------------- the night behind: still rain
for x,y,ln,w in [(-880,-640,210,9),(-300,-700,150,7),(250,-560,260,11),(620,-700,170,7),(1010,-470,240,10),(-140,500,230,9),(330,520,180,8),(560,380,300,12),(1050,560,220,9),(-460,590,150,6),(1190,330,150,6)]: sliv((x+ln*.24,y),(x-ln*.05,y+ln),w,'#cfd6d1',.7)
# the sash at her waist, two folds
s1=[(-1500,60,1),(-1230,190),(-1010,360),(-850,600),(-770,930,1),(-1500,930,1)]; q=path(s1); paint(c,pm(T(q)),RED); line(q,LW+1,INK,True)
q=path([(-1500,330,1),(-1290,440),(-1130,620),(-1050,930,1),(-1500,930,1)]); paint(c,pm(T(q)),REDD); stroke([[-1500,322],[-1290,432],[-1130,612],[-1046,930]],8); stroke([[-1010,520],[-930,640],[-890,800]],7)
# ---------------------------------------------------------------- scabbard
sc=np.array([[-1800,-300],[-600,-300],[-600,300],[-1800,300]]); shape(sc,'#1a2228'); paint(c,pm(T(np.array([[-1800,40],[-600,40],[-600,300],[-1800,300]]))),'#0c1115')
sliv((-1790,-196),(-640,-186),40,PAPER,.42); sliv((-1500,-146),(-840,-140),9,PAPER,.5); sliv((-1690,250),(-640,254),11,'#4d5a5d',.4)
MX=-440                                                                                                # the mouth
colr=np.vstack([[[MX-165,-326]],ell(MX,0,64,326,-90,90),[[MX-165,326]],ell(MX-165,0,64,326,90,-90)[1:-1]]); shape(colr,PAPER); mk=pm(T(colr))
for y0,y1,cl in ((60,400,'#a3aba4'),(212,400,'#4d5a5d')): paint(c,pm(T(np.array([[MX-260,y0],[MX+100,y0],[MX+100,y1],[MX-260,y1]])))*mk,cl)
line(ell(MX-98,0,64,326,-90,90),LW*.7); line(colr,LW,INK,True); shape(ell(MX,0,64,326),'#d9d6ca'); shape(ell(MX+4,0,50,286),INK)
# ---------------------------------------------------------------- steel: it has a curve, a ridge, a calm temper line
X0,X1=MX-2,640; sag=lambda x:21*((np.asarray(x,float)-60)/600)**2-9                                    # both ends lower than the middle
TOP,RID,BOT=-226,-96,212
def rail(y,x0=X0,x1=X1,n=80): x=np.linspace(x0,x1,n); return np.stack([x,y+sag(x)],1)
def strip(a,b): return np.vstack([rail(a),rail(b)[::-1]])
left=pm(T(ell(MX+4,0,50,286))); right=pm(T(np.array([[MX+4,-900],[1500,-900],[1500,900],[MX+4,900]]))); inside=np.maximum(left,right)
mb=pm(T(strip(TOP,BOT)))*inside; paint(c,mb,'#e6e1d3'); top=pm(T(strip(TOP,RID)))*inside; paint(c,top,'#97a09b')
def mirrored():
    """the key picture's crowd, cut, seen from the other side: ink on steel"""
    camera(1.55,640,880); m=np.zeros((H,W,3),np.float32); m[:]=rgb('#e6e1d3'); R=Q.RED_; dr,db,dw=R.dist(),Q.BLK.dist(),Q.WHI.dist()
    fl=(np.mgrid[0:H,0:W][0]>Cam.FEET+4*SS); m[fl]=rgb('#c3c4b8'); paint(m,R.band(6),RED)
    pal={0:INK,1:'#1a2126',3:'#f3ede0',4:'#a7aca2',5:RED,6:REDD,7:'#46545a'}
    for a,b,x,dy,s,f,rot,man in Q.CREW:
        p=dict(pal); 
        if a!='drone': p[5]=p[3] if a=='wire' else p[7]; p[6]=p[1]
        rg,A,_=figure(fig(a,b),mat(((x+MG)*SS,Cam.FEET+dy*SS),s*Cam.K,WIN[a],f,rot),(W,H),p); L,sl,gap=Q.CUTS[a][0]; ds={id(R):dr,id(Q.BLK):db,id(Q.WHI):dw}[id(L)]
        lo=np.clip(-ds-8*SS+.5,0,1)*A; hi=np.clip(ds+.5,0,1)*A; over(m,rgba(rg,lo)); over(m,trans(rgba(rg,hi),L.D*sl*1.25+L.N*12))
    return m
def reflect(mask,x_shift,y_shift,sx,sy,shear,mul=1.,add=None):
    """lay the mirrored picture along the steel: squeezed, leaning, following its curve"""
    yy,xx=np.mgrid[0:FH,0:FW].astype(np.float32); u=xx/F-C0[0]; v=yy/F-C0[1]; lx=u*CO+v*SI; ly=-u*SI+v*CO-sag(u*CO+v*SI).astype(np.float32)
    px_=(X1-(lx+shear*ly)-x_shift)/sx; py_=(ly-RID-y_shift)/sy                                            # px_ in the key picture, flipped
    q=cv2.remap(MIR,((px_+MG)*SS).astype(np.float32),((py_+MG)*SS).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); k=mask[...,None]
    global c; c=c*(1-k)+(q*mul)*k
MIR=cv2.GaussianBlur(mirrored(),(0,0),.8*SS)
reflect(np.clip(mb-top,0,1),34,-.565*402,.80,.565,.30); reflect(top,74,-.44*545,.80,.44,.55,.66)
# temper line: long quiet waves of different length; the edge below it is white
xs=np.linspace(X0-60,X1,260); hy=158+9*np.sin(xs*.0125+.6)+5*np.sin(xs*.031+2)+sag(xs); e=np.vstack([np.stack([xs,hy],1),rail(BOT+8,X0-60)[::-1]]); km=pm(T(e))*mb; paint(c,km,'#ffffff'); line(np.stack([xs,hy],1),3.4,'#8d9892',m=mb)
line(rail(RID),LW*.8,INK,m=mb); line(rail(RID+9),4.2,'#ffffff',m=mb)
# one hard light across the steel, and a thin one beside it
for a,w,cl in ((236,74,'#ffffff'),(172,15,'#ffffff')):
    k=pm(T(np.array([[a-70,TOP-40],[a-70+w,TOP-40],[a+w*.86-190,BOT+60],[a-190,BOT+60]])))*mb; paint(c,k,cl)
line(rail(RID),LW*.8,INK,m=mb)
line(rail(TOP),LW,INK,m=inside); line(rail(BOT),LW,INK,m=inside)
# ---------------------------------------------------------------- collar, guard, grip
dx=-60; o=sag(X1)-10
hb=np.array([[560,-246+o],[708,-244+o],[708,240+o],[560,236+o]]); shape(hb,'#d8d3c4'); paint(c,pm(T(np.array([[560,60],[708,60],[708,240+o],[560,236+o]]))),'#8f978f'); line(hb,LW,INK,True); sliv((590,-222+o),(590,40),10,'#ffffff',.3)
gx,rx,ry,th=798,118,602,78
gb=np.vstack([ell(gx-th,0,rx,ry,90,270),ell(gx,0,rx,ry,-90,90)]); shape(gb,'#0f1518')
paint(c,pm(T(np.vstack([ell(gx-th,0,rx,ry,96,264),ell(gx-th*.35,0,rx,ry,264,96)]))),'#2a343a'); paint(c,pm(T(np.vstack([ell(gx-th,0,rx,ry,182,262),ell(gx-th*.42,0,rx,ry,262,182)]))),PAPER)
shape(ell(gx,0,rx,ry),'#1c252a'); line(ell(gx,0,rx*.88,ry*.93),3.6,'#55636a'); line(gb,LW,INK,True)
for s_ in (-1,1): shape(ell(gx+4,s_*400,rx*.42,ry*.125),INK); line(ell(gx+4,s_*400,rx*.42,ry*.125),3.2,'#55636a')
gr=np.array([[gx,-205],[1700,-190],[1700,196],[gx,206]]); fu=np.vstack([ell(gx+110,0,34,212,-90,90),ell(gx+10,0,34,212,90,270)]); shape(gr,'#10161a')
for i in range(5):
    x=gx+230+i*190; dm=np.array([[x-84,0],[x,-92],[x+84,0],[x,92]]); shape(dm,PAPER); paint(c,pm(T(np.array([[x-84,0],[x+84,0],[x,92]]))),'#a3aba4')
    for s_ in (-1,1): line(np.array([[x-95,0],[x+6,s_*205]]),3.4,'#3d4a50'); line(np.array([[x+95,0],[x-6,s_*205]]),3.4,'#3d4a50')
shape(fu,'#c9c6b8'); paint(c,pm(T(np.array([[gx-30,50],[gx+150,50],[gx+150,215],[gx-30,215]])))*pm(T(fu)),'#7f8983'); line(fu,LW,INK,True)
# ---------------------------------------------------------------- her left hand: it holds the mouth from behind, the thumb on the rim
SK,SH,DK='#f3ede0','#a3aba4','#4d5a5d'; NA='#d0cbbb'
def finger(cx,tip,bot,w,lean,seed=0):
    r=np.random.default_rng(seed); g=lambda u,v:(cx+u*w*(1+.05*np.sin(v*9+seed))+lean*(1-v),tip+(bot-tip)*v)
    O=[(-.08,0),(.34,.012),(.64,.06),(.79,.15),(.83,.27),(.90,.38),(.99,.47),(.94,.57),(.87,.68),(.93,.82),(.98,.92),(.80,1.03),(.25,1.08),(-.35,1.07),(-.86,1.0),(-1.03,.86),(-.96,.72),(-.98,.60),(-1.06,.48),(-.96,.37),(-.86,.24),(-.78,.12),(-.52,.03)]
    q=path([g(*p) for p in O]); line(q,LW+13,INK,True); m=pm(T(q)); paint(c,m,SK)
    s=[(-1.4,.02,1),(-.66,.06),(-.60,.20),(-.50,.33,1),(-.20,.43,1),(-.44,.52,1),(-.52,.66),(-.36,.77,1),(.10,.80),(.55,.77,1),(1.4,.84,1),(1.4,1.3,1),(-1.4,1.3,1)]; paint(c,pm(T(path([g(*p[:2])+tuple(p[2:]) for p in s])))*m,SH)
    s=[(-1.4,.86,1),(-.5,.95),(.2,.93),(1.4,.99,1),(1.4,1.3,1),(-1.4,1.3,1)]; paint(c,pm(T(path([g(*p[:2])+tuple(p[2:]) for p in s])))*m,DK)
    n=[(-.36,.115),(-.24,.055),(.06,.035),(.34,.055),(.45,.12),(.46,.215),(.34,.285),(.05,.31),(-.25,.285),(-.36,.215)]; nq=path([g(*p) for p in n]); nm=pm(T(nq)); paint(c,nm,NA); paint(c,pm(T(path([g(u-.24,v+.01) for u,v in n])))*0,NA)
    paint(c,pm(T(path([g(.12,.0)+(1,),g(.6,.0)+(1,),g(.6,.35)+(1,),g(.20,.33)+(1,)])))*nm,SK); line(nq,4.4,INK,True)
    for v,a,b in ((.44,-.46,.44),(.485,-.22,.52)): stroke([g(a,v-.006),g((a+b)/2,v+.014),g(b,v-.010)],8 if v<.45 else 6.5)
    stroke([g(.62,.60),g(.52,.70),g(.60,.79)],7)
    line(q,LW+1,INK,True)
finger(-1322,40,470,104,34,4); finger(-1122,-40,486,110,26,1); finger(-910,-72,492,113,18,2); finger(-694,-30,476,108,8,3)
th_=[(-1262,-296,1),(-1236,-392),(-1168,-478),(-1076,-514),(-976,-506),(-884,-510),(-800,-500),(-712,-452),(-632,-384),(-556,-304),(-506,-230),(-504,-172),(-546,-144),(-620,-154),(-700,-186),(-776,-216),(-846,-226),(-912,-250,1),(-990,-252),(-1070,-272),(-1130,-297,1)]
q=path(th_); line(q,LW+13,INK,True,m=pm(T(np.array([[-1700,-700],[-300,-700],[-300,300],[-1700,300]])))); m=pm(T(q)); paint(c,m,SK)
s=[(-1400,-420,1),(-1200,-404),(-1100,-410),(-1010,-386),(-960,-380,1),(-908,-420,1),(-866,-352,1),(-792,-310),(-704,-258),(-612,-198),(-524,-172),(-440,-190,1),(-440,-60,1),(-1400,-60,1)]; paint(c,pm(T(path(s)))*m,SH)
s=[(-1400,-330,1),(-1180,-330),(-1040,-302),(-900,-262,1),(-760,-216),(-640,-162),(-560,-148,1),(-560,-60,1),(-1400,-60,1)]; paint(c,pm(T(path(s)))*m,DK)
n=[(-700,-420),(-652,-396),(-592,-334),(-546,-266),(-538,-228),(-562,-226),(-614,-268),(-664,-326),(-704,-388)]; nq=path(n); nm=pm(T(nq)); paint(c,nm,NA); paint(c,pm(T(np.array([[-660,-420],[-500,-260],[-500,-200],[-556,-250],[-690,-400]])))*nm,SK); line(nq,4.4,INK,True)
for a,w in (([[-900,-496],[-880,-452],[-892,-410]],8),([[-866,-494],[-846,-456],[-852,-420]],6.5),([[-1106,-500],[-1078,-456],[-1086,-420]],7),([[-770,-470],[-742,-446],[-726,-424]],5)): stroke(a,w)
line(q,LW+1,INK,True)
# how it slides home
for a,b,w in [((1250,-300),(420,-300),7),((980,-352),(-40,-350),4),((1180,300),(300,296),9),((900,344),(40,340),4),((1280,-262),(900,-262),4)]: sliv(a,b,w,'#ffffff',.35)
i=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((1280,720),Image.LANCZOS); i.save('b3.png'); i.resize((480,270),Image.LANCZOS).save('b3_s.png')
