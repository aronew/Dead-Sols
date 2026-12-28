"""Puts it together for the game: art/edge/edge.png (maps.py), art/edge/edge.json (how each weapon lies in each drawing), art/edge/<set>_<page>.png
(which pixels of a page are weapon, half as large as the page)."""
import json, os, sys
import cv2, numpy as np
import maps
from katana import poly
from found import plate, S as SP
from paths import ART as G, LAID, ROOT
E=f'{G}/edge'
SETS=['hero','hero_giant','hero_twin','hero_long','hero_whip','hero_motor','hero_laser','hero_smg','hero_double']
STEEL=np.array([0xf1,0xed,0xe4])
HER=np.array([[int(c[i:i+2],16) for i in (0,2,4)] for c in ('3d3f44','22252a','e9dbc3','a1967f','e9c09f','b98d70','29324c','171c2c')])      # her own flat colours: trousers, jacket, skin and hair, in light and in shade
NO_BLADE={('hero','roll',i) for i in range(1,9)}
STUCK={'hero':['slam_land'],'hero_giant':['slam_land'],'hero_long':['slam_land'],'hero_twin':['slam_land'],'hero_motor':['slam_land']}
def disc(r): n=int(np.ceil(r)); y,x=np.mgrid[-n:n+1,-n:n+1]; return (x*x+y*y<=r*r+.3).astype(np.uint8)
def her(rgb,near):
    """which pixels have one of her own colours"""
    return np.abs(rgb[...,None,:].astype(int)-HER).max(-1).min(-1)<near
def on_drawing(n,m,f,size):
    """the picture of a weapon as it lies in a drawing, and where it is there"""
    pic,so,g,k=plate(n)
    M=np.array([[m[0,0]/k*144,-m[0,1]/k*144,(m[0,2]-m[0,0]*g[0]/k+m[0,1]*g[1]/k)*144-f['o'][0]],[m[1,0]/k*144,-m[1,1]/k*144,(m[1,2]-m[1,0]*g[0]/k+m[1,1]*g[1]/k)*144-f['o'][1]]])
    sol=cv2.warpAffine(cv2.blur(so.astype(np.float32),(4,4)),M,size[::-1])
    return cv2.warpAffine(cv2.blur(pic*so[...,None],(4,4)),M,size[::-1])/np.maximum(sol,.05)[...,None]*255,sol
def by_colour(im,f,lays):
    """the weapon in a finished drawing nobody has kept the layers of: where its picture lies and has the same colours"""
    h,w=im.shape[:2]; K=4; out=np.zeros((h,w),np.uint8)
    rgb=im[...,:3].astype(int); a=im[...,3]
    for n,*m in lays:
        m=np.array(m).reshape(2,3)
        if n=='katana':
            q=(poly@m[:,:2].T+m[:,2])*144-f['o']; s=np.zeros((h*K,w*K),np.uint8); cv2.fillPoly(s,[np.round(q*K*16).astype(np.int32)],1,shift=4)
            sol=cv2.resize(s.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA); exp=np.full((h,w,3),STEEL,float)
        else:
            exp,sol=on_drawing(n,m,f,(h,w))
        inside=sol>.5
        far=np.abs(rgb-exp).max(-1); own=her(rgb,8)&(np.abs(rgb[...,None,:]-HER).max(-1).min(-1)<far)       # her dark trousers are nearly as dark as the steel, her jacket as light as a stripe
        hit=inside&(far<(20 if n=='katana' else 42))&(a>120)&~own
        if n!='katana':                                            # the ink lines and soft seams within the picture belong to it
            miss=inside&~hit; cnt,comp,st,_=cv2.connectedComponentsWithStats(miss.astype(np.uint8),connectivity=4)
            core=cv2.erode(miss.astype(np.uint8),disc(2)); keep=np.bincount(comp[core>0],minlength=cnt)>6; keep[0]=False
            hit=inside&~keep[comp]&~own
            hit&=cv2.dilate(cv2.morphologyEx(hit.astype(np.uint8),cv2.MORPH_OPEN,disc(2)),disc(1.5))>0      # no slivers between two of her own lines
        ring_=cv2.dilate(sol,disc(2.2))>.4
        dark=(rgb.sum(-1)<150)|(a<200)
        out|=((cv2.dilate(hit.astype(np.uint8),disc(2.6))>0)&ring_&(hit|dark|inside)&(a>0)&~own).astype(np.uint8)
    return out*255
