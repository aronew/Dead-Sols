# triangles of the finished file, by colour, and how high they are: solid ones and those the water mirrors
import json,zlib,numpy as np,collections
b=open('game/art/palmhouse/place.bin','rb').read(); n,raw=np.frombuffer(b[4:12],np.uint32); head=json.loads(b[12:12+n]); body=zlib.decompress(b[12+n:])
P={a:body[c:c+l] for a,c,l in head['parts']}
for k in ('solid','pool'):
    pos=np.frombuffer(P[k+'_pos'],'<f4').reshape(-1,3,3); uv=np.frombuffer(P[k+'_uv'],'<f4').reshape(-1,3,2)
    row=(uv[:,0,0]//4).astype(int); z=pos[:,:,1].min(1)
    c=collections.Counter(row); print(k,len(row),'above 9:',(z>9).sum())
    print('  ',[(head['rows'][r],m,int(((row==r)&(z>9)).sum())) for r,m in c.most_common(16)])
