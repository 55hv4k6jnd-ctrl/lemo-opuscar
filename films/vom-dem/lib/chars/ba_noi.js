// BA NOI CHO - tho may ve huu, cao ~1.32 m. Long mat ong, hai tai dai gon song biet DIEN, mui nau to, kinh gong vang tut thap, ao hoa do ruou, thuoc day vang tren co, quan nau tum ong, hai theu.
// Tu the rieng: ear / earL / earR 0..1 = venh tai (goc tai nhac len, dau tai van ru xuong, 1.3 = dung han), am = tai ap sat dau; earBL earBR = uon them dau tai;
//   kinh = truot kinh: 0 mac dinh (thap tren mui), 1 = day len ngang mat, -1 = tut toi chop mui; tailS -1..1 vay duoi (duoi ngan), tailL venh.
// Neo: ch.pin (goi cam kim ca chua o co tay TRAI, +z cua ch.pin huong ra ngoai mat goi, ch.pinTop = diem cam cuc), ch.kinh (kinh), ch.thuoc (thuoc day). Ngoi ghe: hip ~ -.04 (hong .42), fL/fR z ~ .24.
import {THREE,V,PI,cl,mix,sm,rnd,C,G_,mat,cloth,fur,blob,Tube,mesh,lathe,rbox,canvasTex} from '../core.js';
import {Character,headShape,onFace} from '../rig.js';
import {lc,gs,shoe,button} from './common.js';
import {may} from './ong_noi.js';
const {Vai,locks,cuff,wrist}=may,Y=V(0,1,0),TAU=PI*2;
const HO=0xcf9c66,HD=0xab7444,HL=0xe8c598,CR=0xf8e6cc;
// hoa nam canh kem tren nen do ruou
const hoa=canvasTex(512,512,(x)=>{x.fillStyle='#5f2132';x.fillRect(0,0,512,512);const r=rnd(11);for(let i=0;i<2600;i++){x.fillStyle=r()<.5?'rgba(40,0,10,.10)':'rgba(255,150,150,.06)';x.fillRect(r()*512,r()*512,9*r(),1.5)}
 const P=[[70,80,1],[230,40,.75],[400,90,1],[150,215,.8],[320,230,1.05],[475,250,.75],[60,340,1],[235,370,.8],[400,385,1],[140,470,.75],[310,480,.9],[490,470,.7]];for(const[a,b,s]of P)for(const dx of[-512,0,512])for(const dy of[-512,0,512]){x.save();x.translate(a+dx,b+dy);x.rotate(a*.7);x.scale(s*1.15,s*1.15);for(let k=0;k<5;k++){x.rotate(TAU/5);x.fillStyle='#fbe6dc';x.beginPath();x.moveTo(0,-4);x.bezierCurveTo(-13,-14,-11,-31,-3,-30);x.quadraticCurveTo(0,-26,3,-30);x.bezierCurveTo(11,-31,13,-14,0,-4);x.fill();x.strokeStyle='rgba(200,90,100,.55)';x.lineWidth=1.6;x.beginPath();x.moveTo(0,-7);x.lineTo(0,-17);x.stroke()}x.fillStyle='#eab04c';x.beginPath();x.arc(0,0,5.5,0,7);x.fill();x.restore()}});
