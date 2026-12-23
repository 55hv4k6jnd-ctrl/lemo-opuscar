# Làm phim 3D bằng code: phần nâng cao

Phần cơ bản (chuyển động của một nhân vật) ở [README.md](README.md). Phần này là những gì biến các chuyển động đẹp thành **một bộ phim**: máy quay, dựng cảnh, ánh sáng kể chuyện, diễn xuất, âm thanh, hậu kỳ. Mọi mục đều đã áp dụng vào phim ngắn *Đèn cuối phố* (21 giây, 8 cảnh); các file `den_*.py` là bài giải mẫu.

Ký hiệu nguồn: ✅ đã đọc bài gốc. 🔎 chỉ đọc tóm tắt tìm kiếm hoặc một phần. 🧪 tự rút ra và đo được khi làm phim này.

## 1. Quy trình: rẻ trước, đắt sau

| Bước | File | Thời gian máy | Bắt được lỗi gì |
|---|---|---|---|
| Kịch bản phân cảnh: mỗi cảnh ghi rõ *vì sao* quay như vậy | [`den_TREATMENT.md`](den_TREATMENT.md) | 0 | truyện mờ, cảnh thừa |
| Diễn xuất + máy quay bằng số | `den_kich_ban.py` | 3 giây | nhảy hình, cắt qua trục, chân trượt, tay hụt |
| Ảnh thử mỗi cảnh một khung | `den_dung.py <ra> s:30,130` | 1 phút | bố cục, ánh sáng, màu |
| Animatic: cả phim, khung nhỏ, ít mẫu | `PCT=36 SPP=3 EVERY=2` | vài phút | nhịp dựng, tư thế gãy, vật xuyên nhau |
| Đo tỉ lệ sáng trên mặt | `ty_le_sang.py` | 1 phút | ánh sáng phẳng dù khung hình tối |
| Render thật | `den_dung.py <ra>` | hàng chục phút | |
| Âm thanh, hậu kỳ | `den_am_thanh.py`, `den_hau_ky.py` | 1–2 phút | |

🧪 Bộ soát lỗi bằng số tìm ra 4 lỗi trước khi render khung nào: nhân vật sát mép khung, thiếu khoảng trống trước mặt, mèo quá sát máy, bàn tay hụt núm kéo 0,31 đơn vị (gần một bàn tay).

## 2. Máy quay (✅ [Arem Kim, layout artist Sony Pictures Imageworks](https://www.cgchannel.com/2018/10/10-essential-tips-to-improve-your-cg-layout-work/))

- **Máy trễ sau diễn viên vài khung.** Người quay thật không đoán trước được. Máy chạy trước nhân vật là lỗi hay gặp nhất ở phim sinh viên. Dùng: `Shot(follow=..., lag=.17)`.
- **Máy có trọng lượng.** Bắt đầu và dừng đều từ từ. Lò xo tắt dần (z=1) cho máy, lò xo lố (z=.6) cho người.
- **Đẩy máy thì đẩy vào mắt**, không vào miệng hay ngực.
- **Góc cao** làm nhân vật nhỏ bé, yếu. **Góc thấp** làm họ lớn lên. Ngang mắt là ngang hàng. Trong phim: mèo lần đầu quay từ trên xuống, sau khi có đèn thì quay ngang mắt.
- **Quy tắc 180°:** mọi máy đứng cùng một bên đường nối hai nhân vật.
- **Quy tắc 20% và 30°:** hai cảnh liền nhau cùng chủ thể phải đổi cỡ ít nhất 20% hoặc đổi góc ít nhất 30°. Bài gốc khuyên đạt cả hai; `soat()` chỉ báo lỗi khi trượt cả hai. Đừng dùng cùng một ống kính cho hai cảnh liền nhau.
- **Khoảng trống trước mặt (nose room):** nhân vật nhìn sang bên nào thì chừa chỗ bên đó.
- **Không cắt khung ngang cổ, gối, khuỷu.** Rộng ra hoặc chặt vào hẳn.
- ⚠️ Bài gốc ghi ống rộng "nén" không gian, ống dài "giãn" ra. Ngược lại mới đúng. 🧪 Tính bằng phép chiếu, giữ nhân vật cao nửa khung: với ống 24 mm, toà nhà cách sau lưng 10 m hiện nhỏ còn 36%; với ống 100 mm còn 70%, tức là hậu cảnh bị kéo sát lại.

## 3. Dựng cảnh (✅ [sáu tiêu chí của Walter Murch](https://nofilmschool.com/2016/11/6-rules-good-cutting-according-oscar-winning-editor-walter-murch))

Thứ tự ưu tiên khi cắt: **cảm xúc** (51%) → **câu chuyện** → **nhịp** → **đường mắt** → mặt phẳng khung hình → không gian 3D. Phải bỏ thì bỏ từ dưới lên, không bao giờ bỏ cảm xúc.

