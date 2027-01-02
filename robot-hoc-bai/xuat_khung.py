import bpy,sys,os,time
a=sys.argv; bpy.ops.wm.open_mainfile(filepath=a[1]); s=bpy.context.scene; r=s.render; out=a[2]; os.makedirs(out,exist_ok=True); r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.use_persistent_data=True; r.resolution_percentage=float(a[4]).__int__(); s.cycles.samples=int(a[5]); s.camera=bpy.data.objects[a[3]]; s.view_settings.exposure+=s.camera.get("phoi_sang",0); c=s.cycles; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.seed=1
r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position="START"
for f in eval(a[6]):
    p=f"{out}/{f:04d}.png"
    if os.path.exists(p): continue
    t=time.time(); s.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); print("KHUNG",f,round(time.time()-t,1),flush=True)
