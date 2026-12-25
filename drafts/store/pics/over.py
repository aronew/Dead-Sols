"""What is drawn past the standing edges of the two gaps, from the camera of somebody who stands at the take-off. From pics/dry/parts.pickle.
python3 pics/over.py [limit]"""
import pickle, sys, collections
D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
P=pickle.load(open(D+'pics/dry/parts.pickle','rb'))
lim=float(sys.argv[1]) if len(sys.argv)>1 else 0.05
R=16.0
# name, camera x, camera height, standing edge, side (+1: the floor lies to the right of the edge, so past the edge means smaller x), heights, how far beyond the edge to look
V=[('LOWER from the gallery: the stub',51.2,10.4,49,-1,(5.0,8.2)),
   ('LOWER from the gallery: her own edge',51.2,10.4,53,+1,(5.0,8.2)),
   ('LOWER from the stub: the gallery',50.8,10.4,53,+1,(5.0,8.2)),
   ('LOWER from the stub: her own edge',50.8,10.4,49,-1,(5.0,8.2)),
   ('UPPER from the plates: the platform',53.8,17.4,57,+1,(10.5,15.2)),
   ('UPPER from the plates: her own edge',53.8,17.4,52,-1,(10.5,15.2)),
   ('UPPER from the platform: the plates',55.2,17.4,52,-1,(10.5,15.2)),
   ('UPPER from the platform: her own edge',55.2,17.4,57,+1,(10.5,15.2))]
gap={49:(49,53),53:(49,53),52:(52,57),57:(52,57)}
for name,cx,cz,edge,side,(z0,z1) in V:
    print('\n'+name,'camera x',cx)
    a,b=gap[edge]; mid=(a+b)/2
    rows=[]
    for o in P:
        best=None
        idx=set(i for f in o['f'] for i in f)|set(i for e in o['loose'] for i in e)
        for i in idx:
            x,y,z=o['v'][i]
            if y<-6 or y>12: continue
            k=R/(R+y); X=cx+(x-cx)*k; Z=cz+(z-cz)*k
            if not z0<=Z<=z1: continue
            over=(X-edge) if side<0 else (edge-X)
            if over<lim or over>abs(mid-edge)+0.3: continue
            if best is None or over>best[0]: best=(over,x,y,z)
        if best: rows.append((best[0],o['name'],best[1:],o['props'].get('when',0)))
    for over,n,q,w in sorted(rows,reverse=True): print('  %.2f past  %-34s x %.2f y %.2f z %.2f  when %s'%(over,n[:34],*q,w))
