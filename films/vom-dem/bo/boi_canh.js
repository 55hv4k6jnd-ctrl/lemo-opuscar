// DANH BA BOI CANH cua ca series. Trang thai (st) cua tung boi canh: doc dau tep lib/sets/<tep>.js.
// g: nhom hinh, A: moc vi tri, P: do vat, CAMS: goc may mau [vi tri, diem nhin, tieu cu, st, {sr, ap, focus}], update(t,st).
export const BC={
 kitchen:{ten:'Gian bếp nhà Mỡ',tep:'kitchen',sang:['bepsang','beptoi'],noi:'Bến Nắng'},
 photoTable:{ten:'Mặt bàn album ảnh (cận)',tep:'kitchen',sang:['beptoi'],noi:'Bến Nắng'},
 yard:{ten:'Sân nhà, hiên, giàn mướp',tep:'yard',sang:['binhminh','san','hoanghon','mua','dem','bn_sang'],noi:'Bến Nắng'},
 bicycle:{ten:'Xe đạp của bố (đạo cụ)',tep:'bicycle',sang:[],noi:'Bến Nắng',daoCu:1},
 city:{ten:'Phố Bến Nắng, sông, tháp chuông',tep:'city',sang:[],noi:'Bến Nắng'},
 dome:{ten:'Vòm Đêm toàn cảnh',tep:'dome',sang:[],noi:'Vòm Đêm'},
 tower:{ten:'Ban công Tháp Thời Gian',tep:'tower',sang:['dem'],noi:'Vòm Đêm'},
 hosp:{ten:'Phòng sinh ban đêm',tep:'hosp',sang:['benhvien'],noi:'Vòm Đêm'},
 hospOut:{ten:'Mặt ngoài bệnh viện trăng khuyết',tep:'hosp',sang:['dem'],noi:'Vòm Đêm'},
 womb:{ten:'Trong bụng mẹ (trừu tượng)',tep:'womb',sang:['womb'],noi:'ký ức'},
};
const M={};
export async function napBC(khoa){for(const k of khoa){if(!BC[k])throw Error('khong co boi canh: '+k);M[k]=await import(`../lib/sets/${BC[k].tep}.js`)}}
export function taoBC(k,bien){const s=M[k][k]();return bien?.BC?.[k]?.(s)||s}
