// node bo/tao_tap.mjs <so> "<ten tap>" : tao thu muc tapNN tu bo/mau. Khong bao gio ghi de tap da co.
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';
const B=path.dirname(fileURLToPath(import.meta.url)),[so,ten]=process.argv.slice(2);if(!/^\d{1,3}$/.test(so||'')||!ten){console.log('dung: node bo/tao_tap.mjs 02 "Ten tap"');process.exit(1)}
const n=so.padStart(2,'0'),D=path.join(B,'..','tap'+n);if(fs.existsSync(D)){console.log(`tap${n} da co, khong ghi de`);process.exit(1)}
fs.mkdirSync(D);for(const f of fs.readdirSync(path.join(B,'mau'))){const js=/\.m?js$/.test(f),t=js?JSON.stringify(ten).slice(1,-1).replaceAll("'","\\'"):ten;fs.writeFileSync(path.join(D,f),fs.readFileSync(path.join(B,'mau',f),'utf8').replaceAll('__SO__',String(+so)).replaceAll('__NN__',n).replaceAll('__TEN__',()=>t))}
console.log(`da tao tap${n}: ${fs.readdirSync(D).join(', ')}\nxem thu: node thu.cjs tap${n}/film thu/tap${n} 960 - 3 8 13 18`);
