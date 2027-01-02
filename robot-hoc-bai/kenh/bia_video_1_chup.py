import bpy; from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath="rb/b/dien.blend"); s=bpy.context.scene; r=s.render; W=V((.62,-.62,.7452)); s.frame_set(125)
print("CAY",[o.name for o in s.objects if any(k in o.name.lower() for k in("cay","chau","la.","xanh"))][:20])
for o in s.objects:
    if o.name.lower().startswith(("cay","chau")):
        for q in [o,*o.children_recursive]: q.hide_render=True
c=bpy.data.cameras.new("K"); o=bpy.data.objects.new("K",c); s.collection.objects.link(o); s.camera=o; c.clip_start=.005; c.dof.use_dof=True
p,t=W+V((-.12,.95,.135)),W+V((.078,0,.158)); o.location=p; o.rotation_euler=(t-p).to_track_quat("-Z","Y").to_euler(); c.lens=80; c.dof.aperture_fstop=5; c.dof.focus_distance=(W+V((0,.04,.146))-p).length; s.view_settings.exposure+=.6
r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100; s.cycles.samples=36; s.cycles.use_denoising=True; r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.filepath="bia/v1_nen.png"; bpy.ops.render.render(write_still=True)
