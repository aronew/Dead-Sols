"""Where the weapon lies in every finished drawing: for each drawing the pictures of the weapon that are in it and how each one is laid (2x3, cells of the
picture from its grip -> cells from her feet, y down), and as a check which pixels of the finished drawing are weapon (laid/<set>.npz)."""
import json, os, sys
import cv2, numpy as np
from paths import POSES as P, ART as G, LAID, ROOT
sys.dont_write_bytecode=True
sys.path[:0]=[f'{P}/art/weapons',f'{P}/art/ink',f'{P}/art/redraw']
import arm, lay, ink
from layout import meta, spec_of
from concurrent.futures import ProcessPoolExecutor

def raw_of(who,clip):
    for r in (P,):
        if os.path.exists(f'{r}/build/raw/{who}/{clip}.json'): return r
    return None

def laid(name, at, k=1.0):
    """plate cells (a along, u up) -> world (x, y down) of its face"""
    spec=lay.plate(name)[2]
    o,A,U=(np.array(v,float) for v in at)
    N=np.cross(A,U); N=N/max(np.linalg.norm(N),1e-6)*spec.get('thick',0.05)/2
    if N[2]>0: N=-N
    f=o+N
    return [A[0],U[0],f[0],-A[1],-U[1],-f[1]]

def job(a):
    who,clip,i,fr=a
    r=raw_of(who,clip)
    if not r: return (clip,i,None,None,'no raw')
    m=json.load(open(f'{r}/build/raw/{who}/{clip}.json')); at=m['anchors'][i]; spec=spec_of(who)
    if 'plates' not in at: return (clip,i,None,None,'no plates')
    win,paper,k=m['window'],m.get('paper',m['window']),m['px']*4
    name=f'{clip}_{i:02d}'
    mine,shared=(f'{P}/art/paintover/{w}/body' for w in (who,spec.get('like',who)))
    folder,file=mine if os.path.exists(f'{mine}/{name}.png') else shared,name
    if not os.path.exists(f'{folder}/{file}.png'):
        folder,file=mine,arm.same_pose(who,at,mine)
        if not file: return (clip,i,None,None,'no body')
    names=list(spec['colours'])
    marks=arm.without_rod(arm.body(folder,file,win),[names.index(n)+2 for n in ('hilt','guard') if n in names],k)
    p=ink.read_passes(f'{r}/build/raw/{who}/{name}.exr')
    solid=p['A']>.5; size=marks.shape[::-1]
    away=cv2.resize(np.where(solid,p['Z']-60.0,1e3).astype(np.float32),size,interpolation=cv2.INTER_NEAREST)
    flat=(ink.to_srgb(p['flat'])*255+.5).astype(np.int32)
    model=json.load(open(f'{r}/build/raw/{who}/colours.txt'))
    skin=np.zeros(solid.shape,bool)
    for n in ('skin','skinF'):
        c=np.array([int(model[n][j:j+2],16) for j in (1,3,5)]); skin|=solid&(np.abs(flat-c).sum(-1)<7)
    skin=cv2.resize(skin.astype(np.uint8),size,interpolation=cv2.INTER_NEAREST)>0
    arms=[]
    for plate,where,dz,fists in lay.held(at):
        d=arm.slip(marks,skin,solid,[names.index(n)+2 for n in ('skin','skin_shade')],fists,win,k)
        go=lambda q:[q[0]+d[0],q[1]+d[1],q[2]]
        arms.append((plate,[go(where[0]),where[1],where[2]],dz,[go(f) for f in fists]))
    colour=arm.table_of(spec)[marks]
    colour,marks=arm.wear(colour,marks,p,spec,model,k)
    colour,marks,away=(lay.on_paper(v,win,paper,k,b) for v,b in ((colour,0),(marks,0),(away,1e3)))
    low=0.0 if clip in spec.get('stuck',[]) else None
    # the same with a weapon in one loud colour: what is changed is what can be seen of it
    keep={}
    for n,_,_,_ in arms:
        lay.plate(n); keep[n]=lay._kept[n]
    c0,fig=lay.lay(colour.copy(),marks,arms,paper,k,away,low=low)
    ink0=lay.INK.copy()
    masks=[]
    for n in keep:
        pic,sol,sp=keep[n]; lay._kept[n]=(np.ones_like(pic)*np.array([1,0,1],np.float32),sol,{**sp,'side':'#ff00ff'})
    M_=np.array([1,0,1],np.float32); lay.INK[:]=M_                                  # its line too
    c1,_=lay.lay(colour.copy(),marks,arms,paper,k,away,low=low)
    lay.INK[:]=ink0
    for n in keep: lay._kept[n]=keep[n]
    see=(np.abs(c1-M_).sum(-1)<.02).astype(np.float32)                                # everything the weapon covers, its line included
    h,w=see.shape
    small=lambda v:cv2.resize(v,(w//4,h//4),interpolation=cv2.INTER_AREA)
    done=ink.down(c0,fig.astype(np.float32),4)
    s=small(see)
    x0=round(fr['o'][0]-paper[0]*144); y0=round(fr['o'][1]+paper[3]*144)
    _,_,W_,H_=fr['r']
    s=s[y0:y0+H_,x0:x0+W_]; d0=done[y0:y0+H_,x0:x0+W_]
    return (clip,i,[[n]+[round(float(v),4) for v in laid(n,q)] for n,q,_,_ in arms],(s*255).astype(np.uint8),(d0*255+.5).astype(np.uint8))

if __name__=='__main__':
    who=sys.argv[1]; only=sys.argv[2].split(',') if len(sys.argv)>2 else None
    j=json.load(open(f'{G}/{who}/{who}.json'))
    pages=[cv2.cvtColor(cv2.imread(f'{G}/{who}/{p}',cv2.IMREAD_UNCHANGED),cv2.COLOR_BGRA2RGBA) for p in j['pages']]
    jobs=[(who,c,i,{'o':f['o'],'r':f['r']}) for c in j['clips'] for i,f in enumerate(j['clips'][c]['frames']) if not only or c in only]
    import os,time
    out={}; tr={}; bad=[]; t0=time.time(); left=0
    if os.path.exists(f'{LAID}/{who}.json') and not only:
        out=json.load(open(f'{LAID}/{who}.json')); z=np.load(f'{LAID}/{who}.npz'); tr={k:z[k] for k in z.files}
        jobs=[q for q in jobs if f'{q[1]}_{q[2]}' not in tr]
    alljobs=jobs
    with ProcessPoolExecutor(2) as ex:
      for b0 in range(0,len(alljobs),12):
        if time.time()-t0>500: left=len(alljobs)-b0; break
        for c,i,a,s,d in ex.map(job,alljobs[b0:b0+12]):
            if a is None: bad.append((c,i,d)); continue
            out.setdefault(c,{})[i]=a; tr[f'{c}_{i}']=s
            f=j['clips'][c]['frames'][i]; r=f['r']; fin=pages[f['p']][r[1]:r[1]+r[3],r[0]:r[0]+r[2]].astype(int)
            if d.shape!=fin.shape: bad.append((c,i,'shape',d.shape,fin.shape)); continue
            A=fin[...,3:]/255.; e=np.abs(d*(d[...,3:]/255.)-fin*A)[...,:3].max(-1); n=int((e>40).sum())
            if n>30: bad.append((c,i,'differs',n))
    json.dump(out,open(f'{LAID}/{who}.json','w')); np.savez_compressed(f'{LAID}/{who}.npz',**tr)
    print(who,'left',left,len(jobs),'drawings',len(bad),'odd:',bad[:60],flush=True)
