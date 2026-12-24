"""fit(hour, which, {row: target colour}) -> [tint, how strongly, brighter, more colourful]: the words that bring the station's rows nearest to the wanted ones"""
import json, sys, numpy as np
from scipy.optimize import differential_evolution
A='/tmp/claude-0/s/214224207069/scratchpad/sw/area'; sys.path.insert(0,A+'/art')
from hours import through, lab, back, grade
BASE=json.load(open(A+'/game/art/station/palette.json'))
def station(hour,row): 
    r=through(BASE,row,BASE['colours'][row])[hour]; return list(r)
def fit(hour, which, want, show=True):
    i={'light':0,'shade':1,'under':2,'far':0,'ink':3}[which]
    src=np.array([lab(station(hour,n)[i]) for n in want]); dst=np.array([lab(c) for c in want.values()])
    def run(p,v):
        t=p[:3]; much,bright,rich=p[3:]
        ab=v[:,1:]*rich*(1-much)+t[1:]*much
        L=v[:,0]+(100-v[:,0])*bright if bright>0 else v[:,0]*(1+bright)
        L=L*(1-much*.25)+t[0]*much*.25
        return np.c_[L,ab]
    f=lambda p: float((((run(p,src)-dst)**2).sum(1)).mean()+0.4*abs(p[3]-.5)+0.4*abs(p[5]-1))
    r=differential_evolution(f,[(5,95),(-40,40),(-60,50),(0,.85),(-.65,.6),(.2,1.5)],seed=3,maxiter=220,tol=1e-6,polish=True)
    p=r.x; g=[back(np.float32(p[:3])),round(float(p[3]),3),round(float(p[4]),3),round(float(p[5]),3)]
    if show:
        print(which,g,'rms %.1f'%np.sqrt((((run(p,src)-dst)**2).sum(1)).mean()),' '.join(f"{n}:{c}->{grade(station(hour,n)[i],g)}" for n,c in want.items()))
    return g
