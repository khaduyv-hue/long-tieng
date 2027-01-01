"""Dựng 1 cảnh của tập tiệm đồng hồ. Chạy lại được: khung có rồi thì bỏ qua, ghi tệp tạm rồi mới đổi tên.
python dung_tiem.py canh.blend loai may thu_muc [tt=0,1,2,3] [chi=nen,mat,vung,lac] [khung=1,60] [mau=64 mv=40 ml=40] [ti=60] [tl=100] [phan=100] [luong=4] [v4=0|1]
Ra: nen_<tt>.png (16 bit), v/%04d.png vùng Cót 192 khung, lac<k>/%04d.png quả lắc trên tường 48 khung, dhc/%04d.png đồng hồ chính đang chạy (tt=4) 192 khung,
v_4/ khi vùng Cót chồng lên đồng hồ đang chạy, mat.png (R kính cửa sổ, G mặt đồng hồ treo tường), tt.json. phan<100 để dựng thử nhỏ."""
import bpy,sys,os,json,time,numpy as np; G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G)
from mathutils import Vector as V; from bpy_extras.object_utils import world_to_camera_view as wc; import tiem
a=sys.argv; loai=a[2]; out=a[4]; op=dict(x.split("=") for x in a[5:] if "=" in x); chi=op.get("chi","nen,mat,vung,lac").split(","); TTS=[int(x) for x in op.get("tt","0").split(",")]; PH=int(op.get("phan","100")); chon=[int(x) for x in op["khung"].split(",")] if "khung" in op else None
os.makedirs(out,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=a[1]); s=tiem.dung(TTS[0],loai,op.get("bo","tho")); s.camera=cam=bpy.data.objects[a[3]]; r=s.render; c=s.cycles; D=bpy.data.objects; W,H=1920,1080
r.threads_mode="FIXED"; r.threads=int(op.get("luong","4")); c.max_bounces=int(op.get('nay','5')); c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=16; c.transmission_bounces=2; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3.; c.use_adaptive_sampling=True; c.adaptive_threshold=float(op.get('nguong','.015')); c.seed=1; c.use_animated_seed=False; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; r.use_persistent_data=True; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=100; r.use_motion_blur=False
px=lambda p:[round(q,2) for q in (lambda v:(v.x*W,(1-v.y)*H))(wc(s,cam,V(p)))]
chan=lambda x0,y0,x1,y1:[int(min(max(q,0),m)//2*2) for q,m in ((x0,W),(y0,H),(x1,W),(y1,H))]
def hop(ds,fr):                                                    # hộp bao trên ảnh của từng vật theo thời gian
    B={}
    for f in fr:
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        for o in ds: e=o.evaluated_get(dg); P=[e.matrix_world@V(k) for k in e.bound_box]; q=[px(k) if wc(s,cam,k).z>.02 else (-9999,-9999) for k in P]; B.setdefault(o.name,[]).append([min(x[0] for x in q),min(x[1] for x in q),max(x[0] for x in q),max(x[1] for x in q)])
    return {n:np.array(b) for n,b in B.items()}
bao=lambda L,p,p2=None:chan(min(b[:,0].min() for b in L)-p,min(b[:,1].min() for b in L)-p,max(b[:,2].max() for b in L)+p,max(b[:,3].max() for b in L)+(p2 or p))
cham=lambda a,b:min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1]); gop=lambda a,b:[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
CHAY=[n for n in ("DHC_1_banhrang","DHC_0_RangNho","DHC_4_quaylac")]; HD=loai in("banhrang","matso","kim","quaylac","vui")
con=[o for o in D["Goc"].children_recursive if o.type in("MESH","CURVE") and not o.hide_render]; B=hop(con,range(1,193,4)); vung=bao([b for b in B.values() if np.ptp(b,axis=0).max()>.8],44)
vung=chan(vung[0]-90,vung[1],W,H) if HD else chan(vung[0],vung[1],vung[2]+16,vung[3]+60)      # chừa chỗ cho bóng đổ: máy N_ bóng ngả phải, dưới
tiem.dat_tt(4); RL=list(hop([D[n] for n in CHAY],range(1,49,3)).values()); rd=bao(RL,20); tiem.dat_tt(TTS[0])
dg_=[b for b in B.values() if np.ptp(b,axis=0).max()>.8]; loi=bao(dg_,18); hep=lambda q,v:next((z for z in ([q[0],q[1],v[0],q[3]],[v[2],q[1],q[2],q[3]],[q[0],q[1],q[2],v[1]],[q[0],v[3],q[2],q[3]]) if z[2]-z[0]>8 and z[3]-z[1]>8 and not cham(z,v)),q)
def tach(q,L):                                                     # vùng nhỏ q chạm vùng Cót: nếu chỉ chạm phần đệm thì cắt bớt cho rời nhau, không thì None
    global vung
    if not cham(q,vung): return q
    t=bao(L,18)
    if cham(t,loi): return None
    for i,(p,n) in enumerate(((t[2]<=loi[0],0),(t[0]>=loi[2],2),(t[3]<=loi[1],1),(t[1]>=loi[3],3))):
        if p:
            m=((t[2]+loi[0]) if n==0 else (t[0]+loi[2]) if n==2 else (t[3]+loi[1]) if n==1 else (t[1]+loi[3]))//4*2; vung[n]=max(vung[n],m) if n<2 else min(vung[n],m); k={0:2,2:0,1:3,3:1}[n]; q=list(q); q[k]=min(q[k],m) if k>1 else max(q[k],m); return q
lac=[]; Ln=[]
for n in s["TD_lac"].split(","):                                   # quả lắc trên tường nằm trong hình
    b=hop([D[n]],range(1,49,4))[n]
    if b.min()<-5000: continue
    q=bao([b],22)
    if q[2]-q[0]<26 or q[3]-q[1]<26: continue
    z=tach(q,[b])
    if z is None: print("LUU Y: lac",n,"cham vung Cot, gop vao vung",q,vung); vung=gop(vung,bao([b],22)); continue
    k=next((i for i,x in enumerate(lac) if cham(x,z)),None)
    if k is None: lac.append(z)
    else: lac[k]=gop(lac[k],z)
v4=False; dhc=None
if 4 in TTS or loai in("quaylac","banhrang"):
    z=tach(rd,RL) if 4 in TTS else None
    if z: dhc=z
    else: vung=gop(vung,rd); v4=not HD and 4 in TTS                # cảnh lặp nhiều trạng thái: tt=4 cần vùng Cót riêng v_4/
if op.get("v4")=="1": v4=True
C=V(s["TuongC"]); R=s["TuongR"]; s.frame_set(1); J={"vung":vung,"C":px(C),"X":[p-q for p,q in zip(px(C+V((-R,0,0))),px(C))],"Z":[p-q for p,q in zip(px(C+V((0,0,R))),px(C))],"nen":px(s["CanNen"]),"lac":lac,"tt_v":TTS[0]}
if dhc: J["dhc"]=dhc
hd=[]
for f in range(1,193): s.frame_set(f); hd.append(px(D["DauXoay"].matrix_world.translation))
J["dau"]=hd; tam=out+"/tt.json.tam"; json.dump(J,open(tam,"w")); os.replace(tam,out+"/tt.json"); print("TT vung",J["vung"],"C",J["C"],"lac",lac,"dhc",dhc,"v_4",v4,flush=True)
def ve(p,pct,mau,rect=None,bit="8"):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); t=time.time(); t2=time.process_time(); r.resolution_percentage=max(1,pct*PH//100); c.samples=mau; r.use_border=r.use_crop_to_border=bool(rect)
    if rect: x0,y0,x1,y1=rect; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W,x1/W,1-y1/H,1-y0/H
    r.image_settings.color_depth=bit; q=p[:-4]+".tam.png"; q=os.path.join(os.path.dirname(os.path.dirname(p)) if rect else os.path.dirname(p),"_tam_"+os.path.basename(p)); r.filepath=q; bpy.ops.render.render(write_still=True); os.replace(q,p); print("KHUNG",os.path.relpath(p,out),round(time.time()-t,1),"giay, cpu",round(time.process_time()-t2,1),flush=True)
def vong(th,rect,n,ti,mau):
    r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position="START"
    for f in chon or range(1,n+1):
        if f<=n and not os.path.exists(f"{out}/{th}/{f:04d}.png"): s.frame_set(f); ve(f"{out}/{th}/{f:04d}.png",ti,mau,rect)
    r.use_motion_blur=False
mau,mv,ml,ti,tl=[int(op.get(k,d)) for k,d in (("mau",64),("mv",40),("ml",40),("ti",60),("tl",100))]
if "nen" in chi:
    for p in TTS: tiem.dat_tt(p); s.frame_set(1); ve(f"{out}/nen_{p}.png",100,mau,bit="16")
if "vung" in chi:
    tiem.dat_tt(TTS[0]); vong("v",vung,192,ti,mv)
    if v4 and 4 in TTS and TTS[0]!=4: tiem.dat_tt(4); vong("v_4",vung,192,ti,mv)
if "lac" in chi:
    tiem.dat_tt(TTS[-1])
    for k,q in enumerate(lac): vong(f"lac{k}",q,48,tl,ml)
    if dhc: tiem.dat_tt(4); vong("dhc",dhc,192,tl,ml)
if "mat" in chi:                                                   # R: kính cửa sổ, G: mặt đồng hồ treo tường
    def phat(n,k): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*k,1); o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0],o.inputs[0]); return m
    den,do,luc=phat("m0",(0,0,0)),phat("m1",(1,0,0)),phat("m2",(0,1,0))
    for o in list(D):
        if o.type=="LIGHT": o.hide_render=True
        elif o.type in("MESH","CURVE") and o.data.materials:
            for i in range(len(o.data.materials)): k=o.data.materials[i].name if o.data.materials[i] else ""; o.data.materials[i]=do if k.startswith("TD_Kinh") and k!="TD_KinhLup" else luc if k.startswith("TD_MatTuong") else den
    s.view_settings.view_transform="Raw"; s.view_settings.look="None"; s.view_settings.exposure=0; s.world.node_tree.nodes["Background"].inputs[1].default_value=0; c.use_denoising=False; c.use_adaptive_sampling=False; s.frame_set(1); ve(out+"/mat.png",100,24)
print("XONG",a[3],flush=True)
