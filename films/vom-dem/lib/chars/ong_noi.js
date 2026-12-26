// ONG NOI KHI - tai xe tau dien ve huu, cao ~1.45 m ke ca mu. Long nau, mat dao hinh tim, toc mai + may bac, mu lai tau, ao khoac cham mo, gile nau, dong ho qua quyt bang dong.
// Tu the rieng: dongHo 0 = dong ho treo truoc gile, 1 = nam trong tay PHAI (day xich noi ve gile); mu = nhac mu len (0..1), muR = nghieng mu;
//   duoi (dai ~1.1 m, tu lo, khong dung ch.tail cua rig): tailS lac ngang, tailC do cuon (2.4), tailL nhac, tailW song, tailX = -1 ben phai ong | 1 ben trai;
//   tailPath(t,b0,inv)->Vector3 he goc nhan vat, hoac dung ch.tailTo([diem the gioi...],{r,turns,axis,dir}) : duoi di qua cac diem, vong moc OM QUANH DIEM CUOI; tailK 0..1 hoa tu dang nghi sang tailPath (dien moc / buong). axis = huong thanh bi moc.
// Neo: ch.dongHo, ch.mu, ch.duoiTip (dau duoi, Vector3 the gioi). Ngoi ghe: hip ~ -.05 (hong .42), fL/fR z ~ .24.
// `may` = bo do may dung chung voi ba_noi.js (vai om than, manh vai, lon long, gau ao, day thuoc).
import {THREE,V,PI,cl,mix,sm,rnd,C,G_,mat,cloth,fur,blob,Tube,mesh,lathe,rbox,canvasTex} from '../core.js';
import {Character,headShape,onFace} from '../rig.js';
import {lc,gs,shoe,button} from './common.js';
const Y=V(0,1,0),TAU=PI*2;
// ---------- vai om theo than: at(v,a,off) v 0 co..1 gau, a = goc quanh than (0 truoc, + ve ben trai nhan vat)
class Vai{constructor(ch,o){this.ch=ch;this.o={top:.95,drop:.1,flare:.2,gap:()=>.012,...o};this.L=[]}
 frame(P){const T=this.ch.torso,h=P.twist*.5;this.fz=V(Math.sin(h),0,Math.cos(h));this.hip=T.p[0];this.dn=T.T[0].clone().negate().lerp(V(0,-1,0),.7).normalize();
  this.sit=this.ch.legs.map(l=>cl((l.tr.p[7].clone().sub(this.hip).dot(this.fz)-.07)/.13));for(const f of this.L)f()}
 at(v,a,off=0){const{o,ch}=this,T=ch.torso,L=ch.b.torsoL,tl=o.top*L,s=v*(tl+o.drop);let c,tg,t=0,b=0;if(s<=tl){t=Math.min(1,o.top-s/L);const j=Math.min(25.999,t*26),i=j|0;c=T.p[i].clone().lerp(T.p[i+1],j-i);tg=T.T[i].clone().lerp(T.T[i+1],j-i).normalize();if(o.top-s/L>1)c.addScaledVector(tg,(o.top-s/L-1)*L)}else{b=s-tl;c=this.hip.clone().addScaledVector(this.dn,b);tg=this.dn.clone().negate()}
  const n=this.fz.clone().addScaledVector(tg,-this.fz.dot(tg)).normalize(),bi=V().crossVectors(tg,n),r=T.rad(t),ca=Math.cos(a),sa=Math.sin(a),g=o.gap(v,a)+off+b*o.flare;c.addScaledVector(n,ca*(r[1]+g)).addScaledVector(bi,sa*(r[0]+g));
  if(b>0&&ca>0){const k=mix(this.sit[0],this.sit[1],cl(.5+sa))*ca**.6;c.addScaledVector(this.fz,k*b*.95);c.y+=k*b*.9}return c}
 // luoi: f(i 0..1, j 0..1)->[v,a,off]; loop = khep vong
 grid(f,n,m,mt,o={}){const N=(n+1)*(m+1),A=new Float32Array(N*3),U=new Float32Array(N*2),I=[];for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){const k=i*(m+1)+j,[v,a]=f(i/n,j/m);U[k*2]=a*.13;U[k*2+1]=-v*.42;if(i<n&&j<m)I.push(k,k+m+1,k+1,k+1,k+m+1,k+m+2)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(A,3).setUsage(THREE.DynamicDrawUsage));g.setAttribute('uv',new THREE.BufferAttribute(o.uv?new Float32Array([].concat(...Array.from({length:N},(_,k)=>o.uv((k/(m+1)|0)/n,(k%(m+1))/m)))):U,2));g.setIndex(I);
  const q=mesh(g,mt);q.frustumCulled=false;this.ch.g.add(q);this.L.push(()=>{for(let i=0;i<=n;i++)for(let j=0;j<=m;j++)this.at(...f(i/n,j/m)).toArray(A,(i*(m+1)+j)*3);g.attributes.position.needsUpdate=true;g.computeVertexNormals();if(o.loop){const B=g.attributes.normal.array;for(let i=0;i<=n;i++){const a=i*(m+1)*3,b=a+m*3,v=V(B[a]+B[b],B[a+1]+B[b+1],B[a+2]+B[b+2]).normalize();v.toArray(B,a);v.toArray(B,b)}}g.attributes.normal.needsUpdate=true});return q}
 // vien / day chay tren mat vai: f(t)->[v,a,off]
 pipe(f,r,mt,n=40){const t=new Tube({n,m:7,rad:()=>r,uvx:.03,uvy:.6}),q=mesh(t.g,mt);q.frustumCulled=false;this.ch.g.add(q);this.L.push(()=>t.set(k=>this.at(...f(k)),V(.3,.2,1)));return q}
 // gan vat cung (khuy) len mat vai
 pin(ob,v,a,off=0){this.ch.g.add(ob);this.L.push(()=>{const p=this.at(v,a,off),x=this.at(v,a+.06,off).sub(p),y=this.at(v-.03,a,off).sub(p);const z=V().crossVectors(x,y).normalize();x.normalize();y.crossVectors(z,x);ob.position.copy(p);ob.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,z))});return ob}
 // tui op: goc (v0,v1,a0,a1) phong nhe, bo goc
 pocket(v0,v1,a0,a1,mt,h=.007){return this.grid((i,j)=>{const x=j*2-1,y=i*2-1,e=Math.min(1-Math.abs(x),1-Math.abs(y));const q=1-.10*Math.max(0,Math.abs(y)**8)*(y>0?1:0);return[mix(v0,v1,i),mix(a0,a1,.5+x*.5*q),.0005+h*sm(0,.13,e)]},12,12,mt)}}
