# Tập "Tiệm sửa đồng hồ" (video dài 2 giờ, dự kiến 14/1/2027)

Cót học trong một tiệm sửa đồng hồ ấm áp. Bên cạnh là chiếc đồng hồ cũ đã hỏng. Mỗi phiên học xong, giờ nghỉ Cót lắp thêm một bộ phận; hết video đồng hồ chạy lại và đổ 9 tiếng chuông.
Người xem: người Mỹ, chữ trên hình tiếng Anh. Giờ trong phim: 7:00 PM -> 9:00 PM.

## Quy ước chung (mọi phần phải theo)
- Toạ độ: L(x,y,z) = vị trí vật "Goc" + (x,y,z), như mai_nha.py. Máy quay đứng phía +y nhìn về -y nên +x nằm bên TRÁI hình. Cót cao khoảng .21. Mặt bàn thợ = z 0. Bàn học (cuốn sách đỏ) và ghế của Cót giữ nguyên chỗ cũ.
- Bàn thợ gỗ: x -.95..+.95, y -.50..+.50. Tường sau ở y=-.60, treo nhiều đồng hồ nhỏ.
- Đồng hồ chính (ĐHC), kiểu để bàn vỏ gỗ, mặt trước nhìn về +y: tâm đáy (-.30,-.06,0), rộng .20 (x), sâu .10 (y), cao .27. Mặt trước ở y=-.01. Tâm mặt số (-.30,-.01,.165), bán kính .062. Khoang quả lắc: z .020-.088, rộng .11. Lỗ lên dây cót: (-.30,-.008,.135). Chỗ Cót đứng sửa: quanh (-.27..-.20, .075..0.11).
- Trạng thái tt của ĐHC: 0 vỏ rỗng, linh kiện nằm trên bàn; 1 thêm bánh răng đồng; 2 thêm mặt số (vành số, hở giữa thấy bánh răng); 3 thêm kim; 4 thêm quả lắc, đang chạy (bánh răng quay, lắc chu kỳ 2 giây, kim 9:00 lúc kết). Phiên học p (0..3) dùng tt=p. Vật thuộc trạng thái nào thì đặt tên "DHC_<n>_..." (hiện khi tt>=n); linh kiện chưa lắp nằm trên bàn "ROI_<n>_..." (hiện khi tt<n). ĐHC vỏ: "DHC_0_...".
- Con lắc, bánh răng nền: chu kỳ là ước của 192 khung (lắc 48 khung), khung/giây 24, mọi vòng lặp 192 khung.
- Đồng hồ treo tường chính (mặt số lớn, tâm "TuongC", bán kính "TuongR" ghi vào scene như ThapC/ThapR của mai_nha.py): để trống kim, kim vẽ lúc ghép (lop_2d.kim_dong_ho) chạy đúng giờ thật.

## Cảnh
| Mã | Loại (robot.py) | Nội dung |
|---|---|---|
| G1..G5 | hoc (dien) | 5 góc học: rộng, gần, từ trên, sau lưng, từ phía đồng hồ. Nền dựng 4 bản tt=0..3 |
| N_vaytay | vaytay | chào đầu video (tt=0) |
| N_daycot | daycot | tự lên dây cót đầu video (tt=0) |
| N_banhrang | banhrang | nghỉ 1: cầm bánh răng đồng đặt vào vỏ (tt 0->1) |
| N_matso | matso | nghỉ 2: ốp mặt số rồi lau (tt 1->2) |
| N_kim | kim | nghỉ 3: gắn kim (tt 2->3) |
| N_quaylac | quaylac | nghỉ 4: treo quả lắc, vặn chìa, đồng hồ chạy (tt 3->4) |
| T | ngamdh | phần còn lại của giờ nghỉ + mở đầu + kết: Cót đứng ngắm đồng hồ, lặp vòng. Nền 4 bản tt=0..4; tt=4 có quả lắc chạy |
| N_vui | vui | kết: đồng hồ đổ chuông, Cót nhún nhảy mừng |

Dòng thời gian giống tập Giao thừa (ghep_gt.py): 0 mở đầu, 56 tên, 62 phiên 1, mỗi phiên 1500+300 giây, 7262 = 9:00 PM đồng hồ đổ chuông, 7342 hết.

## Chia tệp (mỗi người chỉ sửa tệp của mình)
- A bối cảnh: tiem_dong_ho/tiem.py (dung(tt,canh)), tiem_dong_ho/dung_tiem.py (dựng khung)
- B cử động: canh_nghi.py + danh sách loại cảnh trong robot.py
- C âm thanh: tiem_dong_ho/am_tiem.py, tiem_dong_ho/tieng/ (mẫu thu CC0)
- D ghép: tiem_dong_ho/ghep_tiem.py
- E trang phục + bìa: trang_phuc.py (bộ "tho"), kenh/bia_video_3*, kenh/dang_video_3.txt

## Luật của chủ kênh
- KHÔNG có tiếng viết/bút chì. Giữ tiếng xung quanh. Tiếng tích tắc phải rất êm, xa, không gây mệt.
- Âm thanh không được giống AI: nhạc cụ thu mẫu, tiếng động thu thật.
- Không chớp hình: đèn không lập loè nhanh. Tay, khăn, đồ cầm không được xuyên qua thân, mặt, đồ vật; vật không được tự hiện/biến mất trước mắt người xem.
