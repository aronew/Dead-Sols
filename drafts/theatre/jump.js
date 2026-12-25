// the gap in front of the moon: from how far before the edge does a plain held running jump still get across? both ways round
const fs=require('fs'),W=require('./tools/ways.js');
for(const flip of [0,1]){const d=JSON.parse(fs.readFileSync('game/rooms/theatre_01.json'));const o={'>':'<','<':'>',')':'(','(':')'};
 if(flip)d.grid=d.grid.map(r=>[...r].reverse().map(c=>o[c]||c).join(''));
 const r={...W.slanted(d.grid),tall:true,lifts:[]},dir=flip?1:-1,edge=flip?33:45,from=flip?26:52,out=[];
 for(let e=3.0;e>=-0.6;e-=0.25){const h=new W.Hero(r,from,19);h.dir=dir;let j=0,off=-1,t=0;
  for(;t<400;t++){const past=(h.x-edge)*dir>=-e;const J=past&&!j;if(J)j=1;h.tick(dir,J,j,false);if(off<0&&!h.grounded)off=t;if(off>=0&&t>off+3&&h.grounded)break;}
  out.push((e>=0?e.toFixed(2)+' before':(-e).toFixed(2)+' behind')+': x '+h.x.toFixed(1)+' height '+(30-h.y).toFixed(1));}
 console.log((flip?'turned':'normal')+', jump so many cells before the edge (the far edge is at x '+(flip?37:41)+')\n  '+out.join('\n  '));}
