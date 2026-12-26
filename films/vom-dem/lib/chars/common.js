import {THREE,V,PI,cl,mix,sm,C,G_,mat,cloth,fur,blob,Tube,mesh,lathe,rbox,canvasTex} from '../core.js';
export const lc=(a,b,k)=>C(a).lerp(C(b),cl(k));
export const gs=(x,m,s)=>Math.exp(-(((x-m)/s)**2));
// tai meo nhon: goc o chan tai. w,h,d (met). mau ngoai / trong
export function earCat(w,h,d,co,ci,o={}){const sh=q=>{const y=(q.y+1)/2,t=Math.pow(y,.85);const wd=(1-t)**.62*(1+.25*Math.sin(t*PI));const l=Math.hypot(q.x,q.z)||1;const x=q.x/l*wd*Math.min(1,l*1.6)*w/2,z=q.z/l*wd*Math.min(1,l*1.6)*d/2;return V(x,y*h-.012,z-(q.z>0?.012*Math.sin(t*PI):0)+t*t*(o.fwd??.0)*h)};
 return fur(blob(sh,{n:20,r:w*.5,uvs:w*.2,col:(q,p)=>{const t=p.y/h,k=q.z>.12?sm(w*.36*(1-t)**.7,w*.24*(1-t)**.7,Math.abs(p.x))*sm(.93,.7,t):0;return lc(co,ci,k)},len:(q,p)=>q.z>.12&&Math.abs(p.x)<w*.3*(1-p.y/h)?.35:1}),{len:o.len??.013,shells:10})}
// tai ru (de, cho): treo xuong -y tu goc
export function earDrop(w,h,d,co,ci,o={}){const sh=q=>{const t=(1-q.y)/2,wd=(Math.sin(cl(.13+t*.87)*PI*.93)**.55)*(.45+.72*t)*(o.sh?o.sh(t):1);const l=Math.hypot(q.x,q.z)||1,k=Math.min(1,l*1.5);return V(q.x/l*wd*k*w/2,-t*h+.01,q.z/l*wd*k*d/2+(o.cup??.02)*(q.z>0?-1:.4)*(1-(q.x/l)**2)*wd)};
 return fur(blob(sh,{n:22,r:w*.5,uvs:w*.22,col:(q,p)=>{const k=q.z>.1?sm(w*.40,w*.2,Math.abs(p.x))*sm(0,.2,-p.y/h)*sm(1,.8,-p.y/h):0;return lc(co,ci,k*(o.ik??1))},len:q=>q.z>.1?.6:1,comb:()=>V(0,-.5,0)}),{len:o.len??.014,shells:12,droop:.5})}
// tai tron (chuot, khi)
export const earRound=(r,d,co,ci,o={})=>fur(blob(q=>V(q.x*r,q.y*r*(o.k??1),q.z*d*(1-.75*(q.z>0?1:0)*(1-Math.min(1,(q.x*q.x+q.y*q.y)*1.4)))+(q.z>0?-d*.0:0)),{n:20,r,uvs:r*.39,col:(q,p)=>lc(co,ci,q.z>0?sm(r*.80,r*.62,Math.hypot(p.x,p.y/(o.k??1))):0),len:(q,p)=>q.z>0&&Math.hypot(p.x,p.y)<r*.75?.2:1}),{len:o.len??.010,shells:9});
// giay: chieu dai l, rong w, cao h
export function shoe(l,w,h,c,so,o={}){const g=new THREE.Group();const m=o.mat||mat(c,o.r??.55);const f=q=>{const z=q.z,y=q.y;const hh=h*(z>0?mix(1,.72,z):1);return V(q.x*w/2*(1+.12*z),Math.max(-.02,y)*hh+.022,z*l/2+l*.17)};g.add(mesh(blob(f,{n:18}),m));const s=q=>V(q.x*(w/2+.006)*(1+.12*q.z),cl(q.y*2,-1,1)*.012+.012,q.z*(l/2+.006)+l*.17);g.add(mesh(blob(s,{n:12}),mat(so,.8)));if(o.lace){for(let i=0;i<3;i++){const t=new Tube({n:8,m:6,rad:()=>.0055});t.set(u=>{const x=(u*2-1);return V(x*w*.27,h*(.94-.13*i)-Math.abs(x)*h*.22+.022,l*(.22+.085*i))});g.add(new THREE.Mesh(t.g,mat(o.lace,.9)))}}return g}
export const button=(r,c,o={})=>{const g=new THREE.Group();g.add(mesh(lathe([[0,r*.28],[r*.6,r*.26],[r*.8,r*.42],[r,r*.3],[r,0],[0,0]],20),mat(c,o.r??.4,o.m??0)));g.rotation.x=PI/2;return G_(g)};
export const whiskers=(face,h,o={})=>{const g=new THREE.Group();const m=mat(o.c??0xfff4e0,.4);for(const s of[-1,1])for(let i=0;i<3;i++){const t=new Tube({n:8,m:5,rad:u=>.0017*(1-u*.8)});t.set(u=>V(s*(o.x+u*o.l),o.y+(1-i)*.018+(1-i)*u*o.l*.22-u*u*.03,o.z-u*u*.05));g.add(new THREE.Mesh(t.g,m))}return g};
