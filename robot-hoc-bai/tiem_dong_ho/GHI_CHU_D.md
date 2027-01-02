# Ghi chú của D (ghép hình)
- Lịch cảnh: import ghep_tiem rồi đọc DS (đầu, cuối, cảnh, kiểu, phiên, trạng thái) và LOI (bong bóng). import an toàn, không cần tham số.
- Kết: N_vui bắt đầu đúng TM=7262 (một lần 8 giây), nên tiếng chuông đầu = 7262 + chuong trong vui.json (.36). Sau đó T tới hết (7342), mờ đen 2.5 giây cuối.
- Mỗi cảnh chồng mờ .8 giây đầu. Cảnh T luôn bắt đầu từ khung 1; quả lắc chu kỳ 48 khung không lệch nhịp qua các đoạn từ lúc nó chạy.
- Chữ hiện: "Focus" giây .3-3.3 đầu phiên; "Break time" .3-4.1 đầu giờ nghỉ; "The gears are in"... giây 9.2-15.6 của giờ nghỉ.
- THU/<cảnh>: cần nen_<tt>.png đủ trạng thái dùng (G: 0-3, T: 0-4, N_banhrang 0, N_matso 1, N_kim 2, N_quaylac 3, N_vui 4), v/0001..0192.png, tt.json (vung số chẵn). Nếu vùng Cót che lên phần đồng hồ/món đồ đổi theo trạng thái thì tôi tự bù theo chênh lệch hai nền; chắc nhất là dựng thêm v_<tt>/ cho trạng thái đó, tôi sẽ tự dùng.
- Tuyết ngoài cửa sổ tôi vẽ (kênh R của mat.png = kính, đã trừ khung cửa và đồ che phía trước): cảnh dựng đừng có tuyết đang rơi đứng yên.
- Tự bù trạng thái: khung 1 của v/ phải CÙNG dáng với nen_<tt> (nen dựng ở khung 1), tôi lấy khung 1 làm mốc để biết chỗ nào Cót che.
