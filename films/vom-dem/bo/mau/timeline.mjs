// NGUON THOI GIAN DUY NHAT cua tap __SO__ "__TEN__". Hinh va tieng deu doc tu day.
// ma | bat dau (s) | dai (s) | boi canh (khoa trong bo/boi_canh.js) | noi dung
const S=`
s001|0|6|yard|TIEU DE: san nha buoi sang (canh mau, thay bang canh cua tap)
s002|6|5|yard|Mo di ra san, vui (canh mau)
s003|11|5|kitchen|Bo va ba ngoai trong bep nhin ra (canh mau)
s004|16|4|kitchen|Can mat Mo (canh mau)
`;
export const FPS=24,DUR=20;
export const SHOTS=S.trim().split('\n').map(l=>{const[id,a,d,set,txt]=l.split('|');return{id,a:+a,d:+d,b:+a+ +d,set,txt}});
// su kien tieng gan voi hinh: [giay, ten, ghi chu]
export const EV=[];
