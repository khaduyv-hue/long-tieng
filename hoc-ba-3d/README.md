# Học bá 3D (study with me)

Mở `hoc-ba.blend` bằng Blender 5.3. Có sẵn 10 camera và vòng lặp 8 giây (192 khung, 24 fps).

Xuất video bằng card màn hình (cần `pip install bpy` trên Python 3.13):

    python render_loop.py hoc-ba.blend Cam1_ChinhDien khung 100 96 1 gpu
    ffmpeg -framerate 24 -i khung/%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p vong-lap.mp4

Hoặc trong Blender: chọn camera, Render > Render Animation.

Đổi nhân vật:
- `character.py`: gương mặt, dáng người
- `head.py`: tóc, kính, lông mày
- `build_character.py`: tư thế, quần áo
- `room.py`: phòng, đèn, camera
- `animate.py`: chuyển động

Dựng lại: `python build_character.py nv.blend` rồi `python room.py nv.blend hoc-ba.blend`
(cần dữ liệu từ github.com/makehumancommunity/mpfb2, chỉ đường bằng biến `MH_DATA`).

Nguồn: cơ thể và da của MakeHuman (CC0), phông Caveat và Patrick Hand (OFL).

## Cảnh nghỉ

`hoc-ba-nghi.blend`: nhân vật đứng, 5 cảnh, mỗi cảnh 96 khung (24 fps):

| Camera | Khung |
|---|---|
| Nghi1_VuonVai (hoặc Nghi1_Sau) | 1–96 |
| Nghi2_DungDay | 201–296 |
| Nghi3_DiLayNuoc | 401–496 |
| Nghi4_UongNuoc | 601–696 |
| Nghi5_GheTrong | 801–896 |

Dựng lại: `DUNG=1 python build_character.py dung.blend 60000`, rồi `python room.py dung.blend hoc-ba-nghi.blend`. Động tác nằm trong `nghi.py`.
Thế cầm bút nằm trong `cam_but.json` (giải bằng `giai_cam_but.py`). Nét mực hiện dần theo ngòi bút, hết vòng 8 giây thì xoá, nên khi dựng video hãy đổi góc ở chỗ nối vòng.
