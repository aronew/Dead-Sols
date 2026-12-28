"""Drawings of the katana that are not where the render has them (held drawings): found again by laying the blade over them."""
import json,sys,numpy as np,cv2
from found import solve
from katana import poly
from paths import load, LAID
j,pages=load('hero'); T=json.load(open(f'{LAID}/hero.json')); n=0
for c,cl in j['clips'].items():
    for i,f in enumerate(cl['frames']):
        a=T.get(c,{}).get(str(i))
        if not a or (c=='roll' and 1<=i<=8): continue
        r=f['r']; im=np.asarray(pages[f['p']].crop((r[0],r[1],r[0]+r[2],r[1]+r[3])))
        steel=(np.abs(im[...,:3].astype(int)-[0xf1,0xed,0xe4]).max(-1)<9)&(im[...,3]>250)
        def off(m):
            m=np.array(m).reshape(2,3); q=(poly@m[:,:2].T+m[:,2])*144-f['o']; s=np.zeros(steel.shape,np.uint8); cv2.fillPoly(s,[np.round(q*16).astype(np.int32)],1,shift=4)
            cnt,comp,st,_=cv2.connectedComponentsWithStats(steel.astype(np.uint8),connectivity=8); big=st[:,4]>60; big[0]=False; blade=big[comp]
            return int((blade&(cv2.dilate(s,np.ones((3,3),np.uint8))==0)).sum()),int(blade.sum())
        o,t=off(a[0][1:])
        if o>6:
            h=[a[0][3],a[0][6]]; m=np.array(a[0][1:]).reshape(2,3); tip=m[:,:2]@[1.24,.065]+m[:,2]
            best=None
            for d in ((0,0),(.0,.06),(0,-.06),(.08,0),(-.08,0)):
                cst,M,fl,v=solve(im,f,'katana',np.array(h)+d,np.array(tip)+d)
                # as wide and as long as the pose has it
                if best is None or cst<best[0]: best=(cst,M)
            o2,_=off(best[1]); print(c,i,'steel outside',o,'of',t,'->',o2,'cost %.3f'%best[0],flush=True)
            if o2<o: a[0][1:]=[round(float(v),4) for v in best[1]]; n+=1
json.dump(T,open(f'{LAID}/hero.json','w')); print(n)
