// MO SO SINH - be De hong mui trang, quan khan kem. Dat vao tay nguoi be: be.g la goc o lung be, mat nhin +z, dau huong +y
import {THREE,V,PI,cl,mix,sm,rnd,C,G_,mat,cloth,fur,blob,Tube,mesh} from '../core.js';
import {Face,headShape,hand,ik} from '../rig.js';
import {lc,gs,earDrop} from './common.js';
export const PINK=0xf7aab8,PINKD=0xe88398,MUZ=0xfff3ea,HORN=0xf1cf9a;
// lon xoan: qua cau co ranh xoan oc, long theo ranh
export function curl(r,seed=1,o={}){const rn=rnd(seed*77+3),ph=rn()*6.28,dir=rn()<.5?-1:1;const f=q=>{const a=Math.atan2(q.y,q.x),l=Math.hypot(q.x,q.y),sp=Math.sin(a*dir+l*8.5+ph);const k=1+.10*sp*sm(-.35,.2,q.z)*sm(0,.25,l);return V(q.x*r*k,q.y*r*k,q.z*r*.72*k)};
 const co=o.c??PINK,cd=o.d??0xe88098;return fur(blob(f,{n:o.n??18,r,uvs:r*.4,col:q=>{const a=Math.atan2(q.y,q.x),l=Math.hypot(q.x,q.y),sp=Math.sin(a*dir+l*8.5+ph);return lc(cd,co,.35+.65*sm(-.9,.35,sp)).multiplyScalar(.96+rn()*.05)},comb:q=>{const l=Math.hypot(q.x,q.y)||1;return V(-q.y/l*dir*1.1,q.x/l*dir*1.1,0)}}),{len:(o.len??.10)*r+.002,shells:o.shells??8,den:9,root:.62,tip:1.14})}
export function goatHead(k,o={}){// k: ti le (1 = dau Mo 8 tuoi, ban kinh .2)
 const r=[.205*k,.172*k,.180*k],f=headShape(r,[[[.66,-.40,.55],.030*k,[.42,.36]],[[-.66,-.40,.55],.030*k,[.42,.36]],[[0,-.30,.95],.030*k,[.30,.26]],[[0,.9,.3],-.012*k,.6]]);
 return{f,r:.19*k,n:52,flen:.011*k+.0015,shells:14,den:10,col:(d,p)=>{const x=p.x/k,y=p.y/k,z=p.z/k;const c=C(PINK);c.lerp(C(0xfcc4cc),gs(y,.02,.09)*.5*(z>0?1:0));const m=sm(1.25,.45,Math.hypot(x/.098,(y+.088)/.078))*sm(.02,.09,z);const m2=sm(1.2,.5,Math.hypot(x/.026,(y+.018)/.06))*(z>0?1:0);c.lerp(C(MUZ),Math.max(m,m2*.55)*.98);c.lerp(C(0xf66a80),.55*gs(Math.hypot((Math.abs(x)-.138)/1.15,y+.062),0,.042)*(z>0?1:0));return c},comb:d=>V(d.x*.2,-.25,0),fur:{tip:1.12,root:.7},
  eye:{x:.080*k,y:.012*k,w:.098*k,h:.112*k,skin:0xf8b0bc,iris:0x4a2208,iris2:0x9a5c18,lash:.075,lashes:5,ls:k,in:.34,ir:.72,pup:.66,...o.eye},
  brow:{x:.082*k,y:.092*k,w:.062*k,t:.0062*k,c:0x8a4430,arch:.010*k,k,...o.brow},nose:{y:-.047*k,w:.034*k,h:.022*k,d:.020*k,c:0xf38a92,line:1},mouth:{y:-.098*k,w:.125*k,h:.09*k,omega:.13,mw:.42,off:.004*k,line:0x7a3630,...o.mouth},ears:o.ears,extra:o.extra}}
