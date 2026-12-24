// what happens at the hole: she runs at it from the left (normal) or from the right (turned), with different keys
const W=require('./tools/ways.js'),fs=require('fs');const d=JSON.parse(fs.readFileSync(__dirname+'/game/rooms/cistern_01.json'));
const s=W.slanted(d.grid),r={...s,tall:true,left:d.left,right:d.right};
function go(x,dir,jumpAt,hold,again,letgo){const h=new W.Hero(r,x,11);let off=0,t=0;for(;t<400;t++){const edge=dir>0?h.x>20.2:h.x<25.8;if(edge&&!off)off=t||1;const k=off?t-off:-1;
 const j=jumpAt&&k===0,j2=again&&k===again;h.tick(letgo>=0&&k>=letgo?0:dir,j,(jumpAt&&k>=0&&k<hold)||(again&&k>=again&&k<again+8),false);if(off&&k>5&&h.grounded&&!h.pull)break;}return `x ${h.x.toFixed(1)} height ${(12-h.y).toFixed(1)} after ${((t-off)/60).toFixed(2)} s`;}
for(const [n,x,dir] of [['right',15.5,1],['left',29,-1]]){console.log('run off, keep the key:',n,go(x,dir,0,0,0,-1));console.log('run off, let go at once:',n,go(x,dir,0,0,0,6));console.log('run off, let go after 0.25 s:',n,go(x,dir,0,0,0,15));
console.log('short jump:',n,go(x,dir,1,2,0,-1));console.log('held jump:',n,go(x,dir,1,8,0,-1));console.log('two jumps:',n,go(x,dir,1,8,24,-1));}
