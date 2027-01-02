# Ghi chú của B (cử động Cót)
Blend: /tmp/claude-0/s/719997967524/scratchpad/rb/b/<loại>.blend, kèm <loại>.json (giờ sự kiện, giây tính từ đầu cảnh; khung = giây*24+1). C nên ĐỌC json, số dưới đây có thể xê dịch.
## Chỗ đứng (toạ độ L)
- Cót đứng bên PHẢI HÌNH của đồng hồ (x âm hơn), để không che mặt số lúc lắp. Lấy đồ ở x -.29..-.19, y .045..+.07 rồi lùi 4-5 bước tới (-.36..-.385, .045..+.055) để lắp, cuối cảnh lùi về (-.392,.078) và quay ra máy.
- ngamdh và khung đầu của vui: (-.392,.078), góc -90 độ; đầu đung đưa giữa đồng hồ và phía người xem để thấy mặt. A cần chừa trống x -.47..-.18, y .00..+.17.
- Máy N_ (đã đổi trong tiem.py): từ (.05,.71,.18) nhìn (-.264,.02,.120), ống kính 49, để thấy mặt Cót 3/4 lúc nhặt, lúc bưng (Cót ngó ra máy khoe món) và lúc xong. Biến MAY trong canh_nghi.py phải khớp vị trí máy này.
- CAM_* là con của Goc, xoay bằng quaternion. quaylac có 2 món: CAM_quaylac và CAM_chia. scene["TD_chay"]=145 (giây 6.0) trong quaylac.
## Sự kiện (giây, chép tự động từ json; json là chuẩn)
- **banhrang**: buoc (bàn chân đặt xuống) 2.10 2.45 2.80 3.15 6.11 6.51 6.90; cam (tay chạm món) 1.08; lay (nhấc lên) 1.28; dat (đặt/gắn vào đồng hồ) 4.02; day (ấn khít) 4.98; quay (khẩy bánh răng: bắt đầu, dừng hẳn) 5.10 7.00; gat (gật đầu) 7.10 7.50; chop (chớp mắt) 0.50 2.20 4.30 6.40 7.75
- **matso**: buoc (bàn chân đặt xuống) 2.20 2.55 2.90 3.25 6.67 7.03 7.40; cam (tay chạm món) 1.12; lay (nhấc lên) 1.32; dat (đặt/gắn vào đồng hồ) 4.00; day (ấn khít) 4.86; chinh (chỉnh nhẹ) 4.95 5.18; lau (lau tròn: bắt đầu, giữa, xong) 5.42 6.05 6.46; chop (chớp mắt) 0.50 2.40 4.05 6.65 7.80
- **kim**: buoc (bàn chân đặt xuống) 1.86 2.17 2.48 2.79 3.10 5.88 6.32 6.75; cam (tay chạm món) 1.05; lay (nhấc lên) 1.20; dat (đặt/gắn vào đồng hồ) 4.22; chinh (chỉnh nhẹ) 4.45 4.82; nhon (nhún chân) 6.93 7.29; chop (chớp mắt) 0.45 2.30 3.55 5.50 7.65
- **quaylac**: buoc (bàn chân đặt xuống) 1.79 2.08 2.37 2.66 2.95 3.96 4.18 6.72 7.10; cam (tay chạm món) 1.08; lay (nhấc lên) 1.25; dat (đặt/gắn vào đồng hồ) 3.68; cam_chia (cắm chìa) 4.34; van (mỗi vòng vặn (kéo .38 s)) 4.50 5.08 5.66; chay (quả lắc bắt đầu lắc) 6.00; chop (chớp mắt) 0.45 2.30 3.85 5.50 7.05
- **ngamdh**: chop (chớp mắt) 1.70 5.30
- **vui**: buoc (bàn chân đặt xuống) 1.45 1.75 2.05; chuong (tiếng chuông đầu) 0.36; giat (giật mình) 0.42; nhay (chạm đất sau mỗi cú nhảy) 2.67 3.15 3.63 4.11; vo (hai tay chạm nhau) 4.62 4.94 5.26; vay (vẫy: bắt đầu, xong) 5.95 6.95; chop (chớp mắt) 1.50 3.20 7.40
