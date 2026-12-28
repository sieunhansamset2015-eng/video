# 🎬 CẨM NANG SỬ DỤNG XƯỞNG VIDEO MEDIATOP & MẪU KỊCH BẢN CHATGPT

Tài liệu này hướng dẫn chi tiết cách vận hành hệ thống **Xưởng Video MediaTop** (cả bản chạy trên máy tính lẫn bản Web Đám Mây) và giải thích toàn bộ cấu trúc **câu lệnh + kịch bản mẫu đưa vào ChatGPT / Gemini / Claude**.

---

## PHẦN 1: CÁCH SỬ DỤNG ỨNG DỤNG (2 PHIÊN BẢN)

### 1.1. Bản chạy trực tiếp trên máy tính (Riêng tư 100% · Tận dụng card rời GTX 1660 SUPER)
Phù hợp khi bạn ngồi tại máy tính, muốn dựng video riêng tư trên ổ cứng mà không đưa lên GitHub công khai.

1. **Khởi động:** Bấm đúp vào biểu tượng **Xưởng Video** ngoài màn hình Desktop (hoặc chạy file `CHAY_TREN_MAY.bat` trong thư mục dự án).
   - *Lưu ý:* Giữ cửa sổ nền đen mở trong lúc dùng; trình duyệt sẽ tự động bật trang `http://127.0.0.1:8765`.
2. **Chọn loại video:** Bấm chọn 1 trong 4 tab ở đầu trang:
   - **1. Anime 3D** (Phim hoạt hình 3D vẽ bằng code, kể chuyện, hội thoại nhiều vai, cổ tích)
   - **2. Kịch tính** (Phim ngắn drama nhiều tập kiểu tổng tài, trọng sinh, gia đấu)
   - **3. Kể chuyện** (Phim hoạt hình người que stickman hoặc phim nền tranh có bảng biểu minh họa)
   - **4. Vẽ tay** (Bàn tay cầm bút **MediaTop** vẽ từng nét lên bảng trắng, hợp video kiến thức/tư vấn/marketing)
3. **Lấy kịch bản từ AI:**
   - Bấm **📋 Chép câu lệnh cho ChatGPT/Claude** → Mở ChatGPT dán vào và điền chủ đề của bạn → Copy kịch bản ChatGPT trả về dán vào ô kịch bản.
   - Hoặc bấm **📄 Nạp kịch bản mẫu** để xem và sửa trực tiếp từ mẫu có sẵn.
4. **Chọn chế độ giọng & Xuất phim:**
   - **Tiếng bíp (Dựng thử nhanh vài giây):** Dùng khi muốn kiểm tra nhanh bố cục hình ảnh, nhân vật, phụ đề mà không phải chờ đọc giọng.
   - **Giọng tiếng Việt thật (VieNeu-TTS):** Máy tự lồng tiếng Việt miền Bắc tự nhiên cho từng nhân vật.
   - Bấm **🎬 Bắt đầu dựng phim**. Khi xong, video hiện ngay trên trình duyệt để xem thử, hoặc bấm **📂 Mở thư mục chứa video** (lưu tại `video_xuat/`).

---

### 1.2. Bản Web Đám Mây MediaTop (Dùng mọi lúc trên Điện thoại & Máy tính)
Phù hợp khi bạn làm việc từ xa trên điện thoại, máy tính bảng, hoặc muốn giao cho máy chủ đám mây GitHub dựng song song 20 phân đoạn cùng lúc (3–8 phút/video) mà không tốn tài nguyên máy tính.

- **Link truy cập:** https://xuong-video.sieunhansamset2015.workers.dev
  - Trang Vẽ tay bảng trắng: `/`
  - Trang Anime 3D: `/anime`
  - Trang Kịch tính: `/kich-tinh`
  - Trang Kể chuyện người que: `/ke-chuyen`
  - Trang Hoạt hình 2D: `/phim-hay`
- **Mật khẩu đăng nhập:** `XuongVideo-Dfdk5Y`

