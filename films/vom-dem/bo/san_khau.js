// SAN KHAU DUNG CHUNG cho moi tap (ban trung lap cua tap01/stage.js: khong dinh voi cot truyen tap nao).
// Tap moi: import * as G from '../bo/san_khau.js'; await G.nap({nv:[...],bc:[...],bien}); G.dungPhim({SHOTS,DUR,SH}).
import {THREE,V,PI,cl,mix,sm,rnd,C,S,Q,light,look,sunAt,render,shotJPG,key,fill,ui,uiClear,W,H,mesh,mat,rbox,canvasTex,lathe,cloth,Tube} from '../lib/core.js';
import {track,live,walk,look2,EZ,lerpP} from '../lib/rig.js';
import {NV,MODS,napNV,taoNV} from './nhan_vat.js';import {BC,napBC,taoBC} from './boi_canh.js';import {CHU} from './quy_chuan.js';
export {THREE,V,PI,cl,mix,sm,rnd,C,S,light,look,sunAt,key,fill,W,H,mesh,mat,rbox,canvasTex,lathe,cloth,Tube,track,live,walk,look2,EZ,lerpP,NV,BC,MODS};
const CH={},SET={},props=[];let BIEN=null;
// ---------- nap. bien: ten bien the trang phuc/trang tri (lib/bien_the/<ten>.js); bo trong = ngoai hinh goc. Thu nhanh: them bien=<ten> vao query
export async function nap({nv=[],bc=[],bien}={}){bien=Q.get('bien')??bien;if(bien&&bien!=='goc')BIEN=await import(`../lib/bien_the/${bien}.js`);await napNV(nv);await napBC(bc);await chuCai()}
export const ch=k=>{if(!CH[k]){const c=CH[k]=taoNV(k,BIEN);S.add(c.g);c.pose({});if(c.head&&c.d){c.HY=c.head.position.y;c.HZ=c.head.position.z}}CH[k].g.visible=true;return CH[k]};
export const set=k=>{if(!SET[k]){SET[k]=taoBC(k,BIEN);S.add(SET[k].g)}SET[k].g.visible=true;return SET[k]};
export const prop=o=>{props.push(o);S.add(o);return o};
export function anHet(){for(const k in CH)CH[k].g.visible=false;for(const k in SET)SET[k].g.visible=false;for(const p of props)p.visible=false;key.intensity=fill.intensity=0}
// dat boi canh + anh sang + vung nang trong mot lenh. o: {l: anh sang, at: tam vung bong do, sr: ban kinh}
export const canh=(k,t,st={},o={})=>{const s=set(k);light(o.l||s.light);s.update(t,st);sunAt(V(...(o.at||[0,1,0])),o.sr??4);return s};
export const den=(l,p,c,i,d=6)=>{l.position.set(...p);l.color.set(c);l.intensity=i;l.distance=d}; // chi dung key va fill
// goc may mau cua boi canh; d: so nho dich ngang theo k 0..1 cho may song
export const gocMau=(s,i=0,k=0,d=.12)=>{const[p,l,f,,o]=s.CAMS[i];const a=V(...p),b=V(...l),r=V().subVectors(b,a).cross(V(0,1,0)).normalize();look(a.addScaledVector(r,(k-.5)*d),b,f);return{focus:o?.focus?V(...o.focus):b,ap:o?.ap??.3}};
// ---------- dien. K=[[giay,{tu the},ease?],...] moi khoa ghi de len trang thai truoc. Tra ve ham (u, {cong them})
const CONG=new Set(['hip','hx','hz','lean','side','twist','hp','hy','hr','sq','y','tailS','ear','earL','earR']);
export const act=(k,K,o={})=>{const tr=track(K,o.base||{}),seed=[...k].reduce((a,c)=>a+c.charCodeAt(0),0);return(u,x={})=>{const P=live(tr,u,{seed,...o});for(const n in x){const v=x[n];P[n]=typeof v==='number'&&typeof P[n]==='number'&&CONG.has(n)?P[n]+v:v}return ch(k).pose(P)}};
export const xuoiTay=(k,dy=0)=>{const b=ch(k).b;return{hL:[b.shX+.13,b.hipY+.02+dy,.05],hR:[-b.shX-.13,b.hipY+.02+dy,.05]}};
export const ngoi=k=>({...(MODS[k][NV[k].ngoi]||{})});
export const nhin=(k,p)=>look2(ch(k),p.isVector3?p:V(...p)); // {hy,hp} de dau quay ve diem p
export const mieng=(k,dx=0,dy=0,dz=.05)=>{const c=ch(k),h=c.d.head;return[dx,c.HY+(h.mouth?.y??-.08)+dy,c.HZ+h.r*1.12+dz]};
export const suyt=k=>({hR:mieng(k,-.01,-.035,.075),pR:[-.9,-.35,.25],gR:.85,uR:[.9,0,.3]});
export const huong=(a,b)=>Math.atan2(b[0]-a[0],b[1]-a[1]);
// di tu a toi b ([x,z]) trong [u0,u1]; arms: do vung tay, len: do dai buoc
export const di=(u,u0,u1,a,b,o={})=>{const k=cl((u-u0)/(u1-u0)),e=o.lin?k:sm(0,1,k)*.5+k*.5,D=Math.hypot(b[0]-a[0],b[1]-a[1]),n=o.n??Math.max(1,Math.round(D/(o.len??.55))),w=walk(e*n+(o.ph||0),{st:.16,h:.07,...o}),d=k>0&&k<1?Math.min(1,cl((u-u0)/.25),cl((u1-u)/.25)):0,f=v=>v.map((q,i)=>i?q*d:q);
 const r={x:mix(a[0],b[0],e),z:mix(a[1],b[1],e),yaw:o.yaw??huong(a,b),fR:f(w.fR),fL:f(w.fL),frR:[w.frR[0]*d,-.1,0],frL:[w.frL[0]*d,.1,0],hip:w.hip*d,hx:w.hx*d,side:w.side*d,twist:w.twist*d};if(o.arms){const Y=(o.ay??.62)+Math.abs(w.az)*.3,q=w.az*o.arms*d;r.hL=[.27,Y,.05+q];r.hR=[-.27,Y,.05-q]}return r};
