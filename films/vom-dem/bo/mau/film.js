// TAP __SO__ "__TEN__": diem vao de xem thu (thu.cjs) va render (render.cjs)
import * as G from '../bo/san_khau.js';import {SHOTS,DUR} from './timeline.mjs';
// chi nap nhung gi tap nay dung. bien:'tet' = mac do Tet ca tap; bo trong = ngoai hinh goc
await G.nap({nv:['mo','bo','bg'],bc:['yard','kitchen']});
const M=[await import('./hoi1.js')];
G.dungPhim({SHOTS,DUR,SH:Object.assign({},...M.map(m=>m.SH))});
