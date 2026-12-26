from heroine import *
im=fig('hero_long','rush_01').copy(); x,y=np.meshgrid(np.arange(im.shape[1]),np.arange(im.shape[0]))
im[(x<480)&(y<536)&~((x>470)&(y>531))]=0
g=(x>556)&(y>540)&(y<580)&(im[...,3]>0)&(x+0.0>556)
l=im[...,:3]@np.array([.3,.59,.11])
b0=im[...,2]
navy=g&(b0>im[...,0]+3)&(l<75)&(l>22)&(x>604); im[navy,:3]=rgb('#5c3b2c')
dia=g&(l>150)&(x>612)&(x<650)&(im[...,0]<250); im[dia,:3]=rgb('#b48a50')
# only what we need: x 180..700, y 330..660
X0,Y0,X1,Y1=150,330,700,660
b=up(im[Y0:Y1,X0:X1]); size=(b.shape[1],b.shape[0]); q=lambda a,c:((a-X0)*U,(c-Y0)*U)
sheath=scabbard(size,[q(536,534.5),q(512,528.5),q(488,521.5),q(462,512.5),q(434,501),q(404,485.5),q(374,467),q(362,458.5)])
gun=plate('smg',q(507,474),131,size,grip=(178,100),flip=1)
RED,RD='#b9433a','#7c302b'
k=np.array(q(489,519))
t1=ribbon(size,k+np.array([[0,0],[-15,-34],[-28,-70],[-47,-100],[-74,-116],[-88,-137],[-98,-167]])*U,6*U,20*U,RED,RD,phase=0.4)
t2=ribbon(size,k+np.array([[0,3],[-24,9],[-49,20],[-73,35],[-97,43],[-120,39],[-142,25]])*U,6*U,18*U,'#a63d36',RD,phase=2.3)
b=under(knot(b,(488,519),X0,Y0,RED,RD),b)
o=under(under(under(b,t1),under(t2,sheath)),gun)
gd=gun.copy(); aa=gd[...,3:]/255; L=(gd[...,:3]@np.array([.3,.59,.11],np.float32))[...,None]; gd[...,:3]=np.where(L>185,rgb('#e8dcc4'),np.where(L>40,rgb('#3c3f48'),rgb('#0c1016')))*aa
os_=under(under(under(b,t1),under(t2,sheath)),gd)
np.savez_compressed('hero_key.npz',s=os_.astype(np.uint8),o=o.astype(np.uint8),anchor=np.array([(504-X0)*U,(634-Y0)*U]))
bg=np.zeros_like(o[...,:3]); bg[:]=(130,150,150); over(bg,o); save(bg,'hk.png',(size[0]*2//3,size[1]*2//3))
