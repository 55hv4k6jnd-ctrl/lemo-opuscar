// ONG NGOAI GA - ga trong trang long bong, mao do 3 mui, ao nau khuy vai, quan xanh reu tum gau, duoi xanh co vit. Cao 1.55 m ke ca mao (dinh dau 1.40).
// Tham so rieng: open 0..1 (mo that), smile (-1..1 nhac khoe mo), tongue 0..1, comb (mao + tich lac truoc sau, -1..1), combS (lac ngang), beakUp (ngua ham tren),
//   plume (-1 ru .. 0 .. 1 dung len), plumeS (phe phay), puff 0..1 (phong nguc + ma sap gay), red 0..1 (do mat). Khong co mouth decal: teeth/round/skew khong dung.
// nonLa(): cai non la roi, goc o tam vanh, dinh huong +y, ban kinh .215, cao .125. Cam: ch.slots.handL.add(non).
import {THREE,V,PI,cl,mix,sm,rnd,C,mat,cloth,fur,blob,mesh,rbox,canvasTex,normalTex} from '../core.js';
import {Character,headShape} from '../rig.js';
import {lc,gs,shoe} from './common.js';
import {TubeN,stick,onT,swap,Trim,prep,merge,M4,lock,soft,toggle,bloom,stride} from './phu_kien.js';
const W=0xf6ecdc,WD=0xdccbb2,RED=0xd8262a,REDD=0xa81820,GOLD=0xf5aa1c,GOLDD=0xd8800f,DK=0x5a1512;
const redFur={len:.0055,shells:7,den:12,droop:.1,root:.78,tip:1.12};
export function ongNgoai(){const st={puff:0,sz:0};
 const r=[.158,.190,.158],f=headShape(r,[[[.75,-.55,.35],.030,[.45,.45]],[[-.75,-.55,.35],.030,[.45,.45]],[[0,-.9,-.2],.03,.6],[[0,-.1,-1],.012,.6]]);
 const head={f,r:.17,n:36,flen:.034,shells:16,col:(d,p)=>{const c=lc(W,WD,.55*sm(0,-.2,p.y)*sm(.1,-.1,p.z));c.lerp(C(0xf6a088),.62*gs(Math.hypot((Math.abs(p.x)-.112)/1.1,p.y+.030),0,.036)*(p.z>0?1:0));return c},
  len:(d,p)=>{let k=mix(.42,1,sm(.06,-.12,p.y));k*=mix(.45,1,sm(.14,.02,p.z));if(p.z>.05)k*=mix(.12,1,sm(.05,.095,Math.hypot(p.x,(p.y+.035)*.9)));return k},comb:(d,p)=>V(d.x*.5,-.75,d.z*.1),fur:{den:7,droop:.5,root:.84,tip:1.07},
  eye:{x:.066,y:.040,w:.090,h:.112,skin:0xfff6ec,iris:0x4a260c,iris2:0x9a5a1e,lash:.07,in:.36,ir:.64,pup:.66},
  brow:{x:.070,y:.116,w:.090,t:.0165,c:0x77777f,arch:.013,off:.013},extra:beak};
 const jac=cloth(0x4d3022,{rep:30,n:.8}),pan=cloth(0x454d2b,{rep:30,n:.7});
 const wv=normalTex(128,128,(x,w)=>{x.fillStyle='#222';x.fillRect(0,0,w,w);for(let j=0;j<8;j++)for(let i=0;i<8;i++){const o=(i+j)&1;x.fillStyle=o?'#fff':'#888';x.beginPath();x.ellipse(i*16+8,j*16+8,o?9:5,o?5:9,0,0,7);x.fill()}},2);wv.repeat.set(9,9);
 const slip=()=>shoe(.235,.118,.075,0,0xc79a56,{mat:mat(0x4a3426,.6,0,{normalMap:wv,normalScale:new THREE.Vector2(1.2,1.2)})});
 const a0=-.20;
 const ch=new Character({id:'ong_ngoai',head,body:{r:.18,col:W,hipY:.565,torsoL:.425,neckL:0,headUp:.225,headF:.02,flen:.016,
  prof:t=>{const y=cl(t),q=st.puff,top=1-.62*sm(.66,1,y)**1.7;return[(mix(.226,.188,sm(a0,.6,t))+(t<a0+.03?.003:0)+q*.050*gs(t,.62,.30))*top,(mix(.182,.158,sm(a0,.55,t))+q*.075*gs(t,.62,.28)+st.sz*sm(.45,a0,t))*top]},torsoMat:jac,
  shX:.140,shT:.80,armL:.50,armR:[.058,.044],sleeve:.86,sleeveR:k=>mix(.082,.074,k),handCol:0xe9dccb,handS:1.2,armCol:()=>W,
  hipX:.092,footX:.105,legL:.49,legR:[.055,.042],legCol:W,ankle:.075,trouser:.86,trouserR:()=>.1,trouserMat:pan,shoe:slip},
  outfit:ch=>dress(ch,jac,pan,a0),rest:{lid:.06,smile:.55,grip:.2}});
 const p0=ch.pose.bind(ch);ch.pose=P=>{st.puff=cl(P?.puff??0,0,1.3);st.sz=Math.min(.11,stride(P));return p0(P)};return ch}
