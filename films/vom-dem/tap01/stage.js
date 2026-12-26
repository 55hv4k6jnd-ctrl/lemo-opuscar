// SAN KHAU tap 1: nap nhan vat/boi canh, dong thoi gian cua be, cac ham dien chung
import {THREE,V,PI,cl,mix,sm,rnd,C,S,Q,light,look,sunAt,render,shotJPG,key,fill,ui,uiClear,X,W,H,cam,mesh,mat,sun,rbox,canvasTex,lathe,cloth,Tube} from '../lib/core.js';
import {track,live,walk,look2,EZ,lerpP,ik} from '../lib/rig.js';
export {THREE,V,PI,cl,mix,sm,rnd,C,S,light,look,sunAt,render,key,fill,ui,uiClear,X,W,H,cam,mesh,mat,track,live,walk,look2,EZ,lerpP,rbox,canvasTex,lathe,cloth,Tube};
export const CH={},SET={},MODS={};
const CF={bo:'bo',me:'me',on:['ong_noi','ongNoi'],bn:['ba_noi','baNoi'],og:['ong_ngoai','ongNgoai'],bg:['ba_ngoai','baNgoai'],ct:['canh_thap','canhThap'],be:['mo_be','moBe']};
export const NEW={}; // tao lazily
export async function load(){for(const k in CF){const[f,n]=[].concat(CF[k],CF[k]).slice(0,2);try{const m=MODS[k]=await import(`../lib/chars/${f}.js`);NEW[k]=m[n||f]||m[f]}catch(e){console.log('thieu',f,e.message.slice(0,90));const m=await import('../lib/chars/bo.js');NEW[k]=()=>{const c=m.bo();const s={me:.93,on:.86,bn:.8,og:.94,bg:.68,ct:.5}[k]||1;c.g.scale.setScalar(s);return c}}}
 for(const[f,ns]of[['kitchen',['kitchen','photoTable']],['yard',['yard','bicycle']],['city',['city']],['dome',['dome']],['hosp',['hosp','hospOut']],['tower',['tower']],['womb',['womb','fetus']]])try{const m=await import(`../lib/sets/${f}.js`);for(const n of ns)if(m[n])NEW[n]=m[n]}catch(e){console.log('thieu set',f,e.message.slice(0,90))}
 if(Q.get('tet')!=='0')TET=await import('../lib/bien_the/tet.js');
 try{MODS.cudan=await import('../lib/chars/cudan.js')}catch(e){}
 if(MODS.me?.NGOI){const{hL,hR,...q}=MODS.me.NGOI;for(const k in SIT)delete SIT[k];Object.assign(SIT,q);for(const k in HOLDK)delete HOLDK[k];Object.assign(HOLDK,MODS.me.BE)}
 try{CUES=await(await fetch('/v/tap01/audio/cues.json')).json()}catch(e){}}
