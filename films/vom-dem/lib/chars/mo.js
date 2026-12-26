// MO 8 TUOI - be De hong, nhan vat chinh cac tap sau. Toc xoan day, sung kem van xoan, tai ru, yem vang tui mat troi, ao tay phong kem, tat len, giay do quai. Cao ~1.06 m.
// Tai: ear / earL / earR 0 = ru, 1 = dung len (to mo: earL:1), am = cup sat ma. Ngoi: ch.pose({...NGOI}) mat ghe y=.19. Vay tu phu dui (xem me.js: Vay).
import {THREE,V,PI,cl,mix,sm,rnd,C,mat,cloth,fur,blob,Tube,mesh,rbox,canvasTex} from '../core.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {Character} from '../rig.js';
import {lc,gs,earDrop,shoe,button} from './common.js';
import {goatHead,curl,PINK,HORN} from './mo_be.js';
import {Vay,Mieng,Vien,coSen,diem,wrap,veVay} from './me.js';
export const NGOI={hip:-.075,fL:[.072,0,.19],fR:[-.072,0,.19],kL:[.1,1,.6],kR:[-.1,1,.6],hL:[.09,.43,.13],hR:[-.09,.43,.13]};
// gop nhieu curl() thanh mot luoi long (2 lenh ve)
export function gopLon(L,o={}){const G=L.map(c=>{c.updateMatrix();const g=c.children[1].geometry.clone();g.applyMatrix4(c.matrix);const a=g.attributes.aComb,v=V();for(let i=0;i<a.count;i++){v.fromBufferAttribute(a,i).applyQuaternion(c.quaternion);a.setXYZ(i,v.x,v.y,v.z)}return g});return fur(mergeGeometries(G),{len:o.len??.0075,shells:o.shells??6,den:9,root:.84,tip:1.20})}
export function mo(){
 const head=goatHead(1,{brow:{c:0x65301f},eye:{skin:0xfcccd4,ir:.76,iris2:0x85501a},ears:[-1,1].map(s=>({m:earDrop(.150,.240,.062,PINK,0xf3909f,{len:.011,cup:.026}),p:[s*.186,.072,-.008],r:[-.08,s*.32,s*.50],mv:[-.25,.1,1.75]})),
  extra:F=>{const g=F.g,L=[[0,.176,.138,.064],[.088,.164,.112,.050],[-.088,.164,.112,.050],[.145,.137,.078,.046],[-.145,.137,.078,.046],[.182,.096,.045,.040],[-.182,.096,.045,.040],[.050,.190,.085,.052],[-.050,.190,.085,.052],[.120,.182,.040,.055],[-.120,.182,.040,.055],[0,.215,.030,.062],[.178,.120,.015,.050],[-.178,.120,.015,.050],
    [.070,.212,-.035,.062],[-.070,.212,-.035,.062],[.150,.165,-.050,.060],[-.150,.165,-.050,.060],[0,.205,-.100,.068],[.198,.090,-.060,.055],[-.198,.090,-.060,.055],[.095,.170,-.120,.066],[-.095,.170,-.120,.066],[.165,.095,-.125,.062],[-.165,.095,-.125,.062],
    [0,.120,-.178,.078],[.090,.080,-.178,.064],[-.090,.080,-.178,.064],[.195,.020,-.090,.056],[-.195,.020,-.090,.056],[.150,.015,-.150,.060],[-.150,.015,-.150,.060],[0,.015,-.205,.076],[.080,-.025,-.185,.062],[-.080,-.025,-.185,.062],[.185,-.050,-.080,.052],[-.185,-.050,-.080,.052],[.140,-.070,-.130,.058],[-.140,-.070,-.130,.058],[.050,-.095,-.160,.058],[-.050,-.095,-.160,.058],[.160,-.110,-.050,.046],[-.160,-.110,-.050,.046],[.100,-.130,-.095,.050],[-.100,-.130,-.095,.050],[0,-.140,-.115,.052],[.196,-.005,-.030,.040],[-.196,-.005,-.030,.040]];
   g.add(gopLon(L.map(([x,y,z,r],i)=>{const c=curl(r,i+1,{n:r>.06?13:10});c.position.set(x,y,z);c.lookAt(V(x*2.2,y*1.8,z*2.1+.03));return c})));
   const cot=canvasTex(8,256,(x,w,h)=>{for(let i=0;i<h;i++){const k=.5+.5*Math.cos(i/h*2*PI*7),q=C(0xd9a868).lerp(C(0xf8dfb2),.35+.65*k);x.fillStyle='#'+q.getHexString();x.fillRect(0,i,w,1)}});
   for(const s of[-1,1]){const t=new Tube({n:56,m:18,uvx:1,uvy:1,rad:u=>mix(.036,.008,u**.9)*(1+.055*Math.cos(u*2*PI*7))*(u>.96?Math.sqrt(Math.max(.02,1-((u-.96)/.04)**2)):1)});t.set(u=>V(s*(.074+.042*Math.sin(u*2.0)+.034*u*u),.172+.135*Math.sin(u*1.45),.055-.012*u-.045*u*u),V(0,0,1));g.add(mesh(t.g,mat(0xffffff,.5,0,{map:cot})))}}});
 const c0=head.col;head.col=(d,p)=>{const c=c0(d,p),k=Math.max(sm(.03,-.05,p.z),sm(.095,.135,p.y));return c.lerp(C(0xe98a9e),k*.7)};
 const Y0=0xd6a024,yl=cloth(Y0,{rep:16,n:.9}),cream=cloth(0xe6d0ae,{rep:16,n:.6}),creL=cloth(0xeedbbd,{rep:10,n:.6}),tat=cloth(0xe9d6b8,{knit:1,rep:9,n:.7}),W=1.15,LEN=.262,ST='rgba(255,222,120,.95)';
 const net=(x,p,w=.0026)=>{x.strokeStyle=ST;x.lineWidth=w;x.setLineDash([.009,.0055]);x.beginPath();p(x);x.stroke();x.setLineDash([])};
 const vayT=veVay(1536,384,W,LEN,'#d6a024',x=>{for(let i=-10;i<10;i++){const X=(i+.5)*W/20,q=x.createLinearGradient(X-.016,0,X+.016,0);q.addColorStop(0,'rgba(140,80,0,0)');q.addColorStop(.5,'rgba(140,80,0,.24)');q.addColorStop(1,'rgba(140,80,0,0)');x.fillStyle=q;x.fillRect(X-.016,0,.032,LEN)}net(x,x=>{x.moveTo(-1,LEN-.018);x.lineTo(1,LEN-.018)})});
 const vm=cloth(0xffffff,{rep:30,n:.9,map:vayT});
 // tui theu mat troi (bo tron goc duoi) - texture co alpha
 const tuiT=canvasTex(512,460,(x,w,h)=>{const P=m=>{x.beginPath();x.moveTo(m,m);x.lineTo(w-m,m);x.lineTo(w-m,h-150);x.quadraticCurveTo(w-m,h-m,w-150,h-m);x.lineTo(150,h-m);x.quadraticCurveTo(m,h-m,m,h-150);x.closePath()};x.clearRect(0,0,w,h);P(3);x.fillStyle='#dfab2e';x.fill();x.strokeStyle='#b87c0c';x.lineWidth=7;x.stroke();x.strokeStyle='#ffe08a';x.lineWidth=6;x.setLineDash([17,11]);P(24);x.stroke();x.beginPath();x.moveTo(24,58);x.lineTo(w-24,58);x.stroke();x.setLineDash([]);x.translate(w/2,h*.55);for(let i=0;i<8;i++){x.save();x.rotate(i*PI/4);x.fillStyle='#f2dcb4';x.beginPath();x.ellipse(0,-100,17,31,0,0,7);x.fill();x.strokeStyle='#c9a873';x.lineWidth=3;for(const q of[-6,0,6]){x.beginPath();x.moveTo(q,-122+Math.abs(q));x.lineTo(q,-78-Math.abs(q));x.stroke()}x.restore()}x.fillStyle='#f2dcb4';x.beginPath();x.arc(0,0,52,0,7);x.fill();x.strokeStyle='#c9a873';x.lineWidth=3.5;for(const r of[46,34,22,10]){x.beginPath();x.arc(0,0,r,0,7);x.stroke()}},{clamp:true});
 const tuiM=cloth(0xffffff,{rep:8,n:.8,map:tuiT});tuiM.alphaTest=.5;
 const yemT=canvasTex(512,360,(x,w,h)=>{x.fillStyle='#d6a024';x.fillRect(0,0,w,h);x.strokeStyle='#ffde78';x.lineWidth=6;x.setLineDash([17,11]);x.strokeRect(20,22,w-40,h+40)},{clamp:true}),yemM=cloth(0xffffff,{rep:10,n:.9,map:yemT});
 const giay=s=>{const m=mat(0xc41f2c,.30),g=shoe(.168,.096,.064,0xc41f2c,0x7a4a2c,{mat:m}),v=mat(0xd8323c,.35),au=mat(0xe3b04a,.28,.85);g.add(mesh(new THREE.TorusGeometry(.040,.0055,8,32),v,0,.064,.003,{r:[PI/2+.10,0,0],s:[1,1.16,1]}));
  g.add(mesh(rbox(.074,.018,.044,.006),mat(0x7a4a2c,.8),0,.009,-.036));const q=new Tube({n:20,m:8,rad:()=>[.0095,.0032]});q.set(t=>{const a=mix(-1.45,1.45,t);return V(Math.sin(a)*.0475,.030+Math.cos(a)*.052,.040-.006*Math.cos(a))},V(0,0,1));q.set(t=>{const a=mix(-1.5,1.5,t);return V(Math.sin(a)*.0480,.034+Math.cos(a)*.047,.043)},V(-1,0,0));g.add(mesh(q.g,v));
  const k=new THREE.Group();for(const[w,h,x,y]of[[.024,.0045,0,.010],[.024,.0045,0,-.010],[.0045,.024,.0105,0],[.0045,.024,-.0105,0],[.0035,.018,0,0]])k.add(mesh(rbox(w,h,.0045,.0018,2),au,x,y,0));k.position.set(s*.0405,.066,.044);k.rotation.set(0,s*PI/2,0);k.rotateX(-.62);g.add(k);return g};
 const nut=r=>{const b=button(r,0xe9b21c,{r:.45}),h=mat(0x7a5208,.9),t=mat(0xc78f12,.8);for(const x of[-1,1])for(const y of[-1,1])b.add(mesh(new THREE.CircleGeometry(r*.11,10),h,x*r*.24,y*r*.24,r*.30));for(const s of[-1,1])b.add(mesh(rbox(r*.09,r*.66,r*.08,r*.03,2),t,0,0,r*.32,{r:[0,0,s*PI/4]}));return b};
 const prof=t=>{const y=cl(t),b=Math.sqrt(cl(y/.10,.02,1)),n=1-.52*sm(.66,1,y)**1.5;return[mix(.112,.104,y)*n*b,mix(.104,.094,y)*n*b]};
 return new Character({id:'mo',head,body:{r:.11,col:PINK,hipY:.350,torsoL:.245,neckL:0,headUp:.150,headF:.012,flen:.0085,shells:9,prof,torsoMat:cream,
  shX:.080,shT:.82,armL:.325,armR:[.0345,.031],sleeve:.40,sleeveR:k=>mix(.038,.063,sm(-.05,.45,k))-.021*sm(.62,.98,k),handCol:0xf9b3c0,handS:.92,hand:{flen:.005},
  hipX:.054,footX:.066,legL:.305,legR:[.047,.040],ankle:.060,shoe:giay},
  outfit:ch=>{const g=ch.chest,y1=.2*.245,T=ch.torso;g.add(coSen([.050,.047],[.104,.100],y1+.008,y1-.036,creL));const b0=nut(.0095);b0.position.set(0,y1-.034,.0915);b0.rotation.x=-.35;g.add(b0);
   const vay=ch.vay=new Vay(ch,{t:.40,len:LEN,n:24,m:140,mat:vm,uvx:3,uvy:1,sitLen:1.12,lapX:.150,lapZ:.062,lapB:.125,lapH:.052,ang:(k,a)=>1+(.010+.060*sm(0,.85,k))*Math.cos(a*20)*(1-.75*gs(wrap(a),0,.42)),rad:k=>[.108+.078*sm(-.03,1.05,k)**.8+.012*k,.101+.074*sm(-.03,1.05,k)**.8+.012*k]});
   const tui=new Mieng(ch,vay,{n:10,m:12,mat:tuiM,f:(x,y)=>[.27+y*.42,x*mix(.40,.34,y),.0065+.0045*(1-x*x)]});
   const yem=new Mieng(ch,T,{n:10,m:16,mat:yemM,f:(x,y)=>[mix(.735,.385,y),x*mix(.60,.86,y**1.5),.0045]});
   const ong=(r,m,n=40)=>{const t=new Tube({n,m:8,rad:()=>r,uvx:.05,uvy:.5});const q=mesh(t.g,m);q.frustumCulled=false;ch.g.add(q);return t};
   const dai=ong([.0125,.0052],yl,48),quai=[-1,1].map(s=>({s,t:ong([.0165,.0040],yl)})),nb=[-1,1].map(s=>{const b=nut(.0185);ch.g.add(b);return{s,b}});
   const v=ch.arms.map(a=>new Vien(ch,a.sl,.84,1.0,.0425,creL)),bt=ch.legs.flatMap(l=>[new Vien(ch,l.t,.70,.985,.0415,tat),new Vien(ch,l.t,.66,.78,.0475,tat)]);bt.forEach((q,i)=>{if(i%2)q.T.rad=k=>.0475+.004*Math.sin(k*PI)});for(const i of[0,2])bt[i].T.rad=k=>.0445-.002*k;
   for(const a of ch.arms){const R=a.t.rad;a.t.rad=u=>R(u)*Math.sqrt(1-sm(.90,1.02,u)**2)}
   for(const l of ch.legs){const R=l.t.rad;l.t.rad=u=>R(u)*(1-.35*sm(.66,.74,u))}
   return P=>{vay.set(P,ch);tui.set();yem.set();dai.set(t=>vay.pt(.02,t*2*PI,.003),V(0,1,0));
    for(const{s,t}of quai)t.set(u=>{const k=u<.5?mix(.66,.945,Math.sin(u*PI)):mix(.40,.945,Math.sin(u*PI)),a=mix(.50,PI+.42,sm(-.05,1.05,u));return diem(T,k,-s*a,.0065+(s>0?.0025*sm(.7,.85,u):0))},diem(T,.66,-s*.5,1).sub(diem(T,.66,-s*.5)));
    for(const{s,b}of nb){const p=diem(T,.675,-s*.50,.013),n=diem(T,.665,-s*.50,.05).sub(p);b.position.copy(p);b.quaternion.setFromUnitVectors(V(0,0,1),n.normalize())}
    v.forEach(q=>q.set());bt.forEach(q=>q.set())}},
  rest:{lid:.06,smile:.6}})}
