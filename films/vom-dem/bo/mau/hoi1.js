// HOI 1. Moi canh: SH.sNNN = () => { chuan bi mot lan; return (u: giay trong canh, t: giay tuyet doi, k: 0..1) => tuy chon hau ky }
// Khung duoc dung khong theo thu tu: khong luu trang thai giua cac khung, khong Math.random/Date.
import * as G from '../bo/san_khau.js';
const {V,sm,PI,act,canh,may,di,xuoiTay,nhin,canMat}=G;
export const SH={};
SH.s001=()=>u=>{const s=canh('yard',u,{chime:.12,vineH:1},{l:'bn_tieude',sr:16,at:[0,2,-4]});const o=G.gocMau(s,8,u/6,.5);G.tieuDe('__TEN__',sm(.35,1.3,u)*(1-sm(5.2,5.9,u)),u);return{...o,ap:.12,exp:.8,bloom:.2,con:1.12,fade:1-sm(0,1,u)}};
SH.s002=()=>{const a=act('mo',[[0,{smile:.9,lid:.05}],[3.2,{}],[3.7,{earL:1,wide:.5,brow:.6,open:.4,smile:1}]]),c=may([[0,[.4,.75,3.6],[1.0,.62,-.6],30],[5,[.2,.75,3.2],[.7,.62,.4],28]]);
 return(u,t)=>{canh('yard',t,{door:1,chime:.12,vineH:1},{l:'bn_sang',at:[.9,.6,0]});a(u,{...di(u,0,3.4,[1.5,-2.2],[.8,.7],{len:.38,st:.11,h:.05,arms:.7,ay:.42})});return c(u)}};
SH.s003=()=>{const b=act('bo',[[0,{x:.45,z:.35,yaw:-.25,smile:.7,...xuoiTay('bo')}],[2,{hy:-.5,smile:1,open:.3}]]),g=act('bg',[[0,{x:-.5,z:.55,yaw:.3,smile:.6,...G.MODS.bg.CHAP}],[2.4,{hy:.4,happy:.8,lid:.8}]]),c=may([[0,[0,1.25,4.4],[0,.92,0],30],[5,[.1,1.22,4.0],[0,.92,0],29]]);
 return(u,t)=>{canh('kitchen',t,{steam:.5,flame:1,shaft:.6},{at:[0,.9,0]});b(u);g(u);return c(u)}};
SH.s004=()=>{const a=act('mo',[[0,{x:0,z:.6,yaw:.1,smile:.8,...xuoiTay('mo')}],[1.2,{lid:1}],[1.35,{lid:0,wide:.7,brow:.8,open:.3,smile:1,ear:.6},'back']]);
 return(u,t,k)=>{canh('kitchen',t,{},{at:[0,.7,.6],sr:2});a(u);return canMat('mo',{d:1.7-.15*k,goc:.25})}};
