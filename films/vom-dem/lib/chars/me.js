// ME MEO LONG DAI - long kem xu, xu ma bong, tai trong hong, mi dai, vay hong phan theu hoa, giay no. Cao ~1.50 m ke tai.
// Tham so rieng: bump 0..1 (bung bau, phinh ca than ao lan vay) ; vay tu phu len dui khi ngoi (tu nhan ra khi hong ha va goi dua ra truoc); lap 0..1 de ep/tat.
// NGOI: ch.pose({...NGOI}) -> mat ghe o y = .335 (goc nhan vat dat o y=0 san, z=0 la tam mong). BE BE: ch.pose({...NGOI,...BE}) (hoac chi BE khi dung) roi beTrongTay(me,be).
//   So tinh san (me o goc, yaw 0): be.g.position (.040,.584,.206) khi ngoi, (.040,.735,.205) khi dung; be.g.rotation XYZ (-.67,-.355,-1.324). hL/hR cua BE theo he DUNG, rig tu ha theo hong.
//   Mat nhin be: hp .30, hy .32, hr -.10, lid .32, gx .25, gy -.45, smile .7. BAU: {bump:1,...OMBUNG}.
//   beTrongTay dat be.g theo nguc me (theo ca luc me nghieng/lac): dau be o khuyu tay TRAI (+x), chan ve tay phai, mat nhin len/ra truoc.
import {THREE,V,PI,cl,mix,sm,rnd,C,G_,mat,cloth,fur,blob,Tube,mesh,canvasTex} from '../core.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {Character,headShape,onFace} from '../rig.js';
import {lc,gs,earCat,shoe,button,whiskers} from './common.js';
const K=0xf6e9dd,KD=0xe3cbb8,PKs='#c98088';
export const wrap=a=>a>PI?a-2*PI:a;
// phap tuyen luoi cho Tube (dung sau khi nan dinh)
export function gridN(T){const{n,m,P,N}=T,w=(m+1)*3;for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const k=j*w+i*3,a=j*w+((i+1)%m)*3,b=j*w+((i-1+m)%m)*3,c=Math.min(n,j+1)*w+i*3,d=Math.max(0,j-1)*w+i*3;const ax=P[a]-P[b],ay=P[a+1]-P[b+1],az=P[a+2]-P[b+2],bx=P[c]-P[d],by=P[c+1]-P[d+1],bz=P[c+2]-P[d+2];let x=ay*bz-az*by,y=az*bx-ax*bz,z=ax*by-ay*bx;const l=Math.hypot(x,y,z)||1;N[k]=x/l;N[k+1]=y/l;N[k+2]=z/l}T.g.attributes.position.needsUpdate=T.g.attributes.normal.needsUpdate=true}
export const push=(T,fn)=>{const{n,m,P}=T,v=V();for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const k=(j*(m+1)+i)*3;v.set(P[k],P[k+1],P[k+2]);fn(v,j/n,wrap(i/m*2*PI));P[k]=v.x;P[k+1]=v.y;P[k+2]=v.z}};
// VAY/VAT AO: ong xep ly. o:{t (0..1 tren than), len, rad(k)->[rx,rz], ang(k,a), mat, m,n, uvx, sitLen, lapX/lapZ/lapB/lapH: nua rong, du truoc goi, du sau, do day dui}. P.ghe = cao do mat ghe (mac dinh hong-.085), P.gheZ = mep truoc ghe tinh tu hong (.15). set(P,ch) goi trong outfit()
export class Vay{constructor(ch,o){this.o=o;const T=this.T=new Tube({n:o.n??30,m:o.m??144,rad:k=>k,uvx:o.uvx??3,uvy:o.uvy??1});this.m=new THREE.Mesh(T.g,o.mat);this.m.castShadow=this.m.receiveShadow=true;this.m.frustumCulled=false;ch.g.add(this.m)}
 set(P,ch){const o=this.o,b=ch.b,T=this.T,tt=ch.torso,n=tt.p.length-1,at=t=>{const x=t*n,i=Math.min(n-1,Math.floor(x));return tt.p[i].clone().lerp(tt.p[i+1],x-i)};const ty=at(o.t),hip=tt.p[0],F=ch.legs.map(l=>l.f.position),mx=(F[0].x+F[1].x)/2,mz=(F[0].z+F[1].z)/2,Kn=ch.legs.map(l=>l.t.p[l.t.p.length>>1]),kn=Kn[0].clone().add(Kn[1]).multiplyScalar(.5);
  const fd=V(Math.sin(P.twist*.5),0,Math.cos(P.twist*.5)),fw=kn.clone().sub(hip),ks=this.ks=P.lap??sm(.30,.55,fw.z/Math.max(.05,b.legL*.5))*sm(.04,.13,b.hipY-hip.y);
  const lo=V(mix(ty.x,mx,.55)+(P.skx||0),ty.y-o.len*(P.skl??1),mix(ty.z,mz,.55)+(P.skz||0)),md=ty.clone().lerp(lo,.5);md.x=mix(md.x,ty.x,.4);md.z=mix(md.z,ty.z,.4);
  T.rad=o.rad;T.ang=o.ang;T.set(t=>{const u=1-t;return V().addScaledVector(ty,u*u).addScaledVector(md,2*u*t).addScaledVector(lo,t*t)},fd);
  // NGOI: moi tia vai tu eo -> phu len dui -> vuot mep dui/goi -> ru xuong; phia sau va hai ben nam tren mat ghe
  if(ks>0){const sd=V(fd.z,0,-fd.x),L=o.len*(o.sitLen??1),r0=o.rad(0),wx=(o.lapX??.186)+Math.max(0,Math.abs(Kn[1].x-Kn[0].x)/2-b.hipX)*.8,zf=Math.max(.12,fw.dot(fd),V(mx,hip.y,mz).sub(hip).dot(fd))+(o.lapZ??.072),ge=P.gheZ??.15,zb=o.lapB??.165,h=o.lapH??.062,seat=P.ghe??hip.y-.085,yk=kn.y-hip.y,dz=ty.clone().sub(hip).dot(fd),dx=ty.clone().sub(hip).dot(sd),nn=5;
   const v=V();push(T,(q,k,a)=>{const sx=-Math.sin(a),cz=Math.cos(a),z1=cz>0?zf:zb,E=((Math.abs(sx)/wx)**3.4+(Math.abs(cz)/z1)**3.4)**(-1/3.4),R0=r0[0]*r0[1]/Math.hypot(sx*r0[1],cz*r0[0]),yl=z=>hip.y+h+(z>0?yk*sm(.04,zf,z):-.02*sm(0,zb,-z)),y1=yl(cz*R0),y2=yl(cz*E)-.006,a1=ty.y-y1,a2=Math.hypot(Math.max(0,E-R0),y1-y2);const pl=(o.ang?o.ang(k,a):1)-1;let X=0,Y=0,Z=0;
    for(let i=0;i<nn;i++){let s=Math.max(0,k*L+(i/(nn-1)-.5)*.075*sm(0,.12,k)),r,y;if(s<a1){r=mix(R0,R0+.012,s/a1);y=ty.y-s}else if(s<a1+a2){const u=(s-a1)/a2;r=mix(R0+.012,Math.max(E,R0+.012),u);y=mix(y1,y2,u)}else{const e=s-a1-a2;r=Math.max(E,R0+.012)+e*.16;y=y2-e;const m=mix(seat+.006,seat-L,sm(ge,ge+.07,r*cz));if(y<m){r+=Math.min(.018,(m-y)*.3);y=m+.004*(1+Math.cos(a*18))}}const o1=1-cl(s/a1);X+=sx*r+dx*o1;Z+=cz*r+dz*o1;Y+=y}
    const w=pl*.16*sm(.1,.6,k);X=X/nn+sx*w;Z=Z/nn+cz*w;Y=Y/nn+pl*.10*(1-sm(.5,.7,k))-.012*Math.exp(-((sx*E/.035)**2))*sm(-.1,.4,cz)*sm(.1,.3,k);
    v.set(hip.x,0,hip.z).addScaledVector(sd,X).addScaledVector(fd,Z);v.y=Y;q.lerp(v,ks)})}
  if(P.bump)push(T,(v,k,a)=>v.addScaledVector(fd,P.bump*.165*Math.exp(-((a/1.0)**2))*(1+.10*Math.sin(Math.min(1,k/.3)*PI)-.62*sm(.1,1,k))*(1-ks*.85*sm(.05,.4,k))));
  gridN(T)}
 pt(k,a,off=0){return diem(this.T,k,a,off)}}
