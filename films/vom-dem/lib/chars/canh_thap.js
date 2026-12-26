// NGUOI CANH THAP - ong lao Rong ti hon. Dinh dau .78 m, bui toc .84, ngon gac .93. Vay dong xanh, long may + rau bac trang, gac vang phan nhanh, vay tai quat,
// ao cham theu song nuoc (vat + tay ao), khuy vai, quan nau tum gau, duoi vay co bup long kem.
// Tham so rieng: hai soi rau bac dai (~.42 m): wh (cuon: -1 duoi thang .. 0 ru mem .. 1 cuon xoan), whS (dung dua ngang), whU (vuon len 0..1), + hau to L/R (whUL...).
//   whL / whR = mang diem Vector3 the gioi (soi rau di qua cac diem, goc van o mep), whK 0..1 (pha tron, mac dinh 1). beard (dua ngang rau cam), beardF (dua truoc sau),
//   tuft (xoe bup duoi -1..1), nub (cuc toc nay). Mat mac dinh lim dim (lid .30). whTip('L'|'R') tra diem ngon rau (the gioi).
import {THREE,V,PI,cl,mix,sm,rnd,C,mat,cloth,blob,mesh,canvasTex,Tube} from '../core.js';
import {Character,headShape,onFace} from '../rig.js';
import {lc,gs,shoe} from './common.js';
import {TubeN,stick,swap,Trim,prep,merge,M4,lock,soft,hairMat,scaleMat,toggle,bloom,stride} from './phu_kien.js';
const GR=0x527c5a,TE=0x2f6a5e,BR=0x8a7c3e,YE=0xb9b384,WH=0xe2dbd2,WHD=0xaaa19c,CR=0xe0cda4,AN=0x86561f;
export function canhThap(){const st={sz:0};
 const r=[.138,.122,.118],f=headShape(r,[[[0,-.34,.94],.062,[.46,.33]],[[.72,-.35,.55],.020,[.36,.34]],[[-.72,-.35,.55],.020,[.36,.34]],[[0,-.95,.3],-.008,.5],[[0,.9,.3],-.006,.6]]);
 const head={f,r:.12,n:56,flen:.001,shells:3,col:(d,p)=>{const c=lc(GR,TE,sm(-.02,.10,p.y)*.8);c.lerp(C(BR),.35*gs(p.y,.03,.03)*sm(.02,.1,p.z));
   const e=Math.hypot((Math.abs(p.x)-.056)/.050,(p.y-.012)/.042);if(p.z>0)c.lerp(C(0xa9ad7c),.75*sm(1.25,.5,e));
   const m=Math.hypot(p.x/.100,(p.y+.062)/.058);if(p.z>.03)c.lerp(C(YE),.95*sm(1.2,.55,m));c.lerp(C(0xec8468),.55*gs(Math.hypot((Math.abs(p.x)-.094)/1.2,p.y+.026),0,.026)*(p.z>0?1:0));if(p.y<-.07)c.lerp(C(YE),.6);return c},
  len:(d,p)=>{let k=sm(.35,1.0,Math.hypot(p.x/.085,(p.y+.045)/.062));if(p.z<0)k=1;for(const s of[-1,1])k*=mix(.15,1,sm(.8,1.5,Math.hypot((p.x-s*.056)/.046,(p.y-.012)/.042)*(p.z>0?1:9)));return k},
  eye:{x:.056,y:.012,w:.058,h:.064,skin:0xd2d6a4,iris:0x4a2a0c,iris2:0xa8701e,lash:.085,in:.34,ir:.66,pup:.62,roll:-.10},lid0:.30,
  mouth:{y:-.053,w:.140,h:.080,omega:.06,mw:.62,off:.0035,line:0x5a3a22,smile0:.7},
  ears:[-1,1].map(s=>({m:finEar(s),p:[s*.128,-.010,-.022],r:[0,s*.45,-s*.10],mv:[.1,.4,-.6]})),extra:faceX};
 const tx=waveTex(1024,512,0),ts=waveTex(512,512,1);const rb=cloth(0xffffff,{rep:22,n:.8,map:tx}),rs=cloth(0xffffff,{rep:22,n:.8,map:ts,side:0}),inn=mat(0x3a3a6c,.95,0,{side:1}),plain=cloth(0x282a5c,{rep:22,n:.8}),pan=cloth(0x43302e,{rep:22,n:.8}),pip=mat(0xc9a266,.75);
 const sk=scaleMat({mode:'uv',nx:9,ny:13,bump:.0014});const slip=()=>{const g=shoe(.135,.076,.046,0x2c2730,0xc9a878);const w=[];for(const s of[-1,1])w.push(lock(u=>{const a=u*4.6;const q=.013*(1-u*.72);return V(s*(.013+Math.cos(a)*q),.047-.006*Math.abs(s)-u*.001,.044+Math.sin(a)*q)},.0018,{n:16,m:5,k:.8,up:V(0,1,0),pf:()=>1,col:0xd8b070}));const m=mesh(merge(w),mat(0xffffff,.6,0,{vertexColors:true}));m.position.y=.005;m.rotation.x=.10;g.add(m);return g};
 const a0=-.52;
 const ch=new Character({id:'canh_thap',head,body:{r:.10,col:GR,hipY:.285,torsoL:.215,neckL:0,headUp:.118,headF:.022,flen:.001,shells:3,
  prof:t=>{const y=cl(t),top=1-.55*sm(.62,1,y)**1.6;return[mix(.146,.106,sm(a0,.75,t))*top,(mix(.128,.094,sm(a0,.7,t))+st.sz*sm(.4,a0,t))*top]},torsoMat:rb,
  shX:.082,shT:.80,armL:.30,armR:[.030,.026],sleeve:.86,sleeveR:()=>.05,handCol:0x7fa468,armCol:()=>C(0x86a870),handS:.80,hand:{flen:.0008},
  hipX:.052,footX:.064,legL:.236,legR:[.03,.028],legCol:0xd8cba8,ankle:.05,trouser:.90,trouserR:()=>.06,trouserMat:pan,shoe:slip},
  tail:{len:.46,y:-.02,z:.07,rad:u=>[mix(.044,.017,u**.9),mix(.046,.018,u**.9)],flen:.001,col:(u,a)=>{const k=sm(.15,-.5,Math.cos(a));return lc(lc(GR,TE,.5+.3*Math.sin(u*9)),CR,k)},curl:2.7,lift:-.25},
  outfit:ch=>dress(ch,{inn,rb,rs,plain,pan,pip,sk,a0}),rest:{lid:.30,smile:.75,wh:0,grip:.3}});
 const p0=ch.pose.bind(ch);ch.pose=P=>{st.sz=Math.min(.07,stride(P));return p0(P)};ch.whTip=k=>ch.g.localToWorld(ch.wh[k].p.at(-1).clone());return ch}