export function moBe(){const k=.50;
 const head=goatHead(k,{eye:{lashes:4,w:.108*k,h:.122*k,x:.086*k,y:.004*k},ears:[-1,1].map(s=>({m:earDrop(.115*k,.175*k,.05*k,PINK,0xf7a9b0,{len:.007}),p:[s*.172*k,.055*k,-.015*k],r:[-.1,s*.25,s*1.02],mv:[-.15,0,1]})),
  extra:F=>{const g=F.g;const L=[[.165,.05,-.07,.055],[-.165,.05,-.07,.055],[.10,.06,-.14,.07],[-.10,.06,-.14,.07],[0,.10,-.15,.075],[0,-.02,-.165,.07],[.09,-.04,-.14,.06],[-.09,-.04,-.14,.06],[.10,.13,-.09,.06],[-.10,.13,-.09,.06],[0,.17,-.09,.065],[0,.155,.105,.068],[.066,.142,.088,.046],[-.066,.142,.088,.046],[.036,.178,.045,.05],[-.036,.178,.045,.05],[.115,.115,.05,.042],[-.115,.115,.05,.042],[0,.185,-.02,.056],[.08,.165,-.02,.05],[-.08,.165,-.02,.05],[.14,.09,-.05,.05],[-.14,.09,-.05,.05]];const cs=L.map(([x,y,z,r],i)=>{const c=curl(r*k,i+1,{n:14});c.position.set(x*k,y*k,z*k);c.lookAt(V(x*k*2.2,y*k*1.7,z*k*2+.05));g.add(c);return c});
   for(const s of[-1,1]){const t=new Tube({n:10,m:12,rad:u=>.021*k*(1-u*.72)*(1+.07*Math.sin(u*30))+(u>.93?-.002*k:0)});t.set(u=>V(s*(.052+.018*u)*k,(.185+.052*u)*k,(.03-.012*u*u)*k));g.add(mesh(t.g,mat(HORN,.5)))}}});
 const g=new THREE.Group();const face=new Face(head);const hd=new THREE.Group();hd.add(face.g);hd.position.set(0,.175,.028);
 // khan quan: than kem co nep vat cheo
 const F=(d)=>{const y=d.y*.158,t=(d.y+1)/2;const q=Math.sqrt(Math.max(1e-4,1-d.y*d.y))**-.45;let w=.088*q*(1-.22*sm(.5,0,t)),z=.074*q*(1-.15*sm(.5,0,t));const a=Math.atan2(d.x,d.z);const fold=.0045*Math.sin(a*2.2+y*62)*sm(1,.6,Math.abs(d.y));return V(d.x*(w+fold)*1.04,y,d.z*(z+fold)*1.04)};
 const kh=cloth(0xfff0d6,{knit:1,rep:5,n:.5});const body=mesh(blob(F,{n:44,uvs:.25}),kh);g.add(body);
 const flap=new Tube({n:26,m:10,rad:u=>[.030*(1-.3*u),.010]});flap.set(u=>{const a=mix(-1.5,1.7,u);return V(Math.sin(a)*.094,mix(.095,-.035,u),Math.cos(a)*.079)},V(0,1,0));g.add(mesh(flap.g,kh));
 // mu trum + vien
 const hood=new Tube({n:40,m:10,rad:()=>[.0165,.0165]});hood.set(u=>{const a=u*2*PI;return V(Math.sin(a)*.093,.118+Math.cos(a)*.016,.006+Math.cos(a)*.062)},V(0,1,0));g.add(mesh(hood.g,kh));
 g.add(hd);
 // tay nho ra
 const arms=[-1,1].map(s=>{const t=new Tube({n:9,m:10,rad:u=>mix(.0165,.0140,u),uvx:.1,uvy:.12,col:()=>C(PINK)});const m=fur(t.g,{len:.005,shells:7,den:10});g.add(m);const h=hand({col:0xf9b6c0,s:.46,flen:.004});g.add(h.g);return{s,t,h,m}});
 const self={g,face,head:hd,body,P:{},pose(P){this.P=P;hd.rotation.set((P.hp||0),(P.hy||0),-(P.hr||0),'YXZ');hd.position.set(0,.175+(P.neck||0),.028);face.set(P);body.scale.set(1+(P.breath||0)*.012+(P.sq||0)*-.04,1+(P.sq||0)*.06,1+(P.breath||0)*.02);
  for(const a of arms){const k=a.s<0?'R':'L',o=P['arm'+k]??0;const S=V(a.s*.066,.085,.052),T=P['h'+k]?V(...P['h'+k]):V(mix(a.s*.05,a.s*.088,o),mix(.055,.13,o),mix(.082,.125,o));const v=o>.02||P['h'+k];a.m.visible=a.h.g.visible=!!v;if(!v)continue;const I=ik(S,T,.045,.045,V(a.s*.7,-.6,.2));const m1=S.clone().lerp(I.e,.6),m2=I.e.clone().lerp(I.w,.4);a.t.set(t=>{const u=1-t;return V().addScaledVector(S,u*u*u).addScaledVector(m1,3*u*u*t).addScaledVector(m2,3*u*t*t).addScaledVector(I.w,t*t*t)});const y=I.w.clone().sub(I.e).normalize().negate(),z=V(-a.s*.4,0,1);z.addScaledVector(y,-z.dot(y)).normalize();a.h.g.position.copy(I.w);a.h.g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V().crossVectors(y,z),y,z));const rr=P['r'+k];if(rr)a.h.g.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(...rr)));a.h.g.scale.set(a.s<0?1:-1,1,1);a.h.set(P['g'+k]??P.grip??.6)}return this},
  arms,handW(s,v=V()){return arms[s<0?0:1].h.slot.localToWorld(v.clone())}};
 self.pose({});return self}
