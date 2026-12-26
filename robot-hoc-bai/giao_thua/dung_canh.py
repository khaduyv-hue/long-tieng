"""Dựng 1 cảnh: nền nét 1 lần + 192 khung chỉ vùng Cót cử động + mặt nạ trời/mặt đồng hồ + (nếu cần) bản hắt sáng pháo hoa.
python dung_canh.py canh.blend loai cam thu_muc [phao] [chi=nen,mat,vung,sang] [khung=1,60]"""
import bpy,sys,os,json,time,numpy as np; G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,G)
from mathutils import Vector as V; from bpy_extras.object_utils import world_to_camera_view as wc; import mai_nha
a=sys.argv; out=a[4]; os.makedirs(out+"/v",exist_ok=True); PHAO="phao" in a; op=dict(x.split("=") for x in a if "=" in x); chi=op.get("chi","nen,mat,vung,sang").split(","); FR=[int(x) for x in op["khung"].split(",")] if "khung" in op else range(1,193)
bpy.ops.wm.open_mainfile(filepath=a[1]); s=mai_nha.dung("len",None,0,True,a[2]); s.camera=cam=bpy.data.objects[a[3]]; r=s.render; c=s.cycles; D=bpy.data.objects
c.transparent_max_bounces=24; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.seed=1; c.use_denoising=True; r.use_persistent_data=True; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.use_motion_blur=False
W,H=1920,1080
if "doc" in op:                                                          # khung dọc 1080x1920 cho Shorts: doc=máy(3),nhìn tới(3),ống kính,khẩu,điểm nét(3)
    W,H=1080,1920; q=list(map(float,op["doc"].split(","))); L0=D["Goc"].location-V((0,0,D["Goc"].location.z))+V((0,0,D["M7_Nghi"].location.z-.170)); k=bpy.data.cameras.new("Doc"); cam=D.new("Doc",k); s.collection.objects.link(cam); s.camera=cam; p,t,f=[L0+V(q[i:j]) for i,j in((0,3),(3,6),(8,11))]
    k.lens=q[6]; k.clip_start=.005; k.dof.use_dof=True; k.dof.aperture_fstop=q[7]; k.dof.focus_distance=(f-p).length; cam.location=p; cam.rotation_euler=(t-p).to_track_quat("-Z","Y").to_euler(); r.resolution_x,r.resolution_y=W,H; bpy.context.view_layer.update()