// diem tren mat ong T: k doc (>1 = keo dai qua gau), a goc (0 = truoc, + = ben PHAI nhan vat (-x)), off: noi len theo phap tuyen
export function diem(T,k,a,off=0){const{n,m,P,N}=T,x=cl(k)*n,y=((a/(2*PI))%1+1)%1*m,j=Math.min(n-1,x|0),i=Math.min(m-1,y|0),f=x-j,g=y-i,e=(A,c,J,I)=>A[(J*(m+1)+I)*3+c],q=(A,c)=>mix(mix(e(A,c,j,i),e(A,c,j,i+1),g),mix(e(A,c,j+1,i),e(A,c,j+1,i+1),g),f),z=c=>q(P,c)+q(N,c)*off+(k>1?(q(P,c)-mix(e(P,c,n-3,i),e(P,c,n-3,i+1),g))*(k-1)*n/3:0);return V(z(0),z(1),z(2))}
// mieng vai may tren mat ong (tap de, tui): host = Vay hoac Tube; f(x -1..1, y 0..1)->[k,goc,off]. cap nhat duoc
export class Mieng{constructor(ch,host,o){this.h=host;this.o=o;const{n,m}=o,U=[],I=[];this.P=new Float32Array((n+1)*(m+1)*3);const g=this.g=new THREE.BufferGeometry();for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){U.push(i/m,1-j/n);if(j<n&&i<m){const k=j*(m+1)+i;I.push(k,k+m+1,k+1,k+1,k+m+1,k+m+2)}}g.setAttribute('position',new THREE.BufferAttribute(this.P,3).setUsage(THREE.DynamicDrawUsage));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);this.m=new THREE.Mesh(g,o.mat);this.m.castShadow=this.m.receiveShadow=true;this.m.frustumCulled=false;ch.g.add(this.m)}
 set(){const{n,m,f}=this.o;for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const[k,a,o]=f(i/m*2-1,j/n),v=this.h.pt?this.h.pt(k,-a,o):diem(this.h,k,-a,o),q=(j*(m+1)+i)*3;this.P[q]=v.x;this.P[q+1]=v.y;this.P[q+2]=v.z}this.g.attributes.position.needsUpdate=true;this.g.computeVertexNormals()}}
