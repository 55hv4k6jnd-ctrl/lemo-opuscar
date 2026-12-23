# Học hoạt hình 3D: từ cơ bản tới chuyển động có hồn

Ghi chú học được ngày 23/12/2026, kèm bài tập chạy được bằng code. **Agent làm phim 3D có nhân vật: đọc mục 1 và 2 trước khi diễn hoạt, dùng lại `motion.py`.**

**Học tiếp phần nâng cao, từ nhân vật tới cả bộ phim:** [LAM-PHIM.md](LAM-PHIM.md) (máy quay, dựng cảnh, ánh sáng, diễn xuất, âm thanh, hậu kỳ).

**Làm phim có thoại, học từ kênh GLITCH:** [HOC-GLITCH.md](HOC-GLITCH.md), kèm công cụ giọng Việt `giong_viet.py`.

Ký hiệu nguồn: ✅ đã đọc nội dung · 🔗 đã kiểm tra link còn sống, chưa xem nội dung.

## 1. Kỹ thuật làm chuyển động mượt và thật

"Mượt" không phải là mọi thứ trôi đều. Để máy tự nối các tư thế thì chuyển động luôn trơn, nhưng lờ đờ như trôi trong nước. Cảm giác thật đến từ **trọng lượng, quán tính và sự lệch nhịp**.

| # | Kỹ thuật | Làm thế nào (24 khung/giây) | Trong `motion.py` |
|---|---|---|---|
| 1 | **Lấy đà** | Trước khi bật lên phải hạ xuống, tay vung ngược hướng. Vật càng nặng, lấy đà càng sâu và lâu. Động tác nhanh 3–4 khung vẫn đọc được nếu lấy đà đủ rõ [1] | `pose` + `Spring` |
| 2 | **Parabol thật khi ở trên không** | Không ease lên rồi ease xuống. Chỉ chậm ở đỉnh, nhanh nhất lúc rời đất và chạm đất. Vận tốc phải nối liền ở lúc bật và lúc chạm | `jump` |
| 3 | **Nén và giãn, giữ nguyên thể tích** | Giãn khi bay nhanh, nén khi chạm đất. Cao lên bao nhiêu thì hẹp lại bấy nhiêu: `rộng = 1/√cao` | `bs` trong `nhay.py` |
| 4 | **Dẫn và theo** | Hông dẫn chân, cổ tay dẫn ngón, **mắt dẫn đầu** [1]. Mắt đi trước đầu khoảng 2–3 khung | lệch giờ trong `pose` |
| 5 | **Trễ và dừng lệch nhịp** | Tóc, dây áo, tay buông bị kéo lại phía sau, rồi đung đưa thêm sau khi thân đã dừng. Càng nặng càng trễ nhiều và lâu dừng. Mỗi phần một tần số khác nhau [1] | `Drag` |
| 6 | **Hành động gối lên nhau** | Không dừng hẳn rồi mới làm việc tiếp theo. Tay với chìa khóa khi cửa chưa đóng xong [1] | các mốc giờ chồng nhau |
| 7 | **Đi theo cung** | Tay, đầu, mũi vẽ đường cong. Động tác càng nhanh, máy càng nắn cung thành đường thẳng, nên phải kiểm tra lại [1]. Lệch pha hai trục 3–6 khung sẽ ra hình bầu dục hoặc tròn [2] | góc vai + `ik` |
| 8 | **Mắt nhảy, không trượt** | Mắt chuyển điểm nhìn trong 2–3 khung, phần lớn quãng đường nằm gọn trong 1 khung [3] | `gaze`, 11 Hz |
| 9 | **Chớp mắt có thịt** | Đóng 2 khung, dính 1 khung, mở 3 khung [3]. Mí và môi (M, B, P) dính lại vài khung rồi mới bật ra [2]. Chớp khi quay đầu hoặc đổi ý nghĩ | `blink` |
| 10 | **Đứng yên mà vẫn sống** | Thở, đảo trọng tâm, mắt liếc. Làm nhịp thở sớm [2]. Đứng im tuyệt đối trong 3D trông như đơ máy | `noise` |
| 11 | **Phá nhịp đều** | Cười: hai nhịp nhỏ rồi một nhịp to, không phải ba nhịp bằng nhau [2] | xem `nhay.py` |
| 12 | **Trọng tâm nằm trên hai chân** [2] | Ngồi xuống thì hông lùi ra sau, thân cúi ra trước. Bàn chân chạm đất thì không được trượt, và lăn qua mũi khi rời đất | `ik`, `kiem_tra.py` |
| 13 | **Nhòe chuyển động vừa phải** | Chống giật hình khi động tác nhanh [1]. Màn trập 0,2 khung giữ được nét mặt, 0,4 làm nhòe mắt | `motion_blur_shutter` |

