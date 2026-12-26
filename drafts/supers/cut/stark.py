from lib import *
INK='#07090c'; DEEP='#222b30'; PAPER='#f3ede0'; SHADE='#a9b0a8'; RED='#d8261f'; REDD='#7d120f'; MID='#5b6a6c'
WIN={'hero':(432,490),'hero_long':(504,634),'riot':(332,519),'tech':(375,576),'press':(418,648),'archer':(332,504),'wire':(317,447),'drone':(202,159)}
# what each class becomes: ink dark - pale paleshade red - mid
NEG={0:INK,1:DEEP,3:PAPER,4:SHADE,5:RED,6:REDD,7:MID}
def memb(im,M,size,cl,soft=0.85):
    s=np.sqrt(abs(np.linalg.det(M[:,:2])))
    out={}
    for k in np.unique(cl):
        m=((cl==k)&(im[...,3]>110)).astype(np.float32)
        if s>1.0: m=cv2.GaussianBlur(m,(0,0),soft)
        out[int(k)]=cv2.warpAffine(m,M,size,flags=cv2.INTER_CUBIC)
    return out
def figure(im,M,size,pal,cl=None,gain=2.2,soft=0.85):
    """returns RGB float (not premultiplied), silhouette mask 0..1, winning class"""
    cl=classes(im) if cl is None else cl
    al=im[...,3]/255
    s=np.sqrt(abs(np.linalg.det(M[:,:2])))
    if s>1: al=cv2.GaussianBlur(al,(0,0),soft*1.1)
    A=cv2.warpAffine(al,M,size,flags=cv2.INTER_CUBIC); A=np.clip((A-0.5)*gain+0.5,0,1)
    mb=memb(im,M,size,cl,soft)
    keys=sorted(mb); st=np.stack([mb[k] for k in keys]); 
    top=np.sort(st,axis=0)[::-1]
    out=np.zeros((size[1],size[0],3),np.float32); out[:]=rgb(pal[0])
    win=np.array(keys)[np.argmax(st,0)]
    for i,k in enumerate(keys):
        others=np.where(st[i]>=top[0],top[1] if len(keys)>1 else 0,top[0])
        m=np.clip((st[i]-others)*gain+0.5,0,1); m[(top[0]<0.05)]=0
        if k==0: continue
        paint(out,m,pal[k])
    return out,A,win
def shift(m,dx,dy):
    return cv2.warpAffine(m,np.float32([[1,0,dx],[0,1,dy]]),(m.shape[1],m.shape[0]))
def rim(A,dx,dy):
    """hard light on the edge that looks towards (-dx,-dy)"""
    return np.clip(A-shift(A,dx,dy),0,1)
