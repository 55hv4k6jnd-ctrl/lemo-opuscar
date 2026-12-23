# Học từ kênh GLITCH: nguyên tắc khi làm phim hoạt hình có thoại

Bản đầy đủ có nguồn nằm trong mẫu điền ý tưởng của người dùng. File này chỉ giữ phần để làm việc.
Dựa trên bài phỏng vấn, ảnh công khai và biểu đồ xem lại; chưa xem trọn tập phim nào.

1. **Vỏ vui, ruột đau.** Hình rực rỡ và buồn cười, sự thật bên trong thì buồn hoặc đáng sợ. Đặt nhạc và hình nói ngược nhau ở đúng một chỗ ([Cartoon Brew](https://www.cartoonbrew.com/interviews/the-amazing-digital-circus-creator-gooseworx-on-developing-the-internets-hottest-animated-pilot-234217.html)).
2. **Nhân vật trước tình tiết.** Muốn gì, sợ gì, giấu gì. Mỗi người một khối hình, một màu, một dáng đi. Thử bằng bóng đen: không nhận ra thì thiết kế lại.
3. **Mắt và miệng gánh cảm xúc.** Dồn điều khiển vào đó, miệng đổi hẳn hình chứ không chỉ to nhỏ ([80.lv](https://80.lv/articles/glitch-on-character-animations-in-the-amazing-digital-circus)).
4. **Ăn gian theo máy quay.** Phóng to bàn tay gần ống kính, kéo méo người, miễn khung hình đẹp. Nhìn khung như một bức vẽ 2D ([80.lv](https://80.lv/articles/we-spoke-to-the-amazing-digital-circus-lead-animator-about-cheating-in-3d-animation)).
5. **Giọng có trước hình.** Thoại nháp ghép với ảnh phân cảnh thành animatic, chốt nhịp rồi mới diễn ([Storyboard](https://en.wikipedia.org/wiki/Storyboard)).
6. **Giọng phải có người bên trong.** Mỗi câu có ý định. Giữ hơi thở, chỗ vấp ([Carl Kingdom](https://carlkingdom.com/5-tips-for-animation-voice-actors)). Với giọng máy: chia câu ngắn, đổi tốc độ và cao độ theo cảm xúc, chèn khoảng lặng bằng tay.
7. **Hai kiểu ánh sáng.** Cảnh vui: sáng đều, nhiều màu. Cảnh thật lòng: tối, một nguồn sáng, ít màu (quan sát từ ảnh công khai).
8. **Cao trào sát cuối.** Tập 8 Digital Circus được xem lại nhiều nhất ở 93% thời lượng. Có thêm một cú mạnh sớm.
9. **Duyệt từng cảnh nhỏ,** sửa xong mới render.
10. **Không mượn nhân vật của họ.** Chỉ học cách kể, cách diễn.

## Thứ tự triển khai khi mẫu đã điền

Kịch bản → tuyến cảm xúc theo giây → mẫu nhân vật (mặt trước, bóng đen, 6 nét mặt) → giọng ([`giong_viet.py`](giong_viet.py) hoặc bản tự thu) → animatic có giọng → soát bằng `may_quay.soat` → diễn và khớp miệng → ánh sáng ([`ty_le_sang.py`](ty_le_sang.py)) → render → âm thanh → chỉnh màu.
