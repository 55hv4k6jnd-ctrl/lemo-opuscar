// DANH BA NHAN VAT cua ca series. Moi tap goi nhan vat qua day (taoNV), khong tu dung lai.
// ngoai hinh goc nam trong lib/chars/*.js va duoc khoa boi bo/khoa.json (node bo/kiem_tra.cjs khoa).
// cao: met. giu: dau hieu nhan dang, khong duoc doi giua cac tap. ngoi: tu the ngoi (chiVay = ten bien export trong tep).
export const NV={
 mo:{ten:'Mỡ 8 tuổi',loai:'Dê',tep:'mo',ham:'mo',cao:1.06,vai:'nhân vật chính các tập sau',giu:['lông hồng, mõm kem','tóc xoăn dày','sừng kem vân xoắn','tai rủ','yếm vàng túi mặt trời','giày đỏ quai'],ngoi:'NGOI',rieng:'ear/earL/earR 0 rủ..1 dựng, am = cụp sát má'},
 be:{ten:'Mỡ sơ sinh',loai:'Dê',tep:'mo_be',ham:'moBe',cao:.42,vai:'Mỡ trong tập 1 và các đoạn hồi tưởng',giu:['lông hồng, mũi trắng','quấn khăn kem'],rieng:'armL/armR 0..1 đưa tay, gL/gR nắm; gốc ở lưng bé, bế bằng beBe()'},
 bo:{ten:'Bố',loai:'Mèo',tep:'bo',ham:'bo',cao:1.66,vai:'bố của Mỡ',giu:['mèo cam vằn trán, mõm kem','sơ mi xanh nhạt xắn tay','quần xanh đậm, thắt lưng nâu'],rieng:'đuôi tailS tailC tailL'},
 me:{ten:'Mẹ',loai:'Mèo',tep:'me',ham:'me',cao:1.50,vai:'mẹ của Mỡ',giu:['mèo lông dài màu kem xù','váy hồng phấn thêu hoa','giày nơ'],ngoi:'NGOI',rieng:'bump 0..1 bụng bầu (kèm OMBUNG); BE = tư thế bế bé'},
 on:{ten:'Ông nội',loai:'Khỉ',tep:'ong_noi',ham:'ongNoi',cao:1.45,vai:'tài xế tàu điện về hưu',giu:['mặt đào hình tim, tóc mai và mày bạc','mũ lái tàu, áo khoác chàm mở, gile nâu','đồng hồ quả quýt'],rieng:'dongHo 0..1, mu 0..1, đuôi: tailTo([...])'},
 bn:{ten:'Bà nội',loai:'Chó',tep:'ba_noi',ham:'baNoi',cao:1.32,vai:'thợ may về hưu',giu:['lông mật ong, tai dài gợn sóng','kính gọng vàng tụt thấp','áo hoa đỏ rượu, thước dây trên cổ'],rieng:'kinh -1..1, ear/earL/earR, neo ch.pin'},
 og:{ten:'Ông ngoại',loai:'Gà',tep:'ong_ngoai',ham:'ongNgoai',cao:1.55,vai:'ông ngoại của Mỡ',giu:['gà trống trắng, mào đỏ ba múi','áo nâu khuy vải, quần xanh rêu túm gấu','đuôi xanh cổ vịt'],rieng:'puff phồng ngực, red đỏ mặt, comb, plume; không dùng teeth/round/skew'},
 bg:{ten:'Bà ngoại',loai:'Chuột',tep:'ba_ngoai',ham:'baNgoai',cao:1.13,vai:'bà ngoại của Mỡ, lo việc bếp',giu:['lông xám bạc, tai tròn hồng rất to, tóc búi','kính vàng tròn','áo bà ba tím nhạt, tạp dề kem viền ren'],ngoi:'NGOI',rieng:'kinh, rang; CHAP = chắp tay trước ngực'},
 ct:{ten:'Người Canh Tháp',loai:'Rồng',tep:'canh_thap',ham:'canhThap',cao:.93,vai:'canh Tháp Thời Gian ở Vòm Đêm',giu:['ông lão rồng tí hon, vảy đồng xanh','gạc vàng, lông mày và râu bạc','áo chàm thêu sóng nước'],rieng:'hai sợi râu dài wh whS whU, tuft búp đuôi'},
};
export const LOAI=['rat','buffalo','tiger','cat','dragon','snake','horse','goat','monkey','rooster','dog','pig']; // cu dan nen
export const MODS={};
// khoa: 'bo' ... hoac cu dan nen 'cd:<loai>:<so>' (cung loai + cung so = luon cung mot nguoi)
export async function napNV(khoa){for(const k of khoa){const id=k.split(':')[0];if(MODS[id])continue;if(id==='cd'){MODS.cd=await import('../lib/chars/cudan.js');continue}if(!NV[id])throw Error('khong co nhan vat: '+k);MODS[id]=await import(`../lib/chars/${NV[id].tep}.js`)}}
export function taoNV(k,bien){const[id,loai,so]=k.split(':');if(id==='cd'&&!LOAI.includes(loai))throw Error('khong co loai cu dan: '+k);const c=id==='cd'?MODS.cd.cudan(loai,+(so||1)):MODS[id][NV[id].ham]();return bien?.NV?.[id]?.(c)||c}
