"""her other poses, made the same way as the one of the key picture"""
from heroine import *
RED,RD='#b9433a','#7c302b'
def make(pose,box,erase,grip,sheath,gun,k,t1,t2,setn='hero_long',bands=None,feet=(504,634)):
    im=fig(setn,pose).copy(); x,y=np.meshgrid(np.arange(im.shape[1]),np.arange(im.shape[0])); X0,Y0,X1,Y1=box
    for (a,b,c,d) in erase: im[(x>=a)&(x<c)&(y>=b)&(y<d)]=0
    if grip:
        a,b,c,d=grip; g=(x>=a)&(x<c)&(y>=b)&(y<d)&(im[...,3]>0); l=im[...,:3]@np.array([.3,.59,.11],np.float32)
        im[g&(im[...,2]>im[...,0]+3)&(l<75)&(l>22),:3]=rgb('#5c3b2c'); im[g&(l>150)&(im[...,0]-im[...,2]<60)&(x<c-7),:3]=rgb('#b48a50')
    if bands:
        a,b,c,d=bands; g=(x>=a)&(x<c)&(y>=b)&(y<d)&(im[...,0]>1.45*im[...,1])&(im[...,0]>60)&(im[...,1]<110); im[g,:3]=rgb('#20242e')
    b=up(im[Y0:Y1,X0:X1]); size=(b.shape[1],b.shape[0]); q=lambda p:((p[0]-X0)*U,(p[1]-Y0)*U)
    sh=scabbard(size,[q(v) for v in curve(sheath[0],sheath[1]-180,sheath[2] if len(sheath)>2 else 182)])
    gn=plate('smg',q(gun[0]),gun[1],size,grip=(178,100)) if gun else np.zeros_like(b)
    kk=k; k=np.array(q(k)); a=ribbon(size,k+np.array(t1)*U,6*U,20*U,RED,RD,phase=.4); c=ribbon(size,k+np.array(t2)*U,6*U,18*U,'#a63d36',RD,phase=2.3)
    b=under(knot(b,kk,X0,Y0,RED,RD),b); o=under(under(under(b,a),under(c,sh)),gn); s_=under(under(under(b,a),under(c,sh)),grey_gun(gn)); an=np.array([(feet[0]-X0)*U,(feet[1]-Y0)*U])
    np.savez_compressed(f'h_{pose}.npz',o=o.astype(np.uint8),s=s_.astype(np.uint8),anchor=an); return o
def show(o,f):
    bg=np.zeros_like(o[...,:3]); bg[:]=(110,140,150); over(bg,o); save(bg,f,(o.shape[1]//3,o.shape[0]//3))
if __name__=='__main__':
    # low, her hand over the grip: before
    a=make('atk1_00',(200,320,640,660),[(200,380,472,546)],(592,480,640,560),((530,545),192),((498,462),121),(486,515),
        [[0,0],[-22,8],[-46,10],[-72,2],[-98,4],[-122,18],[-142,38]],[[0,3],[-16,18],[-34,36],[-58,48],[-84,52],[-108,66],[-124,84]])
    # upright, the sword is home, her eyes are closed: after
    b=make('atk4_05',(300,220,660,660),[(200,380,482,512)],(561,440,660,482),((512,487),184),((473,428),100),(488,486),
        [[0,0],[-14,24],[-22,52],[-26,82],[-36,110],[-40,134],[-54,156]],[[0,3],[-6,28],[-8,56],[-12,84],[-16,108],[-20,128],[-32,146]],bands=(522,456,560,486))
    # the lunge with the blade out: during
    c=make('rush_02',(150,240,860,520),[],None,((416,400),194,150),((424,352),146),(393,393),
        [[0,0],[-24,-18],[-54,-26],[-88,-16],[-122,-20],[-156,-42],[-186,-46]],[[0,3],[-26,6],[-58,2],[-90,12],[-124,18],[-156,6],[-180,12]],setn='hero',feet=(432,490))
    w=a.shape[1]+b.shape[1]+c.shape[1]; h=max(a.shape[0],b.shape[0],c.shape[0]); o=np.zeros((h,w,4),np.float32); x=0
    for i in (a,b,c): o[:i.shape[0],x:x+i.shape[1]]=i; x+=i.shape[1]
    show(o,'hp.png')