**Lò xo thay cho nội suy** [4]: đưa tư thế đích qua một lò xo có ba núm. `f` là nhanh hay chậm. `z` là độ nảy: 1 dừng êm, 0,6 lố nhẹ rồi về. `r` âm thì tự lùi lấy đà. Lò xo giữ nguyên vận tốc khi đổi đích nên không bao giờ khựng. Mức đã thử thấy hợp với nhân vật đầu to: thân 3,4 Hz, đầu 2,7 Hz, tay 3,3–3,6 Hz, mắt 11 Hz, tóc 3,4–6 Hz với `z` 0,2.

**Lỗi hay gặp:**
- *Lờ đờ, trôi:* khoảng cách giữa các khung quá đều. Bớt khung ở đoạn nhanh, dồn khung ở đầu và cuối.
- *Cứng như robot:* mọi bộ phận bắt đầu và dừng cùng lúc. Lệch mỗi phần 1–3 khung.
- *Đường cong vọt lố ở điểm cực:* do tay nắm tự động. Đừng tin auto tangent, và mạnh tay xóa bớt key [5].
- *Đầu giật cục:* xem từng khung, nắn đầu, cổ và sống lưng cùng lúc thành một cung [6].

## 2. Quy trình

1. **Tư thế chính** kể đủ câu chuyện khi xem dạng ảnh tĩnh. Bóng đen của nhân vật phải đọc được.
2. **Mốc giờ:** chỉnh khi còn dạng bậc thang, chưa nối mượt.
3. **Nối mượt từ gốc ra ngọn:** hông, thân, đầu, tay, bàn tay, rồi tóc và áo. Làm gọn từng đoạn 30–40 khung [5].
4. **Đo trước khi render:** `kiem_tra.py` tính chân trượt, chân lệch, tay với tới chưa, chuyển động có giật không. Mất dưới 1 giây, trong khi render mất nhiều phút.
5. **Render vài tư thế** để soát dàn cảnh: vật quan trọng phải tách màu khỏi nền.
6. **Render đủ, xem lại từng khung** ở đoạn nhanh và ngay sau chỗ cắt cảnh.

## 3. Nguồn học

