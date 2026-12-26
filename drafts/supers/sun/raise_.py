"""Her raise: the blade held up into the sun, the face free. Put together from finished drawings (legs rush 6, body and arm atk2 4,
head rush 6 tilted back, far arm swung out), all at four times their size, with new hair torn up by the pull. Units 1/576 cell from the feet point."""
from crisp import *
import warnings; warnings.filterwarnings('ignore')
S4=576.
HAIR,HAIR2,HAIRD='#283250','#46598c','#141a30'
INKH='#0d1120'
class Cel:
    """an open drawing at 576 px per cell, layers painted from back to front"""
    def __init__(s,x0=-560,y0=-1900,x1=640,y1=60): s.x0,s.y0=x0,y0; s.w,s.h=x1-x0,y1-y0; s.rgb=np.zeros((s.h,s.w,3),np.float32); s.a=np.zeros((s.h,s.w),np.float32)
    def m(s,g):
        q=Pic(1,1,1); q.W,q.H=s.w,s.h; return q.mask([affinity.translate(z,-s.x0,-s.y0) for z in polys(g)])
    def put(s,rgb,al):
        a=al+s.a*(1-al); s.rgb=np.where(a[...,None]>1e-4,(rgb*al[...,None]+s.rgb*(s.a*(1-al))[...,None])/np.maximum(a,1e-4)[...,None],0); s.a=a
    def fill(s,g,col): c=np.empty((s.h,s.w,3),np.float32); c[:]=hx(col); s.put(c,s.m(g))
    def inked(s,g,col,lw=8.4): s.fill(g.buffer(lw/2,join_style=2,mitre_limit=2.2),INKH); s.fill(g.buffer(-lw/2),col)
    def drawing(s,n,c,i,poly,R=0.,piv=(0,0),mv=(0,0),cut=None):
        """the part of a finished drawing inside poly, turned about piv, moved"""
        im,o,f=big(n,c,i); h,w=im.shape[:2]; q=Pic(1,1,1); q.W,q.H=w,h
        ma=q.mask([affinity.translate(z,-o[0],-o[1]) for z in polys(poly)])
        if cut is not None: ma=ma*(1-q.mask([affinity.translate(z,-o[0],-o[1]) for z in polys(cut)]))
        al=im[...,3]/255*ma; pm=np.dstack([im[...,:3]*al[...,None],al]); a=math.radians(R); r=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); piv=np.array(piv,float)
        t=r@(o-piv)+piv+np.array(mv)-np.array([s.x0,s.y0]); z=cv2.warpAffine(pm.astype(np.float32),np.hstack([r,t[:,None]]),(s.w,s.h),flags=cv2.INTER_CUBIC); al=np.clip(z[...,3],0,1)
        s.put(np.where(al[...,None]>.004,z[...,:3]/np.maximum(al,.004)[...,None],0).clip(0,255),al)
        return lambda p: r@(np.array(p,float)-piv)+piv+np.array(mv)
@functools.lru_cache(None)
def big(n,c,i): im,o,f=frame(n,c,i); a,oo=crisp(im,o); return a,oo,f
def bz(*p,n=16):
    """a run of quadratic curves: start, (control, end), ..."""
    q=[np.array([p[0]],float)]; at=np.array(p[0],float)
    for c,b in p[1:]:
        t=np.linspace(0,1,n)[1:,None]; c,b=np.array(c,float),np.array(b,float); q.append((1-t)**2*at+2*t*(1-t)*c+t*t*b); at=b
    return np.vstack(q)
PO=lambda *q: Polygon(q)
TILT=-15.; HEAD=(-34,-968); BODY=(16,146)                 # where the head sits and how far it looks up; the upper body set on the legs
SKIN,SKIND='#eac0a0','#c98f72'
def make(lift=1.):
    """-> picture (rgb, alpha*255), offset, joints in cells"""
    c=Cel(); bx,by=BODY; a_=math.radians(TILT); Rm=np.array([[math.cos(a_),-math.sin(a_)],[math.sin(a_),math.cos(a_)]])
    H=lambda q: (Rm@np.array(q,float).T).T+np.array(HEAD)
    # the far arm swung out behind her
    c.drawing('hero','atk2',4,PO((-112,-858),(-98,-805),(-84,-745),(-70,-738),(-70,-700),(-150,-540),(-240,-540),(-230,-700),(-175,-850),(-125,-880)),40,(-108,-850),(bx+34,by+6))
    # neck and the hair at the back of the head
    neck=PO(*[tuple(v) for v in H([(38,40),(62,84),(56,120)])],(26,-838),(-60,-836),*[tuple(v) for v in H([(-40,60),(-30,20)])]); c.inked(neck,SKIND)
    def hair(q,col=HAIR,lw=8.4): g=Polygon(H(q)).buffer(0); c.inked(g,col,lw); return g
    # upper body, arm and blade
    c.drawing('hero','atk2',4,PO((-60,-690),(-66,-730),(-84,-745),(-98,-795),(-108,-830),(-121,-858),(-119,-880),(-110,-930),(-101,-950),(-109,-988),(-70,-993),(-62,-1006),(-51,-1014),(-49,-1036),(-31,-1046),(-12,-1060),(4,-1064),(55,-1091),(100,-1117),(122,-1134),(134,-1160),(132,-1215),(170,-1232),(300,-1860),(460,-1860),(460,-690)),0,(0,0),(bx,by),
        cut=PO((-130,-1010),(-130,-996),(-72,-996),(-60,-1010)))
    # legs with the belt
    c.drawing('hero','rush',6,PO((-440,60),(-440,-200),(-190,-300),(-158,-400),(-124,-452),(-104,-498),(-90,-590),(-55,-592),(98,-552),(110,-505),(640,-420),(640,60)))
    c.fill(LineString([(-94,-512),(-108,-482),(-124,-442),(-137,-398)]).buffer(5),INKH)
    face(c,H,hair,lift)
    f=dict(neck=[(-36+bx)/S4,(-949+by)/S4],head=[HEAD[0]/S4,HEAD[1]/S4],hips=[0.,-465/S4],hand=[(165+bx)/S4,(-1142+by)/S4],tip=[(383+bx)/S4,(-1815+by)/S4],footN=[346/S4,-66/S4],footF=[-332/S4,-86/S4])
    return np.dstack([c.rgb,c.a*255]).astype(np.float32),np.array([c.x0,c.y0],float),f