hoa.repeat.set(3.4,3.4);
// thuoc day: vach dai ngan, khong co so
const vach=canvasTex(64,512,(x)=>{x.fillStyle='#f3c62e';x.fillRect(0,0,64,512);x.fillStyle='#4a3208';for(let i=0;i<40;i++){const l=i%10===0?64:i%5===0?34:20;x.fillRect(64-l,i*12.8,l,i%10===0?3.4:2.4)}x.fillStyle='rgba(255,255,255,.18)';x.fillRect(0,0,5,512)});
// ---------- TAI DAI GON SONG: uon tren GPU (uB = goc uon dau tai, uH = chieu dai)
function longEar(s,h){const U={uB:{value:0}};const R=rnd(s>0?31:47);
 const L=[],N=9;for(const z of[1,-1])for(let i=0;i<N;i++){const u=(i+(z<0?.5:0))/(N-.5)*2-1,k=R(),e=Math.abs(u),ln=h*(1-.24*e*e-.10*k),ph=R()*1.2+i*.9,p=[];for(let j=0;j<=8;j++){const t=j/8,sp=(.014+.074*sm(0,.55,t))*(1-.25*sm(.8,1,t)),w=sm(.08,.45,t);p.push(V(u*sp+Math.sin(t*12+ph)*.0125*w,-t*ln+.018-.030*e*e*(1-sm(0,.4,t)),z*(.012+.020*(1-e*e)*Math.sin(PI*cl(t*.75+.2)))+Math.cos(t*12+ph)*.0115*w))}
   L.push({p,r:.0235+.006*k,f:.8,blunt:1,c0:lc(HO,HD,.15+.7*k),c1:lc(HO,HL,.05+.7*k)})}
 const g=locks(L,{geo:1,n:22,m:8}),o=fur(g,{len:.0085,shells:8,den:8.5,root:.74,tip:1.3,droop:.4});
 const DEF=`uniform float uB;vec3 bE(vec3 p){float t=clamp(-p.y/${h.toFixed(4)},0.,1.1),b=uB*t*t*.5+uB*.0,H=${h.toFixed(4)};float X=0.,Y=0.;for(int i=0;i<6;i++){float q=t*(float(i)+.5)/6.;float a=uB*q*q;X+=sin(a);Y+=cos(a);}float a=uB*t*t;vec2 c=vec2(X,-Y)*t*H/6.;float y0=min(0.,p.y)==p.y?0.:p.y;return vec3(c+vec2(cos(a),sin(a))*p.x+vec2(0.,y0),p.z);}vec3 bN(vec3 n,float y){float t=clamp(-y/${h.toFixed(4)},0.,1.1),a=uB*t*t;return vec3(cos(a)*n.x-sin(a)*n.y,sin(a)*n.x+cos(a)*n.y,n.z);}\n`;
 const m=o.fur.material,old=m.onBeforeCompile,ok=m.customProgramCacheKey;m.onBeforeCompile=q=>{old(q);q.uniforms.uB=U.uB;q.vertexShader=(DEF+q.vertexShader).replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nobjectNormal=bN(objectNormal,position.y);').replace('vec3 transformed=vec3(position);','vec3 transformed=bE(position);').replace('normalize(normal)*(aH','normalize(objectNormal)*(aH')};m.customProgramCacheKey=()=>ok()+'tai'+h;
 const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:2});d.onBeforeCompile=q=>{q.uniforms.uB=U.uB;q.vertexShader=(DEF+q.vertexShader).replace('#include <begin_vertex>','vec3 transformed=bE(position);')};d.customProgramCacheKey=()=>'taid'+h;o.children[1].customDepthMaterial=d;return{m:o,U}}
export function baNoi(){
 const r=[.205,.205,.190],f=headShape(r,[[[0,-.38,.92],.058,[.56,.40]],[[0,-.36,.93],.046,[.42,.28]],[[0,-.74,.66],.016,[.4,.3]],[[.62,-.46,.55],.026,[.42,.36]],[[-.62,-.46,.55],.026,[.42,.36]],[[0,-.92,.3],-.006,.5],[[.42,.42,.8],.006,.3],[[-.42,.42,.8],.006,.3]]);
 const ears=[-1,1].map(s=>longEar(s,.425));
 const head={f,r:.205,n:64,flen:.022,len:(d,p)=>mix(.8,1.35,sm(.05,.17,p.y))*(p.z>.05?mix(.35,1,sm(.030,.055,Math.hypot((Math.abs(p.x)-.084)*.7,p.y-.140))):1),col:(d,p)=>{const c=lc(HO,HD,.5*sm(.04,-.16,p.z));c.lerp(C(HL),.55*sm(.02,.16,p.z)*sm(.17,-.02,p.y)*sm(.19,.10,Math.abs(p.x)));if(p.z>0){const m=Math.max(sm(1.12,.80,Math.hypot(p.x/.128,(p.y+.090)/.088)),.85*gs(p.x,0,.020)*sm(-.02,.03,p.y)*sm(.19,.10,p.y));c.lerp(C(CR),m*.97);c.lerp(C(0xf09468),.42*gs(Math.hypot((Math.abs(p.x)-.140)/1.1,p.y+.060),0,.036))}return c},comb:(d,p)=>V(d.x*.5,p.y>.06?-.05:-.2,0),fur:{den:7,droop:.3},
  eye:{x:.080,y:.030,w:.110,h:.130,skin:0xe6b47c,iris:0x2e160a,iris2:0x6e3c16,lash:.066,lashes:2,ls:.50,in:.36,ir:.60,pup:.64},
  brow:{x:.084,y:.122,w:.076,t:.0090,c:0x9c6230,arch:.016,off:.013,k:.75},nose:{y:-.040,w:.084,h:.058,d:.054,c:0x3a2018,rough:.28,out:.012,line:1},mouth:{y:-.104,w:.26,h:.160,omega:.075,mw:.54,line:0x6a3420,smile0:.55},
  ears:[-1,1].map((s,i)=>({m:ears[i].m,p:[s*.168,.118,-.015],r:[.02,s*.10,s*.17],mv:[-.12,-.1,1.55]})),
  extra:F=>{const g=F.g,R=rnd(9),L=[];
   // mai toc bong: re ngoi, tua sang hai ben
   for(const s of[-1,1])for(let i=0;i<8;i++){const u=i/7,k=R(),z=mix(.50,-.62,u),P0=[0,.35,.7,1].map((t,j)=>{const a=mix(.16+.10*k,1.02+.12*k,t),d=V(s*Math.sin(a),Math.cos(a),z*(1+.12*Math.sin(t*5+i))).normalize();return f(d).addScaledVector(d,[-.012,.004,.004,-.006][j])});L.push({p:P0,r:.026+.008*k,f:.40,c0:lc(HL,HO,.3+.5*k),c1:lc(HO,HD,.35*k)})}
   for(const[x,z,dx,dz,l]of[[-.02,.05,-.045,.03,1],[.015,.03,.050,.02,1.1],[.0,.0,.02,-.05,.9],[-.03,-.02,-.05,-.03,.9],[.01,.065,.012,.05,.75]])L.push({p:[V(x,.186,z),V(x+dx*.35*l,.184+.026*l,z+dz*.35),V(x+dx*l,.184+.018*l,z+dz)],r:.0105,f:.6,c0:HL,c1:HL});
   g.add(locks(L,{len:.008}));
   // kinh gong vang + day
   const gd=mat(0xd2a040,.25,.9),gl=G_(),rim=new THREE.TorusGeometry(1,.052,8,44),ln=new THREE.MeshStandardMaterial({color:0xffffff,transparent:true,opacity:.13,roughness:.05,metalness:.1,depthWrite:false});
   for(const s of[-1,1]){const q=G_(mesh(rim,gd,0,0,0,{s:[.050,.040,.045],cast:false}),mesh(new THREE.CircleGeometry(1,36),ln,0,0,0,{s:[.049,.039,1],cast:false,recv:false}));q.children[1].renderOrder=4;q.position.set(s*.066,0,0);q.rotation.y=s*.24;gl.add(q);
    const a=new Tube({n:22,m:6,rad:()=>.0024});const A=new THREE.CatmullRomCurve3([V(s*.112,.006,-.012),V(s*.150,.026,-.072),V(s*.186,.052,-.150),V(s*.200,.064,-.225)]);a.set(t=>A.getPoint(t));gl.add(mesh(a.g,gd,0,0,0,{cast:false}));
    const B=new THREE.CatmullRomCurve3([V(s*.176,.044,-.125),V(s*.206,-.05,-.140),V(s*.186,-.15,-.165),V(s*.12,-.215,-.21)]),nb=44,bi=new THREE.InstancedMesh(new THREE.SphereGeometry(.0026,8,6),gd,nb);for(let i=0;i<nb;i++)bi.setMatrixAt(i,new THREE.Matrix4().setPosition(B.getPointAt(i/(nb-1))));bi.frustumCulled=false;gl.add(bi)}
   const br=new Tube({n:10,m:6,rad:()=>.0027});br.set(t=>V(mix(-.020,.020,t),.006+.012*Math.sin(PI*t),.004+.004*Math.sin(PI*t)));gl.add(mesh(br.g,gd));g.add(gl);F.kinh=gl;
   return P=>{const k=P.kinh||0;gl.position.set(0,-.022+k*(k>0?.045:.014),.252+(k<0?-k*.012:-k*.010));gl.rotation.x=.16-.12*k;
    ears.forEach((e,i)=>{const s=i?1:-1,a=P[s<0?'earR':'earL']??P.ear??0,lg=P._lag||[0,0,0];e.U.uB.value=s*(-Math.max(0,a)*1.85+(P[s<0?'earBR':'earBL']||0))+lg[2]*1.1+(P.earSw||0)*.5})}}};
 const bl=cloth(0xffffff,{rep:24,n:.7,map:hoa}),blD=cloth(0x4e1a28,{rep:26}),pan=cloth(0x5a4032,{rep:28,n:.9}),tape=cloth(0xffffff,{rep:30,n:.25,map:vach}),gold=mat(0xd2a040,.3,.85);
 const slm=cloth(0xffffff,{rep:20,n:.7,map:hoa});
 const slip=s=>{const m=cloth(0x64202e,{rep:16,n:.6}),g=shoe(.215,.118,.072,0,0xb98a5a,{mat:m}),l=.215,w=.118,h=.072;const top=(x,z)=>{const q=(z-l*.17)/(l/2),hh=h*(q>0?mix(1,.72,q):1),X=x/(w/2*(1+.12*q));return V(x,Math.sqrt(Math.max(.02,1-q*q-X*X))*hh+.0225,z)};
  const pt=(a,d,c,k=1)=>{const p=top(Math.sin(a)*d,.098+Math.cos(a)*d*1.05),e=mesh(new THREE.SphereGeometry(1,10,8),mat(c,.7),0,0,0,{s:[.0042*k,.0022,.0095*k],cast:false});e.position.copy(p);e.rotation.set(.32,a,0,'XYZ');g.add(e)};for(let i=0;i<8;i++)pt(i*PI/4,.0155,i%2?0xf2cf8a:0xe0aa58);for(let i=0;i<5;i++)pt(i*TAU/5+.3,.0045,0xf8e4b8,.55);for(const q of[-1,1])pt(q*1.9,.030,0x8fa860,.8);
  const cr=new Tube({n:36,m:7,rad:()=>.0050});cr.set(t=>{const a=t*TAU;return V(Math.sin(a)*.044,.066+.004*Math.cos(a),.006+Math.cos(a)*.052)},Y);g.add(mesh(cr.g,blD));return g};
 const ch=new Character({id:'ba_noi',head,body:{r:.16,col:0xe6b878,hipY:.46,torsoL:.375,neckL:0,headUp:.180,headF:.018,flen:.011,
  prof:t=>{const y=cl(t);return[mix(.168,.164,sm(0,.5,y))*(1-.62*sm(.58,1,y)**1.5),(mix(.148,.149,sm(0,.4,y))+.012*gs(y,.52,.18))*(1-.55*sm(.62,1,y)**1.5)]},torsoMat:bl,
  shX:.108,shT:.79,armL:.42,armR:[.048,.044],armCol:u=>lc(HO,0xecc48a,sm(.5,1,u)),sleeve:.72,sleeveR:k=>mix(.070,.074,sm(0,.4,k))+.005*gs(k,.7,.2)-.012*sm(.85,1,k),sleeveMat:slm,handCol:0xecc48a,handS:1.22,
  hipX:.074,footX:.085,legL:.415,legR:[.054,.047],ankle:.070,trouser:.86,trouserR:k=>mix(.108,.112,sm(0,.6,k))-.056*sm(.78,1,k)**1.3+.004*Math.sin(k*17)*sm(.4,.8,k),trouserMat:pan,shoe:slip},
  rest:{lid:.17,lidLL:.08,lidLR:.08,smile:.6,hL:[.265,.47,.07],hR:[-.265,.47,.07]},
  outfit:ch=>{const g=ch.g,U=[];wrist(ch,.0425,0xecc48a);
   ch.hipG.add(mesh(blob(d=>V(d.x*.167,Math.max(-.72,d.y)*.105-.02,d.z*.151),{n:18}),pan));
   for(const l of ch.legs)U.push(cuff(ch,l.tr,.050,.030,cloth(0x4a3226,{rep:20}),{d:-.004}));for(const a of ch.arms)U.push(cuff(ch,a.sl,.062,.026,blD,{d:-.004}));
   const ao=new Vai(ch,{top:.93,drop:.120,flare:.30,gap:(v,a)=>.013+.014*sm(.5,.8,v)+.0055*Math.sin(a*7+.6)*sm(.58,1,v)*(1-gs(Math.sin(a/2),0,.12))});
   const N=30,op=v=>.020+.16*sm(.86,1,v)**2;ao.grid((i,j)=>[i,mix(op(i),TAU-op(i),j),0],N,64,bl);ao.grid((i,j)=>[i,mix(-.12,.10,j),mix(.0045,.004,j)],N,4,bl);ao.pipe(t=>[t,.10,.0045],.0028,blD,40);ao.pipe(t=>[1,mix(op(1),TAU-op(1),t),.001],.0040,blD,70);
   for(let i=0;i<5;i++)ao.pin(button(.0100,0xf2dcb4),.13+i*.185,-.01,.0075);
   for(const s of[-1,1]){ao.grid((i,j)=>{const a=mix(.06,PI,j);return[mix(-.055,.105-.045*sm(0,.9,j)+.018*Math.sin(PI*cl(j*3)),i),s*a,mix(.002,.022,i)+.007*Math.sin(i*PI)]},8,22,bl);ao.pipe(t=>[.105-.045*sm(0,.9,t)+.018*Math.sin(PI*cl(t*3)),s*mix(.06,PI,t),.0225],.0034,blD,34);ao.pocket(.66,.88,s*.42,s*.98,bl,.007);ao.pipe(t=>[.665,s*mix(.42,.98,t),.008],.0034,blD,14)}
   // thuoc day: vat qua co, hai dau tha truoc, dai ngan khac nhau
   const pv=[[.80,.60],[.45,.56],[.20,.66],[.075,1.0],[.02,1.9],[.01,PI],[.02,TAU-1.9],[.075,TAU-1.0],[.20,TAU-.66],[.40,TAU-.56],[.60,TAU-.60]].map(([v,a])=>V(v*3,a,0)),pc=new THREE.CatmullRomCurve3(pv);ch.thuoc=ao.grid((i,j)=>{const p=pc.getPoint(i),q=pc.getTangent(i),x=(j-.5),k=.155;const du=V(-q.y,q.x,0).normalize();return[(p.x+du.x*x*.21)/3,p.y+du.y*x*k,.018+.007*gs(i,.5,.32)+.0015*(1-4*x*x)]},70,4,tape,{uv:(i,j)=>[j,i*5.2]});
   for(const[i,s]of[[0,1],[1,-1]]){const p=pc.getPoint(i);ao.pin(mesh(rbox(.029,.012,.004,.0018),gold),p.x/3+(i?.006:.004),p.y,.020)}
   // duoi ngan xu
   const T=G_(),R=rnd(3),L=[];for(let i=0;i<16;i++){const a=i/16*TAU,k=R();L.push({p:[V(0,0,0),V(Math.cos(a)*.030,Math.sin(a)*.030+.012,-.055),V(Math.cos(a)*(.036+.01*k),Math.sin(a)*.036+.040,-.105-.018*k),V(Math.cos(a)*.012,Math.sin(a)*.012+.078,-.145-.012*k)],r:.027+.004*k,f:.8,c0:lc(HO,HD,.4*k),c1:lc(HL,HO,k*.5)})}T.add(locks(L,{len:.013,droop:.1}));T.position.set(0,-.055,-.165);ch.hipG.add(T);ch.duoi=T;
   // goi cam kim
   const pin=G_(),h=ch.arms[1].h.g,rd=cloth(0xc8322c,{rep:10,n:.4}),gr=cloth(0x4f7a3a,{rep:8});pin.add(mesh(blob(d=>{const a=Math.atan2(d.y,d.x),q=1-.09*Math.abs(Math.cos(a*3))**.5*0-.07*(1-Math.abs(Math.sin(a*3)))**2;return V(d.x*.034*q,d.y*.034*q,d.z*.023+.021-.006*gs(Math.hypot(d.x,d.y),0,.3)*(d.z>0?1:0))},{n:18}),rd));
   for(let i=0;i<6;i++){const a=i*TAU/6,l=mesh(new THREE.SphereGeometry(1,10,8),gr,Math.cos(a)*.0125,Math.sin(a)*.0125,.0405,{s:[.0125,.0045,.0022],r:[0,.22,a]});pin.add(l)}
   const pcol=[0xfff4e0,0x5aa0d8,0xf2c038,0xf08aa0,0x7ac08a];for(let i=0;i<5;i++){const a=i*TAU/5+.5,b=V(Math.cos(a)*.021,Math.sin(a)*.021,.036),d=V(Math.cos(a)*.5,Math.sin(a)*.5,1).normalize(),e=b.clone().addScaledVector(d,.019);const n=mesh(new THREE.CylinderGeometry(.0011,.0011,.020,6),mat(0xd8d8dc,.25,.9));n.position.copy(b).lerp(e,.5);n.quaternion.setFromUnitVectors(Y,d);pin.add(n,mesh(new THREE.SphereGeometry(.0052,12,10),mat(pcol[i],.3),...e.toArray()))}
   const bd=mesh(new THREE.TorusGeometry(.0455,.0085,8,30),blD,0,.030,-.002);bd.rotation.x=PI/2;bd.scale.z=1.5;h.add(bd);pin.position.set(0,.030,-.044);pin.rotation.y=PI;h.add(pin);ch.pin=pin;ch.pinTop=G_();ch.pinTop.position.set(0,0,.046);pin.add(ch.pinTop);
   return P=>{ao.frame(P);for(const u of U)u();T.rotation.set(-(P.tailL??0)*.7,(P.tailS||0)*.9,(P.tailS||0)*.4,'YXZ')}}});
 ch.kinh=ch.face.kinh;return ch}
