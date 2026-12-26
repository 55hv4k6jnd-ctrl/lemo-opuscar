# Bộ dùng chung: làm một tập mới

![Đội hình](anh/doi_hinh.jpg)

## Bắt đầu nhanh

Chạy trong `films/vom-dem`:

```sh
npm i                                               # một lần, cài three.js đúng bản 0.160.1
node bo/tao_tap.mjs 2 "Bước chân thứ ba"            # tạo tap02/ từ mẫu, không ghi đè tập đã có
node thu.cjs tap02/film thu/tap02 960 - 3 8 13 18   # chụp thử các giây 3, 8, 13, 18
node bo/kiem_tra.cjs tap 02                         # soát mốc thời gian và mã
node bo/kiem_tra.cjs khoa                           # nhân vật còn giống bản đã duyệt không
```

Mẫu có sẵn 4 cảnh chạy được (tiêu đề, Mỡ ra sân, bố và bà ngoại trong bếp, cận mặt Mỡ). Đó là cảnh minh họa cách viết, hãy thay bằng cảnh của tập.

## Các bước của một tập

1. **Kịch bản.** Đọc `bo/SO_LIEN_TUC.md`, viết `tapNN/KICH_BAN.md`.
2. **Mốc thời gian.** Điền `tapNN/timeline.mjs`: mỗi cảnh một dòng, nối nhau không hở. Hình và tiếng đều đọc từ tệp này.
3. **Dựng cảnh.** Viết `SH.sNNN` trong `hoi1.js`, `hoi2.js`… rồi thêm tên tệp vào `film.js`. Khai báo nhân vật và bối cảnh cần dùng ở `G.nap({nv, bc})`.
4. **Xem thử.** Chụp mỗi cảnh ít nhất đầu, giữa, cuối. Nhìn: nhân vật có bị che, xuyên đồ vật, hở áo hay tay lơ lửng không.
5. **Soát.** Hai lệnh `kiem_tra.cjs` ở trên đều phải báo OK.
6. **Duyệt.** Gửi bảng ảnh cho chủ dự án, chờ đồng ý rồi mới render.
7. **Render.** `node render.cjs tapNN/film frNN <tổng khung> 3 110`. Chạy lại lệnh thì nó làm tiếp phần còn thiếu.
8. **Ghi sổ.** Thêm điều mới vào `bo/SO_LIEN_TUC.md`.

## Nhân vật

| Khóa | Nhân vật | Loài | Cao (m) | Ảnh mẫu |
|---|---|---|---|---|
| `mo` | Mỡ 8 tuổi, nhân vật chính các tập sau | Dê | 1,06 | [ảnh](anh/mo.jpg) |
| `be` | Mỡ sơ sinh | Dê | 0,42 | [ảnh](anh/be.jpg) |
| `bo` | Bố | Mèo | 1,66 | [ảnh](anh/bo.jpg) |
| `me` | Mẹ | Mèo | 1,50 | [ảnh](anh/me.jpg) |
| `on` | Ông nội, tài xế tàu điện về hưu | Khỉ | 1,45 | [ảnh](anh/ong_noi.jpg) |
| `bn` | Bà nội, thợ may về hưu | Chó | 1,32 | [ảnh](anh/ba_noi.jpg) |
| `og` | Ông ngoại | Gà | 1,55 | [ảnh](anh/ong_ngoai.jpg) |
| `bg` | Bà ngoại, lo việc bếp | Chuột | 1,13 | [ảnh](anh/ba_ngoai.jpg) |
| `ct` | Người Canh Tháp | Rồng | 0,93 | [ảnh](anh/canh_thap.jpg) |
| `cd:<loài>:<số>` | Cư dân nền, 12 con giáp | tùy | 0,95–1,6 | [ảnh](anh/cu_dan.jpg) |

- Dấu hiệu nhận dạng (`giu`) và tham số riêng (`rieng`) của từng người nằm trong `bo/nhan_vat.js`.
- Cư dân nền: cùng loài và cùng số thì luôn ra đúng một người. Ai xuất hiện lại ở tập sau thì ghi khóa vào sổ liên tục, ví dụ `cd:goat:3`. Loại này nhẹ, chỉ hợp cảnh xa (từ 5 m).
- Nhân vật mới: viết `lib/chars/<tên>.js` theo mẫu `lib/chars/bo.js`, thêm vào `bo/nhan_vat.js`, chủ dự án duyệt ảnh mẫu, rồi `node bo/kiem_tra.cjs khoa --ghi <khóa>`.

## Bối cảnh

![Bối cảnh](anh/boi_canh.jpg)

