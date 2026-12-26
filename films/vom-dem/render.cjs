// node render.cjs <module> <outdir> <tong khung> <so tho> <phut toi da> : dung khung 1080p, bo qua khung da co, thua truoc day sau
const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const R={'/three/':path.dirname(path.dirname(require.resolve('three')))+'/','/v/':__dirname+'/'};
const T={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const k=Object.keys(R).find(k=>u.startsWith(k));const p=k?path.join(R[k],u.slice(k.length)):'';if(!k||!fs.existsSync(p)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(r)});
const [,,mod,out,N,W,MAX]=process.argv;fs.mkdirSync(out,{recursive:true});const end=Date.now()+MAX*6e4;const f=i=>`${out}/f${String(i).padStart(5,'0')}.jpg`;
const L=[];for(const o of[0,12,6,18,3,9,15,21,1,2,4,5,7,8,10,11,13,14,16,17,19,20,22,23])for(let i=o;i<+N;i+=24)L.push(i);let ptr=0;const busy=new Set();
const next=()=>{while(ptr<L.length){const i=L[ptr++];if(!busy.has(i)&&!fs.existsSync(f(i))){busy.add(i);return i}}return null};
async function work(w){await new Promise(r=>setTimeout(r,w*15000));while(Date.now()<end){let b;try{b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog','--js-flags=--max-old-space-size=3500']});
 const p=await b.newPage({viewport:{width:640,height:360}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(`http://localhost:${srv.address().port}/v/index.html?m=${mod}&w=1920`);await p.waitForFunction('window.done',null,{timeout:240000});
 let pend=null;const luu=()=>{if(pend){fs.writeFileSync(f(pend.i)+'.tmp',Buffer.from(pend.d.split(',')[1],'base64'));fs.renameSync(f(pend.i)+'.tmp',f(pend.i));pend=null}};
 for(let c=0;c<600&&Date.now()<end;c++){const i=next();if(i===null){luu();await b.close();return}
  const d=await p.evaluate(async t=>{const g=document.querySelector('canvas').getContext('webgl2');if(g.isContextLost())return'MAT';const d=window.frame(t);g.finish();await new Promise(r=>setTimeout(r,0));return g.isContextLost()?'MAT':d},i/24);
  if(d==='MAT'){if(pend)busy.delete(pend.i);busy.delete(i);throw Error('mat 3D '+i)}luu();pend={i,d}}
 luu()}catch(e){console.log('loi',w,String(e).slice(0,300));ptr=0;for(const i of[...busy])if(!fs.existsSync(f(i)))busy.delete(i)}try{await b.close()}catch(e){}}}
srv.listen(0,async()=>{await Promise.all([...Array(+W)].map((_,w)=>work(w)));console.log('xong luot',new Date().toISOString());process.exit()});
