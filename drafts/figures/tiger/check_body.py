"""lays the fitted curves of body.py over the enlarged picture; says which points moved far"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/214224207069/scratchpad/sw/figures/tiger')
from look import *
import body
COL={'light':(0,230,255),'mid':(255,200,0),'deep':(255,0,255)}
items=[]
for n,t in body.WAYS.items():
    # the ways run so that the outside is on the left hand (hump, back) or on the right hand
    side={'hump':-1,'back':-1,'rump':-1,'groin':1,'belly':1,'chest':1,'fore':1,'fore_back':-1,'farfore':1,'farfore_back':-1,'farhind':1,'farhind_back':-1}[n]
    c=Curve(t).fit(side); m=c.moved; bad=[(int(i),round(float(v),1)) for i,v in enumerate(m) if v>1.6]
    if bad: print('way',n,bad)
    items.append((c,(0,0,255)))
for grp in ('TORSO','SPLIT','FORELEG','FARFORE','TAIL'):
    for tone,n,t in getattr(body,grp):
        c=Curve(t,True)
        if grp not in('SPLIT',): c.snap(-1 if tone[-1]=='-' else 1)
        m=getattr(c,'moved',np.zeros(1)); bad=[(int(i),round(float(v),1)) for i,v in enumerate(m) if v>1.6]
        if bad: print(grp,n,bad)
        items.append((c,COL[tone.strip('-')]))
for n,b,k in (('o1',(850,45,1010,200),8),('o2',(870,170,1070,270),6.5),('o3',(980,50,1140,240),7),('o4',(1130,45,1300,240),7),('o5',(1230,60,1400,300),7),('o6',(930,190,1070,380),7),('o7',(1300,85,1600,235),5.5),('o8',(710,205,940,385),7)): over(n+'.png',b,k,items)
