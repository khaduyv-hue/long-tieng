import bpy,sys,math,random; from mathutils import Vector as V
# avt.py ra.png px mau kieu(trang|phong) lens tz tx
a=sys.argv; bpy.ops.wm.open_mainfile(filepath='rb/b/vaytay.blend'); s=bpy.context.scene; r=s.render; W=V((.62,-.62,.7452)); s.frame_set(60); rg=random.Random(4); S=s.collection
def em(n,c,k): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=k; o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0],o.inputs[0]); return m
def pb(n,c,ro,e=0): m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=ro; b.inputs["Emission Color"].default_value=(.8,.88,1,1); b.inputs["Emission Strength"].default_value=e; return m
tx=float(a[7]); tz=float(a[6]); p=W+V((-.135,.640,.150)); t=W+V((tx,.190,tz)); c=bpy.data.cameras.new("K"); o=bpy.data.objects.new("K",c); S.objects.link(o); o.location=p; q=(t-p).to_track_quat("-Z","Y"); o.rotation_euler=q.to_euler(); c.lens=float(a[5]); c.clip_start=.005; c.dof.use_dof=True; c.dof.aperture_fstop=11; c.dof.focus_distance=(W+V((-.045,.23,.15))-p).length; s.camera=o
# tuyết đọng trên đầu
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); H=bpy.data.objects["DauXoay"]; hd=max((x for x in H.children if x.type=="MESH"),key=lambda x:x.dimensions.x*x.dimensions.y*x.dimensions.z); inv=hd.matrix_world.inverted(); vs=[];ix={}; NR,NA=34,180; d=(H.matrix_world.to_3x3()@V((0,0,-1))).normalized()
for i in range(NR+1):
    for j in range(NA):
        an=2*math.pi*j/NA; R=.0305+.0030*math.sin(3*an+1)+.0022*math.sin(5*an+2)+.0014*math.sin(8*an); u=i/NR; x=R*u*math.cos(an)/.86; y=R*u*math.sin(an); ok,h,n,_=hd.ray_cast(inv@(H.matrix_world@V((x,y,.12))),(inv.to_3x3()@d).normalized())
        if not ok: h=inv@vs[-1] if vs else h
        g=(1-u**3.2)**.5; ix[i,j]=len(vs); vs.append(hd.matrix_world@h-d*(-.0012+.0098*g*(1+.07*math.sin(x*240)+.06*math.sin(y*290+1))))
fs=[(ix[i,j],ix[i+1,j],ix[i+1,(j+1)%NA],ix[i,(j+1)%NA]) for i in range(NR) for j in range(NA)]; me=bpy.data.meshes.new("Mu"); me.from_pydata(vs,[],fs); me.polygons.foreach_set("use_smooth",[True]*len(fs)); me.materials.append(pb("TuyetMu",(.86,.90,.96),.7,.10)); S.objects.link(bpy.data.objects.new("Mu",me)); print("mu",len(vs),hd.name)
fw=q@V((0,0,-1)); up=q@V((0,1,0)); rt=q@V((1,0,0))
if a[4]=="trang":
    for o_ in list(bpy.data.objects):
        if o_.name.split('.')[0] in("TuyetRoi","BanSach","VoNho","DenDe","BongDe"): o_.hide_render=True
    def disc(z,R,cx,cy,m,n=128):
        o0=p+fw*z+rt*cx+up*cy; me=bpy.data.meshes.new("Dia"); me.from_pydata([o0+(rt*math.cos(2*math.pi*i/n)+up*math.sin(2*math.pi*i/n))*R for i in range(n)],[],[list(range(n))]); me.materials.append(m); x=bpy.data.objects.new("Dia",me); S.objects.link(x); x.visible_shadow=False; x.visible_diffuse=False
    disc(.522,.8,0,0,em("Troi",(.020,.045,.135),1.)); disc(.520,.090,.0,.010,em("Quang",(.060,.085,.17),1.)); disc(.518,.074,.0,.010,em("Trang",(1.,.40,.055),1.15))
    fl=em("Bong",(.85,.92,1.),1.1)
    for i in range(60):
        z=rg.uniform(.505,.514); x,y=rg.uniform(-.19,.19)*z,rg.uniform(-.19,.19)*z; 
        if y<-.055: continue
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rg.uniform(.0009,.0024),location=p+fw*z+rt*x+up*y,segments=16,ring_count=8); bpy.context.object.data.materials.append(fl)

if a[4]=="trang":
    for x,y,R in ((-.052,.050,.0030),(.058,-.020,.0026),(-.060,-.022,.0034),(.050,.058,.0024)): bpy.ops.mesh.primitive_uv_sphere_add(radius=R,location=p+fw*.36+rt*x+up*y); bpy.context.object.data.materials.append(fl)
s.view_settings.exposure+=.45; r.resolution_x=r.resolution_y=int(a[2]); r.resolution_percentage=100; s.cycles.samples=int(a[3]); r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.filepath=a[1]; bpy.ops.render.render(write_still=True)
