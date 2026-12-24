// where she comes down when she goes into the hole in the roof, both ways round: x, row of the first floor she touches
const fs=require('fs'),W=require('./tools/ways.js');
for(const flip of [1,0]){const d=JSON.parse(fs.readFileSync('game/rooms/theatre_01.json'));const o={'>':'<','<':'>',')':'(','(':')'},wide=d.grid[0].length;
 if(flip)d.grid=d.grid.map(r=>[...r].reverse().map(c=>o[c]||c).join(''));
 const r={...W.slanted(d.grid),tall:true,lifts:[]};
 const run=(name,x,y,dir,f)=>{const h=new W.Hero(r,x,y);h.dir=dir;let t=0,off=-1,mx=0;for(;t<400;t++){const k=f(h,t,off);h.tick(k.x,k.j,k.h,false);if(off<0&&!h.grounded)off=t;if(off>=0&&t>off+3&&h.grounded)break;}console.log((flip?'turned ':'normal ')+name+': down at x '+h.x.toFixed(1)+', row '+h.y.toFixed(1)+' (height '+(30-h.y).toFixed(1)+') after '+((t-off)/60).toFixed(2)+' s');};
 const roof=flip?[23,12,1]:[54,12,-1], br=flip?[25,19,1]:[53,19,-1],edge=flip?29:49,e2=flip?33:45;
 for(const [n,s,e] of [['roof',roof,edge],['roof the way up',flip?[38,12,-1]:[38,12,1],flip?34:44],['bridge',br,e2]]){
  const past=(h,q)=>s[2]>0?h.x>q:h.x<q;
  run(n+', runs off and keeps the key',s[0],s[1],s[2],(h,t,off)=>({x:s[2]}));
  run(n+', runs off, lets go at the edge',s[0],s[1],s[2],(h,t,off)=>({x:past(h,e)?0:s[2]}));
  run(n+', runs off, lets go .25 s later',s[0],s[1],s[2],(h,t,off)=>({x:off>=0&&t>off+15?0:s[2]}));
  let j=0;run(n+', held jump at the edge',s[0],s[1],s[2],(h,t,off)=>{const p=past(h,e-0.6*s[2]);const J=p&&!j&&h.grounded;if(J)j=1;return{x:s[2],j:J,h:j};});
  let j2=0,t0=0;run(n+', two jumps',s[0],s[1],s[2],(h,t,off)=>{const p=past(h,e-0.6*s[2]);let J=p&&!j2&&h.grounded;if(J){j2=1;t0=t;}else if(j2==1&&t==t0+20){J=true;j2=2;}return{x:s[2],j:J,h:j2>0};});
 }}