// ---- mo + mao + tich + long co (he toa do dau)
function beak(F){const g=F.g,hinge=V(0,-.020,.138);
 const smileD=d=>{const k=Math.exp(-(((d.z+.25)/.5)**2))*d.x*d.x;return V(Math.sign(d.x)*.010*k,.040*k,-.006*k)};
 const tp=z=>{const u=cl((z+1)/2);return(1-u**2.2)**.7*.30+.70*(1.12-u*.98)};
 const mk=(sh,col)=>{const q=blob(sh,{n:20,uvs:.1,col});q.morphAttributes.position=[blob(smileD,{n:20}).attributes.position];q.morphTargetsRelative=true;const m=mesh(q,soft(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.34}),.25));m.morphTargetInfluences=[0];m.frustumCulled=false;return m};
 const up=mk(d=>{const u=(d.z+1)/2,t=tp(d.z);return V(d.x*.090*t,(d.y>0?d.y*.056*(1-.35*u):d.y*.010)*Math.max(.2,t)-.036*u**3.2+.010*Math.sin(u*PI),.022+d.z*.112)},d=>{const c=lc(GOLD,GOLDD,.8*sm(.15,-.25,d.y)+.35*sm(.6,1,d.z));if(d.y<-.35)c.lerp(C(DK),sm(-.35,-.6,d.y)*sm(.95,.7,Math.abs(d.x)));return c});
 const lo=mk(d=>{const u=(d.z+1)/2,t=tp(d.z);const dish=d.y>0?-.010*(1-d.x*d.x)*Math.sin(cl(u)*PI):0;return V(d.x*.083*t,(d.y>0?d.y*.006:d.y*.034*(1-.3*u))*Math.max(.25,t)+dish-.010*u*u,.014+d.z*.092)},d=>{const c=lc(GOLD,GOLDD,.35+.5*sm(0,-.8,d.y));if(d.y>.3)c.lerp(C(DK),sm(.3,.55,d.y)*sm(.97,.8,Math.abs(d.x)));return c});
 const jaw=new THREE.Group(),top=new THREE.Group();jaw.position.copy(hinge);jaw.add(lo);top.position.copy(hinge);top.add(up);g.add(jaw,top);
 const tg=mesh(blob(d=>V(d.x*.036*(1-.25*d.z),d.y*.011+.006*d.z,.012+d.z*.062),{n:10}),mat(0xe8697a,.45));jaw.add(tg);
 const cav=mesh(blob(d=>d.clone(),{n:12}),mat(0x4a0f12,.8));g.add(cav);
 for(const s of[-1,1]){const n=mesh(new THREE.SphereGeometry(.0052,10,8),mat(0x7a3a08,.7),s*.021,.036,.056);n.scale.set(.8,.55,1.5);n.rotation.y=s*.3;up.add(n)}
 // tich
 const wt=[-1,1].map(s=>{const o=new THREE.Group();o.position.set(s*.023,-.014,.040);o.add(fur(blob(d=>{const t=(1-d.y)/2,w=.030*(.45+.62*Math.sin(cl(t*.92)*PI*.72));return V(d.x*w,-.048+d.y*.052,d.z*w*.62)},{n:14,uvs:.012,col:d=>lc(RED,REDD,sm(.2,1,d.y))}),redFur));jaw.add(o);return{o,s}});
 // mao 3 mui
 const cmb=new THREE.Group();cmb.rotation.y=-.5;cmb.position.z=.008;g.add(cmb);const L=[[.070,.080,.150,-.50],[-.010,.086,.176,.12],[-.095,.082,.150,.95]].map(([z,rz,h,tilt],i)=>{const o=new THREE.Group();o.position.set(0,.140,z*.75-.004);const q=new THREE.Group();q.rotation.x=-tilt;q.add(fur(blob(d=>{const t=(d.y+1)/2,w=.42+.72*Math.sin(cl(t*.93+.02)*PI*.80)**1.1;return V(d.x*.044*(.7+.4*w)*(1-.15*t),h*t-.015,d.z*rz*.92*w)},{n:16,uvs:.024,col:(d,p)=>lc(RED,REDD,sm(.05,-.02,p.y)*.8)}),redFur));o.add(q);cmb.add(o);return{o,q,i}});
 // yem long co: 4 vong long vu xuoi xuong, trum co ao
 const G=[],rn=rnd(21);for(let k=0;k<6;k++){const N=[22,26,28,28,26,24][k];for(let i=0;i<N;i++){const a=(i+k*.5)/N*2*PI+(rn()-.5)*.12,S=Math.sin(a),Z=Math.cos(a),q=[rn(),rn(),rn(),rn()];if(Z>[2,2,.80,.66,.42,.1][k])continue;const y0=[-.175,-.135,-.095,-.055,-.012,.03][k]+q[0]*.012,R0=[.118,.150,.164,.164,.158,.150][k],l=[.095,.090,.085,.08,.075,.07][k]*(.75+q[1]*.6),ou=[.040,.036,.034,.032,.028,.022][k],z1=k<2?.86:.92;G.push(lock([[S*R0,y0,Z*R0*z1],[S*(R0+ou*.75),y0-l*.45,Z*(R0+ou*.75)*z1],[S*(R0+ou*.8),y0-l,Z*(R0+ou*.8)*z1+(q[2]-.5)*.01]],.026+q[3]*.008,{n:6,m:6,k:.34,up:V(S,.2,Z),len:.9,col:u=>lc(WD,W,.35+u*.9)}))}}
 g.add(fur(merge(G),{len:.015,shells:8,den:8,droop:.7,root:.80,tip:1.07}));
 // ma phong khi nin gay
 const ck=[-1,1].map(s=>{const m=fur(blob(d=>d.clone(),{n:16,uvs:.03,col:d=>lc(W,0xf08a78,.75*sm(-.2,1,d.z*.8+d.x*s*.5))}),{len:.10,shells:9,den:9,droop:.2});g.add(m);return{m,s}});
 for(const b of F.brows)b.t.rad=u=>{const q=.0175*Math.sin(PI*cl(u,.004,.996))**.62*(1.12-.35*u)+1e-4;return[q,q*.62]};const c0=C(0xffffff),cR=C(0xff7a62),sk=C(0xfff6ec),skR=C(0xe88068);
 return P=>{const op=cl(P.open||0),s=cl(P.smile??.55,-1,1.3),q=cl(P.puff||0,0,1.3),rd=cl(P.red||0),cb=(P.comb||0)+(P._lag?.[0]||0)*.8,cs=(P.combS||0)+(P._lag?.[1]||0)*.8,j=op*.86;
  jaw.rotation.x=j;jaw.position.y=hinge.y-.002-op*.004;top.rotation.x=-op*.20-(P.beakUp||0);up.morphTargetInfluences[0]=lo.morphTargetInfluences[0]=s;
  cav.scale.set(.050,.006+op*.040,.030);cav.position.set(0,hinge.y-op*.030,hinge.z-.002);tg.position.set(0,.003+op*.006,(P.tongue||0)*.03);tg.rotation.x=-op*.18;
  for(const w of wt)w.o.rotation.set(-j*.85+cb*.5,0,w.s*.10+cs*.6);
  for(const l of L){l.o.rotation.set(cb*(.18+.10*l.i)*(l.i===1?1.15:1),0,cs*.4+cb*.05*(l.i-1));l.q.scale.set(1+q*.12,1+q*.10-Math.abs(cb)*.05,1+q*.08)}
  for(const c of ck){c.m.visible=q>.02;const k=sm(0,1,q);c.m.position.set(c.s*(.085+.028*k),-.045,.070+.012*k);c.m.scale.set(.03+.044*k,.03+.040*k,.03+.044*k)}
  const k=rd*.85;F.skin.fur.material.color.copy(c0).lerp(cR,k);for(const c of ck)c.m.fur.material.color.copy(c0).lerp(cR,k*.8);for(const e of F.eyes)e.q.scale.z*=mix(1,.5,e.U.uU.value),e.U.uSkin.value.copy(sk).lerp(skR,k)}}
