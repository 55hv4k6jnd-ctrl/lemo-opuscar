// BO MEO - meo cam long ngan, van tran, mom kem. So mi xanh nhat xan tay, quan xanh dam. Cao 1.66 m (chua ke tai)
import {THREE,V,PI,cl,mix,sm,C,G_,mat,cloth,fur,blob,Tube,mesh,rbox,canvasTex} from '../core.js';
import {Character,headShape,onFace} from '../rig.js';
import {lc,gs,earCat,shoe,button,whiskers} from './common.js';
const O=0xe58636,D=0xa94e1a,K=0xffe6c6;
export function bo(){
 const r=[.292,.255,.250],f=headShape(r,[[[.66,-.42,.5],.040,[.42,.36]],[[-.66,-.42,.5],.040,[.42,.36]],[[0,-.36,.95],.044,[.30,.22]],[[0,-.95,.35],-.012,.5],[[0,.95,.1],-.022,.7]]);
 const stripes=(d,p)=>{let k=0;if(p.y>.03){const y=(p.y-.05)/.18;for(const[x,w,a]of[[0,.016,0],[.052,.013,.35],[-.052,.013,-.35]])k=Math.max(k,gs(p.x-a*.05*(p.y/.2),x,w*(1-.3*y))*sm(.045+Math.abs(x)*.25,.085+Math.abs(x)*.25,p.y))}
  if(p.z<.16){for(const y0 of[.03,-.045,-.115])k=Math.max(k,gs(p.y+Math.abs(p.x)*.12-(p.z)*.18,y0+.02,.015)*sm(.13,.02,p.z)*sm(.12,.2,Math.abs(p.x)))}return cl(k*1.15)};
 const head={f,r:.25,n:64,flen:.021,col:(d,p)=>{let c=lc(O,D,stripes(d,p));c.lerp(C(0xf3a45a),gs(p.y,.0,.12)*.35*(p.z>.1?1:0));const m=Math.max(sm(1.1,.75,Math.hypot(p.x/.128,(p.y+.108)/.078)),sm(-.14,-.2,p.y)*sm(.02,.12,p.z));if(p.z>.08)c.lerp(C(K),m*.96);c.lerp(C(0xf08a58),.28*gs(Math.abs(p.x),.165,.05)*gs(p.y,-.07,.045)*(p.z>.05?1:0));return c},
  comb:(d,p)=>V(d.x*.25,-.15,0),fur:{den:8.5,droop:.3},
  eye:{x:.106,y:.020,w:.128,h:.152,skin:0xe88a3c,iris:0x4a240c,iris2:0x8a4e1c,lash:.055,in:.40,ir:.62,pup:.66},
  brow:{x:.110,y:.128,w:.10,t:.0115,c:0x6a3014},nose:{y:-.066,w:.046,h:.030,d:.026,c:0xf08a86,line:1},mouth:{y:-.120,w:.19,h:.125,omega:.16,mw:.5,line:0x6a2c1c},
  ears:[-1,1].map(s=>({m:earCat(.20,.195,.085,O,0xf6b9a4),p:[s*.165,.175,-.015],r:[-.05,s*.28,-s*.38],mv:[.25,.35,-.5]})),
  extra:F=>{F.g.add(whiskers(F,0,{x:.115,y:-.10,z:.235,l:.18}));}};
 const shirt=cloth(0x6f94bd,{rep:22}),pants=cloth(0x2f3f5e,{rep:26});
 return new Character({id:'bo',head,body:{r:.16,col:O,hipY:.60,torsoL:.41,neckL:.0,headUp:.205,headF:.012,flen:.011,
  prof:t=>{const y=cl(t);return[mix(.158,.176,sm(0,.4,y))*(1-.58*sm(.62,1,y)**1.5),mix(.138,.152,sm(0,.4,y))*(1-.50*sm(.66,1,y)**1.5)]},torsoMat:shirt,
  shX:.118,shT:.80,armL:.52,armR:[.056,.050],armCol:u=>lc(O,D,(gs(u,.62,.025)+gs(u,.74,.025)+gs(u,.86,.022))*.75),sleeve:.50,sleeveR:k=>mix(.066,.076,sm(0,.35,k))+(k>.82?.007*sm(.82,.88,k):0)-.075*Math.max(0,.0-k),handCol:0xf0a45e,handS:1.35,
  hipX:.078,footX:.095,legL:.50,legR:[.06,.05],ankle:.085,trouser:.93,trouserR:k=>mix(.100,.084,k)+(k>.86?.008:0),trouserMat:pants,shoe:s=>shoe(.25,.125,.09,0x6b432c,0x3a261c,{lace:0xe8d8bc})},
  tail:{len:.62,y:.0,z:.12,rad:u=>mix(.034,.030,u)*(u>.95?mix(1,.3,(u-.95)*20):1),col:u=>lc(O,D,Math.max(0,Math.sin(u*34))**3*.8+(u>.9?1:0)),curl:2.9,lift:.15},
  outfit:ch=>{const g=ch.chest;// co ao + khuy + tui
   const col=new THREE.Group();for(const s of[-1,1]){const m=mesh(rbox(.088,.012,.058,.006),shirt);m.position.set(s*.046,.078,.082);m.rotation.set(.75,s*.45,-s*.42);col.add(m)}g.add(col);const band=mesh(new THREE.TorusGeometry(.072,.018,10,28),shirt,0,.078,.004);band.rotation.x=PI/2-.12;band.scale.set(1.08,1,1.1);g.add(band);
   for(let i=0;i<4;i++){const b=button(.0088,0xf4e6c6);b.position.set(0,.03-i*.082,[.128,.155,.157,.150][i]);g.add(b)}
   const pk=mesh(rbox(.066,.07,.008,.006),shirt,.080,-.03,.142,{r:[0,.42,0]});g.add(pk);
   const belt=new THREE.Group(),bm=mat(0x4a2e1c,.45);const t=mesh(new THREE.TorusGeometry(.161,.013,8,44),bm);t.scale.set(1.0,.875,1.35);t.rotation.x=PI/2;belt.add(t);belt.add(mesh(rbox(.04,.034,.012,.005),mat(0xd8aa50,.28,.9),0,0,.148));belt.position.y=.035;ch.hipG.add(belt)},
  rest:{lid:.06,smile:.5}})}