// vien tay ao: ong ngan om theo tay ao da co. u0..u1 theo ong tay ao
export class Vien{constructor(ch,arm,u0,u1,r,mt){this.a=arm;this.u=[u0,u1];this.T=new Tube({n:8,m:26,rad:k=>r+.0065*Math.sqrt(Math.max(0,1-(2*k-1)**4))-.004,uvx:.3,uvy:.05});const m=this.m=new THREE.Mesh(this.T.g,mt);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;ch.g.add(m)}
 set(){const p=this.a.p,n=p.length-1;this.T.set(t=>{const x=mix(this.u[0],this.u[1],t)*n,i=Math.min(n-1,x|0);return p[i].clone().lerp(p[i+1],x-i)})}}
// co la sen: 2 la tron om quanh co. r0/r1 [rx,rz] trong/ngoai, y0/y1
export function coSen(r0,r1,y0,y1,mt,o={}){const g=new THREE.Group();for(const s of[-1,1]){const n=30,m=10,P=[],U=[],I=[];for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const a=mix(o.a0??.05,PI,j/n),w=i/m,cn=Math.sqrt(1-(1-cl((a-.05)/.42))**2)*.72+.28,k=w*cn,e=Math.sin(Math.min(1,w*1.0)*PI)*.006-(w>.92?.006:0),b=o.fall?o.fall(a):0;P.push(s*Math.sin(a)*mix(r0[0],r1[0],k),mix(y0,y1,k**1.25)+e-b*k,Math.cos(a)*mix(r0[1],r1[1],k));U.push(a*.1,w*.1);if(j<n&&i<m){const q=j*(m+1)+i;s>0?I.push(q,q+1,q+m+1,q+1,q+m+2,q+m+1):I.push(q,q+m+1,q+1,q+1,q+m+1,q+m+2)}}const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));q.setIndex(I);q.computeVertexNormals();g.add(mesh(q,mt))}return g}
// canvas vay: goc toa do = chinh giua truoc, x met ve ben TRAI nhan vat, y met tu eo xuong. fn(ctx)
export const veVay=(w,h,cir,len,bg,fn)=>{const t=canvasTex(w,h,x=>{x.fillStyle=bg;x.fillRect(0,0,w,h);for(const o of[0,w]){x.save();x.translate(o,h);x.scale(-w/cir,-h/len);fn(x);x.restore()}});t.repeat.set(1/3,1);return t};
export function hoa(x,X,Y,r,c='#fff4ea',c2='#f3b6b4',ce='#e0a040',ro=0){x.save();x.translate(X,Y);x.rotate(ro);for(let i=0;i<5;i++){x.save();x.rotate(i*2*PI/5);x.fillStyle=c;x.beginPath();x.moveTo(0,0);x.bezierCurveTo(r*.62,-r*.35,r*.5,-r*1.05,0,-r*.92);x.bezierCurveTo(-r*.5,-r*1.05,-r*.62,-r*.35,0,0);x.fill();x.strokeStyle=c2;x.lineWidth=r*.055;for(const q of[-.17,0,.17]){x.beginPath();x.moveTo(q*r*.4,-r*.2);x.lineTo(q*r*1.5,-r*(.72-Math.abs(q)*.6));x.stroke()}x.restore()}x.fillStyle=ce;x.beginPath();x.arc(0,0,r*.2,0,7);x.fill();x.restore()}
export function la(x,X,Y,l,a,c='#7d9466'){x.save();x.translate(X,Y);x.rotate(a);x.fillStyle=c;x.beginPath();x.moveTo(0,0);x.quadraticCurveTo(l*.5,-l*.36,l,0);x.quadraticCurveTo(l*.5,l*.36,0,0);x.fill();x.strokeStyle='#b9c49a';x.lineWidth=l*.05;x.beginPath();x.moveTo(l*.1,0);x.lineTo(l*.85,0);x.stroke();x.restore()}
const canh=(x,s)=>{// mot nhanh hoa theu; s = huong
 x.lineCap='round';x.strokeStyle='#7d9466';x.lineWidth=.0042;const L=(p)=>{x.beginPath();x.moveTo(p[0]*s,p[1]);x.bezierCurveTo(p[2]*s,p[3],p[4]*s,p[5],p[6]*s,p[7]);x.stroke()};
 L([-.17,.372,-.08,.33,.0,.40,.09,.345]);L([-.01,.366,.04,.35,.045,.30,.075,.262]);L([.09,.345,.13,.32,.16,.35,.205,.325]);L([.045,.33,.02,.31,.01,.30,.012,.285]);
 for(const[X,Y,l,a]of[[-.13,.36,.028,-.9],[-.10,.352,.026,.8],[-.045,.36,.028,.9],[.0,.368,.026,-2.4],[.05,.362,.028,.7],[.06,.29,.024,-.1],[.062,.285,.022,-2.7],[.12,.333,.026,-1.1],[.14,.334,.026,.9],[.075,.262,.02,-1.2],[.205,.325,.02,-.5],[-.17,.372,.02,2.9]])la(x,X*s,Y,l,s>0?a:PI-a,a>0?'#8a9f6e':'#6f8a5e');
 for(const[X,Y,r,o]of[[-.075,.338,.029,.2],[.022,.352,.024,.9],[.082,.246,.024,.1],[.012,.274,.021,.6],[.10,.352,.021,.4],[.185,.332,.019,1.1],[-.15,.386,.016,.3]])hoa(x,X*s,Y,r,'#f7e2d6','#e79ea2','#e2a548',o);
 x.fillStyle='#fbd9d4';for(const[X,Y]of[[.10,.285],[.045,.248],[.16,.312],[-.11,.325],[.225,.316]]){x.beginPath();x.arc(X*s,Y,.0062,0,7);x.fill()}};