// ---- quan ao, canh tay long vu, duoi
function dress(ch,jac,pan,a0){const b=ch.b;
 ch.torso=swap(ch,ch.torso,new TubeN({n:34,m:56,a:a0,b:1,rad:b.prof,uvx:1.1,uvy:.55,ang:(k,a)=>1+sm(.45,0,k)*.018*Math.sin(a*7+.6)+.012*Math.sin(a*3+k*9)*sm(.95,.6,k)}),jac);ch.torsoMesh=ch.torso.mesh;
 for(const a of ch.arms)a.sl=swap(ch,a.sl,new TubeN({n:22,m:22,a:0,b:b.sleeve,uvx:.45,uvy:.42,rad:(u,k)=>(mix(.086,.074,k)+(k>.86?.009*sm(.86,.89,k):0)+.0022*Math.sin(k*26+a.s)*sm(.2,.45,k)*sm(.86,.7,k))*Math.sqrt(cl(k/.15,.02,1))*(k>.985?.93:1),ang:(k,q)=>1+.03*Math.sin(q*2+k*15)*sm(.2,.5,k)*sm(.86,.7,k)}),jac);
 for(const l of ch.legs)l.tr=swap(ch,l.tr,new TubeN({n:30,m:44,a:0,b:b.trouser,uvx:.6,uvy:.45,rad:(u,k)=>bloom(.098,.112,.064)(k),ang:(k,q)=>1+.055*Math.sin(q*11+l.s)*sm(.45,.86,k)*sm(.94,.89,k)+.015*Math.sin(q*3+k*8)}),pan);
 ch.hipG.add(mesh(blob(d=>V(d.x*.175,d.y*.10,d.z*.125),{n:14}),pan,0,-.02,0));
 // khuy, tui, vien
 const T=[.70,.44,.18].map(t=>{const m=toggle(.098,0xb87a3a);ch.g.add(m);return{m,t}});
 const pk=[-1,1].map(s=>{const m=mesh(rbox(.082,.085,.008,.004),jac);m.add(mesh(rbox(.088,.018,.011,.005),jac,0,.040,.002));ch.g.add(m);return{m,s}});
 const lip=new Trim(ch,ch.torso,{col:0,t0:a0,t1:.93,r:.0050,off:.0005},jac),hem=new Trim(ch,ch.torso,{t:a0,r:.0055},jac);
 // ban tay canh: long ban tay + 3 long vu to + ngon cai
 const cw=k=>lc(0xeadfcf,0xd9c9b4,k);
 for(const a of ch.arms){const h=a.h,g=h.g;for(const c of[...g.children])if(c!==h.slot)g.remove(c);
  g.add(fur(blob(d=>V(d.x*.043,-.030+d.y*.052,d.z*.028),{n:14,uvs:.017,col:()=>cw(.2),comb:()=>V(0,-.8,0)}),{len:.015,shells:9,den:9,droop:0}));
  const wr=[];for(let i=0;i<11;i++){const q=i/11*2*PI,S=Math.sin(q),Z=Math.cos(q);wr.push(lock([[S*.034,.020,Z*.028],[S*.046,-.012,Z*.036],[S*.046,-.048,Z*.036]],.015,{n:5,m:6,k:.5,up:V(S,0,Z),col:0xeadfcf}))}g.add(fur(merge(wr),{len:.008,shells:6,den:9,droop:0}));
  const F=[-1,0,1,2].map(i=>{const th=i===2,t=new TubeN({n:10,m:9,rad:u=>{const w=(th?.0175:.0225)*Math.sin(PI*cl(.22+u*.75))**.6*(u>.96?.55:1)*(u<.01?.7:1);return[w,w*.62]},uvx:.12,uvy:.10,col:u=>cw(.35*(1-u))});g.add(fur(t.g,{len:.0075,shells:7,den:10,droop:0}));return{t,i,th,L:th?.066:[.098,.108,.094][i+1]}});
  h.slot.position.set(0,-.072,.030);h.set=k=>{for(const f of F){const cu=k*(f.th?1.5:2.5)+.12,n=16,pp=[f.th?V(.034,-.018,.006):V(f.i*.027,-.060,0)];let an=f.th?k*.5:0;const sp=f.th?mix(.80,.25,k):f.i*mix(.24,.03,k);for(let j=0;j<n;j++){an+=cu/n;pp.push(pp[j].clone().add(V(Math.sin(sp)*Math.cos(an),-Math.cos(an)*Math.cos(sp),Math.sin(an)).multiplyScalar(f.L/n)))}f.t.set(u=>{const x=cl(u)*n,i=Math.min(n-1,x|0);return pp[i].clone().lerp(pp[i+1],x-i)},V(0,0,1))}};h.set(.2)}
 // duoi long vu
 const barb=normalTex(128,128,(x,w)=>{x.fillStyle='#666';x.fillRect(0,0,w,w);const r=rnd(3);for(let i=0;i<150;i++){const v=60+r()*195|0;x.strokeStyle=`rgba(${v},${v},${v},.7)`;x.lineWidth=1+r()*1.5;const y=r()*w*1.6-w*.3;x.beginPath();x.moveTo(0,y+40);x.lineTo(64,y);x.lineTo(128,y+40);x.stroke()}},1.8);
 const tm=soft(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.42,normalMap:barb,normalScale:new THREE.Vector2(.9,.9),side:2}),.5,[2,7]);
 const D=[[.04,1.24,.044,1],[.26,1.24,.043,1],[-.24,1.20,.043,.99],[.50,1.18,.042,.96],[-.48,1.14,.042,.95],[.76,1.05,.040,.90],[-.74,1.02,.040,.89],[.14,1.0,.040,.86],[-.16,.97,.040,.84],[1.0,.86,.036,.80],[-.98,.84,.036,.80],[.42,.80,.036,.68],[-.40,.78,.036,.66]].map(([az,L,w,up],i)=>{const t=new TubeN({n:24,m:10,rad:u=>{const q=w*Math.sin(PI*cl(.14+u*.86))**.7*(.62+.75*Math.sin(cl(u*1.15)*2.4))+1e-4;return[q,q*.24]},uvx:1,uvy:1,ang:(k,a)=>1-.10*Math.abs(Math.cos(a))**6,col:(u,a)=>{const c=lc(0x06282e,0x10595c,.25+.75*Math.sin(a)**2);c.lerp(C(0x1c7f74),.35*gs(u,.55,.3));c.lerp(C(0x0a2338),.5*sm(.75,1,u));return c}});const m=new THREE.Mesh(t.g,tm);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;ch.g.add(m);return{t,az,L,up,i}});
 const cov=[],rc=rnd(9);for(let i=0;i<16;i++){const a=(rc()-.5)*2.6,b=.2+rc()*1.2,l=.10+rc()*.08;cov.push(lock([[0,0,.02],[Math.sin(a)*l*.5,Math.sin(b)*l*.7,-.03-Math.cos(b)*l*.4],[Math.sin(a)*l*.95,Math.sin(b)*l*.85,-.04-l*.75]],.030,{n:8,m:7,k:.4,uvx:.5,uvy:.4,col:u=>lc(0x06282e,0x14646a,.3+.7*u)}))}const base=mesh(merge(cov),tm);ch.g.add(base);
 return(P,c)=>{for(const o of T)stick(o.m,c.torso,o.t,0,.004);for(const o of pk)stick(o.m,c.torso,.02,o.s*.78,.002);lip.upd();hem.upd();
  const pl=P.plume??0,pS=P.plumeS||0,B=onT(c.torso,.22,PI,-.02),ln=(P.lean||0)*.4;base.position.copy(B);
  for(const d of D){const n=26,a=d.az*(1-.25*Math.max(0,pl))+pS*(.10+.05*Math.sin(d.i*2.1));let e=mix(.95,1.62,d.up)+pl*.28-ln;const cu=mix(3.3,3.75,d.up)*(1-.22*pl)+Math.sin(d.i*1.7+pS*3)*.06,q=[B.clone()];for(let i=0;i<n;i++){const u=i/n;e-=cu/n*(.10+1.0*u+1.25*u*u);const h=Math.cos(e),x=Math.sin(a)*(.55+.45*u);q.push(q[i].clone().add(V(x*Math.max(.25,Math.abs(h))+Math.sin(d.az)*.25,Math.sin(e),-Math.cos(a)*h*.75-.10).normalize().multiplyScalar(d.L/n)))}
   d.t.set(u=>{const x=cl(u)*n,i=Math.min(n-1,x|0);return q[i].clone().lerp(q[i+1],x-i)},V(-Math.sin(d.az)*.4,.15,1))}}}
