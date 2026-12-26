import './film.js';import {R} from '../lib/core.js';
const T=[20,111,150,205,224,313,342,386,470,600,650];R.info.autoReset=false;
window.frame2=window.frame;for(const t of T){window.frame2(t);window.frame2(t+.04);const g=R.getContext(),px=new Uint8Array(4);R.info.reset();const a=performance.now();for(let i=1;i<3;i++){window.frame2(t+.04*i+.04);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)}console.log('DO',t,((performance.now()-a)/2|0)+'ms','draw',R.info.render.calls/2,'tri',(R.info.render.triangles/2e6).toFixed(2)+'M');await new Promise(r=>setTimeout(r,20))}
window.frame=()=>'data:,';window.done=1;
