import * as G from './stage.js';import {SHOTS,shotAt,FPS,DUR} from './timeline.mjs';import {LIGHTS} from '../lib/core.js';
G.LTS_(LIGHTS);
await G.load();await G.fonts();
const M=[await import('./hoi1.js'),await import('./hoi2.js'),await import('./hoi3.js'),await import('./hoi4.js')],SH=Object.assign({},...M.map(m=>m.SH)),F={};
// Tet: tu luc be ve nha; tat trong benh vien va hoi tuong (s051-s058)
const coTet=t=>t>=50&&!(t>=358&&t<420)?1:0;
window.frame=t=>{t=Math.min(t,DUR-1e-4);G.tet(coTet(t));const s=shotAt(t+1e-6),u=Math.max(0,t-s.a);G.uiClear();if(!F[s.id]){G.hideAll();F[s.id]=SH[s.id]?SH[s.id]():()=>({})}G.hideAll();const o=F[s.id](u,t,u/s.d)||{};G.render(o);return document.querySelector('canvas').toDataURL('image/jpeg',.94)};
window.shots=SHOTS;window.done=1;
