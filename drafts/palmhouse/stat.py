import numpy as np, json, collections
z=np.load('build/raw/palmhouse/place.npz'); info=json.loads(str(z['info'])); st=z['start']; ow=z['owner']
c=collections.Counter(); n=collections.Counter(); l=collections.Counter()
for i in range(len(ow)):
    c[ow[i]]+=int(st[i+1]-st[i])-2; n[ow[i]]+=1
for o in z['EO']: l[o]+=1
print('raw triangles',sum(c.values()),'edges',sum(l.values()))
key=[k for k in info['objects'][0]]
names=info.get('names') or [ob.get('name','?') for ob in info['objects']]
for o,k in c.most_common(28): print(k,n[o],l[o],names[o])
