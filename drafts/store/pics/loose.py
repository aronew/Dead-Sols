"""Things that would stand on, or run through, what has changed at the two gaps. From pics/dry/parts.pickle."""
import pickle
D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
P=pickle.load(open(D+'pics/dry/parts.pickle','rb'))
F=-1.5
def inside(q,x,y):
    c=False
    for (a,b),(d,e) in zip(q,q[1:]+q[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
LINE=[(57,F),(57,0.0),(57.35,0.8),(57.45,1.7),(57.85,2.5),(57.9,3.5),(58.05,4.4),(58.6,5.3),(58.65,6.3),(59.2,7.2),(59.3,8.3),(59.9,9.8)]
GAL=[(53,F),(53,0.1),(53.4,1.0),(53.42,1.8),(53.85,2.6),(53.85,3.5),(54.2,4.6)]
STUB=[(49,F),(49,0.0),(48.55,1.0),(48.45,1.7),(48.0,2.5),(47.9,3.4),(47.45,4.6)]
ask=[('stands where the platform is gone',[(55.5,F)]+LINE+[(55.5,9.8)],13.0,16.0),
     ('stands where the plates are gone',[(51.45,0.3),(53,0.3),(53,1.9),(51.45,1.9)],13.3,16.5),
     ('in the new piece of the gallery',GAL+[(56,4.6),(56,F)],5.9,7.6),
     ('where the stub is gone',STUB+[(49.6,4.6),(49.6,F)],5.5,8.5),
     ('hangs in the lower gap',[(49.0,F-1),(53.0,F-1),(53.0,4.6),(49.0,4.6)],5.0,13.0)]
for t,q,z0,z1 in ask:
    print('\n'+t)
    for o in P:
        hit=[v for v in o['v'] if z0<=v[2]<=z1 and inside(q,v[0],v[1])]
        if hit:
            b=[(min(v[k] for v in hit),max(v[k] for v in hit)) for k in range(3)]
            print('  %-34s %3d points  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f  when %s'%(o['name'][:34],len(hit),*b[0],*b[1],*b[2],o['props'].get('when',0)))
