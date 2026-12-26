"""Her and the others in the light of the black sun: two hard tones and a rim on the side of the light."""
from lib import *
INK='#0b0a14'
NIGHT=[(0,'#090813'),(.16,'#11132a'),(.35,'#232a4c'),(.6,'#3f466e'),(.85,'#6d6f92'),(1,'#9a96ac')]
def lightup(f,sun,rim=6.0,rimcol='#ffc24a',hot='#fff0c4',keep=.45,plane=20,planecol='#d98a35',tone=NIGHT,red=True,bright=1.,inner=.5,mul=(.52,.50,.72)):
    """f a Fig. Everything falls to a few dark tones that keep a little of their own colour; what faces the sun takes gold."""
    k=f.k; a=f.al; c=f.rgb; l=lum(c)
    base=gmap(np.clip(l*bright,0,1),tone); g=base*(1-keep)+(c*np.array(mul))*keep
    if red:
        isr=((c[...,0]>100)&(c[...,0]>1.75*c[...,1])).astype(np.float32); isr=cv2.GaussianBlur(isr,(0,0),.6*k/2)*a
        g=g*(1-isr[...,None])+(c*np.array([.80,.62,.72]))*isr[...,None]
    d=np.array(sun,float)-f.pos; d/=np.linalg.norm(d)+1e-6
    out=np.clip(a-shift(a,-d[0]*rim*k,-d[1]*rim*k),0,1); out=step(out,.35,.65)
    solid=a*step(l,.10,.17)                                   # not the ink itself
    wide=np.clip(a-shift(a,-d[0]*plane*k,-d[1]*plane*k),0,1); wide=step(cv2.GaussianBlur(wide,(0,0),1.2*k),.45,.55)*step(l,.50,.56)
    g=g*(1-(wide*solid)[...,None])+hx(planecol)*(wide*solid)[...,None]
    # a line inside throws a thin edge of light on what lies behind it
    if inner>0:
        ln=a*(1-step(l,.10,.16)); ed=np.clip(shift(ln,-d[0]*rim*inner*k,-d[1]*rim*inner*k)*0+shift(ln,d[0]*rim*inner*-1*k,d[1]*rim*inner*-1*k)-ln,0,1)
        ed=step(ed,.4,.7)*solid*step(l,.32,.42); g=g*(1-.75*ed[...,None])+hx(rimcol)*.75*ed[...,None]
    r=(out*solid)[...,None]; near=step(l,.42,.5)[...,None]; g=g*(1-r)+(hx(rimcol)*(1-near)+hx(hot)*near)*r
    return np.dstack([g,a])
def silhouette(f,col='#0a0713',sun=None,rim=0,rimcol='#ffc24a'):
    g=np.empty(f.rgb.shape,np.float32); g[:]=hx(col)
    if sun is not None and rim:
        d=np.array(sun,float)-f.pos; d/=np.linalg.norm(d)+1e-6; o=step(np.clip(f.al-shift(f.al,-d[0]*rim*f.k,-d[1]*rim*f.k),0,1),.35,.65)[...,None]; g=g*(1-o)+hx(rimcol)*o
    return np.dstack([g,f.al])
def rot3(a,b,c):
    ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c)
    return np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
def slab(p,x,y,size,ang,outline,thick,sun,cols=('#3c4670','#222948','#151a33'),lit=('#ffcf6a','#c9702a'),lw=2.1,rim='#fff0c4',seam=None,clip=None):
    """a broken piece of floor: any convex-ish outline in its own plane, given a thickness, turned in space"""
    R=rot3(*ang); o=np.array(outline,float)*size; n=len(o); t=thick*size
    V=np.vstack([np.c_[o,np.full(n,-t/2)],np.c_[o,np.full(n,t/2)]])@R.T
    per=1/(1+V[:,2]/(size*9)); Q=V[:,:2]*per[:,None]+np.array([x,y])
    ls=np.array([sun[0]-x,sun[1]-y,260.]); ls/=np.linalg.norm(ls)
    faces=[(list(range(n))[::-1],R@np.array([0,0,-1.])),(list(range(n,2*n)),R@np.array([0,0,1.]))]
    cen=o.mean(0)
    for i in range(n):
        j=(i+1)%n; e=o[j]-o[i]; nn=np.array([e[1],-e[0],0.]); m=(o[i]+o[j])/2-cen
        if nn[:2]@m<0: nn=-nn
        nn/=np.linalg.norm(nn)+1e-9; faces.append(([i,j,j+n,i+n],R@nn))
    vis=[(f,nv) for f,nv in faces if nv[2]<-.02]          # looking along +z
    hull=unary_union([Polygon(Q[f]).buffer(0) for f,_ in vis]); 
    if hull.is_empty: return hull
    p.fill(hull.buffer(lw/2,join_style=2,mitre_limit=2),INK,clip=clip)
    for f,nv in vis:
        g=Polygon(Q[f]).buffer(-lw*.34,join_style=2); 
        if g.is_empty: continue
        d=float(nv@ls); big=f is faces[0][0] or f is faces[1][0]
        col=lit[0] if d>.55 else lit[1] if d>.18 else cols[0] if d>-.25 else cols[1] if d>-.6 else cols[2]
        p.fill(g,col,clip=clip)
        if big and seam is not None:
            for s0,s1 in seam:
                q=(np.array([[*np.array(s0)*size,-t/2 if f is faces[0][0] else t/2],[*np.array(s1)*size,-t/2 if f is faces[0][0] else t/2]])@R.T); pr=1/(1+q[:,2]/(size*9)); q=q[:,:2]*pr[:,None]+np.array([x,y])
                p.fill(LineString(q).buffer(lw*.33).intersection(g),INK,clip=clip)
    # the edge that looks at the sun
    c=np.array(hull.exterior.coords); d=np.array([sun[0]-x,sun[1]-y],float); d/=np.linalg.norm(d); w=max(1.6,min(4.2,size*.045))
    e=hull.buffer(-lw*.3).difference(affinity.translate(hull.buffer(-lw*.3),-d[0]*w,-d[1]*w)); p.fill(e,rim,clip=clip)
    return hull
