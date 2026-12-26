// DAU VAN ngoai hinh: do luoi hinh, vi tri, mau cua tung nhan vat va boi canh GOC. Chay qua: node bo/kiem_tra.cjs khoa
import {THREE} from '../lib/core.js';import {NV,LOAI,napNV,taoNV} from './nhan_vat.js';import {BC,napBC,taoBC} from './boi_canh.js';
const r=(v,n=4)=>+(+v).toFixed(n),cv=document.createElement('canvas');cv.width=cv.height=24;const cx=cv.getContext('2d',{willReadFrequently:true});
const mauTex=t=>{const i=t?.image;if(!(i instanceof HTMLCanvasElement))return[1,1,1];cx.clearRect(0,0,24,24);cx.imageSmoothingQuality='high';cx.drawImage(i,0,0,24,24);const d=cx.getImageData(0,0,24,24).data,s=[0,0,0];for(let k=0;k<d.length;k+=4)for(let j=0;j<3;j++)s[j]+=d[k+j]/255/576;return s};
const p=new THREE.Vector3();
function luoi(o){const g=o.geometry,P=g.attributes.position,A=g.attributes.color,n=P.count,m=[].concat(o.material)[0];const a=[0,0,0],b=[0,0,0],c=[0,0,0];for(let i=0;i<n;i++){p.fromBufferAttribute(P,i).applyMatrix4(o.matrixWorld);['x','y','z'].forEach((k,j)=>{a[j]+=p[k]/n;b[j]+=p[k]*p[k]/n});if(A){c[0]+=A.getX(i)/n;c[1]+=A.getY(i)/n;c[2]+=A.getZ(i)/n}}
 const mt=m.color?[m.color.r,m.color.g,m.color.b]:[1,1,1],tx=mauTex(m.map);return[n,o.count??1,...a.map(v=>r(v)),...b.map((v,j)=>r(Math.sqrt(Math.max(0,v-a[j]*a[j])))),...[0,1,2].map(j=>r((A?c[j]:1)*mt[j]*tx[j],3))]}
function do_(g){g.updateMatrixWorld(true);const L=[];g.traverse(o=>{if(o.isMesh&&o.geometry?.attributes.position)L.push(luoi(o))});return L}
// boi canh: gop lai thanh tong, vi luoi rat nhieu
const gop=L=>{const N=L.reduce((s,l)=>s+l[0]*l[1],0);return[[N,L.length,...[2,3,4,5,6,7].map(k=>r(L.reduce((s,l)=>s+l[k]*l[0]*l[1],0)/N,3)),...[8,9,10].map(k=>r(L.reduce((s,l)=>s+l[k]*l[0]*l[1],0)/N,3))]]};
window.dauVan=async(loai,k)=>{if(loai==='nv'){await napNV([k]);const c=taoNV(k);c.pose({breath:0});return do_(c.g)}await napBC([k]);const s=taoBC(k);s.update?.(1,{});return gop(do_(s.g))};
window.danhSach=[...Object.keys(NV).map(k=>['nv',k]),...LOAI.map(l=>['nv',`cd:${l}:1`]),...Object.keys(BC).map(k=>['bc',k])];window.done=1;
