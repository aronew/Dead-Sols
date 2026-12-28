"""The katana of the set "hero": its corners are known in every drawing (build/raw/hero/*.json: exact), so how it lies follows from them."""
import json, numpy as np, os
from paths import POSES as P, ART as G, LAID, ROOT
tip=1.24
bow=lambda x:0.055*((x-0.09)/(tip-0.09))**2
xs=[0.09+(tip-0.09)*i/14 for i in range(15)]
back=[(x,bow(x)+0.016) for x in xs]; edge=[(x,bow(x)-0.036+(0.046*max(0,(x-tip+0.12)/0.12)**2)) for x in xs]
poly=np.array(edge+back[::-1])
if __name__=='__main__':
    j=json.load(open(f'{G}/hero/hero.json')); out={}; miss=[]; worst=0
    for c in j['clips']:
        r=next((r for r in (P,) if os.path.exists(f'{r}/build/raw/hero/{c}.json')),None)
        for i,f in enumerate(j['clips'][c]['frames']):
            a=json.load(open(f'{r}/build/raw/hero/{c}.json'))['anchors'][i] if r else {}
            if 'exact' not in a or 'blade' not in a['exact']: miss.append(f'{c}{i}'); continue
            q=np.array(a['exact']['blade']['points'])
            n=len(q)//30; X=np.column_stack([np.tile(poly,(n,1)),np.ones(len(q))])
            Y=np.column_stack([q[:,0],-q[:,1]])
            S=np.linalg.lstsq(X,Y,rcond=None)[0]; e=np.abs(X@S-Y).max(); worst=max(worst,e)
            out.setdefault(c,{})[i]=[['katana']+[round(float(v),4) for v in (S[0,0],S[1,0],S[2,0],S[0,1],S[1,1],S[2,1])]]
    json.dump(out,open(f'{LAID}/hero.json','w'))
    print('worst',worst,'missing',miss)
    d=[abs(a[0][1]*a[0][5]-a[0][2]*a[0][4]) for c in out.values() for a in c.values()]
    print('edge on (<.25):',[(c,i,round(abs(a[0][1]*a[0][5]-a[0][2]*a[0][4]),2)) for c,v in out.items() for i,a in v.items() if abs(a[0][1]*a[0][5]-a[0][2]*a[0][4])<.25])
    print(np.percentile(d,[0,5,10,25,50]))
