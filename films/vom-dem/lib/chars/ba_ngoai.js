// BA NGOAI CHUOT - long xam bac, tai tron hong rat to, toc bui, kinh vang tron, ao ba ba tim nhat, tap de kem vien ren theu hoa xanh, quan tim, dep theu, duoi hong tran. Cao ~1.13 m.
// Tham so rieng: kinh (truot kinh xuong mui, 0..1), rang (0 = giau 2 rang cua; mac dinh tu hien khi ha mieng). Ngoi: ch.pose({...NGOI}) mat ghe y=.225. CHAP: hai tay chap truoc nguc nhu tranh mau.
import {THREE,V,PI,cl,mix,sm,rnd,C,mat,cloth,fur,blob,Tube,mesh,rbox,canvasTex} from '../core.js';
import {Character,headShape,onFace} from '../rig.js';
import {lc,gs,earRound,shoe,whiskers} from './common.js';
import {Vay,Mieng,Vien,hoa,la} from './me.js';
const G=0xa9adc2,GD=0x868aa4,GL=0xe2dee4,PKE=0xf3a9a4;
export const NGOI={hip:-.075,fL:[.075,0,.20],fR:[-.075,0,.20],kL:[.1,1,.6],kR:[-.1,1,.6],hL:[.08,.50,.16],hR:[-.08,.50,.16],tailS:1.2};
export const CHAP={hL:[.021,.530,.178],hR:[-.021,.530,.178],pL:[.55,-1,-.1],pR:[-.55,-1,-.1],uL:[-1,0,0],uR:[1,0,0],rL:[0,0,1.0],rR:[0,0,-1.0],gL:.05,gR:.05};
export function baNgoai(){
 const f=headShape([.188,.160,.168],[[[.72,-.45,.48],.030,[.42,.36]],[[-.72,-.45,.48],.030,[.42,.36]],[[0,-.24,.97],.050,[.33,.27]],[[0,-.18,.98],.017,[.17,.15]],[[0,-.95,.3],-.008,.5]]);
 const head={f,r:.17,n:48,flen:.012,shells:14,den:10,
  col:(d,p)=>{const c=lc(G,GD,.45*sm(-.02,-.16,p.z)+.25*sm(.09,.15,p.y));const q=p.z>0?1:0;c.lerp(C(GL),.92*Math.max(q*sm(1.25,.55,Math.hypot(p.x/.088,(p.y+.075)/.062)),sm(-.07,-.13,p.y)*.8));c.lerp(C(0xcfccd4),.5*q*gs(Math.hypot((Math.abs(p.x)-.072)/1.1,p.y-.03),0,.055));c.lerp(C(0xee9c9c),.50*q*gs(Math.hypot((Math.abs(p.x)-.132)/1.15,p.y+.052),0,.032));return c},
  comb:(d,p)=>V(d.x*.3,-.2,-.3),fur:{droop:.25,tip:1.14},
  eye:{x:.071,y:.032,w:.086,h:.100,d:.026,skin:0xc6c2cc,iris:0x34190a,iris2:0x6b3c18,lash:.07,lashes:3,ls:.72,in:.36,ir:.72,pup:.66},
  brow:{x:.072,y:.100,w:.054,t:.0052,c:0x77747f,arch:.009,k:.85},nose:{y:-.030,w:.036,h:.027,d:.028,c:0xf08a8c,rough:.3,out:.008,line:1},mouth:{y:-.077,w:.125,h:.092,omega:.12,mw:.50,line:0x6e3a38,off:.005,teeth:0},
  ears:[-1,1].map(s=>({m:earRound(.128,.030,G,PKE,{len:.008}),p:[s*.205,.142,-.030],r:[-.06,s*.32,-s*.30],mv:[.2,.35,-.4]})),
  extra:F=>{F.g.add(whiskers(F,0,{x:.058,y:-.055,z:.195,l:.125}));
   // toc chai nguoc ve bui: mot tam vo tia quanh bui (goc q, xa dan s), ranh soi + mau soi theo goc
   const bui=V(0,.150,-.098),bd=bui.clone().normalize(),tm_=mat(0xffffff,.62,0,{vertexColors:true}),soi=q=>.5+.22*Math.sin(q*17+1)+.16*Math.sin(q*41+2.3*Math.sin(q*3))+.12*Math.sin(q*83+1.7),mau=k=>lc(0x6f738c,0xc9ccdd,k);
   {const n=26,m=264,P=[],Cc=[],I=[],e1=V(0,0,1).addScaledVector(bd,-bd.z).normalize(),e2=V().crossVectors(bd,e1);for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const q=i/m*2*PI,s=j/n,ed=1.10+.26*Math.sin(q/2)**2+.10*Math.sin(q)**2-.06*Math.exp(-((Math.sin(q/2)/.10)**2)),th=.06+s*(ed-.06)+.018*s*Math.sin(q*23),d=bd.clone().multiplyScalar(Math.cos(th)).addScaledVector(e1,Math.sin(th)*Math.cos(q)).addScaledVector(e2,Math.sin(th)*Math.sin(q)).normalize();
     const g=Math.cos(q*13+.8*Math.sin(q*2)+s*.5),p=f(d).addScaledVector(d,.016*Math.sqrt(Math.max(0,1-s**7))+.0035*g*sm(.05,.35,s)*(1-s**6)+.0012*(soi(q)-.5)-.004*s**8);P.push(p.x,p.y,p.z);const c=mau(cl(.30+.55*soi(q)+.16*g-.25*s**5));Cc.push(c.r,c.g,c.b);if(j<n&&i<m){const k=j*(m+1)+i;I.push(k,k+m+1,k+1,k+1,k+m+1,k+m+2)}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(Cc,3));g.setIndex(I);g.computeVertexNormals();tm_.side=2;F.g.add(mesh(g,tm_))}
   const b=mesh(blob(d=>{const a=Math.atan2(d.x,d.z),l=Math.hypot(d.x,d.z),k=1+.055*Math.cos(a*5+d.y*3.2)*sm(.05,.6,l)-.10*Math.exp(-((l/.22)**2))*(d.y>0?1:0);return V(d.x*.066*k,d.y*.054*k,d.z*.066*k)},{n:30,col:d=>{const a=Math.atan2(d.x,d.z)+d.y*.64;return mau(cl(.32+.55*soi(a)+.14*Math.cos(a*5)))}}),tm_);b.position.copy(bui).addScaledVector(bd,.042);b.quaternion.setFromUnitVectors(V(0,1,0),V(0,.9,-.43).normalize());F.g.add(b);
   const day=mesh(new THREE.TorusGeometry(.046,.0085,8,30),mat(0x9a78b8,.6));day.position.copy(bui).addScaledVector(bd,.006);day.lookAt(bui.clone().add(bd));F.g.add(day);
   // kinh vang
   const k=new THREE.Group(),au=mat(0xd9a63c,.28,.85),r=.039,ey=-.006,ez=onFace(f,.070,.0,0).p.z+.030;const pn=s=>V(s*.066,ey,ez);
   for(const s of[-1,1]){const o=new THREE.Group();o.position.copy(pn(s));o.rotation.set(-.10,s*.26,0);o.add(mesh(new THREE.TorusGeometry(r,.0023,8,44),au));const g=mesh(new THREE.CircleGeometry(r,32),new THREE.MeshBasicMaterial({color:0xeaf2ff,transparent:true,opacity:.07,depthWrite:false}));g.castShadow=false;o.add(g);k.add(o);const t=new Tube({n:12,m:6,rad:()=>.0019});t.set(u=>V(s*mix(.103,.186,u**.7),ey+.004+u*.045,mix(ez-.012,.0,u)));k.add(mesh(t.g,au))}
   const c=new Tube({n:10,m:6,rad:()=>.0021});c.set(u=>V(mix(-.030,.030,u),ey+.004+.010*Math.sin(u*PI),ez+.012+.006*Math.sin(u*PI)));k.add(mesh(c.g,au));F.g.add(k);
   // 2 rang cua
   const rg=new THREE.Group(),tm=mat(0xfffaf0,.25);for(const s of[-1,1])rg.add(mesh(rbox(.0120,.0145,.006,.0028),tm,s*.0063,-.0062,0));const q=onFace(f,0,-.077-.011+.046*.30,.0065);rg.position.copy(q.p);rg.rotation.x=.12;F.g.add(rg);
   return P=>{const o=P.rang??sm(.08,.3,P.open||0);rg.visible=o>.02;rg.scale.set(1,Math.max(.05,o),1);const x=P.kinh||0;k.position.set(0,-x*.022,x*.024)}}};
 const ao=cloth(0x9c80c0,{rep:18,n:.7}),aoL=cloth(0xb196cf,{rep:10,n:.6}),quan=cloth(0x5d3f7c,{rep:22}),kem=cloth(0xe2cda9,{rep:14,n:.6});
 const tapT=canvasTex(1024,900,(x,w,h)=>{x.clearRect(0,0,w,h);const rr=(m,b)=>{x.beginPath();x.moveTo(m,0);x.lineTo(m,h-b-150);x.quadraticCurveTo(m,h-b,m+150,h-b);x.lineTo(w-m-150,h-b);x.quadraticCurveTo(w-m,h-b,w-m,h-b-150);x.lineTo(w-m,0);x.closePath()};
  // ren: vo so tron + lo
  const D=[];const m=62,b=62,R=150;const len=[h-b-R,PI/2*R,w-2*m-2*R,PI/2*R,h-b-R],tot=len.reduce((a,b)=>a+b),N=31;const at=s=>{let q=s;if(q<len[0])return[m,q,PI];q-=len[0];if(q<len[1]){const a=q/R;return[m+R-Math.cos(a)*R,h-b-R+Math.sin(a)*R,PI-a]}q-=len[1];if(q<len[2])return[m+R+q,h-b,PI/2];q-=len[2];if(q<len[3]){const a=q/R;return[w-m-R+Math.sin(a)*R,h-b-R+Math.cos(a)*R,PI/2-a]}q-=len[3];return[w-m,h-b-R-q,0]};
  x.fillStyle='#ead9ba';for(let i=0;i<=N;i++){const[a,c]=at(i/N*tot);x.beginPath();x.arc(a,c,tot/N*.60,0,7);x.fill()}rr(m-8,b-8);x.fill();
  x.globalCompositeOperation='destination-out';for(let i=0;i<=N;i++){const[a,c,o]=at(i/N*tot);for(const[k,e,rr_]of[[26,0,9],[12,.55,6],[12,-.55,6],[34,.6,4.5],[34,-.6,4.5]]){x.beginPath();x.arc(a+Math.cos(o)*k-Math.sin(o)*e*30,c+Math.sin(o)*k+Math.cos(o)*e*30,rr_,0,7);x.fill()}}x.globalCompositeOperation='source-over';
  rr(m+4,b+4);x.fillStyle='#dfc9a4';x.fill();x.strokeStyle='#bd9f70';x.lineWidth=5;x.setLineDash([16,10]);rr(m+26,b+26);x.stroke();x.setLineDash([]);
  x.save();x.translate(w*.5,h*.50);x.scale(1000,1000);x.strokeStyle='#467038';x.lineWidth=.010;x.lineCap='round';for(const s of[-1,1]){x.beginPath();x.moveTo(0,.05);x.quadraticCurveTo(s*.01,.17,s*.005,.20);x.moveTo(0,.19);x.quadraticCurveTo(s*.07,.17,s*.115,.08);x.stroke();for(const[X,Y,l,a]of[[.05,.165,.055,.35],[.085,.135,.05,-.2],[.115,.085,.05,-1.0],[.02,.195,.055,.6]])la(x,X*s,Y,l,s>0?a:PI-a,'#4c7f3f')}
  hoa(x,0,0,.085,'#2f4cb4','#1c2f7c','#e0a02c',.1);x.restore()},{clamp:true});
 const tapM=cloth(0xffffff,{rep:16,n:.6,map:tapT});tapM.alphaTest=.5;tapM.shadowSide=2;
 const dep=s=>{const g=shoe(.158,.088,.052,0x7b4f9c,0xe0b9a8,{r:.75});g.add(mesh(new THREE.TorusGeometry(.036,.0055,8,30),mat(0x9b72b8,.8),0,.052,.004,{r:[PI/2+.14,0,0],s:[1,1.12,1]}));const m=mat(0xf6e3c8,.8),y=mat(0xe9b24a,.7),top=z=>.022+.052*mix(1,.72,(z-.027)/.079)*Math.sqrt(Math.max(.02,1-((z-.027)/.079)**2));for(const[X,Z,r]of[[0,.066,.0105],[.020,.056,.0075],[-.020,.056,.0075]]){for(let i=0;i<5;i++){const a=i*1.257;const px=X+Math.sin(a)*r,pz=Z+Math.cos(a)*r,py=top(pz)*Math.sqrt(Math.max(.1,1-(px/.045)**2))+.001*0;g.add(mesh(blob(d=>V(d.x*r*.55,d.y*.0022,d.z*r*.55),{n:4}),m,px,py+.003,pz,{r:[.45,0,-px*14]}))}g.add(mesh(blob(d=>V(d.x*r*.36,d.y*.003,d.z*r*.36),{n:4}),y,X,top(Z)*Math.sqrt(1-(X/.045)**2)+.004,Z,{r:[.4,0,0]}))}return g};
 const prof=t=>{const y=cl(t),b=Math.sqrt(cl(y/.10,.02,1)),n=1-.54*sm(.66,1,y)**1.5;return[mix(.142,.130,y)*n*b,(mix(.132,.118,y)+.010*Math.exp(-(((y-.35)/.25)**2)))*n*b]};
 return new Character({id:'ba_ngoai',head,body:{r:.14,col:G,hipY:.385,torsoL:.300,neckL:0,headUp:.142,headF:.016,flen:.008,shells:9,prof,torsoMat:ao,
  shX:.094,shT:.82,armL:.375,armR:[.040,.033],sleeve:.80,sleeveR:k=>mix(.054,.060,sm(0,.35,k))-.010*sm(.4,.85,k),handCol:0xcfcad2,handS:.90,hand:{flen:.005},
  hipX:.064,footX:.074,legL:.335,legR:[.040,.034],legCol:0xcac5cc,ankle:.055,trouser:.86,trouserR:k=>(.062+.026*Math.sin(cl(k*.93+.05)*PI)**.8)*mix(1,.80,sm(.80,1,k))-(k>.985?.012:0),trouserMat:quan,shoe:dep},
  tail:{len:.74,y:-.02,z:.10,rad:u=>mix(.0135,.0045,u**.8)*(u>.97?.7:1),col:u=>lc(0xf0a3a0,0xf7bdb6,u),flen:.0028,curl:2.5,lift:.75,shape:u=>u<.45?1.6:u<.78?.1:1.4},
  outfit:ch=>{const g=ch.chest,Y=t=>(t-.8)*.300;
   const cm=new Tube({n:44,m:10,rad:t=>[.0050,.0150]});cm.set(t=>{const a=mix(.12,2*PI-.12,t);return V(Math.sin(a)*.066,Y(1)+.002-.012*Math.max(0,Math.cos(a))**3,Math.cos(a)*.063)},V(0,1,0));g.add(mesh(cm.g,aoL));
   const z=t=>prof(t)[1];const nep=new Tube({n:18,m:6,rad:()=>[.0085,.0028]});nep.set(t=>{const q=mix(.93,.30,t);return V(.002,Y(q),z(q)+.0015)});g.add(mesh(nep.g,aoL));
   for(const q of[.86,.68,.50]){const n=new THREE.Group();n.position.set(0,Y(q),z(q)+.006);n.rotation.x=q>.8?-.65:-.08;const m=mat(0x8d68ad,.7);for(const s of[-1,1]){const t=new Tube({n:12,m:6,rad:()=>.0032});t.set(u=>{const a=u*PI*2;return V(s*(.019-.013*Math.cos(a)),.0052*Math.sin(a),-.0006*0-Math.abs(.019-.013*Math.cos(a))*.10)});n.add(mesh(t.g,m))}n.add(mesh(blob(d=>V(d.x*.0065,d.y*.0065,d.z*.0055),{n:7}),m));g.add(n)}
   const vat=ch.vay=new Vay(ch,{t:.36,n:18,m:96,len:.185,mat:ao,uvx:1.2,uvy:.4,lapX:.165,lapZ:.085,lapB:.15,lapH:.075,rad:k=>[.137+.044*k**.8,.131+.040*k**.8],ang:(k,a)=>1+.020*k*Math.cos(a*9+.6)*sm(.9,1.5,Math.min(a,2*PI-a))});
   const tap=new Mieng(ch,vat,{n:18,m:30,mat:tapM,f:(x,y)=>[.02+y*1.22,x*1.02*(1-.06*y),.0075+.004*y]});
   const dai=new Tube({n:56,m:8,rad:()=>[.0165,.0045]});const dm=mesh(dai.g,kem);dm.frustumCulled=false;ch.g.add(dm);
   const no=new THREE.Group();for(const s of[-1,1]){no.add(mesh(blob(d=>V(s*(.028+d.x*.028),d.y*(.010+.010*(s*d.x+1)/2),d.z*.009),{n:9}),kem));no.add(mesh(rbox(.018,.085,.004,.002),kem,s*.016,-.045,.002,{r:[0,0,s*.22]}))}no.add(mesh(blob(d=>V(d.x*.011,d.y*.013,d.z*.012),{n:7}),kem));ch.g.add(no);
   const v=ch.arms.map(a=>new Vien(ch,a.sl,.84,1.0,.0535,aoL));
   for(const a of ch.arms){const R=a.t.rad;a.t.rad=u=>R(u)*Math.sqrt(1-sm(.90,1.02,u)**2)}
   return P=>{vat.set(P,ch);tap.set();dai.set(t=>vat.pt(.05,t*2*PI,.006),V(0,1,0));no.position.copy(vat.pt(.05,PI,.014));no.rotation.set(0,PI+P.twist*.5,0);v.forEach(q=>q.set())}},
  rest:{lid:.10,smile:.6}})}
