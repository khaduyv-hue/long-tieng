"""Xuất chuỗi ảnh vòng lặp: render_loop.py canh.blend camera thư_mục [%cỡ] [mẫu] [bước khung] [gpu]. Chạy lại sẽ làm tiếp chỗ dở."""
import sys,os,bpy; a=sys.argv; bpy.ops.wm.open_mainfile(filepath=a[1]); s=bpy.context.scene; s.camera=bpy.data.objects[a[2]]
s.render.resolution_percentage=int(a[4]) if len(a)>4 else 100; s.cycles.samples=int(a[5]) if len(a)>5 else 96; st=int(a[6]) if len(a)>6 else 1; s.render.use_persistent_data=True
if "gpu" in a:
    p=bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX","CUDA","HIP","METAL","ONEAPI"):
        try: p.compute_device_type=t; p.get_devices(); s.cycles.device="GPU"; [setattr(d,"use",True) for d in p.devices]; break
        except Exception: pass
os.makedirs(a[3],exist_ok=True)
for i,f in enumerate(range(1,s.frame_end+1,st)):
    q=f"{a[3]}/{i:04d}.png"
    if os.path.exists(q): continue
    s.frame_set(f); s.render.filepath=q; bpy.ops.render.render(write_still=True)
