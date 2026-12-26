"""Bodies torn along: finished drawings taken apart at a joint and set together again, so that one limb leads and the rest trails."""
from raise_ import *
def J(n,c,i): return big(n,c,i)[2]
def pack(c,f): return np.dstack([c.rgb,c.a*255]).astype(np.float32),np.array([c.x0,c.y0],float),dict(f)
def ball(c,x,y,rx,ry,col,a=0): c.inked(affinity.rotate(affinity.scale(Point(x,y).buffer(1,32),rx,ry),a),col)
@functools.lru_cache(None)
def riot(arm=-40,leg=62,back=6):
    """hangs on his own shield"""
    d=('riot','bash',2); c=Cel(-900,-1500,1100,400)
    ARM=PO((268,-800),(330,-775),(430,-710),(520,-740),(560,-1130),(790,-1130),(770,60),(500,60),(500,-470),(400,-480),(310,-495),(236,-585),(262,-700))
    LEG=PO((30,-440),(130,-486),(400,-450),(420,-150),(500,-70),(500,20),(230,20),(230,-150),(150,-235),(40,-296),(0,-306),(10,-380))
    c.drawing(*d,ARM,arm,(262,-668),(6,-4))
    c.drawing(*d,LEG,leg,(48,-398),(8,2))
    ball(c,40,-398,96,88,'#4b4552'); ball(c,236,-668,58,86,'#4b4552')
    c.drawing(*d,PO((-560,60),(-560,-1150),(420,-1150),(420,-880),(330,-800),(270,-760),(262,-640),(240,-580),(150,-520),(125,-478),(110,-430),(20,-330),(-10,-300),(-60,60)),0,cut=None)
    return pack(c,J(*d))
@functools.lru_cache(None)
def wire(arm=0,leg=70,head=-16):
    """dragged by the hand that threw the hook"""
    d=('wire','throw',1); c=Cel(-900,-1500,1100,500)
    LEG=PO((40,-380),(120,-424),(390,-410),(470,-260),(480,-130),(640,-70),(640,30),(350,30),(350,-140),(250,-232),(0,-268),(-30,-300))
    c.drawing(*d,LEG,leg,(40,-350),(10,-6))
    ball(c,30,-352,80,70,'#4b4353')
    c.drawing(*d,PO((-700,60),(-700,-1100),(700,-1100),(700,-540),(240,-440),(130,-425),(112,-404),(90,-330),(0,-268),(-60,-262),(-200,60)))
    return pack(c,J(*d))
@functools.lru_cache(None)
def tech(arm=-40,shin=66):
    """dragged by his own blade"""
    d=('tech','strike',1); c=Cel(-900,-1700,1500,400)
    S=PO((318,-404),(424,-404),(452,-170),(640,-70),(640,30),(320,30),(326,-280)); c.drawing(*d,S,shin,(385,-392),(-14,4))
    A=PO((262,-776),(330,-790),(392,-764),(560,-590),(1480,-580),(1480,-240),(740,-430),(480,-466),(372,-560),(330,-642),(262,-655),(238,-700))
    c.drawing(*d,PO((-700,60),(-700,-1150),(1480,-1150),(1480,60)),0,cut=[PO((326,-280),(330,-372),(428,-392),(452,-170),(660,-70),(660,60),(322,60)),PO((345,-640),(420,-700),(560,-590),(1480,-580),(1480,-240),(740,-430),(480,-466),(372,-560))])
    ball(c,322,-706,60,60,'#e9e2d2'); c.drawing(*d,A,arm,(318,-706))
    f=J(*d); return pack(c,f)
if __name__=='__main__':
    t=Image.new('RGB',(1900,1200),'#c88a3a')
    for q,(s,x,y,an,fl,k) in enumerate(((riot(),460,420,0,False,200),(wire(),1300,330,-30,True,200),(tech(),420,960,-6,False,150),(big('archer','death',1),1300,900,-34,False,200))):
        f=Fig(None,None,None,x,y,k,an,fl,1,at='hips',src=s); im=f.rgba(); im[...,3]*=255; z=Image.fromarray(im.clip(0,255).astype(np.uint8),'RGBA'); t.paste(z,tuple(int(v) for v in f.tl),z)
    t.save('w/z.png')
