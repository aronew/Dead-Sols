import sys, numpy as np, json
from PIL import Image
L='/tmp/claude-0/s/214224207069/scratchpad/loc/'
SPOTS={
'harbour':{'sky top':(.455,.04),'sky mid':(.462,.30),'sky low':(.505,.60),'mist foot':(.52,.73),'gap low':(.70,.76),'tower near L':(.26,.03),'tower near R':(.60,.20),'tower mid':(.525,.17),'tower far':(.465,.22),'tower far low':(.50,.56),
 'round wall lit':(.30,.49),'round wall dark':(.22,.62),'round roof':(.25,.32),'pavilion roof':(.87,.56),'pavilion pillar':(.88,.72),'low houses':(.62,.77),'window warm':(.34,.42),'window warm 2':(.93,.72),'bridge window':(.45,.545),
 'pier lit':(.055,.12),'pier 2':(.055,.27),'pier side':(.125,.55),'pier overhang':(.14,.35),'pier dark':(.05,.49),'pier ceiling':(.03,.455),'door':(.045,.68),'door frame':(.027,.8),'pipe lit':(.077,.1),'pipe dark':(.098,.1),'hazard':(.148,.745),
 'lamp':(.058,.549),'deck top':(.20,.868),'deck top 2':(.33,.875),'deck edge':(.5,.8965),'deck front':(.4,.925),'deck plate':(.305,.94),'deck low':(.2,.975),'rail':(.5,.8115),'bollard':(.5765,.80),'umbrella':(.64,.768),
 'woman light':(.66,.16),'woman mid':(.66,.40),'woman dark':(.62,.40),'crane light':(.29,.155),'crane mid':(.20,.17),'crane deep':(.25,.235),'sign cream':(.392,.13),'sign ink':(.41,.18),'sign teal':(.955,.27),'sign teal box':(.945,.42),'ink':(.0195,.66)},
'towers':{'sky top':(.50,.05),'sky mid':(.52,.30),'sky low':(.60,.52),'mist foot':(.555,.66),'canopy rim lit':(.30,.08),'canopy rim shade':(.395,.17),'canopy under':(.18,.13),'canopy under dark':(.09,.05),'canopy hole':(.24,.29),'tower lit L':(.255,.45),'tower lit L2':(.45,.17),'tower shade L':(.24,.60),'tower edge':(.33,.72),'panel L':(.40,.25),
 'glass strip':(.462,.24),'glass strip low':(.51,.55),'cyan line':(.0,.0),'tower R lit':(.79,.40),'tower R lit2':(.97,.05),'panel R':(.88,.50),'tower R shade':(.83,.6),'bridge glass':(.50,.44),'bridge floor':(.50,.485),'globe mid':(.62,.12),'globe dark':(.575,.20),'globe light':(.655,.14),
 'deck top':(.40,.85),'deck top 2':(.65,.86),'deck front':(.40,.90),'deck front low':(.30,.93),'works':(.26,.965),'works dark':(.45,.957),'deck R top':(.90,.84),'deck R front':(.88,.89),'deck R low':(.95,.96),'lobby glass':(.02,.33),'lobby glass 2':(.175,.60),'lobby warm':(.09,.60),'lift door':(.075,.70),'pool rim':(.10,.93),'pool water':(.05,.87),'amber lamp':(.41,.814),
 'city near':(.45,.75),'city near lit':(.42,.735),'city mid':(.595,.62),'city far':(.625,.66),'city R':(.93,.76),'ink':(.0425,.92)},
'oldtown':{'sky top':(.37,.04),'sky mid':(.255,.30),'sky low':(.60,.52),'mist foot':(.52,.80),'tower dark':(.46,.10),'tower mid':(.68,.05),'tower near':(.30,.38),'tower near 2':(.70,.36),'tower gap':(.445,.62),'tower far':(.165,.28),'road bridge':(.55,.765),'screen':(.51,.45),'screen R':(.625,.65),
 'rail under':(.10,.20),'rail side':(.05,.25),'rail beam':(.20,.09),'pillar':(.115,.24),'pillar side':(.145,.24),'plaster lit':(.05,.42),'plaster lit 2':(.22,.445),'plaster shade':(.66,.60),'plaster R':(.80,.83),'plaster dark':(.70,.80),'roof tile lit':(.05,.485),'roof tile':(.30,.497),'roof tile R':(.80,.427),'eave':(.33,.52),
 'shutter':(.28,.66),'shutter dark':(.28,.61),'shutter frame':(.30,.54),'cloth':(.05,.61),'cloth 2':(.095,.61),'lantern':(.027,.595),'counter':(.10,.78),'counter top':(.10,.764),'stall wall':(.09,.68),'lamp':(.11,.5405),'pipe':(.045,.395),
 'shop window':(.80,.63),'shop frame':(.785,.76),'sign cream':(.76,.545),'sign red':(.80,.51),'street':(.30,.88),'street 2':(.70,.885),'street edge':(.5,.91),'stone':(.30,.93),'stone low':(.45,.975),'moss':(.71,.852),'grate':(.165,.955),'tiger deep':(.62,.23),'tiger light':(.53,.32),'tiger mid':(.70,.12),'ring':(.233,.2),'ink':(.205,.70)}}
def hx(c): return '#%02x%02x%02x'%tuple(int(v) for v in c)
if __name__=='__main__':
    a=sys.argv[1]; im=np.asarray(Image.open(L+a+'.png').convert('RGB')); H,W=im.shape[:2]
    out=[]
    for n,(x,y) in SPOTS[a].items():
        if x==0 and y==0: continue
        cx,cy=int(x*W),int(y*H); p=im[max(0,cy-4):cy+5,max(0,cx-4):cx+5].reshape(-1,3); out.append(f"{n} {hx(np.median(p,axis=0))}")
    print(' | '.join(out))