**Quy trình 3 bước trên bản Web Đám Mây:**
1. **Bước 1 — Lấy câu lệnh:** Nhập ý tưởng chủ đề trên trang web → Bấm nút **Chép câu lệnh** → Dán vào ChatGPT / Gemini / Claude. (Câu lệnh trên bản Web Đám Mây tự động đính kèm toàn bộ danh sách bối cảnh, nhân vật, kho 424 hình vẽ hiện có để AI chọn chính xác 100%).
2. **Bước 2 — Dán kịch bản & Xem thử:** Dán kịch bản AI viết vào ô số 2. Nếu kịch bản nhắc tới đồ vật hay bối cảnh lạ chưa có trong kho, bấm nút để **AI tự động ghép/vẽ thêm đồ vật và bối cảnh** ngay trên web.
3. **Bước 3 — Bấm Dựng phim:** Máy chủ GitHub Actions tự mở máy ảo dựng phim, kiểm âm bằng Whisper để chọn lượt đọc rõ chữ nhất, ghép nhạc nền và lưu video hoàn chỉnh. **Bạn có thể tắt trình duyệt hoặc khóa màn hình điện thoại**, vài phút sau quay lại tải video MP4 + ảnh bìa về đăng kênh.

---

## PHẦN 2: CÂU LỆNH CHATGPT & CẤU TRÚC KỊCH BẢN MẪU CHO TỪNG LOẠI VIDEO

Nguyên tắc cốt lõi của phần mềm: **Mỗi dòng bắt đầu bằng một Từ khóa viết hoa + dấu hai chấm (`TÊN:`, `VAI:`, `CẢNH:`, `KỂ:`, ...)**. Khi đưa cho ChatGPT, bạn chỉ cần đưa **Câu lệnh (Prompt) kèm 1 đoạn mẫu** dưới đây là ChatGPT viết chuẩn 100%.

---

### LOẠI 1: VIDEO VẼ TAY BẢNG TRẮNG (`Vẽ tay` — Video kiến thức, Marketing, Tư vấn)

#### Giải thích cú pháp từng dòng:
- `TIÊU ĐỀ:` Tên chủ đề hiện trên dải tiêu đề đầu video.
- `NGUỒN:` Ghi nguồn thông tin (nếu có).
- **Mỗi Ô hình trên bảng cách nhau 1 dòng trống**, gồm:
  - **Dòng 1 của Ô:** `Chữ to viết lên bảng | Chữ nhỏ phụ chú @tên_hình` *(Chữ to nên ngắn gọn dưới 18 ký tự để chữ trên bảng đẹp, rõ; thêm `1. `, `2. ` ở đầu để hiện vòng tròn số màu cam; không ghi `@tên_hình` máy sẽ tự chọn hình phù hợp)*.
  - **Dòng 2 của Ô:** Lời thuyết minh để máy đọc giọng tiếng Việt và chạy phụ đề.
- **Ô cuối cùng:** Thêm `@logo` ở cuối dòng 1 để bàn tay tự vẽ **Logo MediaTop** và lời kêu gọi hành động (CTA).

#### 📋 Câu lệnh mẫu copy dán vào ChatGPT (Loại Vẽ tay):
```text
Bạn là biên tập viên kịch bản video ngắn (khung dọc 9:16 cho TikTok/Reels/Shorts) của MediaTop.
Hãy viết cho tôi kịch bản video vẽ tay bảng trắng khoảng 45–60 giây (từ 7 đến 10 ô) về chủ đề: [ĐIỀN CHỦ ĐỀ CỦA BẠN VÀO ĐÂY].

Quy tắc bắt buộc (để phần mềm dựng video tự động đọc được):
1. Dòng đầu ghi "TIÊU ĐỀ: <tên ngắn gọn, thu hút>".
2. Mỗi Ô cách nhau đúng 1 dòng trống, gồm 2 dòng:
   - Dòng trên là chữ viết lên bảng theo dạng: Chữ chính ngắn gọn (tối đa 18 ký tự) | chữ phụ ngắn
   - Các ý liệt kê đánh số "1. ", "2. ", "3. " ở đầu dòng trên.
   - Dòng dưới là câu lời đọc tự nhiên, gãy gọn (15–25 chữ/ô), viết số bằng chữ dễ đọc.
3. Ô đầu tiên phải có câu hỏi hoặc con số gây tò mò trong 3 giây đầu.
4. Ô cuối cùng bắt buộc có ký hiệu @logo ở cuối dòng trên để hiển thị logo MediaTop và kêu gọi bình luận/nhắn tin.
5. Trả kết quả trong một khối mã ``` duy nhất, đúng y hệt mẫu sau:

TIÊU ĐỀ: 3 sai lầm chạy quảng cáo tốn tiền oan

Chạy quảng cáo | sao vẫn lỗ?
Vì sao nhiều chủ shop đổ hàng chục triệu chạy quảng cáo mà vẫn không ra đơn?

1. Nhắm sai | tệp khách hàng
Một: nhắm quá rộng hoặc sai độ tuổi khiến ngân sách bị đốt vào người không có nhu cầu mua.

