// where she comes down when she runs off an edge. All heights and x as drawn (also for the turned room). Lifts that wait at the top are boards here.
const fs=require('fs'),W=require('./tools/ways.js');
const J=JSON.parse(fs.readFileSync('game/rooms/towersa_01.json')),G=J.ground,wide=J.grid[0].length;
const o={'>':'<','<':'>',')':'(','(':')'};
function room(turned,up){let d=J.grid.map(r=>[...r]);(J.lifts||[]).forEach(([a,b,t,f],i)=>{const y=up[i]?t:f;for(let x=a;x<b;x++)if(d[y][x]==='.')d[y][x]='=';});d=d.map(r=>r.join(''));
  if(turned)d=d.map(r=>[...r].reverse().map(c=>o[c]||c).join(''));return{...W.slanted(d),tall:true,lifts:[]};}
function go(name,turned,x,h,edge,mode,up=[0,1,mode.low?0:1]){ // x, edge as drawn; she runs to the right in the normal room, to the left as drawn in the turned one
  const r=room(turned,up),X=v=>turned?wide-v:v,H=new W.Hero(r,X(x),G-h);let t=0,off=-1,j=0,tj=0,path=[];const e=X(edge);
  for(;t<600;t++){const past=H.x>e,air=off>=0?t-off:0;let k=1,jump=false;
    if(mode.let!==undefined&&off>=0&&air>=mode.let)k=0;
    if(mode.jumps&&!j&&H.grounded&&H.x>e-0.5){jump=true;j=1;tj=t;}else if(mode.jumps===2&&j===1&&t===tj+20){jump=true;j=2;}
    H.tick(k,jump,j>0,false);if(off<0&&!H.grounded&&(H.x>e-0.6))off=t;
    if(off>=0&&t>off+3&&H.grounded&&!H.pull)break;if(off>=0&&(t-off)%6===0)path.push([+(X(H.x)).toFixed(1),+(G-H.y).toFixed(1)]);}
  console.log(`${turned?'turned':'normal'} ${name.padEnd(44)} down at x ${X(H.x).toFixed(1)}, height ${(G-H.y).toFixed(1)}, after ${((t-off)/60).toFixed(2)} s`);
  if(mode.path)console.log('   '+path.map(p=>p.join('/')).join(' '));}
module.exports={go};
if(require.main===module)for(const l of fs.readFileSync(process.argv[2]||'leaps.txt','utf8').split('\n').filter(l=>l.trim()&&l[0]!=='#')){const[n,t,x,h,e,m]=l.split('|').map(s=>s.trim());go(n,t==='t',+x,+h,+e,JSON.parse(m));}
