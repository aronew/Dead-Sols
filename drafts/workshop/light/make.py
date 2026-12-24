"""Writes art/areas/*.json of the three districts"""
import json
A='/tmp/claude-0/s/214224207069/scratchpad/sw/area/art/areas/'
R=lambda s: s.split()
harbour={
 "about":"The harbour of light: a rainy night on a steel deck over the water. Deep blue, warm windows, a coral and a cyan hologram.",
 "hours":[
  {"name":"Rain night","take":"Rain night",
   "like":{"light":["#000e40",0.385,-0.2,1.0],"shade":["#000b4a",0.27,-0.26,1.0],"far":["#2b5a86",0.75,0.0,1.0],"lamps":["#ffd09a",0.25,0.03,1.0],"ink":["#050b18",0.7,0,1]},
   "own":{k:R(v) for k,v in {
    "floor":"#3f546b #26384c #18273a #0a121c","asphalt":"#33475c #213143 #162434 #0a121c","lip":"#a9c3d6 #5f819e #2b4056 #0a121c","deck_lip":"#a9c3d6 #5f819e #2b4056 #0a121c","lab_lip":"#a9c3d6 #6a8ba7 #2b4056 #0a121c","coping":"#7690a8 #42607b #2b4056 #0a121c",
    "edge":"#26354a #19242f #111a26 #070d15","edge_flake":"#1c2838 #141d29 #0f1722 #070d15","edge_drip":"#1f2c3e #161f2c #101823 #070d15","under":"#152130 #0e1723 #0a121c #050a11","under_drip":"#111b28 #0c141f #09101a #050a11",
    "wall":"#303c4e #1c2635 #131c29 #070d15","wall_flake":"#40495a #283341 #1b2532 #070d15","wall_drip":"#28333f #18212e #111925 #070d15","plaster":"#4d5d72 #2a394b #1d2a3a #0a111b","plaster_flake":"#5a5f6c #333d4c #222d3b #0a111b","plaster_drip":"#425165 #243242 #1a2635 #0a111b",
    "stone":"#43546a #243345 #1a2737 #0a111b","frame":"#17222f #0f1823 #0a121b #050a11","fascia":"#1d2b3c #121d2a #0c1521 #060c14","roof":"#18293a #0f1c2a #0a1421 #050a12","ceil":"#2a3140 #1b222f #161d29 #080c14",
    "deck":"#2f4257 #1b2a3b #132031 #070d15","deck_low":"#182430 #101a26 #0b131e #050a11","navy":"#17293f #0f1c2e #0a1422 #050a12","rail":"#4a6883 #294158 #1a2d40 #07101a","pipe":"#8d6b57 #4c474d #2f313a #0b0f16","flange":"#6d5a50 #40404a #292d37 #0b0f16",
    "far_a":"#213d57 #182d42 #132537 #0b1c2c","far_b":"#1c354c #15293c #102133 #0b1c2c","far_flake":"#33526d #243d55 #1b3045 #102436","far_drip":"#1c354c #15293c #102133 #0b1c2c","far_rail":"#2f506d #213b53 #183044 #102436",
    "tower_a":"#215074 #1d4768 #1a4160 #163955","tower_b":"#2d638b #285b82 #25557a #1f4b6e","tower_c":"#3e78a1 #39719a #356b93 #2e6187","tower_win":"#1a4160 #173a57 #23527500 #163955","hill_a":"#1a3f5d #173852 #15334b #112c43","hill_b":"#2a5c82 #265478 #234e70 #1d4465","hill_c":"#3b739b #366b93 #32658b #2b5b80",
    "mist_a":"#5a93ba #5a93ba #5a93ba #5a93ba","mist_b":"#4982aa #4982aa #4982aa #4982aa","mist_c":"#3f779f #3f779f #3f779f #3f779f","rock":"#3a4f66 #27394c #1c2c3d #0f1d2b","rock_b":"#2c4056 #1f3042 #172535 #0f1d2b","dam":"#2a3f55 #1c2e40 #142433 #0a1520",
    "water":"#2f6488 #244f6e #1b3e58 #0f2638","fall":"#a9d0e6 #7fb0cd #6a9dbd #2c5674","fall_shade":"#7fb0cd #6a9dbd #5b8daf #2c5674",
    "lamp":"#fdf0c6 #fdf0c6 #fdf0c6 #3a2c18","warm":"#e9b27b #e9b27b #c99263 #54402c","warm_floor":"#f8c98f #f8c98f #dfa873 #5d452c","warm_glare":"#ffdfb0 #ffdfb0 #ffdfb0 #54402c","window":"#f0bd86 #f0bd86 #f0bd86 #4a3828",
    "pane":"#2b4c66 #1b3347 #15293a #0a141f","pane_lit":"#ffd5a0 #ffd5a0 #e6ac74 #4a3524","pane_dim":"#d79a69 #d79a69 #b47c52 #3d2b1d",
    "eve_a":"#ffdca8 #ffdca8 #ffdca8 #4a3828","eve_b":"#ffcc90 #ffcc90 #ffcc90 #4a3828","eve_c":"#ffe8c6 #ffe8c6 #ffe8c6 #4a3828","eve_d":"#f1ae78 #f1ae78 #f1ae78 #4a3828","eve_e":"#cfe4ec #cfe4ec #cfe4ec #2a3a48","eve_f":"#ffd59b #ffd59b #ffd59b #4a3828",
    "far_eve_a":"#bcd9e6","far_eve_b":"#ffd3a0","far_eve_c":"#dfecee","far_eve_d":"#f7bd85","far_eve_e":"#9cc9de","far_eve_f":"#ffe2ba",
    "neon_a":"#86e4ea","neon_b":"#ff8f78","neon_c":"#ffd08a","sign":"#dfe3e0 #9fb0bd #3b5066 #0a121c","unit":"#4c5e74 #2b3b4d #1d2b3b #0a111b","bush":"#2a5160 #1a3644 #132a37 #08131b","bush_dark":"#1f4050 #142c39 #0f222e #08131b"}.items()},
   "sky":["#1f4c74","#285b85","#38709a","#5590b8"],"tint":"#dbe4f1","stark":["#d6e6f4","#3b6f98","#060d18","#ffd9b0"]},
  {"name":"Blue hour","take":"Rain night",
   "like":{"light":["#20305c",0.40,-0.06,1.0],"shade":["#1c2a5c",0.34,-0.12,1.0],"far":["#4a6c9a",0.75,0.1,1.0],"lamps":["#ffd09a",0.25,0.0,1.0],"ink":["#0a1020",0.7,0,1]},"own":{},
   "sky":["#3b4f86","#4f6b9c","#7690b4","#a9b3c4"],"tint":"#e2e6f2","stark":["#dfe6f4","#5b78a8","#0a1020","#ffdcb8"]}],
 "day":{"clear":[[0,"Rain night"],[6,"Rain night"],[12,"Blue hour"],[19,"Blue hour"],[21,"Rain night"],[24,"Rain night"]],"cloudy":[[0,"Rain night"],[6,"Rain night"],[12,"Blue hour"],[19,"Blue hour"],[21,"Rain night"],[24,"Rain night"]]},
 "stay":{"from":20.6,"to":1.0,"minutes":12,"weather":1},"sun":0,"rows":{}}