// vay tai: quat 5 gan, mang luon, mep khoet
function finEar(s){const N=5,P=[],U=[],I=[],K=[],nx=40,ny=10;for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const u=i/nx,v=j/ny,q=u*(N-1),fr=q-Math.floor(q),rib=Math.abs(Math.cos(q*PI)),a=mix(.95,-1.25,u);const L=.105*(.80+.30*Math.sin(u*2.6))*(1-.20*(1-(fr*2-1)**2))*(1);const l=L*v;P.push(s*Math.cos(a)*l,Math.sin(a)*l*.95,-.012*(1-rib)*Math.sin(v*PI*.8)-.030*v*v);U.push(u,v);const c=lc(0xd99a58,CR,sm(.1,.9,v));c.lerp(C(0xb06c38),.45*rib**8);c.lerp(C(GR),sm(.38,.05,v));K.push(c.r,c.g,c.b);if(i<nx&&j<ny){const b=j*(nx+1)+i;I.push(b,b+1,b+nx+2,b,b+nx+2,b+nx+1)}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setAttribute('color',new THREE.Float32BufferAttribute(K,3));g.setIndex(I);g.computeVertexNormals();const o=new THREE.Group();o.add(mesh(g,soft(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,side:2}),.5)));
 const R=[];for(let k=0;k<N;k++){const u=k/(N-1),a=mix(.95,-1.25,u),L=.108*(.80+.30*Math.sin(u*2.6));R.push(lock(v=>V(s*Math.cos(a)*L*v,Math.sin(a)*L*v*.95,-.030*v*v+.001),.0050,{n:7,m:6,k:.9,pf:v=>1-.75*v-(v>.98?.2:0),col:v=>lc(GR,0xd8a868,sm(.1,.6,v))}))}o.add(mesh(merge(R),mat(0xffffff,.6,0,{vertexColors:true})));return o}
