// xem boi canh: ?s=kitchen&l=bepsang ; khung t = chi so may quay trong set.CAMS [[pos],[target],fov,{st}] ; nv=1: dat Bo + be de do ti le tai set.A.nv
import {THREE,V,PI,S,Q,light,look,sunAt,render,shotJPG,key,fill,R} from './core.js';
const id=Q.get('s'),M=await import('./sets/'+id+'.js');const s=M[id]();S.add(s.g);let ch;if(Q.get('nv')){ch=(await import('./chars/bo.js')).bo();S.add(ch.g);const a=s.A.nv||V();ch.pose({x:a.x,y:a.y,z:a.z,hL:[.36,.55,.08],hR:[-.36,.55,.08],smile:.8})}
window.frame=i=>{const[c,t,f,st,o]=s.CAMS[Math.round(i)];key.intensity=fill.intensity=0;light(st?.light||Q.get('l')||s.light);s.update(st?.t??1,st||{});look(V(...c),V(...t),f);sunAt(V(...t),o?.sr??4);R.info.reset();render({focus:o?.focus?V(...o.focus):V(...t),ap:o?.ap??.3});return shotJPG()};
R.info.autoReset=false;const f0=window.frame;window.frame=i=>{const d=f0(i);console.log('cam',i,'draw',R.info.render.calls,'tri',R.info.render.triangles);return d};window.done=1;