2. Video 3 giây đầu | không có điểm nhấn
Hai: ba giây đầu lan man, không nêu thẳng nỗi đau của khách nên bị lướt qua ngay.

3. Thiếu kịch bản | chốt đơn rõ ràng
Ba: cuối video không có ưu đãi hoặc lời kêu gọi hành động cụ thể nên khách xem xong rồi quên.

Công thức đúng | Nội dung + Đúng tệp
Muốn ra đơn bền vững, bảy mươi phần trăm thắng lợi nằm ở kịch bản nội dung chạm đúng nhu cầu.

Cần tối ưu Marketing? | Nhắn ngay MediaTop! @logo
Bạn đang gặp khó ở khâu nào? Bình luận bên dưới hoặc nhắn ngay cho MediaTop để được tư vấn chiến lược nhé!
```

---

### LOẠI 2: PHIM HOẠT HÌNH ANIME 3D (`Anime` — Kể chuyện, Hội thoại, Tình huống đời sống, Cổ tích)

#### Giải thích cú pháp từng dòng:
- `TÊN:` Tên phim (sẽ tự động in lên ảnh bìa).
- `NHẠC:` Nhạc nền (`nhẹ`, `ấm áp`, `buồn`, `vui`...).
- `VAI:` Khai báo nhân vật bằng tên nghề hoặc mô tả ngoại hình — máy tự ghép nhân vật 3D! Ví dụ: `VAI: Nam = nhân viên văn phòng áo sơ mi xanh; Sếp = giám đốc đeo kính; Mẹ = mẹ quê`.
- `CẢNH:` Mở bối cảnh mới. Hỗ trợ **chia đôi màn hình** bằng dấu `+` (ví dụ gọi điện hai nơi: `CẢNH: văn phòng, đêm + bếp nhà quê | Nam, Mẹ`).
- `[Tên: cử chỉ, nét mặt]` Giao hành động không lời (ví dụ: `[Nam: gọi điện, cười]`, `[Nam: làm việc, mệt]`, `[Nam: ôm]`).
- `Tên (nét mặt, cầm đồ vật): Lời thoại` Nhân vật nói chuyện, máy tự nhép miệng và đổi góc máy quay cận/trung/toàn.
- `KỂ:` Giọng người dẫn chuyện.
- `BẢNG:` Vẽ bảng tính toán thu chi/con số minh họa ngay trên màn hình.
- `KẾT:` Màn hình kết thúc đúc kết thông điệp (`Dòng 1 | Dòng 2 | Câu hỏi tương tác`).
- *(Mẹo: Trang Anime còn nhận cả đoạn văn/truyện chữ thông thường không cần định dạng, máy sẽ tự chia cảnh và chọn góc quay!)*

#### 📋 Câu lệnh mẫu copy dán vào ChatGPT (Loại Anime 3D):
```text
Hãy viết kịch bản phim hoạt hình Anime 3D ngắn (khoảng 60 giây) theo ĐÚNG cú pháp máy dựng dưới đây về chủ đề: [ĐIỀN CÂU CHUYỆN / CHỦ ĐỀ CỦA BẠN].

Quy tắc cú pháp bắt buộc:
- Chỉ dùng các lệnh đầu dòng: TÊN:, NHẠC:, VAI:, CẢNH:, KỂ:, BẢNG:, KẾT:, hành động [Tên: cử chỉ], và lời thoại "Tên (cảm xúc): lời nói".
- Cảm xúc trong ngoặc chọn các từ đơn giản: cười, buồn, ấm áp, lo, giận, ngạc nhiên, mệt, nghiêm.
- Cử chỉ thông dụng: gọi điện, làm việc, đi, vẫy tay, ôm, ăn, thở dài, che miệng, chỉ tay.
- Trả kịch bản trong một khối ``` duy nhất theo đúng mẫu sau:

TÊN: Cuộc gọi lúc mười giờ đêm
NHẠC: nhẹ
VAI: Minh = nhân viên văn phòng trẻ; Mẹ = mẹ quê

CẢNH: văn phòng, đêm | Minh
[Minh: làm việc, mệt]
KỂ: Mười giờ đêm tại công ty, cả tầng văn phòng chỉ còn mỗi chiếc đèn bàn của tôi sáng.
[Minh: thở dài, buồn]
KỂ: Dự án đầu tiên làm trưởng nhóm, sửa đi sửa lại đến lần thứ bảy vẫn chưa được duyệt.

CẢNH: văn phòng, đêm + bếp nhà quê | Minh, Mẹ
[Minh: gọi điện, cười]
[Mẹ: gọi điện]
Mẹ (ấm áp): Ngủ chưa con? Nay làm có mệt không?
Minh (cười): Con chuẩn bị ngủ rồi mẹ ạ. Việc trên công ty nhàn lắm!
KỂ: Mẹ im lặng vài giây.
Mẹ (ấm áp): Nhàn mà giờ này mẹ vẫn nghe tiếng gõ bàn phím lạch cạch thế kia?

CẢNH: văn phòng, đêm | Minh
[Minh: cười]
KỂ: Hóa ra câu nói dối nào của con cái, bố mẹ cũng đều nghe thấu.

KẾT: Dù ngoài kia vất vả thế nào, | vẫn có người chờ bạn về nhà. | Lần cuối bạn gọi về cho mẹ là khi nào?
```