// ---- non la
export function nonLa(){const R=.215,H=.125;const tx=canvasTex(1024,512,(x,w,h)=>{const r=rnd(5);x.fillStyle='#ecd196';x.fillRect(0,0,w,h);for(let i=0;i<64;i++){const X=i*w/64;x.fillStyle=`hsla(${38+r()*6},${52+r()*14}%,${66+r()*13}%,.8)`;x.fillRect(X,0,w/64,h);x.fillStyle='rgba(140,92,34,.55)';x.fillRect(X,0,1.6,h);for(let k=0;k<5;k++){x.fillStyle=`rgba(255,240,200,${.15+r()*.2})`;x.fillRect(X+r()*14,0,1,h)}}for(let j=1;j<13;j++){const y=j*h/13;x.fillStyle='rgba(128,82,30,.55)';x.fillRect(0,y,w,3);x.fillStyle='rgba(255,244,210,.5)';x.fillRect(0,y+3,w,2);x.fillStyle='rgba(110,66,20,.8)';for(let i=0;i<128;i++)x.fillRect(i*8+2,y-1,3,5)}});
 const g=new THREE.Group(),pf=[];for(let i=0;i<=26;i++){const t=i/26;pf.push(new THREE.Vector2(R*t+1e-4,H*(1-t)*(1-.05*Math.sin(t*PI))-(t<.06?.004*(1-t/.06):0)))}g.add(mesh(new THREE.LatheGeometry(pf.reverse(),72),mat(0xc9bba6,.75,0,{map:tx,side:2})));
 g.add(mesh(merge([[1,.0042],[.77,.0018],[.54,.0018],[.31,.0018]].map(([t,q])=>prep(new THREE.TorusGeometry(R*t,q,7,72),0xc08a42,1,M4([0,H*(1-t)*(t<1?.96:1),0],[PI/2,0,0])))),mat(0xc08a42,.6)));return g}
