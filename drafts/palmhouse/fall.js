// Where does she land? Jumps and falls with the hero of tools/ways.js. node fall.js
const fs=require('fs'),W=require('./tools/ways.js');const d=JSON.parse(fs.readFileSync(__dirname+'/game/rooms/palmhouse_01.json'));
const o={'>':'<','<':'>',')':'(','(':')'};
const room=flip=>({...W.slanted(d.grid.map(r=>flip?[...r].reverse().map(c=>o[c]||c).join(''):r)),tall:true,lifts:[]});
const n=room(false),t=room(true),H=24;
function go(r,x,h,dir,edge,again){const q=new W.Hero(r,x,H-h);let j=-1;for(let i=0;i<300;i++){if(j<0&&(q.x-edge)*dir>=0)j=i;const k=j<0?-1:i-j;q.tick(dir,k===0||(again&&k===again),k>=0&&k<7||(again&&k>=again&&k<again+8),false);if(j>=0&&k>3&&q.grounded&&!q.pull)return`x ${q.x.toFixed(1)} h ${(H-q.y).toFixed(1)}`}return'-'}
function off(r,x,h,stop){const q=new W.Hero(r,x,H-h);let m=0;for(let i=0;i<500;i++){q.tick(q.x<stop?1:0,false,false,false);if(i>3&&q.grounded&&!q.pull&&q.y>H-h+1.4)return`x ${q.x.toFixed(1)} h ${(H-q.y).toFixed(1)}`}return'-'}
for(const a of[0,8,14,20,26])console.log('second jump at',a,'| fork to gallery',go(n,16.8,11,1,18.7,a),'| hole in the gallery',go(n,40,16,1,45.7,a),'| terrace to walk',go(n,60,5,-1,57.3,a),'| walk to deck',go(n,50,7,-1,46.3,a),'| turned: over the hole',go(t,16.8,15.7,1,20.7,a),'| turned: gap to the walk',go(t,36,7,-1,31.3,a));
for(const s of[21.3,22,23,24,25,99])console.log('turned: runs off the hole, lets go at',s,off(t,18.6,15,s));
{const h=new W.Hero(t,5,H-14);let s=[];for(let i=0;i<1200;i++){h.tick(1,false,false,false);if(i%30==0)s.push(h.x.toFixed(0)+','+(H-h.y).toFixed(0))}console.log('turned, hold right only:',s.join(' '))}