---

### LOẠI 3: PHIM NGẮN KỊCH TÍNH (`Kịch tính` — Tổng tài, Trọng sinh, Drama lật kèo)

#### Giải thích cú pháp đặc trưng:
- `CÓ: Vy (nằm)` — Nhân vật có mặt sẵn trong cảnh với tư thế.
- `VÀO: Phong` — Nhân vật bước vào cảnh tạo cao trào.
- `KỂ (Vy): ...` — Lời độc thoại nội tâm của nhân vật chính.
- `* Vy tát Linh` — Hiệu ứng hành động kịch tính + âm thanh.
- `XOÁY: 3 NĂM TRƯỚC` — Hiệu ứng chuyển cảnh xuyên không / quay ngược thời gian.
- `CHỮ: NGÀY ĐÁM CƯỚI` — Chữ chuyển cảnh đập lớn giữa màn hình.

#### 📋 Câu lệnh mẫu copy dán vào ChatGPT (Loại Kịch tính):
```text
Hãy viết kịch bản phim ngắn kịch tính nhịp nhanh, gay cấn (45–60 giây, có nút thắt lật kèo) theo ĐÚNG cú pháp phần mềm dưới đây.
Ý tưởng cốt truyện: [ĐIỀN CỐT TRUYỆN DRAMA / TỔNG TÀI / TRỌNG SINH CỦA BẠN].

Trả kết quả trong một khối ``` theo đúng mẫu cú pháp sau:

TÊN: Trọng Sinh Trước Ngày Ký Hợp Đồng
NHẠC: tram_lang
VAI: Vy = nữ chính thông minh; Khang = đối tác phản bội; Phong = tổng tài

CẢNH: phòng họp
KỂ (Vy): Kiếp trước, tôi tin lời hắn mà đặt bút ký bản hợp đồng nhượng toàn bộ thương hiệu tâm huyết.
Khang (cười, đưa tay): Ký nhanh đi em, anh đã chuẩn bị sẵn lễ mừng công rồi!
Vy (lạnh): Bản hợp đồng phụ lục trang số tám, anh tưởng tôi chưa đọc sao?
Khang (sốc): Em... sao em biết chuyện đó?!
* Vy tát Khang
Vy (giận, chỉ tay): Từ hôm nay, toàn bộ dự án này chấm dứt với công ty các người!
VÀO: Phong
Phong (lạnh, đút túi): Cô ấy không ký với anh, vì MediaTop đã độc quyền đầu tư gấp ba lần.
Khang (sốc): Chủ tịch Phong?!
Phong (vênh): Đi thôi, buổi họp báo của chúng ta sắp bắt đầu rồi.
KẾT: Nhìn thấu lòng người, | lật ngược ván cờ! | Xem tiếp tập 2
```

---

### LOẠI 4: PHIM KỂ CHUYỆN NGƯỜI QUE (`Kể chuyện` — Storytelling kết hợp Kiến thức Viral)

Đây là dòng video cực dễ lên xu hướng nhờ công thức **Câu chuyện cảm xúc + Khung bảng biểu/con số trực quan + Phụ đề chạy từng chữ**.

#### Các lệnh đồ họa đặc biệt trong kịch bản Kể chuyện:
- `CẬN: <tên đồ vật>` — Máy quay tự phóng cận cảnh vào đồ vật được nhắc tới.
- `BẢNG: Tiêu đề bảng` kèm các dòng `+ Mục = Giá trị` — Máy tự vẽ bảng và zoom theo từng dòng giọng đọc.
- `DANH SÁCH: Tiêu đề` kèm `+ ✗ Điều cần tránh` hoặc `+ ✓ Điều nên làm` + `DẤU: Lời nhắc đóng dấu đỏ`.
- `THẺ: Dòng 1 | Dòng 2 | Dòng 3` — Thẻ thông tin cảnh báo/kiến thức nổi bật.
- `HÓA ĐƠN: Tiêu đề` — Máy in đẩy tờ hóa đơn từng khoản cộng/trừ và tự khoanh đỏ khoản tốn tiền nhất.
- Cuối kịch bản có thể kèm `CHỮ BÌA:`, `BÀI FACEBOOK:`, `BÀI TIKTOK:`, `BÀI YOUTUBE:` để phần mềm đóng gói trọn bộ bài đăng cho bạn.

#### 📋 Câu lệnh mẫu copy dán vào ChatGPT (Loại Kể chuyện người que):
```text
Hãy viết kịch bản phim hoạt hình người que kể chuyện xen kẽ kiến thức hữu ích (công thức 30% hài hước đời thường, 30% kiến thức con số thực tế, 40% cảm xúc) về chủ đề: [ĐIỀN CHỦ ĐỀ CỦA BẠN].