// lon long: L=[{p:[V..],r,f(det),c0,c1}] gop thanh 1 luoi long
function locks(L,o={}){const P=[],N=[],U=[],K=[],I=[],A=[];for(const l of L){const n=o.n??9,m=o.m??7,cu=new THREE.CatmullRomCurve3(l.p),len=cu.getLength();const t=new Tube({n,m,rad:u=>{const k=l.r*(l.blunt?Math.sqrt(cl((1-u)*4+.02))*(.42+.58*sm(0,.22,u)):Math.pow(1-u,.62)*(.22+1.08*Math.sin(PI*Math.min(1,u*1.15+.04)))+.0006);return[k,k*(l.f??.6)]},uvx:l.r*6,uvy:len});t.set(u=>cu.getPoint(u),l.up||V(0,0,1));const b=P.length/3;P.push(...t.P);N.push(...t.N);U.push(...t.g.attributes.uv.array.map((x,i)=>x+(i%2?l.r*31:l.r*17)));for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const q=lc(l.c0,l.c1??l.c0,j/n);K.push(q.r,q.g,q.b);A.push(mix(.7,1,j/n))}for(const i of t.g.index.array)I.push(i+b)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setAttribute('color',new THREE.Float32BufferAttribute(K,3));g.setAttribute('aLen',new THREE.Float32BufferAttribute(A,1));g.setIndex(I);return o.geo?g:fur(g,{len:.006,shells:7,den:9,root:.78,...o})}
// gau ao / gau quan lat: vong cuon gan cuoi ong tube
function cuff(ch,tb,r,h,mt,o={}){const g=mesh(lathe([[r*.86,h*.5],[r*.98,h*.55],[r+.006,h*.40],[r+.007,-h*.35],[r+.001,-h*.52],[r*.88,-h*.5],[r*.80,-h*.2]],28,{n:30}),mt);g.material.side=2;ch.g.add(g);return()=>{const n=tb.n,t=tb.T[n];g.position.copy(tb.p[n]).addScaledVector(t,o.d??0);g.quaternion.setFromUnitVectors(Y,t.clone().negate())}}
// co tay: khoi long lap khe giua ong tay va ban tay
function wrist(ch,r,c,len=.011){for(const a of ch.arms)a.h.g.add(fur(blob(d=>V(d.x*r,d.y*r*1.05+.004,d.z*r),{n:12,r,uvs:r*.39,col:()=>C(c)}),{len,shells:9,den:9}))}
export const may={Vai,locks,cuff,wrist};
// ---------- MU LAI TAU
function capMesh(){const g=G_(),na=cloth(0x2c3c68,{rep:30,n:.7}),dk=cloth(0x24325a,{rep:30,n:.7}),br=mat(0xd6a648,.28,.85);
 const sh=(pts,m)=>{const q=mesh(lathe(pts,56),m);q.scale.z=.97;g.add(q);return q};
 sh([[.2,-.012],[.207,-.008],[.208,.01],[.207,.045],[.2,.055]],dk);
 sh([[.200,.046],[.214,.054],[.238,.070],[.254,.094],[.252,.116],[.228,.132],[.16,.144],[.07,.148],[0,.149]],na);
 const pp=new Tube({n:64,m:7,rad:()=>.0045});pp.set(t=>V(Math.sin(t*TAU)*.2545,.107,Math.cos(t*TAU)*.2545*.97),Y);g.add(mesh(pp.g,dk));
 for(const k of[0,1]){const b=new Tube({n:120,m:7,rad:t=>.0042});b.set(t=>{const a=mix(-1.45,1.45,t),w=t*96+k*PI;return V(Math.sin(a)*(.2115+.0030*Math.cos(w)),.010+.0038*Math.sin(w)+.012*Math.cos(a)**2,Math.cos(a)*(.2115+.0030*Math.cos(w))*.97+.003)},Y);g.add(mesh(b.g,mat(k?0xc0b294:0x8e7c5c,.65,.15)))}
 for(const s of[-1,1])g.add(mesh(new THREE.SphereGeometry(.0165,18,14),br,s*.212,.012,.028,{s:[.6,1,1]}));
 // luoi trai: mat cong day, vuot xuong
 const vf=d=>{const a=Math.atan2(d.x,Math.max(1e-4,d.z)),l=cl(Math.hypot(d.x,d.z)),R=.198,w=Math.max(0,Math.cos(a*.98))**.55*.080;const q=(d.z>0?l:0);const r=R+w*q-(1-q)*.012;return V(Math.sin(a)*r,-.004-.034*q*q-.010*Math.sin(a)**2*3*q+d.y*.007,Math.cos(a)*r*.97)};
 g.add(mesh(blob(vf,{n:26}),dk));return g}