// be (so sinh) trong tay me: goi sau khi me da pose({...MODS.me.BE,...})
export const beBe=(m,P={},o={})=>{const b=ch('be');b.pose({lid:.4,smile:.5,armL:.6,armR:.5,breath:0,...P});MODS.me.beTrongTay(m,b,{dau:[.90,.42,.10],mat:[.02,.36,.93],...o});return b};
// ---------- may quay. K=[[giay,[vi tri],[diem nhin],tieu cu,{ap,f:[diem net]},ease?],...]
export const may=(K,o={})=>{const tr=track(K.map(([u,p,l,f,x,e])=>[u,{p,l,v:f,...(x||{})},e])),h=o.hand??.004,s=o.s??3,n=(u,f,q)=>Math.sin(u*f+q*s)*.6+Math.sin(u*f*1.63+q*2.1*s)*.4;return u=>{const c=tr(u);look(V(c.p[0]+n(u,.8,1)*h,c.p[1]+n(u,.7,2)*h,c.p[2]+n(u,.6,3)*h),V(c.l[0]+n(u,.9,4)*h,c.l[1]+n(u,.75,5)*h,c.l[2]),c.v,c.roll||0);return{focus:V(...(c.f||c.l)),ap:c.ap??.55}}};
export const canMat=(k,o={})=>{const h=ch(k).head.getWorldPosition(V()),d=o.d??1.5,a=(ch(k).P.yaw||0)+(o.goc??.3);look(h.clone().add(V(Math.sin(a)*d,(o.dy??.06)*d,Math.cos(a)*d)),h,o.f??24);return{focus:h.clone().add(V(Math.sin(a)*.15,0,Math.cos(a)*.15)),ap:o.ap??.5}};
export const nhip=(t,c,w=.2)=>Math.exp(-(((t-c)/w)**2)),song=(t,f=1,p=0)=>Math.sin(t*f*2*PI+p);
// ---------- chu: chi dung o the tieu de
async function chuCai(){for(const[f,u]of[['latin','U+0000-00FF,U+2010-2027'],['latin-ext','U+0100-0101,U+0104-0127,U+012A-0167,U+016A-019F,U+01A2-01AE,U+01B1-024F'],['vietnamese','U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB']]){const q=new FontFace('Baloo2',`url(/v/lib/font/baloo-2-${f}-800-normal.woff2)`,{unicodeRange:u});await q.load();document.fonts.add(q)}}
export function chu(txt,x,y,co,a,u,o={}){const c=ui();c.save();c.scale(W/1920,W/1920);c.font=`800 ${co}px Baloo2`;c.lineJoin='round';c.lineWidth=co*.17;c.strokeStyle=o.st||CHU.vien;c.fillStyle=o.c||'#fff3da';let cx=x-c.measureText(txt).width/2,i=0;for(const g of txt){const gw=c.measureText(g).width,e=EZ.back(cl((u-i++*.035)/.45));if(e>0){c.save();c.globalAlpha=a*cl(e);c.translate(cx+gw/2,y+(1-e)*26);c.scale(.6+.4*e,.6+.4*e);c.textAlign='center';c.shadowColor='rgba(40,15,40,.35)';c.shadowBlur=co*.16;c.strokeText(g,0,0);c.shadowColor='transparent';c.fillText(g,0,0);c.restore()}cx+=gw}c.restore()}
export const tieuDe=(ten,a,u)=>{chu(CHU.tieuDe,960,372,142,a,u-.3,{c:CHU.mau});chu(ten,960,492,66,a,u-1.3,{c:'#ffffff',st:'#8a3f5c'})};
// ---------- phim: noi SHOTS (timeline.mjs) voi SH (cac canh). window.frame(t) dung duoc theo thu tu bat ky
export function dungPhim({SHOTS,DUR,SH}){const F={};window.frame=t=>{t=Math.min(t,DUR-1e-4);const s=SHOTS.find(s=>t+1e-6>=s.a&&t+1e-6<s.b)||SHOTS.at(-1),u=Math.max(0,t-s.a);uiClear();anHet();if(!F[s.id]){if(!SH[s.id])throw Error('chua dung canh '+s.id);F[s.id]=SH[s.id](s);anHet()}render(F[s.id](u,t,u/s.d)||{});return shotJPG()};window.shots=SHOTS;window.done=1}