// toc may rau gac (he toa do dau)
function faceX(F){const g=F.g,h=F.h,f=h.f,rn=rnd(5);F.skin.fur.visible=false;const skin=new THREE.Mesh(F.skin.children[1].geometry,scaleMat({nx:34,ny:13,bump:.0026,r:.52}));skin.receiveShadow=true;g.add(skin);
 const hm=hairMat({n:.9,rim:.45});const hc=(k=0)=>u=>lc(WHD,WH,.25+.9*u-k);
 // lo mui
 for(const s of[-1,1]){const q=onFace(f,s*.025,-.012,.001);const n=mesh(blob(d=>V(d.x*.012,d.y*.0085,d.z*.007),{n:8}),mat(0xb9b872,.6));n.position.copy(q.p);n.lookAt(q.p.clone().add(q.n));g.add(n);const d=mesh(new THREE.SphereGeometry(.0045,10,8),mat(0x2e2a18,.9));d.position.copy(q.p).addScaledVector(q.n,.0045);d.scale.set(1.1,.62,.7);d.rotation.z=s*.35;g.add(d)}
 // long may: chum loc quet ra ngoai va len
 const brow=[-1,1].map(s=>{const o=new THREE.Group(),G=[];for(let i=0;i<9;i++){const u=i/8,x=s*mix(-.022,.030,u),y=.010*Math.sin(u*PI)+(rn()-.5)*.004,l=.040+.036*u+rn()*.012;G.push(lock([[x-s*.012,y-.004,-.002],[x+s*l*.30,y+.013+.004*rn(),.008],[x+s*l*.72,y+.010-.008*u,.004-.012*u],[x+s*l*1.05,y-.006-.020*u+rn()*.012,-.016-.022*u]],.0125,{n:9,m:7,k:.6,up:V(0,.3,1),col:hc(i%3*.08)}))}o.add(mesh(merge(G),hm));g.add(o);return{o,s}});
 // toc mai + gay
 const T=[];for(const s of[-1,1])for(let i=0;i<12;i++){const u=i/11,a=mix(1.0,2.95,u);const x=Math.sin(a)*.128*s,z=Math.cos(a)*.112,y=.045+.012*Math.sin(i*2.1)-.02*u;const o=V(x,0,z).normalize();T.push(lock([[x*.93,y+.022,z*.93],[x*1.08+o.x*.01,y+.002,z*1.08+o.z*.012],[x*1.10+o.x*.02,y-.045,z*1.08+o.z*.022],[x*1.10+o.x*(.042+rn()*.02),y-.075-rn()*.025,z*1.08+o.z*(.040+rn()*.02)]],.021,{n:10,m:8,k:.5,up:o,col:hc(i%2*.12)}))}
 // toc vuot len bui
 for(let i=0;i<16;i++){const a=i/16*2*PI,x=Math.sin(a),z=Math.cos(a);T.push(lock([[x*.060,.094-.006*Math.abs(x),z*.050-.034],[x*.042,.114,z*.038-.034],[x*.016,.121,z*.015-.034]],.013,{n:6,m:7,k:.5,up:V(x*.5,1,z*.5),col:hc(.1)}))}
 g.add(mesh(merge(T),hm));
 const bun=new THREE.Group();bun.position.set(0,.118,-.034);const B=[];for(let i=0;i<9;i++){const a=i/9*2*PI;B.push(lock(u=>{const q=u*PI;return V(Math.sin(a+u*.9)*Math.sin(q*.93+.12)*.031,.006+.054*(1-Math.cos(q*.93+.12))/2,Math.cos(a+u*.9)*Math.sin(q*.93+.12)*.029)},.0155,{n:10,m:7,k:.6,pf:()=>1,up:V(Math.sin(a),0,Math.cos(a)),col:hc(i%2*.15)}))}bun.add(mesh(merge(B),hm));for(const y of[.002,.008]){const t=mesh(new THREE.TorusGeometry(.0185,.0045,8,24),mat(0xb5281f,.7),0,y,0);t.rotation.x=PI/2;bun.add(t)}g.add(bun);
 // gac
 const A=[];for(const s of[-1,1]){const am=(P,r,n)=>lock(P,r,{n,m:12,k:1,up:V(0,0,1),pf:u=>(1-.48*u+.055*Math.sin(u*n*1.9)**2)*(u>.95?Math.sqrt(cl((1-u)/.05,0,1)):1),col:u=>lc(AN,0xbd8c40,sm(0,1,u)*.8+.25*Math.sin(u*n*1.9)**2)});A.push(am([[s*.058,.080,-.012],[s*.082,.118,-.020],[s*.112,.146,-.030],[s*.122,.176,-.026],[s*.152,.200,-.020],[s*.176,.196,-.014]],.0185,34),am([[s*.112,.146,-.030],[s*.103,.176,-.040],[s*.108,.206,-.046]],.0125,16),am([[s*.090,.128,-.022],[s*.112,.122,-.004],[s*.130,.134,.010]],.0095,14))}
 g.add(mesh(merge(A),soft(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.42,metalness:.25}),.4)));
 // rau cam: nhieu loc luon song, quay quanh cam
 const bd=new THREE.Group();bd.position.set(0,-.100,.098);const D=[];for(let i=0;i<13;i++){const u=i/6-1,q=onFace(f,u*.054,-.090-rn()*.004+.010*u*u,-.003).p.add(V(0,.100,-.098));D.push(lock([[q.x,q.y,q.z],[u*.058,q.y-.020,q.z+.010],[u*.052,q.y-.055-rn()*.02,mix(q.z,.018,.6)+.004]],.0115,{n:7,m:7,k:.6,up:V(u*.6,.2,1),col:hc(i%3*.08)}))}for(let k=0;k<4;k++)for(let i=0;i<[7,8,7,5][k];i++){const n=[7,8,7,5][k],u=n>1?i/(n-1)*2-1:0;const w=[.060,.054,.042,.026][k],L=[.13,.19,.235,.265][k]*(1-.38*u*u)*(.92+rn()*.16),z0=[-.022,-.010,.002,.010][k],ph=rn()*6;D.push(lock(t=>V(u*w*(1-.62*t*t)+Math.sin(t*5+ph)*.0065*t,.004+Math.sin(ph)*.005+Math.abs(u)*.010-L*t,z0*(1-t)+.020*Math.sin(t*2.2)-.030*u*u*(1-t)+Math.sin(t*6+ph*2)*.004*t),.0165,{n:14,m:7,k:.6,uvx:.15,uvy:.5,pf:t=>(.70+.55*Math.sin(cl(t*1.2+.1)*PI*.8))*(1-t**3.2)+.02,col:hc(((i+k)%3)*.10)}))}const bm=mesh(merge(D),hm);bd.add(bm);g.add(bd);
 // ria trang ngan hai ben mieng
 const bp=[-1,1].map(s=>onFace(f,s*.060,.052,.006));
 return P=>{const cd=(n,s)=>P[n+(s<0?'R':'L')]??P[n]??0;for(const b of brow){const q=bp[b.s<0?0:1];b.o.position.copy(q.p);b.o.position.y+=cd('brow',b.s)*.016-(P.lid>.9?.004:0);b.o.position.z+=.004;b.o.rotation.set(-.25,b.s*.42,b.s*(-.10+cd('browT',b.s)*.42),'YXZ');const k=1+cd('browA',b.s)*.12;b.o.scale.set(1,k,1)}
  for(const e of F.eyes)e.q.scale.z*=mix(1,.45,sm(.5,1,e.U.uU.value));const op=cl(P.open||0);bd.rotation.set(cl(-(P.hp||0)*.75-(P.lean||0)*.6+(P.beardF||0)*.6+op*.10,-1.1,.55),0,(P.beard||0)*.5+(P.hr||0)*.8+(P.side||0)*.6+(P._lag?.[1]||0)*.5);bd.position.y=-.100-op*.018;const lg=P._lag?.[0]||0;bun.rotation.set(lg*.6+(P.nub||0)*.4,0,(P._lag?.[1]||0)*.5);bun.scale.set(1-(P.nub||0)*.08,1+(P.nub||0)*.18,1-(P.nub||0)*.08)}}