export let CUES=null;
export let TET=null;const TETON={v:0};export const tet=on=>{if(!TET||TETON.v===on)return;TETON.v=on;for(const k in CH)CH[k].tet?.(on);for(const k in SET)SET[k].tet?.(on)}; // bien the Tet: bat/tat ca nha + boi canh
export const ch=k=>{if(!CH[k]){const c=CH[k]=NEW[k]();if(TET?.NV[k]){TET.NV[k](c);c.tet(TETON.v)}S.add(c.g);if(c.head&&c.d){c.pose({});c.HY=c.head.position.y;c.HZ=c.head.position.z}}CH[k].g.visible=true;return CH[k]};
const EMPTY={g:new THREE.Group(),A:{},P:{},update(){},light:'san'};
export const set=n=>{if(!SET[n]){const s=SET[n]=NEW[n]?(TET?.BC[n]?(q=>(TET.BC[n](q),q.tet(TETON.v),q))(NEW[n]()):NEW[n]()):(()=>{const g=new THREE.Group(),f=mesh(new THREE.PlaneGeometry(60,60),mat(0xcfa77c,.95));f.rotation.x=-PI/2;g.add(f);return{...EMPTY,g}})();S.add(s.g)}SET[n].g.visible=true;return SET[n]};
const props=[];export const prop=(o)=>{props.push(o);S.add(o);return o};
export function hideAll(){for(const k in CH)CH[k].g.visible=false;for(const k in SET)SET[k].g.visible=false;for(const p of props)p.visible=false;key.intensity=fill.intensity=0}
// ---------- dien
export const act=(k,K,o={})=>{const tr=track(K,o.base||{});return(u,x={})=>{const c=ch(k);const P=live(tr,u,{seed:k.charCodeAt(0)+k.charCodeAt(1),...o});for(const n in x){const v=x[n];P[n]=typeof v==='number'&&typeof P[n]==='number'&&ADD.has(n)?P[n]+v:v}c.pose(P);return c}};
const ADD=new Set(['hip','hx','hz','lean','side','twist','hp','hy','hr','sq','y','tailS','ear','earL','earR']);
// may quay: K=[[u,[p],[l],fov,{ap,f:[x,y,z]},ease]...]
export const shoot=(K,o={})=>{const tr=track(K.map(([u,p,l,f,x,e])=>[u,{p,l,v:f,...(x||{})},e]));return(u)=>{const c=tr(u),h=o.hand??.004,s=o.s??3;const n=(f,q)=>Math.sin(u*f+q*s)*.6+Math.sin(u*f*1.63+q*2.1*s)*.4;look(V(c.p[0]+n(.8,1)*h,c.p[1]+n(.7,2)*h,c.p[2]+n(.6,3)*h),V(c.l[0]+n(.9,4)*h,c.l[1]+n(.75,5)*h,c.l[2]),c.v,c.roll||0);return{focus:c.f?V(...c.f):V(...c.l),ap:c.ap??.55}}};
export const yawTo=(a,b)=>Math.atan2(b[0]-a[0],b[1]-a[1]);
// di tu diem a toi b trong [u0,u1], n buoc (vong)
export const go=(u,u0,u1,a,b,o={})=>{const k=cl((u-u0)/(u1-u0)),e=o.lin?k:sm(0,1,k)*.5+k*.5,D=Math.hypot(b[0]-a[0],b[1]-a[1]),n=o.n??Math.max(1,Math.round(D/(o.len??.55)));const m=k>0&&k<1?1:0,w=walk(e*n+(o.ph||0),{st:o.st??.16,h:o.h??.07,...o}),d=Math.min(1,cl((u-u0)/.25),cl((u1-u)/.25))*m;const yaw=o.yaw??yawTo(a,b);const r={x:mix(a[0],b[0],e),z:mix(a[1],b[1],e),fR:w.fR.map((v,i)=>i?v*d:v),fL:w.fL.map((v,i)=>i?v*d:v),frR:[w.frR[0]*d,-.1,0],frL:[w.frL[0]*d,.1,0],hip:w.hip*d,hx:w.hx*d,side:w.side*d,twist:w.twist*d,_w:w,_d:d};if(!o.noyaw)r.yaw=yaw;if(o.arms!==0&&o.arms){const q=o.arms,Y=o.ay??.62;r.hL=[.27,Y+Math.abs(w.az)*.3,.05+w.az*q*d];r.hR=[-.27,Y+Math.abs(w.az)*.3,.05-w.az*q*d]}return r};
// diem mieng (he goc nhan vat)
export const mouth=(k,dx=0,dy=0,dz=.05)=>{const c=ch(k);const h=c.d.head,m=h.mouth||{y:-.08};return[dx,c.HY+m.y+dy,c.HZ+(h.r*1.12)+dz]};
export const hushR=k=>{const m=mouth(k,-.01,-.035,.075);return{hR:m,pR:[-.9,-.35,.25],gR:.85,uR:[.9,0,.3]}};
export const DOWN=(k,o=0)=>{const b=ch(k).b;return{hL:[b.shX+.13,b.hipY+.02+o,.05],hR:[-b.shX-.13,b.hipY+.02+o,.05]}};
// ---------- DONG THOI GIAN CUA BE (giay tuyet doi)
const BEK=[
[5,{cry:0,hand:0,lid:1,happy:0,open:0,smile:.25,round:0,gx:0,gy:0,earL:-1.3,earR:-1.3,hy:0,hp:.05,hr:0,brow:0,browT:0,arm:0,mw:1,blush:0,wide:0}],
[7.95,{}],[8.12,{earL:.25},'back'],[8.5,{}],[8.72,{earR:.25},'back'],[9.4,{earL:0,earR:0}],[10.6,{lid:.55,gy:.2}],[11.4,{browT:-.9,brow:.3,smile:-.6}],
[11.6,{cry:1,arm:1,hand:.8,lid:1},'o'],[17.5,{}],[21,{cry:.62}],[28,{cry:.35}],[30.3,{cry:.18}],[30.8,{cry:0,lid:.35,browT:0,smile:.1,wide:.4,arm:.6,hand:.5}],[32,{smile:.6,wide:0,lid:.5}],[34,{lid:1,arm:.35,hand:0}],
[57,{lid:1,hand:0,arm:.8,smile:.2}],[66.8,{}],[69.6,{hand:1},'o'],[71,{lid:.86}],[76,{hand:.75}],[86,{hand:0,arm:.3,lid:1}],
[116,{lid:.25,gy:.15}],[124.4,{lid:.45}],[125.1,{open:.95,round:.6,lid:1,smile:0,brow:.6,arm:1,hand:1}],[126.2,{}],[126.9,{open:0,round:0,brow:0,smile:.4,arm:.35,hand:.1}],
[128,{}],[128.12,{lidL:0,wide:.0,browT:-.4,lid:.8}],[128.6,{lid:1}],[129.1,{lid:.85}],[130,{browT:0,lid:1}],
[262.5,{}],[262.8,{wide:.3,lid:.9}],[264,{lid:1}],[281,{}],[295,{lid:1}],[295.18,{lidX:.75},'back'],[299,{gx:.5}],[301,{lidX:.2,gx:0}],[302,{hand:.1,arm:.9,lidX:0}],
[303.6,{}],[306,{hand:1,smile:.5,browT:0}],[309.5,{}],[312.5,{hand:.05,browT:-1,smile:-.5,brow:.3}],[316.8,{}],[318.4,{hand:1,browT:0,smile:.35}],[320.5,{}],[322.5,{hand:.2,browT:-.7,smile:-.35}],[325,{lid:.5,wet:1,open:.12,wob:1}],[327.8,{open:.2,smile:-.9,browT:-1}],
[328.1,{cry:.6,arm:1,hand:.6,open:0,lid:1,wob:0},'o'],[337.6,{}],[338,{cry:1}],[358,{}],[420,{cry:.8}],[455.9,{}],[456.05,{cry:0,lid:.75,open:.12,browT:-.6,wet:1,hand:.4},'o'],[457.4,{}],[457.65,{earL:.55,lid:.25},'back'],[459,{gx:.4,wide:.4,open:0,smile:0}],[482,{hy:0,wet:.6}],[483.2,{hy:-.5,gx:-.6,lid:.12,wide:.7,earL:.4,earR:.2}],[485,{hand:1,open:.25,round:.6,smile:.2}],[487,{open:0,round:0,smile:.5,browT:0,wet:.2}],[490.5,{hy:0,gx:0}],[494.2,{wide:.9,brow:.5}],[495.2,{smile:1,open:.55,wide:.2,happy:.6,lid:.25,mw:1.25}],[497.5,{open:.4}],[499,{open:.12,smile:.8,happy:0,wide:0,wet:0,earL:0,earR:0,mw:1}],[532,{lid:.25,arm:1,hand:1,gy:-.1}],[537.9,{}],[538.4,{hand:.05}],[546,{lid:.4,open:0,smile:.6}],[549,{lid:.75}],[550.5,{lid:.55}],[554,{lid:.95}],[556,{lid:1}],[560,{hand:.15,brow:0}],[676,{lid:1}],[684,{lid:.3,arm:.8}],[689.4,{smile:1,open:.5,wide:.3,hand:.9}],[692,{}],[704,{lid:1,open:0,smile:.7,hand:.1,arm:1,wide:0}],[709.6,{hand:.02,smile:.95}],[720,{}]];
const beT=track(BEK);
export const env=(re,t)=>{const E=CUES?.env;if(!E)return 0;for(const k in E){const e=E[k];if(k.startsWith(re)&&t>=e.t0&&t<e.t0+e.v.length/24){const i=(t-e.t0)*24,j=Math.floor(i);return mix(e.v[j],e.v[Math.min(e.v.length-1,j+1)],i-j)}}return 0};
export const cryEnv=t=>Math.max(env('cry',t),.12);
export function beP(t){const b=beT(t),c=b.cry,e=c>.01?cryEnv(t):0,q=c*e;const P={lid:b.lid,happy:b.happy,open:b.open,smile:b.smile,round:b.round,gx:b.gx,gy:b.gy,earL:b.earL,earR:b.earR,hy:b.hy,hp:b.hp,hr:b.hr,brow:b.brow,browT:b.browT,armL:b.arm,armR:b.arm*.8,gL:1-b.hand,gR:.9,wet:b.wet||0,wob:b.wob||0,wide:b.wide,mw:b.mw,breath:Math.sin(t*2.4),_lag:[0,0,0],lidL_:0};
 if(b.lidX)P.lidL=undefined,P.lid=b.lid,P.lidLL=1;P.eyeOpenL=b.lidX||0;
 if(c>.01){P.open=mix(P.open,.35+.65*e,c);P.round=mix(P.round,.35,c);P.smile=mix(P.smile,-.7,c);P.lid=mix(P.lid,1,c);P.happy=mix(P.happy,.75,c);P.browT=mix(P.browT,-1.1,c);P.brow=mix(P.brow,.1,c);P.hp+=-.16*q;P.hr+=Math.sin(t*9)*.05*q;P.hy+=Math.sin(t*3.1)*.12*c;P.wob=c*Math.sin(t*22)*.6;P.mw=1+.25*q;P.sq=q*.25*Math.sin(t*11);P.wet=1;P.armL=Math.min(1.1,P.armL+.1*Math.sin(t*8)*c);P.armR=Math.min(1.1,P.armR+.12*Math.sin(t*7+1)*c);P.gL=mix(P.gL,.55+.4*Math.sin(t*6),c*.6);P.earL+=-.25*q;P.earR+=-.25*q}
 // chop mat khi thuc
 const n=Math.floor(t/2.7),u=t-n*2.7-rnd(n+5)()*2;if(u>0&&u<.24)P.blink=Math.sin(u/.24*PI);return P}
