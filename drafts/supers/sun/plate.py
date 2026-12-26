"""the clean noon place without the globe, the ship and the people in the tube"""
import sys; sys.path.insert(0,'.')
from lib import *
def clean():
    a=np.array(Image.open('../plates/towers/01.png').convert('RGB')).astype(np.float32); H,W=a.shape[:2]
    p=Pic(W,H,1); 
    v=Polygon([(1263,-9),(1453,583),(2140,583),(2164,500),(2286,118),(2333,-9)]).buffer(-3)
    m=p.mask(v)[...,None]
    col=np.median(a[:,1395:1412],axis=1)               # sky beside the left tower
    y=np.arange(H); xs=[0,60,150,250,330]; col2=np.array([np.median(a[i,1300+int(i*.325)+8:1300+int(i*.325)+30],axis=0) for i in range(583)])
    c=np.stack([np.poly1d(np.polyfit(np.arange(583),col2[:,k],2))(np.arange(H)) for k in range(3)],1)
    a=a*(1-m)+c[:,None,:]*m
    # ship is inside; people in the tube: a piece of empty glass from beside each
    for x0,x1 in ((1066,1094),(1520,1550),(1666,1690),(1856,1896),(2122,2148)):
        w=x1-x0; best=min((float(np.abs(np.diff(lum(a[624:664,x0+d:x0+d+w]),axis=1)).sum()+3*np.abs(lum(a[624:664,x0+d:x0+d+w])[:,[0,-1]]-lum(a[624:664])[:,[x0-2,x1+1]]).mean()),d) for d in list(range(-90,-w-2,3))+list(range(w+2,90,3)))[1]
        a[624:664,x0:x1]=a[624:664,x0+best:x0+best+w].copy()
    # the lamp right behind her
    a[1138:1166,1600:1654]=a[1138:1166,1540:1594]; a[1166:1222,1600:1654]=a[1166:1222,1540:1594]
    return a
if __name__=='__main__':
    a=clean(); np.save('w/clean.npy',a.astype(np.uint8)); Image.fromarray(a.astype(np.uint8)).crop((760,300,2680,1380)).save('w/clean.png')