TILES=dict(A=[(-1.3,-.5),(.9,-.5),(1.15,-.2),(.95,.05),(1.3,.5),(-1.2,.5)],B=[(-.9,-.7),(.5,-.75),(.95,-.1),(.4,.65),(-.35,.45),(-.8,.6)],C=[(-1.2,-.1),(.2,-.45),(1.3,.1),(.1,.35)],D=[(-.6,-.55),(.7,-.4),(.55,.5),(-.75,.35)],E=[(-1.4,-.12),(1.2,-.2),(1.5,.05),(-1.0,.2)],F=[(-1.0,-.55),(-.2,-.6),(.05,-.35),(.95,-.5),(1.05,.45),(-.9,.55)])
def broken(rng,n=6,a=1.,b=.7,j=.22):
    t=np.sort((np.arange(n)+rng.uniform(-.3,.3,n))/n*2*math.pi)
    return [(a*math.cos(x)*(1+rng.uniform(-j,j)),b*math.sin(x)*(1+rng.uniform(-j,j))) for x in t]
def cloth(p,c,w,tw,light,dark,lw=2.1,sun=None,rim=0,rimcol='#ffc24a',notch=True,side=-1):
    """a ribbon of cloth: middle line, width, and how it turns (cos of tw: its front or its back)"""
    c=np.array(c,float); n=len(c); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nn=np.stack([-t[:,1],t[:,0]],1)
    e=np.cos(tw); a=c+nn*(w*e)[:,None]/2; b=c-nn*(w*e)[:,None]/2
    minw=1.6
    Fr,Ba=[],[]
    for i in range(n-1):
        q=Polygon([a[i],a[i+1],b[i+1],b[i]]); q=q if q.is_valid else q.convex_hull
        q=q.buffer(.35) if q.area>0 else LineString([c[i],c[i+1]]).buffer(minw/2)
        (Fr if e[i]>=0 else Ba).append(q)
    if notch:
        A,B,E=a[-1],b[-1],c[-1]; d=t[-1]*abs(w[-1]); tip=[A,A+d*.75,E-d*.15,B+d*.5,B]; q=Polygon(tip).buffer(0); (Fr if e[-1]>=0 else Ba).append(q)
    F_,B_=unary_union(Fr),unary_union(Ba); al=unary_union([F_,B_])
    p.fill(al.buffer(lw*.85,join_style=2,mitre_limit=2),INK)
    p.fill(B_,dark); 
    if not F_.is_empty:
        p.fill(F_.buffer(lw*.3).intersection(al),INK) if not B_.is_empty else None
        p.fill(F_.buffer(-.2),light)
        u=np.linspace(0,1,n); m=c+nn*(w*np.abs(e)*(.20+.22*np.sin(u*5+1.)))[:,None]*side; lo=c+nn*(w*np.abs(e)/2)[:,None]*side; q=[]
        for i in range(n-1):
            z=Polygon([m[i],m[i+1],lo[i+1],lo[i]]); q.append((z if z.is_valid else z.convex_hull).buffer(.3))
        p.fill(unary_union(q).intersection(F_.buffer(-.2)),dark)
    if rim and sun is not None:
        m=np.array(sun,float)-c.mean(0); m/=np.linalg.norm(m); r=al.difference(affinity.translate(al,-m[0]*rim,-m[1]*rim)); p.fill(r,rimcol)
    return al