Sử dụng đúng các từ khóa điều khiển máy quay và bảng biểu như mẫu dưới đây (TÊN:, NHẠC:, CẢNH:, CẬN:, BẢNG:, THẺ:, DANH SÁCH:, DẤU:, KỂ:, KẾT:, CHỮ BÌA:) và đặt trong một khối ``` duy nhất:

TÊN: Mở quán cà phê 300 triệu, đóng cửa sau 3 tháng
NHẠC: tươi

CẢNH: quán cà phê | Nam, Bạn
Nam (cười): Ba trăm triệu tiết kiệm năm năm, tao dồn hết mở quán này đấy!
Bạn (lo): Mày đã tính tiền mặt bằng với chi phí vận hành tháng đầu chưa?

BẢNG: 300 triệu bay màu thế nào?
KỂ: Lúc chưa mở thì tính toàn tiền lãi, lúc mở ra mới thấm từng khoản.
+ Cọc mặt bằng 6 tháng = -120 triệu
+ Sửa quán, bàn ghế, máy pha = -150 triệu
KỂ: Chưa kịp bán ly cà phê nào đã bay mất hai trăm bảy mươi triệu.
+ Vốn dự phòng còn lại = 30 triệu
KỂ: Vốn xoay vòng chỉ còn đúng ba mươi triệu để gồng.

DANH SÁCH: 3 nguyên tắc sống còn khi mở quán
+ ✗ Đừng dồn quá 50% vốn vào sửa sang mặt bằng
+ ✓ Giữ ít nhất 6 tháng chi phí duy trì
+ ✓ Có kế hoạch Marketing kéo khách ngay tuần đầu
KỂ: Đừng dồn hết tiền vào trang trí. Phải giữ quỹ dự phòng ít nhất sáu tháng và làm Marketing kéo khách ngay từ đầu.
DẤU: Tính kỹ trước khi xuống tiền
KỂ: Đam mê thôi chưa đủ, phải tính kỹ dòng tiền trước khi làm.

KẾT: Khởi nghiệp bằng đam mê, | giữ nghiệp bằng con số. | Bạn từng mất học phí khởi nghiệp bao nhiêu?
CHỮ BÌA: Cầm 300 triệu mở quán | 3 tháng đóng cửa!
```

---

## PHẦN 3: MẸO XỬ LÝ NHANH KHI DÙNG

1. **Sửa từ tiếng nước ngoài / viết tắt để máy đọc chuẩn tiếng Việt:**
   - Trong kịch bản hoặc trong file `engine/phat_am.json` (hoặc mục *Từ điển đọc* trên Web Đám Mây), bạn có thể thêm từ viết tắt và cách đọc phiên âm tiếng Việt (ví dụ: `"MediaTop": "Mê đi a Tóp"`, `"Marketing": "Ma két tinh"`, `"TikTok": "Tích Tốc"`).
2. **Lần dựng đầu tiên bằng giọng đọc thật trên máy tính:**
   - Lần đầu tiên bấm dựng với `VieNeu-TTS`, máy sẽ tự tải bộ mô hình giọng nói tiếng Việt về bộ nhớ đệm của máy (mất khoảng 1–2 phút ở lần đầu). Từ video thứ hai trở đi máy dùng ngay mô hình có sẵn trên ổ cứng nên chạy rất nhanh.
3. **Thay đổi Hotline xuất hiện cuối video Vẽ tay:**
   - Trên trang Web Đám Mây (`/`), bạn chỉ cần gõ số Hotline/Zalo của MediaTop vào ô **Hotline** (trình duyệt sẽ tự nhớ cho các lần sau; nếu để trống sẽ chỉ hiện logo **MediaTop** và lời kêu gọi nhắn tin gọn đẹp).