// lon long dai (loc): gop nhieu chom giot nuoc thanh 1 luoi long. L=[{p,dir,n,l,w}] ; col(p)->Color
export function locLong(L,col,o={}){const gs_=L.map(({p,dir,n,l,w,b=.25})=>{const y=dir.clone().normalize(),z=n.clone().addScaledVector(y,-n.dot(y)).normalize(),x=V().crossVectors(y,z);const g=blob(d=>{const t=(d.y+1)/2,k=Math.min(1,Math.hypot(d.x,d.z)*1.35)/(Math.hypot(d.x,d.z)||1)*Math.sin(PI*Math.pow(t,.62))**.8*(1.06-.35*t);return p.clone().addScaledVector(y,t*l).addScaledVector(x,d.x*k*w).addScaledVector(z,d.z*k*w*(o.fl??.45)-b*l*t*t)},{n:o.n??5,uvs:w*.5,len:d=>.55+.45*sm(-1,.2,d.y)});const N=g.attributes.position.count,c=new Float32Array(N*3),h=new Float32Array(N*3);for(let i=0;i<N;i++){const q=V().fromBufferAttribute(g.attributes.position,i),k=col(q,p),nn=V().fromBufferAttribute(g.attributes.normal,i).lerp(n,o.nk??.92).normalize();g.attributes.normal.setXYZ(i,nn.x,nn.y,nn.z);c.set([k.r,k.g,k.b],i*3);h.set([y.x*1.1,y.y*1.1,y.z*1.1],i*3)}g.setAttribute('color',new THREE.BufferAttribute(c,3));g.setAttribute('aComb',new THREE.BufferAttribute(h,3));return g});
 const G=fur(mergeGeometries(gs_),{len:o.len??.030,shells:o.shells??9,den:o.den??8,droop:.1,root:o.root??.96,tip:o.tip??1.05});G.children[1].castShadow=false;return G}