export function be(t,x={}){const c=ch('be'),P={...beP(t),...x};const L={...P};if(P.eyeOpenL>0){L.lidL=1;c.pose(L);const U=c.face.eyes[1].U;U.uU.value=mix(1,.12,P.eyeOpenL);U.uL.value=.04}else c.pose(L);return c}
// ---------- me ngoi be con
export const MOM={x:-1.05,z:-.75,yaw:.25,seat:.42};
export const SIT={hip:-.18,hz:-.02,fL:[.10,0,.36],fR:[-.10,0,.36],kL:[.12,.7,1],kR:[-.12,.7,1]};
export const HOLDP={p:[.02,.80,.24],y:[.86,.42,.10],z:[-.12,.42,.9]};// de len tu me.js neu co
export let HOLDK={hL:[.20,.74,.30],hR:[-.17,.68,.30],pL:[.8,-.5,-.2],pR:[-.8,-.5,-.2],gL:.5,gR:.5};
export const setHold=(p,k,s)=>{Object.assign(HOLDP,p||{});Object.assign(HOLDK,k||{});Object.assign(SIT,s||{})};
export const NHIN={dau:[.90,.42,.10],mat:[.02,.36,.93]}; // be quay mat ve ong kinh
export function putBe(m,o){o={...NHIN,...(o||{})};if(MODS.me?.beTrongTay&&!o.raw)return MODS.me.beTrongTay(m,ch('be'),o);const c=ch('be'),y=V(...(o.y||HOLDP.y)).normalize(),z=V(...(o.z||HOLDP.z));z.addScaledVector(y,-z.dot(y)).normalize();const x=V().crossVectors(y,z),M=new THREE.Matrix4().makeBasis(x,y,z);M.setPosition(V(...(o.p||HOLDP.p)));M.premultiply(m.g.matrixWorld);M.decompose(c.g.position,c.g.quaternion,c.g.scale);c.g.scale.setScalar(o.s||1);c.g.updateMatrixWorld(true);return c}
export const momSit=(K=[[0,{}]],o={})=>{const a=act('me',K.map(([u,p,e])=>[u,p,e]),{base:{x:MOM.x,z:MOM.z,yaw:MOM.yaw,...SIT,...HOLDK,smile:.6,hp:.30,hy:.12,gy:-.3,lid:.2},...o});return(u,t,x={},bx={})=>{const r=o.rock===0?0:Math.sin(t*1.25)*.035;const m=a(u,{pitch:r,...x});const c=be(t,bx);if(!x.nohold)putBe(m,o.hold);return m}};
export const rock=t=>Math.sin(t*1.25)*.035;
// cuoi rung: bien do theo su kien
export const giggle=(t,a,b,k=1)=>{const e=sm(a,a+.3,t)*sm(b,b-.6,t)*k,s=CUES?env('mom',t):Math.abs(Math.sin((t-a)*8.5));return{hip:e*.012*s,sh:e*(.5+.8*s),hp:-e*.05*s,sq:-e*.015*s,_e:e,_s:s}};
export const SW=(t,f=1,p=0)=>Math.sin(t*f*2*PI+p);
export const bump=(t,c,w=.2)=>Math.exp(-(((t-c)/w)**2));
export const hit=(t,c,d=.3)=>t<c?0:Math.exp(-(t-c)/d);
export const LTS={};export const LTS_=L=>Object.assign(LTS,L);
// ---------- chu (chi o the tieu de)
export async function fonts(){const F=[['Baloo2','baloo-2-latin-800-normal','U+0000-00FF,U+2010-2027'],['Baloo2','baloo-2-latin-ext-800-normal','U+0100-0101,U+0104-0127,U+012A-0167,U+016A-019F,U+01A2-01AE,U+01B1-024F'],['Baloo2','baloo-2-vietnamese-800-normal','U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB']];for(const[n,f,u]of F){const q=new FontFace(n,`url(/v/lib/font/${f}.woff2)`,{unicodeRange:u});await q.load();document.fonts.add(q)}}
export function letters(txt,x,y,size,a,u,o={}){const c=ui();c.save();c.scale(W/1920,W/1920);c.font=`800 ${size}px Baloo2`;c.textBaseline='alphabetic';const w=c.measureText(txt).width;let cx=x-w/2;const n=[...txt].length;let i=0;for(const g of txt){const gw=c.measureText(g).width;const e=o.pop===0?1:EZ.back(cl((u-(o.d||0)-i*.035)/.45));if(e>0){c.save();c.globalAlpha=a*cl(e);c.translate(cx+gw/2,y-size*.3+(1-e)*26);c.scale(.6+.4*e,.6+.4*e);c.textAlign='center';c.lineJoin='round';c.lineWidth=size*.17;c.strokeStyle=o.st||'#5a2f4a';c.shadowColor='rgba(40,15,40,.35)';c.shadowBlur=size*.16;c.shadowOffsetY=size*.05;c.strokeText(g,0,size*.3);c.shadowColor='transparent';c.fillStyle=o.c||'#fff3da';c.fillText(g,0,size*.3);c.restore()}cx+=gw;i++}c.restore()}
export const title=(a,u)=>{letters('Hẹn nhau ở Vòm Đêm',960,372,142,a,u-.3,{c:'#ffe9b8'});letters('Suỵt! Cả thành phố nghe nào',960,492,66,a,u-1.3,{c:'#ffffff',st:'#8a3f5c'})};

// can mat be: vi tri may tinh theo dau be luc dung yen. d khoang cach, dx/dy lech; k: 0..1 tien vao
let B0={};export const cuBe=(id,o={})=>(u,D=1)=>{const h=ch('be').head.getWorldPosition(V());const q=(B0[id]??=h.clone());const c=q.clone().lerp(h,.25),k=sm(0,1,u/D),d=mix(o.d??.95,o.d2??((o.d??.95)*.9),k);const sg=o.back?-1:1,l=c.clone().add(V((o.lx??-.03)*sg,o.ly??-.02,0));look(l.clone().add(V((o.dx??.22)*d*sg,(o.dy??.16)*d,d*sg)),l,o.f??24);return{focus:h,ap:o.ap??.55}};