towers={
 "about":"The white towers: a clean hazy day high above the city. Lavender air, white stone, dark glass, cyan lines, small amber lamps.",
 "hours":[
  {"name":"Haze","take":"Rain",
   "like":{"light":["#e8dcec",0.22,0.2,0.62],"shade":["#6f7ba8",0.36,0.08,0.45],"far":["#aeb2d2",0.85,0.03,0.5],"lamps":["#ffe6b8",0.25,0.05,0.9],"ink":["#262a36",0.8,0.05,0.6]},
   "own":{k:R(v) for k,v in {
    "floor":"#ddd0cb #aaa7b5 #7f8296 #2b2f3a","asphalt":"#a9a4ac #7f8296 #5f647a #2b2f3a","lip":"#fcf4ed #cfcbd8 #8d90a6 #2b2f3a","deck_lip":"#fcf4ed #cfcbd8 #8d90a6 #2b2f3a","lab_lip":"#fcf4ed #cfcbd8 #8d90a6 #2b2f3a","coping":"#f3eae5 #bebdce #8d90a6 #2b2f3a",
    "edge":"#a1989d #7b7e93 #575c73 #23262f","edge_flake":"#8a838b #6a6d82 #4e5369 #23262f","edge_drip":"#948c92 #717489 #52576d #23262f","under":"#454a59 #2e3341 #232733 #171a22","under_drip":"#3d4250 #292e3b #20242f #171a22",
    "wall":"#dcd5d7 #a5aac2 #7a819d #2f333f","wall_flake":"#c9c0c3 #969bb4 #6f7692 #2f333f","wall_drip":"#cbc4c8 #989db6 #727994 #2f333f","plaster":"#efe7e4 #b4b9ce #8a91ac #333743","plaster_flake":"#ddd3d2 #a5aac1 #8087a2 #333743","plaster_drip":"#e0d8d7 #a8adc4 #828aa5 #333743",
    "stone":"#d8d1d4 #a1a6be #777e9a #2f333f","frame":"#3e4352 #2c313e #22262f #14171e","fascia":"#4b5364 #353c4c #282e3a #171a22","roof":"#4e5667 #373e4e #2a303c #171a22","ceil":"#8d8281 #726d75 #5e5c68 #24262e",
    "deck":"#8f91a1 #676d83 #4d5369 #20242d","deck_low":"#4b505f #353a49 #292d39 #171a22","navy":"#46506a #333b52 #262d40 #161a24","rail":"#8d94a9 #60677e #464c5f #20242d","pipe":"#aab1c3 #747c94 #565d74 #20242d","flange":"#97909a #6b6b7c #50525f #20242d",
    "far_a":"#9aa0c0 #868db0 #787fa3 #6a7196","far_b":"#8d94b5 #7b82a6 #6e759a #5f668b","far_flake":"#b3b7d1 #9aa0bf #888eb0 #6a7196","far_drip":"#9097b8 #7e85a9 #7178 9c #6a7196".replace("7178 9c","71789c"),"far_rail":"#7f86a9 #6d749a #61688d #555c81",
    "tower_a":"#a9adcb #9ba0c0 #9097b8 #828aac","tower_b":"#bcbfdb #afb2d0 #a6aaca #999ec0","tower_c":"#cccce2 #c2c3dc #bbbdd8 #afb2d0","tower_win":"#9198bb #878eb2 #a3a8c8 #8389ae","hill_a":"#8f95b6 #8188ab #787fa3 #6b7297","hill_b":"#a5aac8 #999ebf #9196b8 #8489ad","hill_c":"#b9bcd7 #afb3cf #a8acca #9ca1c1",
    "mist_a":"#dddceb #dddceb #dddceb #dddceb","mist_b":"#cfcfe4 #cfcfe4 #cfcfe4 #cfcfe4","mist_c":"#c5c6de #c5c6de #c5c6de #c5c6de","rock":"#a9acc0 #8a8ea6 #757a94 #4d5269","rock_b":"#8c90a8 #74799 2 #646982 #4d5269".replace("74799 2","747992"),"dam":"#8990aa #6f7693 #5d6480 #2f3546",
    "water":"#7fb3bd #5c8898 #466d7f #2a4353","lamp":"#ffe3a4 #ffe3a4 #ffe3a4 #4a3c22","pane":"#6d8799 #45596e #33445a #1c2430","pane_lit":"#f6e2b8 #f6e2b8 #dfc394 #5a4a30","pane_dim":"#cdb48f #cdb48f #ab9474 #4a3c2a","window":"#cfe6e8 #cfe6e8 #cfe6e8 #3a4a56",
    "neon_a":"#78f0e2","neon_b":"#ff9a86","neon_c":"#ffc873","sign":"#e9e3e4 #aeb3c8 #7d849f #2b2f3a","unit":"#d5cfd3 #9ea3ba #757c97 #2b2f3a","cloth":"#f4ece8 #bcc1d4 #9298b0 #333743","bush":"#86aea2 #5f8389 #476874 #22323c","bush_dark":"#6c948b #4d6f78 #3b5865 #22323c",
    "leaf":"#c4524a #94404a #743545 #331a22","brick":"#ad8f8c #7f7282 #615a6c #2b2831","wood":"#b2968c #83747f #655c6b #2b2831","tile":"#b3827c #82687a #645566 #2b2831"}.items()},
   "sky":["#bfbfdd","#c6c5e0","#d3d1e7","#e3dfeb"],"tint":"#ffffff","stark":["#f7f2f4","#8a90b8","#1d2130","#e3e3f4"]},
  {"name":"Late haze","take":"Rain",
   "like":{"light":["#ffdcc8",0.30,0.18,0.85],"shade":["#76729f",0.40,0.04,0.6],"far":["#c3aecb",0.85,0.04,0.7],"lamps":["#ffdca4",0.3,0.05,1.0],"ink":["#28263a",0.8,0.05,0.7]},"own":{},
   "sky":["#b3aed6","#cdb9d6","#e6c8d0","#f7dcd0"],"tint":"#fff3ea","stark":["#fdeee4","#9a8cb4","#1f1d30","#f7e2dc"]}],
 "day":{"clear":[[0,"Haze"],[13,"Haze"],[17,"Late haze"],[20,"Late haze"],[24,"Haze"]],"cloudy":[[0,"Haze"],[13,"Haze"],[17,"Late haze"],[20,"Late haze"],[24,"Haze"]]},
 "stay":{"from":12.5,"to":17.0,"minutes":14,"weather":0},"sun":0,"rows":{}}