// ---------- DONG HO QUA QUYT (tam o moc treo, than o duoi)
function watch(){const g=G_(),b=mat(0xe0ae4c,.25,.9),e=mat(0xffffff,.32,.8,{map:canvasTex(256,256,(x)=>{x.fillStyle='#e6b657';x.fillRect(0,0,256,256);x.translate(128,128);x.strokeStyle='#8a5a1c';x.lineWidth=4;for(const r of[112,100]){x.beginPath();x.arc(0,0,r,0,7);x.stroke()}for(let i=0;i<12;i++){x.save();x.rotate(i*PI/6);x.fillStyle=i%2?'#a87428':'#8a5a1c';x.beginPath();x.moveTo(0,-20);x.quadraticCurveTo(15,-50,0,-(i%2?66:88));x.quadraticCurveTo(-15,-50,0,-20);x.fill();x.restore()}x.beginPath();x.arc(0,0,13,0,7);x.fillStyle='#8a5a1c';x.fill()},{clamp:1})});
 const R=.040,c=G_();c.position.y=-R-.026;const w=mesh(lathe([[0,.010],[R*.80,.009],[R*.86,.0115],[R*.97,.008],[R,0],[R*.97,-.008],[R*.86,-.0115],[0,-.010]],40),b);w.rotation.x=PI/2;c.add(w);for(const s of[1,-1]){const f=mesh(new THREE.CircleGeometry(R*.80,40),e,0,0,s*.0108);if(s<0)f.rotation.y=PI;c.add(f)}c.add(mesh(new THREE.CylinderGeometry(.006,.007,.012,14),b,0,R+.005,0));g.add(c,mesh(new THREE.TorusGeometry(.0105,.0024,8,22),b,0,-.0085,0));return g}