export const NGOI={hip:-.145,fL:[.085,0,.25],fR:[-.085,0,.25],kL:[.10,1,.6],kR:[-.10,1,.6],hL:[.11,.655,.20],hR:[-.11,.655,.20],tailS:1.2,tailC:1.6,tailL:1.1,lean:.03};
export const OMBUNG={hL:[.07,.57,.285],hR:[-.07,.725,.275],pL:[1,-.3,-.35],pR:[-1,-.3,-.35],uL:[-.3,.3,-1],uR:[.3,-.2,-1],gL:.1,gR:.1}; // hai tay om bung bau (dung voi bump:1)
export const BE={hL:[-.05,.625,.255],hR:[-.055,.750,.308],pL:[1,-.55,.05],pR:[-1,-.5,.15],uL:[.1,1,-.1],uR:[.1,-.25,-1],gL:.45,gR:.25};
export const beTay={p:[.040,-.130,.205]};
export function beTrongTay(me,be,o={}){const m=new THREE.Matrix4();const Y=V(...(o.dau||[.90,.40,.10])).normalize(),Z=V(...(o.mat||[-.30,.62,.72]));Z.addScaledVector(Y,-Z.dot(Y)).normalize();m.makeBasis(V().crossVectors(Y,Z),Y,Z).setPosition(...(o.p||beTay.p));me.chest.updateWorldMatrix(true,false);m.premultiply(me.chest.matrixWorld);if(be.g.parent)m.premultiply(be.g.parent.matrixWorld.clone().invert());m.decompose(be.g.position,be.g.quaternion,be.g.scale);be.g.updateMatrixWorld(true);return be}
export function me(){
 const base=headShape([.258,.232,.230],[[[.80,-.42,.30],.036,[.42,.34]],[[-.80,-.42,.30],.036,[.42,.34]],[[0,-.34,.95],.040,[.28,.21]],[[0,-.95,.35],-.006,.5]]);
 const f=base;
 const head={f,r:.24,n:46,flen:.042,shells:20,den:7.5,
  len:(d,p)=>{const face=sm(.225,.12,Math.hypot(p.x/1.0,(p.y+.0)*.95))*sm(.0,.12,p.z);return mix(1,.17,face)*mix(1,.8,sm(-.5,-1,d.y))},
  col:(d,p)=>{const c=lc(K,KD,.35*sm(-.10,-.22,p.y)+.15*sm(.05,-.2,p.z));const q=p.z>0?1:0;c.lerp(C(0xfff2e6),.75*q*sm(1.1,.5,Math.hypot(p.x/.10,(p.y+.095)/.065)));c.lerp(C(0xf2a6a2),.62*q*gs(Math.hypot((Math.abs(p.x)-.178)/1.25,p.y+.062),0,.044));c.lerp(C(0xeec0b4),.35*q*gs(Math.hypot((Math.abs(p.x)-.098)/1.2,p.y-.03),0,.075));return c},
  comb:(d,p)=>{const s=Math.sign(d.x)||1,k=sm(.3,.8,Math.abs(d.x));return V(s*.35*k+d.x*.2,-.45+(d.y>.4?.35:0),-.25*k)},fur:{droop:.35,root:.80,tip:1.10},
  eye:{x:.100,y:.018,w:.118,h:.132,skin:0xf9e2d4,iris:0x2c1206,iris2:0x54290f,lash:.085,lashes:6,ls:.95,d:.032,in:.44,ir:.76,pup:.66},
  brow:{x:.104,y:.122,w:.074,t:.0050,c:0x644a3e,arch:.013,off:.013},nose:{y:-.058,w:.036,h:.023,d:.022,c:0xf08e92,line:1},mouth:{y:-.106,w:.155,h:.110,omega:.15,mw:.46,line:0x84463c,off:.007},
  ears:[-1,1].map(s=>({m:earCat(.175,.170,.080,K,0xf3a8a4,{len:.020}),p:[s*.150,.150,-.015],r:[-.05,s*.25,-s*.42],mv:[.25,.35,-.5]})),
  extra:F=>{F.g.add(whiskers(F,0,{x:.105,y:-.085,z:.225,l:.16}));
   // loc long: vong ma, gay, dinh dau
   const rn=rnd(7),L=[],add=(d,dir,l,w,b,sink=.012)=>{d.normalize();const p=f(d);L.push({p:p.addScaledVector(d,-sink),dir,n:d.clone(),l:l*(.85+.3*rn()),w:w*(.9+.25*rn()),b})};
   for(const s of[-1,1]){for(const[z0,k,m]of[[.60,.50,8],[.44,.9,9],[.26,1,9],[.06,1.05,9],[-.16,1.05,9],[-.38,1,8],[-.60,1,7],[-.8,.95,5]])for(let i=0;i<m;i++){const a=mix(.78,-1.0,(i+rn()*.7)/m),c=Math.sqrt(1-z0*z0);const d=V(s*Math.cos(a)*c,Math.sin(a)*c,z0+(rn()-.5)*.08);const e=sm(.5,-.5,a);add(d,V(s*(.70-.32*e),-.55-.32*e+Math.max(0,a)*.45,-.40-.35*(z0<0?1:.2)),.11*k,.020*k,.12-.08*e,.018)}
    for(let i=0;i<8;i++)add(V(s*(.10+.09*i),.93-.05*i,.22-.16*(i%4)),V(s*(.35+.2*i),.10,-.85),.09,.022,.2,.016)}
   for(let i=0;i<13;i++){const x=(i-6)/6;add(V(x*.6,-.25-.22*(i%3),-.9),V(x*.4,-.85,-.35),.12,.024,.08,.016)}
   for(let i=0;i<12;i++){const x=(i-5.5)/6;add(V(x*.7,.15+.22*(i%3),-.85),V(x*.5,-.85,-.35),.12,.024,.08,.018)}
   F.g.add(locLong(L,q=>lc(K,KD,.30*sm(-.13,-.27,q.y)+.12*sm(.05,-.2,q.z)),{len:.040,shells:8}));
   // tum long trong tai
   const T=[];for(const s of[-1,1])for(let i=0;i<4;i++)T.push({p:V(s*(.090+.017*i),.168-.008*i,.040-.004*i),dir:V(s*(.62-.12*i),.8,.02),n:V(-s*.3,.1,1),l:.105-.014*i,w:.017,b:.02});F.g.add(locLong(T,()=>C(0xf6e8da),{n:5,len:.018,shells:8,fl:.3}))}};
 const W=1.62,LEN=.45;const tx=veVay(2048,560,W,LEN,PKs,x=>{for(let i=-14;i<14;i++){const X=i*W/18,q=x.createLinearGradient(X-.02,0,X+.02,0);q.addColorStop(0,'rgba(120,40,60,0)');q.addColorStop(.5,'rgba(120,40,60,.20)');q.addColorStop(1,'rgba(120,40,60,0)');x.fillStyle=q;x.fillRect(X-.02,0,.04,LEN)}
   x.strokeStyle='rgba(255,214,212,.65)';x.lineWidth=.0022;x.setLineDash([.008,.005]);x.beginPath();x.moveTo(-1,LEN-.018);x.lineTo(1,LEN-.018);x.stroke();x.setLineDash([]);
   for(const[c,s]of[[.13,1],[-.24,-1],[.60,1],[-.68,-1]]){x.save();x.translate(c,0);canh(x,s);x.restore()}});
 const dr=cloth(PKs,{rep:20,n:.7}),sk=cloth(0xffffff,{rep:46,n:.7,map:tx}),lt=cloth(0xe6b1b2,{rep:14,n:.6}),PKM=0xe08a94;
 const no=()=>{const g=new THREE.Group(),m=mat(0xdf8791,.55);for(const s of[-1,1]){g.add(mesh(blob(d=>V(s*(.021+d.x*.021),d.y*(.0085+.0075*(s*d.x+1)/2*1.4),d.z*.009),{n:9}),m));const t=mesh(blob(d=>V(d.x*.006*(1.3-d.y*.5),d.y*.014,d.z*.0035),{n:6}),m,s*.012,-.004,.013,{r:[-1.1,0,s*.55]});g.add(t)}g.add(mesh(blob(d=>V(d.x*.0085,d.y*.0095,d.z*.0105),{n:7}),m));return g};
 const giay=s=>{const g=shoe(.205,.108,.070,PKM,0xb9606c,{r:.42});g.add(mesh(new THREE.TorusGeometry(.043,.0065,8,30),mat(0xeba6ab,.6),0,.074,.004,{r:[PI/2+.16,0,0],s:[1,1.12,1]}));const b=no();b.position.set(0,.078,.062);b.rotation.x=-.45;g.add(b);return g};
 return new Character({id:'me',head,body:{r:.15,col:K,hipY:.565,torsoL:.375,neckL:0,headUp:.212,headF:.016,flen:.016,shells:13,
  prof:t=>{const y=cl(t),b=Math.sqrt(cl(y/.10,.02,1));const w=mix(.150,.122,sm(.05,.42,y))+.020*sm(.45,.72,y),z=mix(.136,.112,sm(.05,.42,y))+.020*sm(.45,.70,y);const n=1-.56*sm(.70,1,y)**1.5;return[w*n*b,z*n*b]},torsoMat:dr,
  shX:.104,shT:.83,armL:.475,armR:[.044,.039],sleeve:.42,sleeveR:k=>mix(.052,.083,sm(-.05,.42,k))-.030*sm(.60,.98,k),handCol:0xf6e8dc,handS:1.12,hand:{flen:.010},
  hipX:.070,footX:.082,legL:.50,legR:[.055,.046],legCol:0xf3e5d8,ankle:.075,shoe:giay},
  tail:{len:.66,y:.03,z:.11,rad:u=>(.030+.030*Math.sin(cl(u*.92+.02)*PI)**.9)*Math.sqrt(Math.max(.01,1-sm(.80,1.0,u)**2)),col:u=>lc(K,0xfff0e2,u),flen:.060,curl:2.6,lift:.95},
  outfit:ch=>{const g=ch.chest,y0=.2*.375;
   g.add(coSen([.060,.056],[.128,.122],y0+.010,y0-.046,lt));
   for(let i=0;i<2;i++){const b=button(.0080,0xf6dcc4);b.position.set(0,y0-.062-i*.030,[.1235,.1335][i]);b.rotation.x=-.25+i*.12;g.add(b)}
   const vay=ch.vay=new Vay(ch,{t:.36,len:LEN,mat:sk,sitLen:1.16,ang:(k,a)=>1+(.012+.060*sm(.0,.9,k))*Math.cos(a*18)*(.72+.25*Math.cos(a*3+1)),rad:k=>{const e=.127+.012*sm(0,.05,k)-.004;return[e+.128*sm(-.02,1.05,k)**.85+.02*k,e-.008+.118*sm(-.02,1.05,k)**.85+.02*k]}});
   const dai=new Tube({n:44,m:8,rad:()=>[.015,.0065],uvx:.05,uvy:1});dai.up=V(0,1,0);const dm=mesh(dai.g,dr);dm.frustumCulled=false;ch.g.add(dm);
   const v=ch.arms.map(a=>new Vien(ch,a.sl,.84,1.0,.0555,lt));
   for(const a of ch.arms){const R=a.t.rad;a.t.rad=u=>R(u)*Math.sqrt(1-sm(.90,1.02,u)**2)}
   for(const l of ch.legs){const R=l.t.rad;l.t.rad=u=>R(u)*(.35+.65*sm(0,.3,u))}
   return P=>{if(P.bump){const fd=V(Math.sin(P.twist*.5),0,Math.cos(P.twist*.5));push(ch.torso,(q,t,a)=>q.addScaledVector(fd,P.bump*.165*Math.exp(-((a/1.0)**2))*(t<.34?1:Math.exp(-(((t-.34)/.25)**2)))));gridN(ch.torso)}
    vay.set(P,ch);dai.set(t=>vay.pt(.02,t*2*PI,.002),V(0,1,0));v.forEach(q=>q.set())}},
  rest:{lid:.10,smile:.55}})}