- **Đường mắt:** người xem đang nhìn vào đâu lúc cắt thì điều quan trọng của cảnh sau nên nằm gần đó. `soat()` in ra khoảng nhảy của mắt; trong phim này lớn nhất là 16% chiều cao khung (ngưỡng nhắc nhở 34% là mình tự đặt).
- **Cắt giữa hành động:** động tác bắt đầu ở cảnh trước và làm nốt ở cảnh sau, thành cây cầu khiến mắt không để ý chỗ cắt (✅ [Cutting on action](https://en.wikipedia.org/wiki/Cutting_on_action), [Videomaker](https://www.videomaker.com/article/13536)). Cảnh 1 → 2 cắt giữa bước chân.
- **Cảnh đệm giấu bước nhảy thời gian:** cậu bé đang đứng, cắt sang mặt mèo, cắt lại thì cậu đã ngồi xổm. Không ai hỏi vì sao.
- **Hai khung giống nhau:** mở phim và cao trào dùng chung góc máy, chỉ ánh sáng đổi.
- 🧪 Đổi tư thế lúc nhảy thời gian phải rơi đúng khung cắt. Bản đầu để lệch 0,3 giây, nhân vật nhoè ở hậu cảnh "nhảy" giữa cảnh.

## 4. Ánh sáng và màu kể chuyện

- **Color script trước, đặt đèn sau.** Danielle Feinberg (giám đốc hình ảnh ở Pixar): ánh sáng và màu là xương sống của cảm xúc. *WALL-E* cấm màu xanh lá cho tới lúc tìm thấy cái cây, nên cái cây mới "đấm" vào mắt (✅ [TED Ideas](https://www.ted.com/ideas/how-color-helps-a-movie-tell-its-story/)). Phim này cấm ánh vàng cho tới giây 11,9. 🧪 Bản thử đầu bị lộ vì cửa sổ và đèn "đã tắt" vẫn có màu nền vàng.
- **Tỉ lệ sáng = (chính + phụ) : phụ**, cách tính của ASC (✅ [Lighting ratio](https://en.wikipedia.org/wiki/Lighting_ratio)). Chênh 1 nấc ≈ 2:1, 2 nấc = 4:1, 3 nấc = 8:1. 2:1 là sáng đều, 4:1 bắt đầu tối và kịch tính, 8:1 rất gắt (✅ [Đại học Texas](https://cloud.wikis.utexas.edu/wiki/spaces/rtf318/pages/80022816/Lighting+ratios), [StudioBinder](https://www.studiobinder.com/blog/lighting-ratios/)).
- 🧪 **Tối không có nghĩa là tương phản.** Bản đêm đầu tiên trông tối nhưng đo chỉ 2–3:1, mặt phẳng lì. Dời đèn chính từ trước mặt sang bên thì mặt có khối ngay. Bản cuối: đêm 8–9:1, sau khi bật đèn 2,6–3,4:1. Đo giữa mặt trước và mặt bên của đầu, đừng đo hai điểm trên cùng một mặt phẳng.
- **Nguồn nào cũng phải có lý do trong cảnh:** trăng, đèn, biển hiệu. Đèn tăng cường chỉ đi theo hướng của nguồn có thật.
- **Đèn viền phía sau** tách tóc tối khỏi nền tối. Không có nó, đầu cậu bé tan vào trời đêm.
- **Bóng đèn thật không bật tuyến tính:** loé, tắt, loé yếu, rồi mới sáng hẳn, quá tay 12% rồi dịu (`lamp()`, `pop()`).
- **AgX** giữ màu đậm và vùng cháy sáng tốt hơn Filmic; Filmic đã bị đánh dấu là cũ (✅ [Blender Manual](https://docs.blender.org/manual/en/latest/render/color_management/displays_views.html)).
- 🔎 Nền tảng của nghề này là bài "Storytelling Through Lighting" của Sharon Calahan (Pixar), SIGGRAPH 1996 khoá 30. Mình chỉ đọc được [mục lục trên kho SIGGRAPH](https://history.siggraph.org/wp-content/uploads/2021/08/1996-30-Contents-Pixel-Cinematography-A-Lighting-Approach-for-Computer-Graphics.pdf).

## 5. Diễn xuất (✅ [bảy nguyên tắc của Ed Hooks](https://adweaver.blogspot.com/2012/12/7-acting-principle-ed-hooks.html), [bản bàn thêm](https://www.actingcoachscotland.co.uk/blog/principles-acting-animators-and-actors))

1. **Suy nghĩ dẫn tới kết luận, cảm xúc dẫn tới hành động.** Nhân vật phải nghĩ xong rồi mới làm.
2. Người xem đồng cảm với cảm xúc, không với suy nghĩ.
3. Sự thật sân khấu khác sự thật đời thường: lược bỏ phần nhạt.
4. Diễn là làm, và diễn cũng là phản ứng.
5. Làm một việc cho tới khi có chuyện khiến phải đổi việc.
6. Cảnh bắt đầu ở giữa chừng: phim mở khi cậu bé đã đang đi.
7. Mỗi cảnh là một cuộc thương lượng.

**Chuỗi nghĩ dùng trong cảnh 4** (thứ tự quan trọng hơn biên độ):

| Giây | Mắt | Đầu, thân | Người xem hiểu |
|---|---|---|---|
| 8,68 | liếc lên đèn | 4 khung sau đầu mới ngẩng | "đèn tắt" |
| 9,28 | liếc xuống mèo | đầu nghiêng | "nó lạnh" |
| 9,55 | lên lại núm kéo | đứng yên | "à..." |
| 9,60 | **chớp mắt** | mày nhướng, miệng cười | quyết định xong |
| 9,72 | | bước tới | hành động |

Chớp mắt đặt đúng lúc đổi ý nghĩ. Nghe tiếng động thì 4 khung sau mắt mới đi, thêm 3 khung nữa đầu mới quay.

## 6. Dáng đi (✅ [Walk cycle](https://en.wikipedia.org/wiki/Walk_cycle), 🔎 [Pluralsight](https://www.pluralsight.com/blog/tutorials/walk-cycle-animation-in-blender))

- Bốn tư thế: **tiếp đất → lún → lướt qua → vươn**. Tự nhiên là khoảng 12 khung mỗi bước. Mệt, buồn: bước ngắn hơn, nhịp không nhanh, đầu cúi, ít nhún.
- 🧪 `Walk` đặt bàn chân xuống đất trước rồi mới suy ra thân người. Vì vậy chân trụ trượt đúng 0,000.
- **Vai xoay ngược hông.** Hông xoay theo chân, vai soi gương lại; hông làm trước vì mọi thứ khác đi ra từ hông (✅ [bài tập đi bộ của SIGGRAPH](https://education.siggraph.org/static/HyperGraph/animation/character_animation/walking/walking_excercise.htm)). Thân nhân vật ở đây là một khối nên chỉ xoay được thân ngược với chân, đầu bù lại.
- 🧪 Tay trễ hơn chân một chút, hông đổ sang chân trụ **trước khi** chân kia nhấc.

## 7. Âm thanh (✅ phần lớn bài, [Randy Thom, "Designing a Movie for Sound"](http://filmsound.org/articles/designing_for_sound.htm))

- **Thiết kế phim cho âm thanh ngay từ kịch bản.** Phần lớn cảnh âm thanh hay là cảnh nghe qua tai nhân vật.
- **Cho nhân vật có lúc được lắng nghe.** Nếu nhân vật không bao giờ nghe, người xem mất hẳn một chiều của họ.
- **Cho thấy nguồn tiếng một lần** là đủ; sau đó chỉ cần nghe, người xem tự nhớ.
- **Bỏ đói con mắt thì cái tai thức dậy:** ta nghe tiếng "meo" trước khi thấy mèo.
- **Im lặng là nhạc cụ.** 🧪 Trước tiếng "tách" mức âm thanh là −35 dB, sau đó phố sáng lên ở −13 dB. Chênh 22 dB đó mới là cú nổ, không phải tiếng to.
- Nhạc khớp hình: mỗi cụm đèn sáng là một nốt trong cùng một thang âm, nên bật ngẫu nhiên vẫn hoà.

## 8. Render và hậu kỳ

- 🧪 **Đo trước khi tối ưu.** Mình đoán nghẽn ở số vật thể, gộp 792 khối còn 291 mà không nhanh hơn. Đo ra mới biết do lấy mẫu hơn trăm đèn tí hon. Đặt `emission_sampling='NONE'` cho chúng và tắt light tree: khoảng 11 → 8 giây mỗi khung, hình gần như không đổi.
- 🧪 Ghi keyframe từng cái bằng `keyframe_insert` càng về sau càng chậm. Gom lại rồi đổ một lần bằng `foreach_set` (`put`, `xa` trong `dung_khop.py`).
- Light tree giúp giảm nhiễu khi cảnh có nhiều đèn (✅ [Sampling](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/sampling.html)), nhưng trên CPU với ít mẫu nó đắt hơn phần nó tiết kiệm được.
- Giữ màu bề mặt dưới 0,8 và tăng đèn thay vì tăng màu (✅ [Reducing Noise](https://docs.blender.org/manual/en/latest/render/cycles/optimizations/reducing_noise.html)).
- Mỗi cảnh một máy quay riêng, để nhoè chuyển động không dính qua chỗ cắt.
- Hậu kỳ theo thứ tự: loé sáng → màu vùng tối, vùng sáng → độ tương phản → tối góc → hạt phim → chữ. Hạt phim nhẹ còn che được chỗ khử nhiễu rung giữa các khung.

## 9. Bài tập tiếp

1. Đổi ánh sáng phim mẫu sang "đáng sợ" mà không đụng tới diễn xuất.
2. Quay lại cảnh 4 bằng ba góc máy khác, chạy `soat()`, chọn bản cắt tốt nhất.
3. Làm hai nhân vật nói chuyện, chỉ dùng phản ứng của người nghe.
4. Bỏ hết nhạc. Phim còn hiểu được không?
