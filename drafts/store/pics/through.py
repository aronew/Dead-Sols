"""What the game shows through a floor in front of her (y < 0): anything drawn at its true depth close below it, and under a wet floor anything at all.
From pics/dry/parts.pickle. python3 pics/through.py"""
import pickle, math, collections
D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
P=pickle.load(open(D+'pics/dry/parts.pickle','rb'))
SOAK={'wood','stone','deck','fascia','roof','tile','tile_edge','hall_floor','store_tile','floor','water','asphalt'}
PAINT={'hazard','store_brass','store_mint','store_line','hall_red','vend_a'}
H=3.37; F=-1.5
def normal(q):
    x=[0,0,0]
    for a,b in zip(q,q[1:]+q[:1]):
        x[0]+=(a[1]-b[1])*(a[2]+b[2]); x[1]+=(a[2]-b[2])*(a[0]+b[0]); x[2]+=(a[0]-b[0])*(a[1]+b[1])
    k=sum(c*c for c in x)**.5 or 1; return tuple(c/k for c in x)
def inside(q,x,y):
    c=False
    for a,b in zip(q,q[1:]+q[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: c=not c
    return c
floors=[]
for o in P:
    if o['props'].get('floor',0):
        for f,m in zip(o['f'],o['mat']):
            q=[o['v'][i] for i in f]; n=normal(q)
            if n[2]>0.85 and min(v[1] for v in q)<-0.2: floors.append((q,n,m,o['name'],o['props'].get('when',0)))
hits=collections.defaultdict(list)
for o in P:
    fl=o['props'].get('floor',0); w=o['props'].get('when',0)
    if o['props'].get('draw',1)==0: continue
    things=[]                                    # (points along it, kind, tucked?)
    for f,m in zip(o['f'],o['mat']):
        q=[o['v'][i] for i in f]; n=normal(q); hi=max(v[2] for v in q)-min(v[2] for v in q)
        tuck=fl==2 or (fl==1 and (n[2]>0.5 or (abs(n[0])>0.9 and hi<0.6)))
        if n[2]<-0.3 or n[1]>0.3: continue        # its back is turned to her
        c=[sum(v[k] for v in q)/len(q) for k in range(3)]
        pts=[[a[k]+(c[k]-a[k])*t for k in range(3)] for a in q for t in (0.03,0.3)]+[[a[k]+(b[k]-a[k])*s+(c[k]-a[k]-(b[k]-a[k])*s)*0.03 for k in range(3)] for a,b in zip(q,q[1:]+q[:1]) for s in (0.1,0.3,0.5,0.7,0.9)]
        things.append((pts,'face '+m,tuck))
        if o['props'].get('line',1)>0 and m not in PAINT:
            things+= [([[a[k]+(b[k]-a[k])*s for k in range(3)] for s in (0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1)],'line '+m,fl==2) for a,b in zip(q,q[1:]+q[:1])]
    for pts,kind,tuck in things:
        for x,y,z in pts:
            if not -1.49<y<(0.11 if kind[0]=='l' else -0.02): continue            # lines are drawn 0.12 nearer than they are
            for q,n,m,name,w2 in floors:
                if w and w2 and w!=w2: continue
                if name==o['name'] and False: continue
                zf=q[0][2]-(n[0]*(x-q[0][0])+n[1]*(y-q[0][1]))/n[2]         # the floor straight above it
                d=zf-z
                if not 0.03<d<0.6: continue
                # where the line of sight from right in front goes through that floor
                y2=-16+(y+16)*H/(H+d)
                if F<y2<0 and inside(q,x,y2):
                    if tuck and m not in SOAK: continue
                    hits[(name,m,o['name'],kind)].append((x,y,z,d,y2-F))
for k,v in sorted(hits.items(),key=lambda t:-max(q[4] for q in t[1])):
    print('%-30s %-10s shows %-34s %-18s %3d points, x %.1f..%.1f, d %.2f..%.2f, up to %.2f deep'%(k[0][:30],k[1],k[2][:34],k[3],len(v),min(q[0] for q in v),max(q[0] for q in v),min(q[3] for q in v),max(q[3] for q in v),max(q[4] for q in v)))
