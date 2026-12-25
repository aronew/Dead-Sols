"""measure.py: how far do the edges of tiger.json lie from the edges of the picture?
Along every edge between two tones a short cut across it is read from the picture; the place of the steepest step of the right sign
is compared with the edge. Prints the spread and the worst places. Places covered by houses, rings of light or towers show up too."""
import json, sys, cv2, numpy as np, shapely
from shapely.geometry import Polygon, Point
H=340.3; X0,Y0=1143.3,391.5; S='/tmp/claude-0/s/214224207069/scratchpad/sw/figures/tiger/'
F=json.load(open(S+'tiger.json')); I=cv2.imread('/tmp/claude-0/s/214224207069/scratchpad/loc/oldtown.png').astype(np.float32); L=I@np.float32([.114,.587,.299])
LUM=dict(deep=105,mid=147,light=190,line=232)
T={k:shapely.union_all([Polygon([(x*H+X0,Y0-z*H) for x,z in s[0]],[[(x*H+X0,Y0-z*H) for x,z in h] for h in s[1:]]).buffer(0) for s in v]) for k,v in F['tones'].items()}
for v in T.values(): shapely.prepare(v)
def tone(p):
    out=np.full(len(p),'out',dtype=object)
    for k,v in T.items(): out[shapely.contains_xy(v,p[:,0],p[:,1])]=k
    return out
rows=[]
seen=set()
for k,v in F['tones'].items():
    for s in v:
        for r in s:
            c=np.array(r)*(H,-H)+(X0,Y0); c=np.vstack([c,c[:1]])
            for a,b in zip(c,c[1:]):
                l=np.hypot(*(b-a))
                if l<1.2: continue
                key=tuple(sorted([tuple(a.round(2)),tuple(b.round(2))]))
                if key in seen: continue
                seen.add(key); n=max(1,int(l/3)); t=(b-a)/l; q=a+(b-a)*((np.arange(n)+.5)/n)[:,None]; nn=np.array([t[1],-t[0]])
                A=tone(q+nn*.6); B=tone(q-nn*.6)
                for p,x,y in zip(q,A,B):
                    if x==y or 'out' in (x,y): continue
                    d=np.arange(-3,3.01,.25); pr=cv2.remap(L,(p[0]+nn[0]*d-.5).astype(np.float32)[None],(p[1]+nn[1]*d-.5).astype(np.float32)[None],cv2.INTER_CUBIC)[0]
                    g=np.gradient(pr,.25)*(1 if LUM[x]>LUM[y] else -1); w=g*np.exp(-(d/2.2)**2); j=int(w.argmax())
                    if g[j]<6: rows.append((p[0],p[1],np.nan,x,y)); continue
                    rows.append((p[0],p[1],d[j],x,y))
R=np.array([(a,b,c) for a,b,c,_,_ in rows]); ok=~np.isnan(R[:,2])
print('places',len(R),'with an edge in the picture',ok.sum(),'mean',R[ok,2].mean().round(2),'half of them within',np.percentile(abs(R[ok,2]),50),'nine of ten within',np.percentile(abs(R[ok,2]),90))
# worst neighbourhoods
bad=(~ok)|(abs(R[:,2])>1.2); P=R[bad,:2]
from scipy.cluster.hierarchy import fcluster, linkage
c=fcluster(linkage(P,'single'),7,'distance')
for i in sorted(set(c),key=lambda i:-(c==i).sum())[:int(sys.argv[1]) if len(sys.argv)>1 else 25]:
    q=P[c==i]; m=R[bad][c==i,2]; kinds={}
    for a,b in [(rows[j][3],rows[j][4]) for j in np.where(bad)[0][c==i]]: kinds['/'.join(sorted((a,b)))]=kinds.get('/'.join(sorted((a,b))),0)+1
    if len(q)<3: break
    print(len(q),'x %.0f..%.0f y %.0f..%.0f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()),'no edge',int(np.isnan(m).sum()),'off',np.round(np.nanmean(m),1) if (~np.isnan(m)).any() else '-',kinds)