def face(c,H,hair,lift=1.):
    skin=np.vstack([bz((92,-52),((101,-30),(98,-10)),((92,2),(97,12)),((106,24),(112,33)),((108,40),(100,41))),bz((100,41),((106,47),(101,52)),((97,54),(103,60)),((100,68),(94,70)),((98,80),(90,89)),((78,96),(60,88)),((34,76),(20,40))),[(14,-10),(20,-60)]])
    g=Polygon(H(skin)).buffer(0); c.inked(g,SKIN,8.0)
    c.fill(Polygon(H([(20,44),(34,72),(60,88),(86,90),(66,76),(46,48),(40,10),(16,4)])).intersection(g.buffer(-4)),SKIND)
    # the eye: lash, white, iris, brow; the mouth
    c.fill(Polygon(H([(68,-2),(90,-5),(91,14),(74,15)])),'#fbf4ea'); c.fill(Polygon(H([(76,-5),(90,-7),(91,13),(86,18),(78,14)])),'#1d2a4a')
    c.fill(Polygon(H([(58,-1),(66,-11),(84,-16),(96,-12),(94,-5),(80,-6),(70,-2),(64,5)])),INKH); c.fill(Polygon(H([(70,15),(90,17),(88,20),(74,19)])),SKIND)
    c.fill(Polygon(H([(56,-30),(78,-34),(98,-24),(97,-19),(78,-27),(58,-24)])),INKH)
    c.fill(Polygon(H([(84,52),(101,50),(101,54),(86,55)])),'#7a3f3a')
    # hair: one mass, torn up; valley, (control, tip), (control, valley) ...
    out=bz((106,-36),((136,-70),(158,-172)),((112,-130),(88,-110)),((108,-196),(172,-296)),((92,-246),(50,-136)),((64,-286),(132,-446)),((14,-336),(-6,-132)),((-18,-240),(26,-338)),((-62,-262),(-52,-108)),((-104,-236),(-64,-412)),((-160,-256),(-88,-66)),((-168,-140),(-176,-286)),((-222,-140),(-96,-14)),((-190,-34),(-256,-150)),((-214,8),(-80,30)),((-136,48),(-196,2)),((-150,86),(-56,56)),((-30,70),(2,56)),((14,66),(26,92)),((40,40),(36,-6)),((44,-30),(62,-40)),((66,-24),(62,-4)),((80,-22),(84,-42)),((92,-30),(94,-14)),((104,-24),(106,-36)),n=18)
    L=lambda q: np.array([v if v[1]>-100 and v[0]>-100 else np.array([0,-60])+(np.array(v,float)-np.array([0,-60]))*(np.clip(1-(1-lift)*(np.hypot(v[0],v[1]+60)-90)/200,lift,1)) for v in np.array(q,float)])
    out=L(out); g=hair(out)
    ins=g.buffer(-4)
    def sh(q,col): c.fill(Polygon(H(q)).buffer(0).intersection(ins),col)
    sh(bz((-120,40),((-60,20),(-84,-50)),((-40,0),(-46,-84)),((-10,-10),(8,-60)),((10,0),(40,-20)),((30,40),(26,92)),((0,80),(-60,90))),HAIRD)
    for q in (bz((60,-130),((80,-270),(126,-420)),((36,-320),(14,-150))),bz((-50,-116),((-88,-240),(-66,-388)),((-120,-260),(-74,-104))),bz((84,-116),((108,-200),(158,-280)),((96,-230),(66,-130)))): sh(L(q),HAIR2)
    for q in ([(34,-96),(24,-190),(54,-300),(92,-380)],[(-26,-84),(-36,-170),(-20,-250)],[(-62,-60),(-116,-150),(-124,-260)],[(-70,-14),(-140,-50),(-196,-110)],[(66,-70),(84,-110),(124,-150)]):
        s_=spline(H(L(q)),10); c.fill(ribbon(s_,7*taper(len(s_),.3,.7,.12)),INKH)
    for q,w in ((((-6,-330),(-10,-430),(36,-520)),6),(((-140,-300),(-150,-390),(-112,-470)),5),(((-250,-100),(-292,-160),(-300,-240)),5)):
        s_=spline(H(L(q)),12); c.fill(ribbon(s_,w*1.6*taper(len(s_),.35,.7,.1)),'#10142a')
@functools.lru_cache(None)
def raised(lift=1.): return make(lift)
