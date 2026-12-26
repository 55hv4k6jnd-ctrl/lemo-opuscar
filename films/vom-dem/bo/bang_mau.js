// BANG MAU de so nhan vat. khung 0: ca doi hinh theo dung ti le cao; khung 1..9: tung nhan vat (4 goc + 4 net mat); 10: cu dan nen.
// node thu.cjs bo/bang_mau thu/mau 960 - 0:11:1   (them bien=tet thay cho '-' de xem bien the)
import * as G from './san_khau.js';import {render} from '../lib/core.js';
const {V,PI,NV,W,H,S,mesh,mat,THREE,ch,look,light,sunAt}=G,K=Object.keys(NV),CD=['buffalo','goat','tiger','pig','horse','dog'].map((l,i)=>`cd:${l}:${i+1}`);
await G.nap({nv:[...K,'cd']});const san=mesh(new THREE.CircleGeometry(9,64),mat(0xd9b48c,.95));san.rotation.x=-PI/2;S.add(san);
const E=[{},{smile:1,happy:1,lid:1,open:.7,teeth:1,brow:.6},{lid:.05,wide:1,brow:1,open:.35,round:1,smile:0,pup:.45},{smile:-.6,brow:.3,browT:-1,gx:-.3,gy:.4,wet:1}];
const tay=k=>k==='be'?{armL:1,armR:.6}:G.xuoiTay(k);
const dat=(k,P)=>{ch(k).pose(P);if(k==='be'){ch(k).g.position.set(P.x||0,.17,0);ch(k).g.updateMatrixWorld(true)}return ch(k)};
const hang=(L,sp)=>{G.anHet();light('bepsang');let x=0;const X=L.map((k,i)=>{const w=sp(k);x+=w/2;const q=x;x+=w/2;return q});L.forEach((k,i)=>dat(k,{...(k.startsWith('cd')?{}:tay(k)),x:X[i]-x/2,breath:0}));look(V(0,1.0,7.2),V(0,.80,0),Math.max(16,x*8.6*9/16));sunAt(V(0,.8,0),x*.62);render({focus:V(0,.8,.2),ap:.05});return document.querySelector('canvas').toDataURL('image/jpeg',.94)};
window.frame=i=>{i=Math.round(i);if(i===0)return hang(K,k=>k==='be'?.42:.66);if(i===10)return hang(CD,()=>.8);
 const k=K[i-1],be=k==='be',h=NV[k].cao*(be?1:1.08),c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d'),ve=(n,y0,hh)=>{const w=W/4,s=w/hh*H;x.drawImage(document.querySelector('canvas'),(W-s)/2,0,s,H,n*w,y0,w,hh)};const h1=Math.round(H*.58);
 for(let n=0;n<8;n++){const m=n>=4;G.anHet();light('bepsang');const q=dat(k,{...tay(k),breath:0,...(m?E[n-4]:{})});const hp=q.head.getWorldPosition(V()),T=m?hp.clone():V(0,h*.53,0),a=m?.3:[0,PI/4,PI/2,PI][n],D=m?h*(be?2.0:k==='ct'?1.5:1.35):h*2.5;look(T.clone().add(V(Math.sin(a)*D,h*(m?.06:.1),Math.cos(a)*D)),T,m?26:27);sunAt(T,h*1.1);render({focus:hp.clone().add(V(0,0,h*.1)),ap:.2});ve(n%4,m?h1:0,m?H-h1:h1)}
 return c.toDataURL('image/jpeg',.94)};window.done=1;