Theo thứ tự ảnh: `kitchen` bếp, `yard` sân, `city` phố Bến Nắng, `dome` Vòm Đêm, `tower` Tháp Thời Gian, `hosp` phòng sinh, `hospOut` mặt ngoài bệnh viện, `womb` trong bụng mẹ. Ngoài ra có `photoTable`, mặt bàn album ảnh, và `bicycle`, xe đạp của bố.

- `G.canh('kitchen', t, {trạng thái}, {l: ánh sáng, at, sr})` đặt bối cảnh, ánh sáng và vùng bóng đổ. Trạng thái của từng bối cảnh ghi ở đầu tệp `lib/sets/*.js`.
- `s.A` là các mốc vị trí (ghế, cửa, bếp), `s.CAMS` là góc máy mẫu. Xem một góc: `node thu.cjs lib/xemset thu/x 960 's=kitchen' 0`.
- Bối cảnh mới dựng từ bộ đồ nghề có sẵn: `pho_kit.js` (nhà, cây, xe), `yard_kit.js` (sân vườn), `dem_chung.js` (cảnh đêm).

## Quy chuẩn hình ảnh

- **Khung:** 1920×1080, 24 hình/giây, không lời. Chữ chỉ có ở thẻ tiêu đề, không logo.
- **Chất liệu:** đồ chơi lông mềm, đầu to, mắt to bóng, vải thấy sợi. Cạnh đồ vật luôn bo tròn.
- **Màu:** Bến Nắng là nắng mật ong, xanh lá mướp, hồng phấn, gỗ ấm, đất nung. Vòm Đêm là chàm, tím mực, vàng đèn. Mã màu ở `bo/quy_chuan.js`.
- **Thế giới:** chỉ có 12 con giáp Việt Nam (có Mèo, không có Thỏ), không có người.
- **Máy quay:** thấp, ngang mắt trẻ; tiêu cự (góc nhìn) khoảng 24–34°; xóa phông nhẹ.
- **Ánh sáng:** chỉ dùng các bộ có tên trong `LIGHTS` và hai đèn `key`, `fill`. Không tạo đèn mới vì làm chậm mọi cảnh.
- **Tính lặp lại:** không `Math.random`, không giờ máy, dùng `rnd(số)`. Khung được dựng không theo thứ tự nên không lưu trạng thái giữa các khung.

## Khóa ngoại hình

`bo/khoa.json` lưu số đo hình và màu của từng nhân vật, cư dân và bối cảnh theo bản tập 1. `kiem_tra.cjs khoa` dựng lại rồi so, báo `LECH` nếu có gì đổi. Nó không so chi tiết nhỏ trong hoa văn vải hay vật liệu lông, nên sau khi sửa `core.js` vẫn phải xem lại ảnh mẫu:

```sh
node thu.cjs bo/bang_mau thu/mau 1280 - 0:11:1   # 0 đội hình, 1–9 từng nhân vật, 10 cư dân
```

Chỉ dùng `--ghi` khi chủ dự án đã đồng ý đổi ngoại hình.

## Biến thể (Tết, mưa, đi học…)

Ngoại hình gốc luôn là mặc định. Một biến thể là một tệp `lib/bien_the/<tên>.js`:

```js
export const NV = { bo(c) { /* gắn thêm đồ vào c.chest, c.head, c.slots... */ } };
export const BC = { yard(s) { /* s.g.add(...) */ } };
```

Bật cho cả tập bằng `G.nap({nv, bc, bien: 'tet'})`, hoặc xem nhanh bằng cách thay `-` trong lệnh `thu.cjs` thành `bien=tet`. Hàm có thể trả về một đối tượng mới để thay hẳn bản gốc.

## Tiếng

Chưa có bộ tiếng dùng chung. Tiếng tập 1 nằm trong `tap01/audio/` và gắn với mốc thời gian của tập đó. Tập mới nên chép thư mục này sang rồi viết lại phần nhạc, giữ nguyên lời chào của nhà: gõ hai nhịp cách nhau 0,4 giây, rồi một tiếng chuông xe đạp.

## Trong thư mục này

| Tệp | Việc |
|---|---|
| `san_khau.js` | nạp nhân vật, diễn, đi lại, máy quay, tiêu đề |
| `nhan_vat.js`, `boi_canh.js` | danh bạ |
| `quy_chuan.js` | khung hình, bảng màu, chữ |
| `tao_tap.mjs`, `mau/` | tạo tập mới và tệp mẫu |
| `kiem_tra.cjs`, `dau_van.js`, `khoa.json` | soát trước khi render |
| `bang_mau.js`, `anh/` | bảng ảnh mẫu |

Tập 1 (`tap01/`) có sân khấu riêng, viết trước bộ này. Đừng mượn mã từ đó: cần gì dùng lại thì chuyển vào `bo/` hoặc `lib/`.