px=lambda p:[round(q,2) for q in (lambda v:(v.x*W,(1-v.y)*H))(wc(s,cam,V(p)))]; vl=bpy.context.view_layer
# vùng cử động: hộp bao các vật có hộp bao đổi theo thời gian
goc=D["Goc"]; con=[o for o in goc.children_recursive if o.type in("MESH","CURVE") and not o.hide_render]; B={}
for f in range(1,193,6):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for o in con: e=o.evaluated_get(dg); q=[px(e.matrix_world@V(k)) for k in e.bound_box]; B.setdefault(o.name,[]).append([min(x[0] for x in q),min(x[1] for x in q),max(x[0] for x in q),max(x[1] for x in q)])
dg=[np.array(b) for b in B.values() if np.ptp(np.array(b),axis=0).max()>.8]; al=np.vstack(dg); x0,y0,x1,y1=al[:,0].min()-46,al[:,1].min()-36,al[:,2].max()+46,al[:,3].max()+40; w=x1-x0
x0,y0,x1,y1=[int(min(max(q,0),m)//2*2) for q,m in ((x0,W),(y0,H),(x1,W),(y1,H))]
s.frame_set(1); C=V(s["ThapC"]); R=s["ThapR"]; J={"vung":[x0,y0,x1,y1],"C":px(C),"X":[p-q for p,q in zip(px(C+V((-R,0,0))),px(C))],"Z":[p-q for p,q in zip(px(C+V((0,0,R))),px(C))],"nen":px(s["CanNen"])}
if "DauQue" in D:
    J["que"]=[]
    for f in range(1,193): s.frame_set(f); J["que"].append(px(D["DauQue"].matrix_world.translation))
hd=[]
for f in range(1,193): s.frame_set(f); hd.append(px(D["DauXoay"].matrix_world.translation))
J["dau"]=hd; json.dump(J,open(out+"/tt.json","w")); print("TT",J["vung"],J["C"],flush=True)
def ve(p,pct,mau,vung=False,bit="8"):
    if os.path.exists(p): return
    t=time.time(); r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=pct; c.samples=mau; r.use_border=r.use_crop_to_border=vung; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W,x1/W,1-y1/H,1-y0/H; r.image_settings.color_depth=bit; r.filepath=p; bpy.ops.render.render(write_still=True); print("KHUNG",os.path.basename(p),round(time.time()-t,1),flush=True)
KF=int(op.get("nen","1"))
if "nen" in chi: s.frame_set(KF); ve(out+"/nen.png",100,int(op.get("mau","40")),bit="16")
if "vung" in chi:
    r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position="START"
    for f in FR:
        if not os.path.exists(f"{out}/v/{f:04d}.png"): s.frame_set(f); ve(f"{out}/v/{f:04d}.png",int(op.get("ti","60")),int(op.get("mv","28")),True)
    r.use_motion_blur=False
if "sang" in chi and PHAO:                                                # thêm đèn trắng từ phía bầu trời -> lúc ghép nhuộm màu theo từng quả
    os.makedirs(out+"/s",exist_ok=True); W0=goc.location
    for n,p,e,sz in (("P1",(-.5,-1.7,1.35),20.,.6),("P2",(.7,-1.7,1.45),14.,.6),("P3",(-.35,1.0,1.2),5.,.8)): l=bpy.data.lights.new(n,"AREA"); l.energy=e; l.size=sz; o=D.new(n,l); s.collection.objects.link(o); o.location=W0+V(p); o.rotation_euler=(V((0,0,.05))-V(p)).to_track_quat("-Z","Y").to_euler()
    for m in bpy.data.materials:                                          # nhà cửa tự sáng nên phải tăng tay
        if m.name in("tuyet","thong","cot") or m.name.startswith("tuong"):
            for n in m.node_tree.nodes:
                if n.type=="EMISSION": n.inputs[1].default_value*=1.75
    s.frame_set(KF); ve(out+"/nen_sang.png",100,int(op.get("mau","40")),bit="16")
    for f in range(1,193,6): s.frame_set(f); ve(f"{out}/s/{f:04d}.png",int(op.get("ti","60")),20,True)
if "mat" in chi:                                                          # R: trời, G: mặt đồng hồ
    def phat(n,k): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*k,1); o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0],o.inputs[0]); return m
    den,do,luc=phat("m0",(0,0,0)),phat("m1",(1,0,0)),phat("m2",(0,1,0))
    for o in list(D):
        n=o.name.split(".")[0]
        if n=="Quang" or o.type=="LIGHT": o.hide_render=True; continue
        if o.type in("MESH","CURVE") and o.data.materials:
            k=o.data.materials[0].name if o.data.materials[0] else ""; m=do if k in("troi","sao","trang") else luc if k.startswith("MN_MatDH") or k.startswith("MN_Kim") else den
            for i in range(len(o.data.materials)): o.data.materials[i]=m
    s.view_settings.view_transform="Raw"; s.view_settings.look="None"; s.view_settings.exposure=0; s.world.node_tree.nodes["Background"].inputs[1].default_value=0; c.use_denoising=False; c.use_adaptive_sampling=False; s.frame_set(KF); ve(out+"/mat.png",100,24)
    if PHAO:
        os.makedirs(out+"/m",exist_ok=True)
        for f in range(1,193,2): s.frame_set(f); ve(f"{out}/m/{f:04d}.png",60,6,True)
print("XONG",a[3],flush=True)
