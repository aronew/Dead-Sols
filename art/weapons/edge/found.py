"""The knee slide has no render left: its weapons are found again in the finished drawings, by laying the plate over them until it fits."""
import json,sys,numpy as np,cv2
from scipy.optimize import minimize
sys.dont_write_bytecode=True
from paths import POSES as P, ART as G, LAID, ROOT, load
from katana import poly
S=json.load(open(f'{P}/art/weapons/plates.json'))
def plate(n):
    if n=='katana':
        k=288; pic=np.zeros((60,380,3),np.float32); sol=np.zeros((60,380),np.uint8); g=(20,30)
        cv2.fillPoly(sol,[np.round((poly*[k,-k]+g)*16).astype(np.int32)],1,shift=4); pic[sol>0]=np.array([0xf1,0xed,0xe4])/255; big=cv2.dilate(sol,np.ones((5,5),np.uint8)); pic[(big>0)&(sol==0)]=np.array([12,16,22])/255; return pic,big>0,g,k
    im=cv2.cvtColor(cv2.imread(f'{P}/art/weapons/{n}.png',-1),cv2.COLOR_BGRA2RGBA); g=S[n]['plate']['grip']; return im[...,:3].astype(np.float32)/255,im[...,3]>127,g,576
def pts(n,step):
    pic,sol,g,k=plate(n); sol=cv2.erode(sol.astype(np.uint8),np.ones((5,5),np.uint8)) if n!='katana' else sol; ys,xs=np.nonzero(sol[::step,::step]); ys*=step; xs*=step
    return np.stack([(xs-g[0])/k,(g[1]-ys)/k],1),pic[ys,xs]
def fit(img,f,name,hand,tip,flip=1,tl=None,free=False):
    X,C=pts(name,6 if name!='katana' else 2)
    A=np.array(tip,float)-hand; L=tl; s=np.hypot(*A)/L; A/=np.hypot(*A)
    # local direction to the tip
    a0=np.arctan2(*(np.array(S[name]['plate']['grip'])-S[name]['plate']['tip'])[::-1]) if name!='katana' and 'tip' in S[name]['plate'] else None
    rgb=img[...,:3].astype(np.float32)/255; al=img[...,3].astype(np.float32)/255
    def cost(v,full=False):
        t=v[2]; c,q=np.cos(t),np.sin(t)
        if name=='katana': v=[v[0],v[1],t,1,1]
        # A' along, U' = perpendicular (y down): up is -y
        M=np.array([[c*v[3],q*flip*v[4]],[q*v[3],-c*flip*v[4]]])
        p=(X@M.T+[v[0],v[1]])*144-f['o']
        x,y=p[:,0].astype(np.float32),p[:,1].astype(np.float32)
        c_=cv2.remap(rgb,x[None],y[None],cv2.INTER_LINEAR,borderValue=0)[0]; a_=cv2.remap(al,x[None],y[None],cv2.INTER_LINEAR,borderValue=0)[0]
        e=np.minimum(np.abs(c_*a_[:,None]-C).sum(1)+ (1-a_)*1.0,0.6)
        return (M,e) if full else e.mean()
    return cost,A,s
def solve(img,f,name,hand,tip):
    n=S[name]['plate'] if name!='katana' else {'grip':(0,0),'tip':(1.24*576,-0.052*576)}
    d=(np.array(n['tip'])-n['grip'])/576; L=np.hypot(*d); off=np.arctan2(d[1],d[0])
    best=None
    for flip in (1,-1):
        cost,A,s=fit(img,f,name,np.array(hand),np.array(tip),flip,L)
        t0=np.arctan2(A[1],A[0])-off*flip
        for dt in (0,.06,-.06):
          for dx,dy in ((0,0),(.05,0),(-.05,0),(0,.05),(0,-.05)):
            r=minimize(cost,[hand[0]+dx,hand[1]+dy,t0+dt,1,1],method='Nelder-Mead',options={'initial_simplex':np.array([[0,0,0,0,0],[.05,0,0,0,0],[0,.05,0,0,0],[0,0,.05,0,0],[0,0,0,.03,0],[0,0,0,0,.03]])+[hand[0]+dx,hand[1]+dy,t0+dt,1,1],'xatol':1e-4,'fatol':1e-5,'maxiter':500})
            if best is None or r.fun<best[0]: best=(r.fun,r.x,flip,cost)
    M,e=best[3](best[1],True); v=best[1].copy()
    if name=='katana': v[3:]=1
    return best[0],[M[0,0],M[0,1],v[0],M[1,0],M[1,1],v[1]],best[2],v
if __name__=='__main__':
    J={}
    def go(who,clip,name,h='hand',t='tip',frames=None):
        if who not in J: J[who]=load(who)
        j,pages=J[who]; res=[]
        for i,f in enumerate(j['clips'][clip]['frames']):
            if frames and i not in frames: continue
            r=f['r']; im=np.asarray(pages[f['p']].crop((r[0],r[1],r[0]+r[2],r[1]+r[3])))
            c,M,fl,v=solve(im,f,name,f[h],f[t]); res.append((i,name,M)); print(who,clip,i,name,'cost %.3f'%c,'flip',fl,'scale %.3f %.3f'%(v[3],v[4]),'off %.3f %.3f'%(v[0]-f[h][0],v[1]-f[h][1]),flush=True)
        return res
    if sys.argv[1]=='test':
        T=json.load(open(f'{LAID}/hero_giant.json'))
        for i,n,M in go('hero_giant','low','giant'): print('  err',np.abs(np.array(M)-T['low'][str(i)][0][1:]).round(3))
    else:
        S['long_closed']['plate']['tip']=[1548,20]
        S['whip']['plate'].setdefault('tip',None)
        out={}
        for who,parts in {'hero':[('katana','hand','tip')],'hero_giant':[('giant','hand','tip')],'hero_twin':[('twin','fist2','tip2'),('twin','hand','tip')],'hero_long':[('long_closed','hand','tip')],
                'hero_whip':[('whip','hand','tip')],'hero_motor':[('motor','hand','tip')],'hero_laser':[('laser','hand','tip')],'hero_smg':[('smg','hand','tip')],'hero_double':[('double','hand','tip')]}.items():
            if sys.argv[2:] and who not in sys.argv[2:]: continue
            for n,h,t in parts:
                for i,_,M in go(who,'slide',n,h,t): out.setdefault(who,{}).setdefault(str(i),[]).append([n]+[round(float(v),4) for v in M])
            old=json.load(open(f'{LAID}/slide.json')) if __import__('os').path.exists(f'{LAID}/slide.json') else {}
            old.update(out); json.dump(old,open(f'{LAID}/slide.json','w'))