oldtown={
 "about":"The old town: dusk after the rain. Purple air, rust, stained plaster, warm lamps and a tiger of green light.",
 "hours":[
  {"name":"Lamps","take":"Rain",
   "like":{"light":["#5a2c10",0.24,-0.1,1.0],"shade":["#25100c",0.33,-0.27,1.0],"far":["#696a82",0.85,-0.3,0.6],"lamps":["#ffb45c",0.2,0.04,1.25],"ink":["#120e0c",0.7,-0.1,1]},
   "own":{k:R(v) for k,v in {
    "floor":"#8f7c6c #5a5049 #3d3834 #17150f","asphalt":"#6b6057 #47413c #33302d #17150f","lip":"#e3c9a6 #a08a76 #5a4c42 #1a1612","deck_lip":"#e3c9a6 #a08a76 #5a4c42 #1a1612","lab_lip":"#e3c9a6 #a08a76 #5a4c42 #1a1612","coping":"#c4a88a #836f5f #5a4c42 #1a1612",
    "edge":"#625548 #3e372f #2b2723 #12100d","edge_flake":"#4a4036 #302b25 #231f1c #12100d","edge_drip":"#4f4a38 #35322a #26241f #12100d","under":"#2c2d2a #1c1d1c #151615 #0b0b0a","under_drip":"#262a22 #191b18 #131412 #0b0b0a",
    "wall":"#9a8268 #574a3f #3d352f #191512","wall_flake":"#8b4f3e #54342c #3c2722 #191512","wall_drip":"#7f6a53 #483d34 #342d28 #191512","plaster":"#c79c77 #6b5646 #4c3e34 #1a1512","plaster_flake":"#94523f #5a342b #422722 #1a1512","plaster_drip":"#a27e5f #57473a #3f342c #1a1512",
    "brick":"#8a5040 #4f3029 #3a2520 #150d0a","tile":"#9d5945 #5d3731 #432925 #160d0b","tile_edge":"#7a4336 #4a2c27 #372320 #160d0b","tile_flake":"#bd8f79 #74574e #503c37 #160d0b","shutter":"#3c5846 #2b4033 #1f2e26 #0e1511","blind":"#b39a78 #6a5a4a #4c4137 #1a1512",
    "stone":"#59523f #3a3830 #28291f #12130f","stone_flake":"#484334 #302f27 #22231c #12130f","stone_drip":"#4c5236 #333727 #24271c #12130f","frame":"#2e2a24 #1f1c19 #171513 #0c0a08","fascia":"#3a3d3a #272927 #1c1d1c #0c0c0b","roof":"#3c3d3a #272826 #1b1b1a #0b0b0a","ceil":"#4a3a2a #33291f #2a221a #120d08",
    "deck":"#5f574c #3a3631 #2a2724 #12100d","deck_low":"#33322e #232320 #1a1a18 #0c0b0a","navy":"#363a4a #22242f #191b23 #0b0b10","rail":"#6b5546 #40352e #2e2723 #110d0a","pipe":"#6e5a4d #41383 4 #2f2a27 #120e0c".replace("41383 4","413834"),"flange":"#7a5a48 #47372f #332926 #120e0c",
    "far_a":"#5a6076 #474e63 #3c4357 #293041","far_b":"#4d5468 #3e4558 #343b4d #293041","far_flake":"#757186 #5d5b70 #4e4e62 #293041","far_drip":"#4e5668 #404759 #363d4e #293041","far_rail":"#414a5c #353d4e #2c3343 #232938",
    "tower_a":"#4c566b #434c61 #3c4559 #323a4d","tower_b":"#64657f #5a5b75 #53546d #474960","tower_c":"#8c7b98 #81718d #796a85 #6b5e79","tower_win":"#3c4559 #353d50 #53546d #323a4d","hill_a":"#465065 #3e475b #384054 #2f3749","hill_b":"#62637d #595a74 #52536c #46475f","hill_c":"#877894 #7d6f8a #766883 #695c76",
    "mist_a":"#b299bc #b299bc #b299bc #b299bc","mist_b":"#9785a8 #9785a8 #9785a8 #9785a8","mist_c":"#7f7a98 #7f7a98 #7f7a98 #7f7a98","rock":"#6a6a72 #4d4d58 #3c3d48 #24252f","rock_b":"#565762 #40414c #33343f #24252f","dam":"#4c4d58 #383944 #2b2c36 #17181f",
    "water":"#6d6a88 #4e4c68 #3b3a53 #23233a","lamp":"#ffe7a0 #ffe7a0 #ffe7a0 #3f2c14","warm":"#e2a45c #e2a45c #c1864a #55391c","warm_floor":"#f2b766 #f2b766 #d79a53 #5a3e1f","window":"#f2b86a #f2b86a #f2b86a #402c16","pane":"#4c5560 #33394a #282c3b #14151d","pane_lit":"#ffc877 #ffc877 #e09f58 #4d331a","pane_dim":"#c98a4c #c98a4c #a56d3b #3b2614",
    "eve_a":"#ffd089","eve_b":"#ffb767","eve_c":"#ffe2ae","eve_d":"#f29f5c","eve_e":"#c9ecb8","eve_f":"#ffc877","far_eve_a":"#ffcf8a","far_eve_b":"#ff9f7c","far_eve_c":"#ffe4ae","far_eve_d":"#f5b26c","far_eve_e":"#b4eebf","far_eve_f":"#ffd190",
    "neon_a":"#8ff0b0","neon_b":"#ff7a62","neon_c":"#ffd28a","lantern":"#ff7046 #ff7046 #d84f30 #4a160c","lantern_b":"#ffd08a #ffd08a #e2a75f #4a3014","sign":"#d9b48c #8a7360 #5b4b40 #1a1512","banner":"#9c382c #5f2821 #45201b #170c0a","unit":"#b8a58c #6d6154 #4c443c #1a1512",
    "bush":"#5f6e3c #3f4a2d #2d3622 #12160d","bush_dark":"#4a5832 #313b25 #242c1c #12160d","wood":"#7d4f34 #4a3126 #36241d #150e0a","wood_top":"#9c7352 #60483a #44332a #150e0a","wood_lip":"#d0a77c #8a6e58 #4f3e33 #150e0a"}.items()},
   "sky":["#6e6190","#8a71a0","#a588b0","#c7a5bd"],"tint":"#f8e8da","stark":["#ffe0b4","#7a6a94","#140f14","#e6ccd8"]},
  {"name":"Last light","take":"Rain",
   "like":{"light":["#b0602c",0.32,0.0,1.05],"shade":["#3a1c30",0.36,-0.2,1.0],"far":["#a07596",0.85,-0.18,0.8],"lamps":["#ffb45c",0.2,0.04,1.2],"ink":["#170f12",0.7,-0.1,1]},"own":{},
   "sky":["#6a5a92","#a2749c","#d8919a","#f6b592"],"tint":"#ffe6d2","stark":["#ffdcb0","#94688c","#180f16","#f6cdb8"]}],
 "day":{"clear":[[0,"Lamps"],[14,"Last light"],[17.6,"Last light"],[19.2,"Lamps"],[24,"Lamps"]],"cloudy":[[0,"Lamps"],[14,"Last light"],[17.6,"Last light"],[19.2,"Lamps"],[24,"Lamps"]]},
 "stay":{"from":18.6,"to":21.0,"minutes":12,"weather":0},"sun":0,"rows":{}}
for n,d in (('harbour',harbour),('towers',towers),('oldtown',oldtown)):
    for h in d['hours']:
        for k,row in h['own'].items():
            assert all(len(c) in (7,9) and c[0]=='#' for c in row),(n,k,row)
    json.dump(d,open(A+n+'.json','w'),ensure_ascii=False,indent=1)
print('written')