// ---------- TAI TRON TO: vanh long, long tai dao co xoay loa
const tai=s=>{const r=.090;return fur(blob(q=>{const l=Math.hypot(q.x,q.y),a=Math.max(0,q.z);return V(q.x*r,q.y*r*1.08,q.z*.036*(1-1.05*sm(.92,.45,l)*(a>0?1:0))+(q.z>0?.006*gs(l,.50,.13)*sm(-.9,.2,q.y+q.x*s*.4):0))},{n:26,r,uvs:r*.39,col:(q,p)=>{const l=Math.hypot(q.x,q.y);if(q.z<=0)return C(0xa8764a);const c=lc(0xb98456,0xeeb088,sm(.93,.78,l));c.lerp(C(0xc97a58),.65*sm(.52,.12,Math.hypot(q.x+s*.16,q.y+.10)));return c.lerp(C(0xd08a64),.45*gs(l,.68,.06))},len:q=>q.z>0&&Math.hypot(q.x,q.y)<.8?.15:1}),{len:.010,shells:9})};
// ---------- ONG NOI
const BR=0x8f6844,BD=0x6e4a2c,PE=0xdfa272,PL=0xecba90,SV=0xe9e4dc,SD=0xb9b2aa;
export function ongNoi(){
 const r=[.220,.212,.200],f=headShape(r,[[[0,-.46,.88],.066,[.66,.44]],[[0,-.42,.90],.054,[.46,.27]],[[0,.95,.1],-.010,.6],[[0,-.80,.6],.012,[.4,.4]],[[.7,-.35,.55],.016,[.4,.4]],[[-.7,-.35,.55],.016,[.4,.4]],[[.4,.40,.85],.010,[.32,.2]],[[-.4,.40,.85],.010,[.32,.2]]]);
 const mask=(x,y,z)=>{if(z<0)return 0;const e=Math.min(Math.hypot((Math.abs(x)-.070)/.094,(y-.050)/.094),Math.hypot(x/.172,(y+.105)/.108));return sm(1.06,.9,e)*sm(.0,.05,z)};
 const head={f,r:.215,n:64,flen:.023,len:(d,p)=>mix(1,.22,mask(p.x,p.y,p.z)),col:(d,p)=>{const m=mask(p.x,p.y,p.z),c=lc(BR,BD,.55*sm(.05,-.15,p.z)+.35*gs(p.y,.17,.06));const q=lc(PE,PL,sm(.13,.03,Math.hypot(p.x/1.35,p.y+.095)));{const ax=Math.abs(p.x),fx=.030+.082*sm(-.030,-.110,p.y)**.8;q.lerp(C(0xc47a4c),.50*gs(ax,fx,.0055)*sm(-.028,-.042,p.y)*sm(-.112,-.085,p.y));q.lerp(C(0xc47a4c),.42*gs(p.x,0,.0035)*sm(-.044,-.050,p.y)*sm(-.080,-.066,p.y));for(let i=0;i<3;i++)q.lerp(C(0xc07848),.40*gs(p.y-.046-(i-1)*(ax-.112)*.45-(i-1)*.007,0,.0028)*sm(.128,.134,ax)*sm(.162,.150,ax))}q.lerp(C(0xd98a5e),.38*gs(Math.hypot((Math.abs(p.x)-.082)/1.05,(p.y-.036)/1.1),.080,.013));q.lerp(C(0xe8805c),.40*gs(Math.hypot((Math.abs(p.x)-.138)/1.1,p.y+.048),0,.036));return c.lerp(q,m)},comb:(d,p)=>V(d.x*.3,-.2,0),fur:{den:7,droop:.3},
  eye:{x:.072,y:.046,w:.108,h:.130,skin:0xefb98a,iris:0x2c1408,iris2:0x6a3814,lash:.050,in:.36,ir:.58,pup:.64},
  brow:{x:.082,y:.126,w:.104,t:.0145,c:SV,arch:.016,off:.006},nose:{y:-.026,w:.050,h:.026,d:.020,c:0xd98f62,rough:.6},mouth:{y:-.106,w:.30,h:.185,omega:0,mw:.55,line:0x7a3c22,smile0:.6},
  ears:[-1,1].map(s=>({m:tai(s),p:[s*.262,-.012,-.030],r:[0,s*.38,-s*.10],mv:[0,-.35,.25]})),
  extra:F=>{const g=F.g,R=rnd(5),L=[];
   for(const m of F.nose?[-1,1]:[]){const q=mesh(new THREE.SphereGeometry(1,12,10),mat(0x6a3420,.8),m*.0115,-.0035,.0075,{s:[.0058,.0036,.004],r:[0,0,m*.35],cast:false});F.nose.add(q)}
   // toc mai + quai ham bac
   for(const s of[-1,1]){const b=fur(blob(d=>V(d.x*.046,d.y*.088,d.z*.062),{n:16,r:.06,uvs:.03,len:()=>.8,col:(d,p)=>lc(SV,SD,.35*sm(.2,-.8,d.y)),comb:()=>V(s*.3,-1.0,0)}),{len:.026,shells:18,den:5,droop:.5});b.position.set(s*.180,-.070,.062);b.rotation.set(.12,s*.5,s*.24);g.add(b);
    for(let i=0;i<30;i++){const u=i/29,k=R(),d=V(s*mix(.95,.68,u**1.4),mix(.10,-.70,u),mix(.50,.66,u)-k*.55).normalize(),p=f(d),n=V(s*.8,-.1,.3).normalize();const ln=mix(.062,.092,Math.sin(PI*cl(u*.9+.1)))*(.8+R()*.4);p.addScaledVector(d,.004);const dir=V(s*(.55+.2*R()-.3*u),-.80+R()*.12,-.02+R()*.12).normalize();L.push({p:[p,p.clone().addScaledVector(dir,ln*.5).addScaledVector(n,.018),p.clone().addScaledVector(dir,ln).add(V(-s*.006,-.010,0))],r:.0165+R()*.005,f:.6,c0:lc(SV,SD,.15+R()*.4),c1:lc(0xffffff,SV,R()*.8)})}}
   g.add(locks(L));
   // may bac rau: long tren ong may cua rig
   for(const b of F.brows){b.m.visible=false;const N=b.t.g.attributes.position.count,cb=new Float32Array(N*3);for(let i=0;i<N;i++){const u=Math.floor(i/9)/8;cb.set([b.s*(.5+.6*u),.30-1.25*u,.15],i*3)}b.t.g.setAttribute('aComb',new THREE.BufferAttribute(cb,3));const q=fur(b.t.g,{len:.026,shells:14,den:2.2,color:SV,droop:0,root:.8,tip:1.2});q.children[1].castShadow=false;g.add(q)}
   // mu
   const cap=capMesh(),o=G_(cap);g.add(o);cap.scale.setScalar(.88);F.mu=o;
   return P=>{const m=(P.mu||0)+.10*Math.max(0,((P.browL??P.brow??0)+(P.browR??P.brow??0))/2);o.position.set(0,.150+m*.13,-.040-m*.02);o.rotation.set(-.30-m*.22,0,-.07-(P.muR||0))}}};
 const navy=cloth(0x3c4a6a,{rep:15,n:.6}),coatM=cloth(0x3a4f7c,{rep:24,n:.8}),coatD=cloth(0x2f4168,{rep:24,n:.8}),coatL=cloth(0x64799f,{rep:24,n:.8}),shirt=cloth(0xf0e0c0,{rep:24}),vest=cloth(0x6b4a34,{rep:30,n:.9}),vestD=cloth(0x523626,{rep:30,n:.9}),brass=mat(0xd6a648,.28,.85);
 const ch=new Character({id:'ong_noi',head,body:{r:.155,col:BR,hipY:.47,torsoL:.375,neckL:0,headUp:.182,headF:.018,flen:.012,
  prof:t=>{const y=cl(t);return[mix(.146,.152,sm(0,.5,y))*(1-.62*sm(.60,1,y)**1.5),(mix(.128,.136,sm(0,.4,y))+.014*gs(y,.30,.22))*(1-.54*sm(.64,1,y)**1.5)]},torsoMat:shirt,
  shX:.112,shT:.80,armL:.46,armR:[.050,.046],armCol:u=>lc(BR,0xa67a50,sm(.6,1,u)),sleeve:.80,sleeveR:k=>mix(.066,.070,sm(0,.35,k)),sleeveMat:coatM,handCol:0xa67a50,handS:1.32,
  hipX:.074,footX:.088,legL:.42,legR:[.055,.048],ankle:.075,trouser:.90,trouserR:k=>mix(.100,.092,k)+.006*Math.sin(k*19)*sm(.45,1,k),trouserMat:navy,shoe:s=>shoe(.235,.122,.085,0x6e4429,0x3c271a,{lace:0x4a2c1a})},
  rest:{lid:.17,lidLL:.10,lidLR:.10,browT:-.25,smile:.68,hL:[.27,.46,.07],hR:[-.27,.46,.07]},
  outfit:ch=>{const g=ch.g,U=[];wrist(ch,.0445,0xa67a50);
   const pel=mesh(blob(d=>V(d.x*.156,Math.max(-.72,d.y)*.105-.022,d.z*.142),{n:18}),navy);ch.hipG.add(pel);
   for(const l of ch.legs)U.push(cuff(ch,l.tr,.095,.062,cloth(0x4a5f8c,{rep:20,n:.8}),{d:-.018}));for(const a of ch.arms)U.push(cuff(ch,a.sl,.070,.056,coatL,{d:-.020}));
   // gile
   const gl=new Vai(ch,{top:.90,drop:.050,flare:.10,gap:()=>.008});const ov=v=>v<.50?.62*(1-v/.50)**.85+.012:.012+.42*Math.max(0,(v-.86)/.14)**1.4;
   gl.grid((i,j)=>[i,mix(ov(i),TAU-ov(i),j),0],26,44,vest);for(const s of[-1,1])gl.pipe(t=>[t,s*ov(t),.001],.0042,vestD,40);gl.pipe(t=>[1,mix(ov(1),TAU-ov(1),t),0],.0042,vestD,50);
   for(let i=0;i<3;i++)gl.pin(button(.0095,0x3a2418),.545+i*.125,.055,.003);gl.pipe(t=>[.60,mix(-.62,-.32,t),.002],.0036,vestD,8);
   // so mi: co + khuy
   const sm_=new Vai(ch,{top:1,drop:0,gap:()=>.002});for(const s of[-1,1])sm_.grid((i,j)=>{const a=mix(.10,1.5,j);return[mix(-.045,.125*(1-.55*j)+.06*(1-j)**2,i),s*a,mix(.004,.018,i)+.006*Math.sin(i*PI)]},6,12,shirt);sm_.grid((i,j)=>[mix(-.045,.05,i),mix(1.45,TAU-1.45,j),mix(.004,.018,i)],4,16,shirt);for(let i=0;i<3;i++)sm_.pin(button(.0065,0xd9b878),.17+i*.10,0,.004);sm_.pipe(t=>[mix(.08,.5,t),.075,.001],.0018,cloth(0xdcc8a0),12);
   // ao khoac
   const oa=v=>.50-.10*Math.sin(PI*cl(v*1.6))+.26*sm(.45,1,v);const ck=new Vai(ch,{top:.94,drop:.135,flare:.17,gap:(v,a)=>.017+.004*v+.0035*Math.sin(a*5+1)*sm(.5,1,v)});
   ck.grid((i,j)=>[i,mix(oa(i),TAU-oa(i),j),0],30,56,coatM);const E=t=>t<.36?[1-t/.36,oa(1-t/.36),.001]:t>.64?[(t-.64)/.36,-oa((t-.64)/.36),.001]:[0,mix(oa(0),TAU-oa(0),(t-.36)/.28),.001];ck.pipe(E,.0052,coatD,90);ck.pipe(t=>[1,mix(oa(1),TAU-oa(1),t),0],.0052,coatD,60);
   for(const s of[-1,1]){// ve ao + co be
    ck.grid((i,j)=>{const v=mix(.02,.36,i),w=.44*Math.sin(PI*cl(.18+i*.82))**.8*(i<.12?.8:1)+.01;return[v+.05*j*(1-i),s*(oa(v)-.015+w*j),.005+.012*Math.sin(PI*cl(j*.9+.06))]},14,8,coatD);
    ck.grid((i,j)=>{const a=mix(oa(0)-.05,PI,j);return[mix(-.045,.115-.035*sm(0,.8,j),i),s*a,mix(.004,.022,i)+.006*Math.sin(i*PI)]},7,18,coatL.clone?coatM:coatM);
    ck.pipe(t=>[.115-.035*sm(0,.8,t),s*mix(oa(0)-.05,PI,t),.022],.0042,coatD,26);
    ck.pocket(.655,.90,s*.86,s*1.52,coatM,.008);ck.pocket(.625,.70,s*.83,s*1.55,coatD,.013);}
   ck.pocket(.30,.43,.78,1.18,coatM,.007);for(let i=0;i<3;i++)ck.pin(button(.0105,0xc79a4a,{m:.6,r:.35}),.44+i*.19,oa(.44+i*.19)+.09,.003);
   // dong ho + day xich
   const w=watch();g.add(w);ch.dongHo=w;const nl=34,lk=new THREE.InstancedMesh(new THREE.TorusGeometry(.0052,.0015,6,12),brass,nl);lk.frustumCulled=false;lk.castShadow=true;g.add(lk);const M=new THREE.Matrix4(),q0=new THREE.Quaternion(),q1=new THREE.Quaternion();
   // duoi
   const tn=64,tl=new Tube({n:tn,m:12,rad:u=>mix(.036,.029,u)*(u>.93?Math.sqrt(cl((1-u)/.07*1.0+.02)):1)*(ch._ts||1),uvx:.21,uvy:1.1,col:u=>lc(0x9a6e46,BD,.15+.5*sm(.55,1,u)),len:u=>u>.97?.8:1});const tm=fur(tl.g,{len:.016,shells:11,den:9,droop:.15});g.add(tm);ch.duoi=tm;ch.duoiTip=V();
   ch.tailTo=(pts,o={})=>(t,b0,inv)=>{const a=o.axis?o.axis.clone():V(0,0,1);const Pn=pts.map(p=>p.clone().applyMatrix4(inv));a.transformDirection(inv);const c=Pn.at(-1),pv=Pn.length>1?Pn.at(-2):b0.clone().add(V(0,-.02,-.12));const ro=o.r??.062,di=o.dir??1,x=pv.clone().sub(c);x.addScaledVector(a,-x.dot(a));if(x.lengthSq()<1e-6)x.set(1,0,0);x.normalize();const y=V().crossVectors(a,x).multiplyScalar(di),tn_=o.turns??1.2,A=[b0.clone(),b0.clone().add(V(0,-.045,-.10)),...Pn.slice(0,-1)];const k=Math.max(6,Math.round(tn_*9));for(let i=0;i<=k;i++){const u=i/k,an=.75+u*tn_*TAU,rr=mix(ro*1.12,ro*.80,u);A.push(c.clone().addScaledVector(x,Math.cos(an)*rr).addScaledVector(y,Math.sin(an)*rr).addScaledVector(a,(u-.35)*.062*tn_))}return A};
   const idle=(P,b0)=>{const s=P.tailX??-1,S=P.tailS??0,li=(P.tailL??.3)-.3,c=(P.tailC??2.4)/2.4;const A=[b0,b0.clone().add(V(s*.05,-.05,-.10))];const add=(x,y,z)=>{const h=cl(y/.5+.25,0,1.4);A.push(V(b0.x+s*x+S*h*.28+(P.tailW||0)*.05*Math.sin(y*14),b0.y+y+li*h*.35,b0.z+z-li*.1*h))};add(.19,-.065,-.155);add(.335,.03,-.135);add(.415,.20,-.09);add(.415,.385,-.055);const cx=.318,cy=.445;for(let i=0;i<9;i++){const u=i/8,an=.10+u*2.0*PI*.72*c,rr=mix(.100,.052,u);add(cx+Math.cos(an)*rr,cy+Math.sin(an)*rr*1.05,-.045+u*.05)}return A};
   return P=>{gl.frame(P);sm_.frame(P);ck.frame(P);for(const u of U)u();
    // duoi
    const hp=ch.torso.p[0],b0=hp.clone().add(V(0,-.02,-.125));let A;const inv=g.matrixWorld.clone().invert();if(typeof P.tailPath==='function'){const r0=P.tailPath(0,b0,inv);A=Array.isArray(r0)?r0:Array.from({length:27},(_,i)=>P.tailPath(i/26,b0,inv))}else A=P.tailPath?Array.from({length:27},(_,i)=>P.tailPath.getPoint(i/26)):idle(P,b0);
    const tk=P.tailPath?cl(P.tailK??1):1;if(tk<1){const rs=X=>new THREE.CatmullRomCurve3(X,false,'centripetal').getSpacedPoints(30),a=rs(idle(P,b0.clone())),b=rs(A);A=a.map((p,i)=>p.lerp(b[i],tk))}const cu=new THREE.CatmullRomCurve3(A,false,'centripetal');cu.arcLengthDivisions=260;const ln=cu.getLength();ch._ts=cl(Math.sqrt(1.1/ln),.72,1.05);const S=cu.getSpacedPoints(tn);tl.set(t=>S[Math.min(tn,Math.round(t*tn))].clone(),V(.2,1,.1));ch.duoiTip.copy(S[tn]).applyMatrix4(g.matrixWorld);
    // day xich
    const k=cl(P.dongHo||0),bt=gl.at(.545,.05,.010),pk=gl.at(.60,-.42,.010),h=g.worldToLocal(ch.slots.handR.getWorldPosition(V()));const wp=gl.at(.655,-.13,.017).lerp(h.clone().add(V(0,-.028,0)),k);w.position.copy(wp);w.rotation.set(0,P.twist*.5*(1-k)-.25*(1-k),(P.dhS||0));
    const e=k>.5?h:pk,md=bt.clone().lerp(e,.5).add(V(0,-.038-.05*k*cl(1-bt.distanceTo(e)*2),.006)),c2=new THREE.CatmullRomCurve3(k>.5?[bt,md,e,wp]:[wp,bt.clone().add(V(0,-.016,.004)),bt,md,pk]);const L=c2.getSpacedPoints(nl-1);for(let i=0;i<nl;i++){const d=L[Math.min(nl-1,i+1)].clone().sub(L[Math.max(0,i-1)]).normalize();q0.setFromUnitVectors(Y,d);q1.setFromAxisAngle(Y,i%2*PI/2+.4);M.compose(L[i],q0.multiply(q1),V(.8,1.25,.8));lk.setMatrixAt(i,M)}lk.instanceMatrix.needsUpdate=true}}});
 ch.mu=ch.face.mu;return ch}