// vai cham theu song: kind 0 than ao (u=0 mat truoc), 1 tay ao (v=0 vai, v=1 gau tay)
function waveTex(w,h,kind){return canvasTex(w,h,(x)=>{const r=rnd(3+kind);x.fillStyle='#262858';x.fillRect(0,0,w,h);for(let i=0;i<2600;i++){x.fillStyle=`rgba(${120+r()*60|0},${130+r()*50|0},${210+r()*40|0},${r()*.09})`;x.fillRect(r()*w,r()*h,1+r()*7,1)}
 const S=kind?w/3:w/8,flip=kind;x.save();if(flip){x.translate(0,0)}const base=y=>flip?y:h-y; // y tinh tu gau
 const cr='#ead7ac',bl=['#2f5fa0','#3f7dbb','#24488a','#5a9cc8'];x.lineJoin=x.lineCap='round';
 const curl=(cx,R,by,d)=>{ // con song cuon
  for(let q=0;q<4;q++){const k=1-q*.2;x.beginPath();const n=60;for(let i=0;i<=n;i++){const t=i/n,a=PI*1.06-t*PI*2.25,rr=R*k*(1-.72*sm(.45,1,t));const X=cx+d*(Math.cos(a)*rr+(t>.45?R*k*.20*sm(.45,1,t):0)),Y=base(by+R*.55+Math.sin(a)*rr*.95-(1-sm(0,.12,t))*0);i?x.lineTo(X,Y):x.moveTo(X,Y)}if(!q){const p=new Path2D();x.strokeStyle='#2f5fa0';x.lineWidth=R*.34;x.stroke()}x.strokeStyle=q%2?bl[3]:cr;x.lineWidth=q%2?R*.055:R*.07;if(q<3)x.stroke()}};
 const top=kind?h*.30:h*.20;
 // lop song nen
 for(let j=2;j>=0;j--){const y0=top*(.34+.30*j);for(let i=-1;i<=w/(S*.5)+1;i++){const cx=(i+(j&1)*.5)*S*.5,R=S*.30;for(let q=0;q<4;q++){x.beginPath();x.arc(cx,base(y0-R*.9),R*(1-q*.24),0,2*PI);x.fillStyle=bl[(q+j)%3];x.fill();x.strokeStyle=cr;x.lineWidth=Math.max(1.6,S*.018);x.stroke()}}}
 for(let i=0;i<Math.round(w/S);i++){const d=i%2?1:-1,big=.36+.12*((i*7)%3)/2;curl((i+.5)*S,S*big,top*.55,d)}
 for(let i=0;i<w/S*3;i++){const X=r()*w,Y=base(top*(1.25+r()*.7));x.beginPath();x.arc(X,Y,1.5+r()*3,0,7);x.fillStyle=r()<.5?cr:bl[3];x.fill()}
 x.fillStyle='#d9bd86';x.fillRect(0,flip?0:h-h*.022,w,h*.022);x.restore()},{})}