def no_belt(m,im,f,lays):
    """the shells on her belt and in her hand came with the double barrel, but nothing of them is lit, also where a sword behind her touches them"""
    for n,*q in lays:
        if n not in ('round','shells','shell'): continue
        exp,sol=on_drawing(n,np.array(q).reshape(2,3),f,m.shape); own=(sol>.4)&(np.abs(im[...,:3].astype(int)-exp).max(-1)<60)
        own=cv2.morphologyEx(own.astype(np.uint8),cv2.MORPH_CLOSE,disc(2)); m=np.where((cv2.dilate(own,disc(2.6))>0)&(cv2.dilate(sol,disc(2.2))>.4),0,m)
    return m
def main(only=None):
    os.makedirs(E,exist_ok=True)
    sheet,js=maps.pack(maps.build()); cv2.imwrite(f'{E}/edge.png',cv2.cvtColor(sheet,cv2.COLOR_RGB2BGR))
    old=json.load(open(f'{E}/edge.json'))['sets'] if os.path.exists(f'{E}/edge.json') else {}
    slide=json.load(open(f'{LAID}/slide.json')); sets=dict(old)
    for who in SETS:
        if only and who not in only: continue
        if not os.path.exists(f'{LAID}/{who}.json'): continue
        T=json.load(open(f'{LAID}/{who}.json')); Z=np.load(f'{LAID}/{who}.npz') if os.path.exists(f'{LAID}/{who}.npz') else {}
        j=json.load(open(f'{G}/{who}/{who}.json')); pages=[cv2.cvtColor(cv2.imread(f'{G}/{who}/{p}',-1),cv2.COLOR_BGRA2RGBA) for p in j['pages']]
        masks=[np.zeros(p.shape[:2],np.uint8) for p in pages]; sets[who]={}; none=0; odd=[]
        for c,cl in j['clips'].items():
            rows=[]
            for i,f in enumerate(cl['frames']):
                lay=T.get(c,{}).get(str(i)) or slide.get(who,{}).get(str(i),[]) if c=='slide' else T.get(c,{}).get(str(i),[])
                if (who,c,i) in NO_BLADE: lay=[]
                on_top=[['double_open',*q] for n,*q in lay if n=='double'] if (who,c)==('hero_double','open') else []      # broken open it is the second of two pictures that take turns
                r=f['r']; im=pages[f['p']][r[1]:r[1]+r[3],r[0]:r[0]+r[2]]
                if lay:
                    m=Z[f'{c}_{i}'] if f'{c}_{i}' in Z else by_colour(im,f,lay)
                    if who=='hero_double': m=no_belt(m,im,f,lay)
                    m=np.maximum(m,np.where(im[...,3]<250,cv2.dilate(m,np.ones((5,5),np.uint8)),0))         # the soft last pixel of its line too
                    masks[f['p']][r[1]:r[1]+r[3],r[0]:r[0]+r[2]]=np.maximum(masks[f['p']][r[1]:r[1]+r[3],r[0]:r[0]+r[2]],m)
                    if (m>127).sum()<20: lay=[]
                    q=cv2.erode((her(im[...,:3],3)&(m>90)&(im[...,3]>250)).astype(np.uint8),np.ones((2,2),np.uint8)).sum()
                    if q>12: odd.append((c,i,int(q)))              # light would fall on herself
                none+=not lay
                rows.append([f['p']]+[[n,*q] for n,*q in lay+on_top if n in js])
            sets[who][c]=rows
        for p,m in enumerate(masks): cv2.imwrite(f'{E}/{who}_{p}.png',cv2.resize(m,(m.shape[1]//2,m.shape[0]//2),interpolation=cv2.INTER_AREA))
        print(who,'without any:',none,'on herself:',odd)
    json.dump({'about':'Made by art/weapons/edge/bake.py. maps: where on edge.png the picture of each weapon is, where its grip is in it, from where to where along it the light goes, in its scabbard or not. sets: for every drawing the weapons in it and how they lie, cells from the grip to cells from her feet.','px':maps.PX,'far':maps.FAR,'maps':js,'stuck':STUCK,'sets':sets},open(f'{E}/edge.json','w'),separators=(',',':'))
if __name__=='__main__': main(sys.argv[1:])
