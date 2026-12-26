# "Hẹn nhau ở Vòm Đêm": hướng dẫn cho agent

Đây là series hoạt hình 3D của chủ dự án, dựng hoàn toàn bằng mã (three.js, Chromium chạy ẩn, không Blender). Mục tiêu là 100 tập với nhân vật giống hệt nhau.

- **Làm tập mới:** đọc [`bo/HUONG_DAN.md`](bo/HUONG_DAN.md) và [`bo/SO_LIEN_TUC.md`](bo/SO_LIEN_TUC.md) trước, rồi chạy `node bo/tao_tap.mjs <số> "<tên>"`.
- **Không dựng lại nhân vật hay bối cảnh đã có.** Gọi qua `bo/nhan_vat.js` và `bo/boi_canh.js`.
- **Không sửa ngoại hình gốc** trong `lib/chars/` nếu chủ dự án chưa đồng ý. Trang phục theo dịp (Tết, mưa, đi học) là biến thể trong `lib/bien_the/`.
- Tham số tư thế, nét mặt và API dựng hình: [`lib/HUONG_DAN.md`](lib/HUONG_DAN.md).
- Trước khi render: `node bo/kiem_tra.cjs khoa` và `node bo/kiem_tra.cjs tap <số>` đều phải báo OK.
- Render cả tập mất nhiều giờ. Chỉ chạy khi chủ dự án đã duyệt ảnh thử.