function dress(ch,o){const b=ch.b,{rb,rs,plain,pan,pip,sk,a0}=o;
 // than ao: uv 0..1 de theu dung cho (mat truoc u=0)
 rb.map.repeat.set(1,1);ch.torso=swap(ch,ch.torso,new TubeN({n:34,m:60,a:a0,b:1,rad:b.prof,uvx:1,uvy:1,ang:(k,a)=>1+sm(.5,0,k)*(.030*Math.sin(a*6+.8)-.035*Math.exp(-((Math.min(a,2*PI-a)/.10)**2))*sm(.35,.05,k))+.012*Math.sin(a*3+k*9)*sm(.95,.6,k)}),rb);ch.torsoMesh=ch.torso.mesh;
 const cuffs=[];for(const a of ch.arms){a.sl=swap(ch,a.sl,new TubeN({n:22,m:26,a:0,b:b.sleeve,uvx:1,uvy:1,rad:(u,k)=>{const q=(mix(.050,.047,sm(0,.4,k))+.026*sm(.35,1,k)**1.5)*Math.sqrt(cl(k/.14,.02,1));return[q,q*(1+.14*sm(.5,1,k))]},ang:(k,q)=>1+.03*Math.sin(q*2+k*13)*sm(.2,.5,k)*sm(.9,.7,k)}),rs);{const q=new THREE.Mesh(a.sl.g,o.inn);q.frustumCulled=false;q.receiveShadow=true;ch.g.add(q)}cuffs.push(new Trim(ch,a.sl,{t:b.sleeve,r:.0036},pip));
  // long trong tay ao
  a.h.g.traverse(q=>{if(q.isMesh&&q.material?.isMeshLambertMaterial&&!q.material.vertexColors){q.material=ch.hm??=soft(new THREE.MeshStandardMaterial({color:0x7a9f66,roughness:.6}),.4)}})}
 for(const l of ch.legs)l.tr=swap(ch,l.tr,new TubeN({n:28,m:40,a:0,b:b.trouser,uvx:.36,uvy:.25,rad:(u,k)=>bloom(.058,.068,.040)(k),ang:(k,q)=>1+.05*Math.sin(q*10+l.s)*sm(.45,.86,k)*sm(.94,.89,k)+.02*Math.sin(q*3+k*8)}),pan);
 ch.hipG.add(mesh(blob(d=>V(d.x*.104,d.y*.060,d.z*.084),{n:12}),pan,0,-.012,0));
 // khuy, nep, vien, tua gau
 const T=[.74,.47,.20].map(t=>{const m=toggle(.056,0xd2a045);ch.g.add(m);return{m,t}});const tr=[new Trim(ch,ch.torso,{col:-.035,t0:a0,t1:.95,r:.0021,n:26},pip),new Trim(ch,ch.torso,{col:.035,t0:a0,t1:.95,r:.0021,n:26},pip),new Trim(ch,ch.torso,{t:a0,r:.0040},pip)];
 const nF=84,fg=[];for(let i=0;i<1;i++)fg.push(lock([[0,.002,0],[.0008,-.007,.0008],[-.0006,-.014,.0004]],.0016,{n:3,m:4,k:.7,col:0xd9c08c}));const fr=new THREE.InstancedMesh(fg[0],mat(0xffffff,.9,0,{vertexColors:true}),nF);fr.frustumCulled=false;ch.g.add(fr);
 const col=mesh(new THREE.TorusGeometry(.050,.011,10,30),plain);col.rotation.x=PI/2-.2;col.scale.set(1.05,1,1.5);col.position.set(0,.052,.004);ch.chest.add(col);
 // duoi vay + bup long
 ch.tailMesh.children[0].visible=false;const tl=new THREE.Mesh(ch.tail.g,scaleMat({mode:'uv',nx:48,ny:44,bump:.0020}));const tn=ch.tail;tn.g.setAttribute('aLen',new THREE.BufferAttribute(new Float32Array(tn.g.attributes.position.count).fill(1),1));tl.receiveShadow=true;tl.frustumCulled=false;ch.g.add(tl);
 const tf=new THREE.Group(),rn=rnd(12),G=[];for(let i=0;i<20;i++){const a=i/20*2*PI*3.1,q=.25+.75*rn(),l=.085+rn()*.075;const X=Math.sin(a)*q,Z=Math.cos(a)*q;G.push(lock([[X*.010,-.022,Z*.010],[X*.032,l*.30,Z*.032],[X*.040,l*.68,Z*.040+.012],[X*.030+.010*Math.sin(i),l*1.05,Z*.026+.034]],.0145,{n:10,m:7,k:.55,up:V(X,.1,Z+.01),col:u=>lc(0xd8b878,0xf6ead0,u*1.2)}))}tf.add(mesh(merge(G),hairMat({n:.8,rim:.6})));ch.g.add(tf);
 // gai long song duoi
 const rd=new THREE.InstancedMesh(lock([[0,-.004,0],[0,.012,-.004],[0,.026,-.018],[0,.030,-.034]],.0085,{n:7,m:6,k:.45,up:V(0,0,1),col:u=>lc(0xd8b878,0xf6ead0,u*1.3)}),hairMat({n:.6,rim:.6}),13);rd.frustumCulled=false;ch.g.add(rd);
 // rau bac dai
 const wm=soft(mat(0xf2f0ee,.35,.15),.6);ch.wh={};for(const s of[-1,1]){const t=new Tube({n:34,m:7,rad:u=>.0038*(1-.72*u)*(u>.985?.4:1)});const m=mesh(t.g,wm);m.frustumCulled=false;ch.g.add(m);ch.wh[s<0?'R':'L']=t}
 const f=ch.d.head.f,rt=[-1,1].map(s=>onFace(f,s*.068,-.030,-.002)),M=new THREE.Matrix4(),q=new THREE.Quaternion(),q2=new THREE.Quaternion(),one=V(1,1,1);
 return(P,c)=>{for(const k of T)stick(k.m,c.torso,k.t,0,.003);for(const k of tr)k.upd();for(const k of cuffs)k.upd();const o={position:V(),quaternion:new THREE.Quaternion()};for(let i=0;i<nF;i++){stick(o,c.torso,a0,i/nF*2*PI,.001);fr.setMatrixAt(i,M.compose(o.position,o.quaternion,one))}fr.instanceMatrix.needsUpdate=true;
  const t=c.tail,n=t.n,e=t.p[n],d=t.T[n];tf.position.copy(e);q.setFromUnitVectors(V(0,1,0),d);tf.quaternion.copy(q);const k=1+(P.tuft||0)*.35;tf.scale.set(k,1,k);
  for(let i=0;i<13;i++){const u=.30+.66*i/12;stick(o,t,u,PI,0);const v=V().fromArray(t.N,(Math.round(u*n)*(t.m+1)+5)*3);const y=v.normalize(),z=t.T[Math.round(u*n)].clone().negate(),x=V().crossVectors(y,z).normalize();z.crossVectors(x,y);q.setFromRotationMatrix(M.makeBasis(x,y,z));const pp=V().fromArray(t.P,(Math.round(u*n)*(t.m+1)+5)*3);rd.setMatrixAt(i,M.compose(pp,q,V(1,1,1).multiplyScalar(.55+.75*u)))}rd.instanceMatrix.needsUpdate=true;
  // rau: tich phan goc trong he nhan vat, goc o mep
  const hd=c.head;hd.updateMatrix();const cd=(n,s,d=0)=>P[n+(s<0?'R':'L')]??P[n]??d;let inv;for(const s of[-1,1]){const key=s<0?'R':'L',r0=rt[s<0?0:1].p.clone().applyMatrix4(hd.matrix),hq=hd.quaternion;const wq=P['wh'+key],wh=cl(typeof wq==='number'?wq:+P.wh||0,-1,1.4),S=(P.whS||0),U=cd('whU',s),N=34,L=.43,pp=[r0];
    // mat phang uon: ngang ra (s) & len; bat dau huong ra truoc-ngoai-len, cong xuong
    const D=V(s*.92,0,.40).applyQuaternion(hq);D.y*=.4;D.normalize();const UP=V(0,1,0);let a=.95+U*.35+wh*.15;for(let i=0;i<N;i++){const u=i/N;const cu=mix(mix(2.55,1.2,cl(-wh)),mix(2.55,9.5,cl(wh)),wh>0?1:0)*(1-U*.55)*(wh>0?(.35+1.3*u*wh+(1-wh)*(1.35-1.5*u)):(2.3*Math.exp(-u*3.2)+.12-U*.5*u));a-=cu/N;if(wh<=0&&U<.3)a=Math.max(a,-1.50+.25*Math.sin(u*5+1));const out=Math.cos(a),y=Math.sin(a),sw=S*u*(.8+.5*Math.sin(u*4));pp.push(pp[i].clone().addScaledVector(D,out*L/N).addScaledVector(UP,y*L/N).add(V(sw*L/N,0,.10*u*L/N)))}
    const w=P['wh'+key];let path=null;if(Array.isArray(w)&&w.length){inv??=new THREE.Matrix4().compose(c.g.position,c.g.quaternion,c.g.scale).invert();const cc=new THREE.CatmullRomCurve3([r0,...w.map(v=>v.clone().applyMatrix4(inv))]);path=u=>cc.getPointAt(cl(u))}
    const K=P.whK??1,A=u=>pp[Math.min(N,Math.round(u*N))].clone();c.wh[key].set(path?(u=>A(u).lerp(path(u),K)):A,V(0,0,1))}}}