### Cơ bản
- **Tiếng Việt**
  - [Học Blender từ cơ bản đến nâng cao](https://www.youtube.com/playlist?list=PLjwKgtGkoR2FxnWHF8biLBcHsape7Y_MM), kênh Học Blender, 154 video 🔗
  - [Hướng dẫn Animation trong Blender](https://www.youtube.com/playlist?list=PL_ii6ZyIEnXcJQdSEILwjykavH8pb0QuC), Phi Hung Le, 75 video, sát nhu cầu làm phim nhất 🔗
  - [Hướng dẫn rig nhân vật toàn diện](https://www.youtube.com/watch?v=oGeyJdIfxlw), Tuấn Anh Nguyễn, 39 phút 🔗
- **Tiếng Anh**
  - [Beginner Blender Tutorial 2026](https://www.youtube.com/watch?v=z-Xl9tGqH14), Blender Guru, 4 giờ 19 phút 🔗
  - [12 Principles of Animation](https://www.youtube.com/watch?v=uDqjIdI4bF4), Alan Becker, 24 phút, hơn 16 triệu lượt xem 🔗
  - [Pixar in a Box](https://www.khanacademy.org/computing/pixar), Khan Academy, miễn phí 🔗
  - [Blender Manual: Animation](https://docs.blender.org/manual/en/latest/animation/index.html) 🔗

### Trung cấp: rig, đồ thị, dáng đi
- [Rigging isn't Scary](https://www.youtube.com/playlist?list=PLdcL5aF8ZcJsSWrFwmLsQvCIKisuyyMnU), CGDive, 34 video 🔗
- [Graph Editor như dân chuyên](https://www.youtube.com/watch?v=vKgO3NsYORo), BrianKouhi, 16 phút 🔗
- [Walk cycle trong Blender](https://www.youtube.com/watch?v=MzJZ7yEEgRA), Alex on Story, 47 phút 🔗
- [Animation Fundamentals](https://studio.blender.org/training/animation-fundamentals/), Blender Studio: 13 video, 7 giờ 24 phút, đi từ quả bóng nảy tới diễn xuất. Cần gói thành viên (trang ghi 17 USD/tháng). Bộ rig mẫu miễn phí ✅ (đọc đề cương)
- [Character Animation](https://studio.blender.org/training/character-animation/), Blender Studio: phần Blender Animation Workflow gồm 13 bài **miễn phí** ✅ (đọc đề cương)

### Nâng cao: diễn xuất, sức nặng, chuyển động bằng code
- [1] [Principles of Traditional Animation Applied to 3D Computer Animation](https://ics.uci.edu/~fowlkes/class/ics162/exercises/lasseter.pdf), John Lasseter (Pixar), SIGGRAPH 1987. Bài nền tảng, 10 trang ✅
- [2] [10 mẹo nhỏ cải thiện diễn hoạt](https://www.cgchannel.com/2024/10/10-subtle-tricks-to-improve-your-character-animation/), Adrien Liv (DreamWorks) ✅
- [3] [Chớp mắt và chuyển động mắt](https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/), Animation Mentor. Trang chặn đọc tự động, số liệu lấy từ bản tóm tắt tìm kiếm
- [4] [Spring-It-On](https://theorangeduck.com/page/spring-roll-call), Daniel Holden: toán lò xo cho chuyển động ✅ (phần đầu và công thức). Xem thêm video [Giving Personality to Procedural Animations using Math](https://www.youtube.com/watch?v=KPoeNZZ6H4s), t3ssel8r, 15 phút 🔗
- [5] [Nối mượt và làm sạch đường cong](https://blog.animschool.edu/tag/splining/), AnimSchool ✅
- [6] [Nắn cung chuyển động](https://blog.animschool.edu/tag/arcs/) và [diễn hoạt mắt, mặt](https://blog.animschool.edu/tag/eye-animation/), AnimSchool ✅
- [Diễn hoạt sức nặng](https://www.youtube.com/watch?v=ZYKAMCZq2UI) và [Vì sao bản nối mượt trông tệ](https://www.youtube.com/watch?v=KSRZg7PwgyU), Sir Wade Neistadt 🔗
- [11 Second Club](https://11secondclub.com/): cuộc thi diễn hoạt theo thoại để luyện tay 🔗

## 4. Lộ trình bài tập

Mỗi bài thêm đúng một ý mới. Chưa đạt thì chưa qua bài sau.

1. **Bóng nảy:** cùng một quả bóng, làm ra bóng tennis và bóng bowling chỉ bằng nhịp.
2. **Con lắc có đuôi:** trễ và đung đưa.
3. **Nhảy tại chỗ:** lấy đà, parabol, nén. Bài mẫu ở mục 5.
4. **Đi bộ:** trọng tâm, chân không trượt.
5. **Nâng vật nặng:** sức nặng.
6. **Nghe tin rồi phản ứng, không thoại:** mắt, lông mày, nhịp nghĩ.
7. **Một câu thoại 10 giây:** khẩu hình và cử chỉ.

## 5. Bài mẫu: nhảy bắt ngôi sao

```sh
pip install bpy pillow numpy                        # bpy 5.3 cần Python 3.13
python kiem_tra.py bieu_do.png                      # đo chuyển động, chưa cần render
python dung_phim.py sau   out/sau                   # bản áp dụng kỹ thuật
python dung_phim.py truoc out/truoc                 # bản để máy tự nối
python ghep.py out so_sanh.mp4                      # ghép cạnh nhau, kèm tiếng
```

`rig.py` là nhân vật và quán phở, `nhay.py` là diễn xuất, `dung_phim.py` chuyển thành keyframe Blender (đặt `BLEND=ten.blend` để lưu file mở được trong Blender). Font Be Vietnam Pro theo giấy phép SIL OFL 1.1.

## 6. Bài mẫu nâng cao: phim ngắn *Đèn cuối phố*

```sh
python den_kich_ban.py                              # soát dựng cảnh, chân, tay trong 3 giây, chưa render
python den_dung.py out/thu s:30,130,460             # ảnh thử vài khung (PCT=50 để nhỏ lại)
PCT=36 SPP=3 EVERY=2 python den_dung.py out/nhap    # animatic
PCT=100 SPP=5 python den_dung.py out/phim           # render thật; chạy lại sẽ làm tiếp chỗ dở
python den_am_thanh.py a.wav && python den_hau_ky.py out/phim a.wav phim.mp4
```

| File | Dùng lại cho phim khác |
|---|---|
| `dien_vien.py` | bộ máy diễn: đưa tư thế theo thời gian, tự thêm lò xo, thở, IK; `Walk` (đi), `step_to` (bước tại chỗ) |
| `may_quay.py` | `Shot`, máy bám trễ, `soat()` soát lỗi dựng |
| `dung_khop.py` | chuyển trạng thái thành keyframe Blender, gộp khối cho nhẹ |
| `ty_le_sang.py` | đo tỉ lệ sáng trên mặt nhân vật |
| `meo.py` | nhân vật mèo |
