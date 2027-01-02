# Kênh đồ chơi xếp gạch: bàn giao

## Chủ kênh muốn gì
- Trả lời bằng tiếng Việt, xưng "tao/mày", câu ngắn, chữ đơn giản. Giờ Việt Nam (UTC+7).
- Kênh mới: stop motion người đồ chơi xếp gạch, hài, không lời thoại, nhắm người xem quốc tế. Tách riêng khỏi Study with Cott.
- Nhân vật: anh chàng đi làm (sơ mi xanh nhạt, cà vạt cam, quần xanh, tóc rẽ ngôi). Chủ kênh đã bảo làm "trông người lớn hơn".
- Không dùng tên LEGO, không chép dáng minifigure (đã đăng ký nhãn hiệu). Thiết kế riêng.
- Đang không tiện nghe tiếng thì gửi thêm bản không tiếng.
- Chủ kênh ghét lỗi xuyên hình (vật đâm vào nhau, trượt chân): đo từng khung trước khi gửi, rồi tự coi khung hình.
- Không tự chạy nhiều agent nếu chủ kênh không bảo.

## Đang có gì
- `mau.py`: dựng nhân vật và bếp (hình mẫu). `python mau.py ra.png ti=100 mau=32 tho=3`
- `phim.py`: phim hài "Cà phê" 16 giây, 12 hình/giây, 192 khung. `python phim.py thu_muc ti=50 mau=12 tho=1 [khung=0,3,6]`; `do=1` chỉ đo va chạm, không dựng.
- `am_phim.py`: tiếng cho phim (nhạc cụ thu mẫu + tiếng thu thật trong robot-hoc-bai/phim_ngan/tieng). `python am_phim.py ra.wav`
- Ghép: `ffmpeg -framerate 12 -i thu_muc/%04d.png -i ra.wav -r 24 -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -shortest phim.mp4`

## Truyện "Cà phê"
Với lấy ly, quẹt ngã, đổ. Hoảng, ngó trái phải. Hua tay cho cà phê bay ngược về ly. Gật gù tự hào, rớt đầu xuống bàn. Thân mò tìm đầu, đầu nhìn máy quay.

## Tình trạng
- Đã gửi chủ kênh bản mờ 540x960 có tiếng và không tiếng. Chưa có phản hồi "buồn cười không".
- Còn phải coi: lần đo cuối (trước chỉnh cuối) thấy tay trái chạm thân ở khung 33 và cà phê chạm miệng ly khung 39-41; đã chỉnh, chưa đo lại. Đoạn cà phê bay về ly hơi nhỏ trên điện thoại. Chưa ai coi chạy liên tục hay nghe tiếng ở phía Claude.
- Dựng chậm: khoảng 17 giây/khung mỗi tiến trình, chạy 3 tiến trình song song (cách 3 khung), cả phim khoảng 55 phút. Lệnh nền phải đặt timeout 7200000.

## Máy mới cần
Python 3.13, `pip install bpy==5.3.1 numpy scipy pillow mido`; ffmpeg, fluidsynth, musescore-general-soundfont (apt).
