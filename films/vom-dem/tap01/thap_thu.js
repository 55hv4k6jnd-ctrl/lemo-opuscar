import * as G from './stage.js';import {LIGHTS} from '../lib/core.js';import {thap,cthap} from './hoi1.js';
G.LTS_(LIGHTS);await G.load();const {V}=G;
const C=[[[1.1,1.25,2.9],[-.18,.72,1.15],26],[[1.15,.95,1.9],[-.2,.72,1.12],34],[[-1.5,1.05,2.2],[-.1,.74,1.1],30],[[.35,1.1,2.75],[-.2,.74,1.1],27],[[-.9,.9,2.3],[-.15,.78,1.1],30],[[1.0,.85,1.25],[-.25,.72,1.1],38]];
let a;window.frame=t=>{G.hideAll();a??=cthap([[0,{smile:1,lid:.4}]]);thap({t:3});a(1,{wh:.4});const c=C[t|0];G.look(V(...c[0]),V(...c[1]),c[2]);const h=G.ch('ct').head.getWorldPosition(V());G.sunAt(h,2.5);G.render({focus:h,ap:.4});return document.querySelector('canvas').toDataURL('image/jpeg',.94)};window.done=1;
