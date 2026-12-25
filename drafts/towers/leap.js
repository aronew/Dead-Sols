// Where she comes down when she leaps, with lift 3 moving as in lift.gd. All x and heights as drawn, also for the turned room (T).
const fs=require('fs'),W=require('./tools/ways.js');
const J=JSON.parse(fs.readFileSync(process.env.ROOM||(__dirname+'/game/rooms/towers_01.json'))),G=J.ground,wide=J.grid[0].length;
const o={'>':'<','<':'>',')':'(','(':')'};
function room(turned){let d=J.grid;if(turned)d=d.map(r=>[...r].reverse().map(c=>o[c]||c).join(''));return{...W.slanted(d),tall:true,lifts:[]};}
class Lift{constructor([a,b,t,f],turned,y){this.x0=turned?wide-b:a;this.x1=turned?wide-a:b;this.top=t;this.foot=f;this.y=this.last=this.goal=y??f;this.vel=0;this.wait=0;this.on=false;this.been=false;}
  tick(H){this.last=this.y;const over=H.x>=this.x0&&H.x<this.x1,stood=this.on;this.on=H.grounded&&over&&Math.abs(H.y-this.y)<(stood?.05:.004);
    if(this.y===this.goal){const other=this.y===this.top?this.foot:this.top;if(this.on){if(++this.wait>26&&!this.been){this.goal=other;this.been=true;}}else{this.wait=0;this.been=false;
      if(Math.abs(H.x-(this.x0+this.x1)/2)<(this.x1-this.x0)/2+9&&Math.abs(H.y-other)<3)this.goal=other;}}
    if(this.y!==this.goal){const d=this.goal-this.y,most=Math.min(this.on||this.been?.2:.34,Math.sqrt(2*.0084*Math.abs(d))+.004);let p=.0084*(Math.abs(this.vel)<most?1:2.2);if(this.vel*d<0)p=.0084*4;
      const to=Math.sign(d)*most;this.vel+=Math.sign(to-this.vel)*Math.min(p,Math.abs(to-this.vel));if(Math.abs(d)<=Math.abs(this.vel)+.004){this.y=this.goal;this.vel=0;this.wait=0;}else this.y+=this.vel;}
    if(this.on){H.y=this.y;}
    else if(over&&!H.grounded&&H.y>=this.y-.001&&H.was<=this.last+.05&&H.vy>this.y-this.last){H.y=this.y;H.grounded=true;H.vy=0;H.air=1;this.on=true;this.caught=(this.caught||0)+1;}}}
// from: where she starts to run (from rest), edge: the end of the solid floor, how: {let: ticks after the edge until she lets go, jumps: 1 or 2, at: jumps so far before the edge}
function go(turned,from,h,edge,how={},lifts=true){const r=room(turned),X=v=>turned?wide-v:v,H=new W.Hero(r,X(from),G-h);const f=H.path(H.x,H.y,H.x,1);if(f<Infinity)H.y=f;const L=lifts?J.lifts.map(q=>new Lift(q,turned)):[];const e=X(edge);let off=-1,j=0,tj=0,path=[],land=[],t=0;
  for(;t<900;t++){const air=off>=0?t-off:0;let k=1,jump=false;if(how.let!==undefined&&off>=0&&air>=how.let)k=0;
    if(how.jumps&&!j&&H.grounded&&H.x>e-(how.at??.5)){jump=true;j=1;tj=t;}else if(how.jumps===2&&j===1&&t===tj+20){jump=true;j=2;}
    H.was=H.y;H.tick(k,jump,j>0,false);for(const l of L)l.tick(H);
    if(off<0&&!H.grounded&&H.x>e-.7)off=t;
    if(off>=0&&(t-off)%6===0)path.push([+X(H.x).toFixed(1),+(G-H.y).toFixed(1)]);
    if(off>=0&&t>off+3&&H.grounded&&!H.pull){const on=L.find(l=>l.on);if(on){if(!land.length||land[land.length-1][0]!=='lift')land.push(['lift',+X(H.x).toFixed(1),+(G-H.y).toFixed(1)]);if(k===0||t-off>300)break;continue;}break;}}
  return{x:+X(H.x).toFixed(1),h:+(G-H.y).toFixed(1),s:+((t-off)/60).toFixed(2),path,land};}
module.exports={go,J,room,Lift,G,wide};
if(require.main===module){const [a,b]=J.lifts[2],D={};
  const say=(n,r)=>console.log(n.padEnd(58),`x ${r.x}, height ${r.h}, ${r.s} s`,r.land.length?JSON.stringify(r.land):'');
  console.log('THE LEAP, normal room (edge x 62, lift 3 on its way up)');
  const hh=x=>x<50?22:x<59?22-(x-50)/3:19;
  for(const from of [44,50,54,57,59,61])say(`starts to run at x ${from}, keeps the key`,go(false,from,hh(from),62));
  for(const from of [50,58])say(`from x ${from}, held jump at the edge`,go(false,from,hh(from),62,{jumps:1}));
  for(const from of [50,58])say(`from x ${from}, two jumps`,go(false,from,hh(from),62,{jumps:2}));
  say('lets go at the edge',go(false,50,22,62,{let:0}));say('lets go after 0.3 s',go(false,50,22,62,{let:18}));
  let n=0,hit=0;for(let f=40;f<61.9;f+=.1)for(const how of [{}, {jumps:1},{jumps:1,at:1.2},{jumps:1,at:2.4},{jumps:2},{let:15},{let:24}]){n++;if(go(false,f,hh(f),62,how).land.length)hit++;}console.log(`the rising plate touches her in ${hit} of ${n} leaps`);
  console.log('THE LEAP, turned room (edge x 25)');
  for(const from of [44,36,32,29,26.5])say(`starts to run at x ${from}, keeps the key`,go(true,from,from>38?22:from>35?21.4:from>28?21:20.4,25));
  for(const l of [0,6,12,18,24,32])say(`lets go after ${(l/60).toFixed(1)} s`,go(true,34,21,25,{let:l}));
  for(const at of [.4,1.5,3])say(`held jump ${at} before the edge`,go(true,34,21,25,{jumps:1,at}));say('two jumps',go(true,34,21,25,{jumps:2}));
  say('gallery, runs off to the left',go(true,30,13,21));say('gallery, held jump',go(true,30,13,21,{jumps:1}));
  console.log('NORMAL ROOM, the big joint on the back (edge x 20, going right)');
  say('runs off',go(false,10,21,20));for(const at of [.4,1,1.8])say(`held jump ${at} before the edge`,go(false,10,21,20,{jumps:1,at}));say('two jumps',go(false,10,21,20,{jumps:2}));
  console.log('path, normal:',go(false,50,22,62).path.map(p=>p.join('/')).join(' '));console.log('path, turned:',go(true,34,21,25).path.map(p=>p.join('/')).join(' '));}
