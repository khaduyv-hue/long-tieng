"""Phim ngắn trong nhà (dọc 9:16), trên mặt bàn cạnh cửa sổ. Cùng cách diễn với dien.py: mỗi khung tính thẳng từ mảng tư thế.
python nha.py <mam|bong> thu_muc_ra [ti=30] [mau=8] [buoc=2] [tho=2] [khung=0,50]    (chạy ở thư mục nháp có rb/b/daycot.blend)"""
import bpy,sys,os,math,time,numpy as np; G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[G,os.path.dirname(os.path.abspath(__file__))]
from mathutils import Vector as V,Euler,Matrix as M; import canh_nghi as cn; pi=math.pi; D=bpy.data
a=sys.argv; TR,OUT=a[1],a[2]; op=dict(x.split("=",1) for x in a if "=" in x); os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="rb/b/daycot.blend"); s=bpy.context.scene; r=s.render; c=s.cycles; W=D.objects["Goc"].matrix_world.translation.copy()
g=lambda n:D.objects[n]; PZ,ZB=.042,.0705
B,H,A,KE=g("Than"),g("DauXoay"),g("AngTen"),g("Khoa"); TAY={1:g("Tay"),-1:g("Tay.001")}; CHAN={1:g("Chan"),-1:g("Chan.002")}; ONG={("tay",1):g("Ong_tay"),("tay",-1):g("Ong_tay.001"),("chan",1):g("Ong_chan"),("chan",-1):g("Ong_chan.001")}
MAT=[o for o in D.objects if o.name.startswith("MatDen")]
for o in [B,H,A,KE,*TAY.values(),*CHAN.values(),*MAT]: o.animation_data_clear()
for o in MAT: o.data.shape_keys.animation_data_clear()
for o in ONG.values(): o.shape_key_clear()
# giữ lại thân Cót, bỏ bàn học tí hon và đồ của nó
than={*ONG.values()}
for e in (B,H,A,KE,*TAY.values(),*CHAN.values()): than|={e,*e.children_recursive}
for o in list(D.collections["Robot"].objects):
    if o not in than: D.objects.remove(o)
for o in list(s.objects):
    if o.type=="CAMERA": D.objects.remove(o)
D.materials["R_DenRau"].node_tree.animation_data_clear(); DR=next(x for x in D.materials["R_DenRau"].node_tree.nodes if x.type=="BSDF_PRINCIPLED").inputs["Emission Strength"]
MT=D.materials["R_Mat"].node_tree; MT.animation_data_clear(); DM=next(x for x in MT.nodes if x.type=="BSDF_PRINCIPLED").inputs["Emission Strength"]; DM0=DM.default_value
den={o.name:o.data.energy for o in D.objects if o.type=="LIGHT"}
for o in D.objects:
    if o.type=="LIGHT": o.data.animation_data_clear()
def vl(n,mau,ro=.6,kim=0.,sang=0.):
    m=D.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*mau,1); b.inputs["Roughness"].default_value=ro; b.inputs["Metallic"].default_value=kim
    if sang: b.inputs["Emission Color"].default_value=(*mau,1); b.inputs["Emission Strength"].default_value=sang
    return m
def vat(n,vs,fs,m,cha=None,muot=True):
    me=D.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],fs); me.polygons.foreach_set("use_smooth",[muot]*len(fs)); o=D.objects.new(n,me); s.collection.objects.link(o); me.materials.append(m); o.parent=cha; return o
def emp(n,p=(0,0,0),cha=None): e=D.objects.new(n,None); s.collection.objects.link(e); e.location=p; e.parent=cha; return e
def tien(n,prof,m,cha=None,K=48):        # khối tròn xoay quanh trục z
    vs=[(x*math.cos(2*pi*i/K),x*math.sin(2*pi*i/K),z) for x,z in prof for i in range(K)]; fs=[(j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i) for j in range(len(prof)-1) for i in range(K)]; return vat(n,vs,fs,m,cha)
def ong(n,P,R,m,cha=None,K=12):          # ống theo đường gấp khúc
    P=np.asarray(P,float); R=np.broadcast_to(R,(len(P),)); vs=[]; nv=np.array([.31,.89,.33])
    for i in range(len(P)):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t); nv=nv-t*(nv@t); nv/=np.linalg.norm(nv); q=np.cross(t,nv); vs+=[P[i]+R[i]*(math.cos(2*pi*k/K)*nv+math.sin(2*pi*k/K)*q) for k in range(K)]
    fs=[(i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k) for i in range(len(P)-1) for k in range(K)]+[tuple(range(K))[::-1],tuple(range((len(P)-1)*K,len(P)*K))]; return vat(n,vs,fs,m,cha)
def cau(n,r_,m,cha=None,p=(0,0,0),K=20,J=12):
    rx,ry,rz=r_; vs=[(rx*math.cos(a_)*math.cos(b),ry*math.cos(a_)*math.sin(b),rz*math.sin(a_)) for a_ in np.linspace(-pi/2,pi/2,J) for b in np.linspace(0,2*pi,K,endpoint=False)]
    o=vat(n,vs,[(j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i) for j in range(J-1) for i in range(K)],m,cha); o.location=p; return o
def nguon(n,p,e,mau,size=.004):
    l=D.lights.new(n,"POINT"); l.energy=e; l.color=mau; l.shadow_soft_size=size; o=D.objects.new(n,l); s.collection.objects.link(o); o.location=p; return o
def cot(P,f):
    q=lambda k:P[k][f]; base=np.array([W.x+q("x"),W.y+q("y"),W.z]); rz=q("rz"); Rz=np.array(M.Rotation(rz,3,"Z")); E=Euler((q("pitch"),q("roll"),rz)); RB=np.array(E.to_matrix()); pB=base+[q("rung"),0,PZ+q("bob")+q("lift")]
    B.location=pB; B.rotation_euler=E; H.rotation_euler=(q("tl"),q("rl"),q("tn")); A.rotation_euler=(q("ax"),q("ay"),0); KE.rotation_euler=(0,q("key"),0); DR.default_value=1.6+8*max(0,q("glow")); DM.default_value=DM0
    for o in MAT: o.data.shape_keys.key_blocks["nham"].value=float(np.clip(q("mat"),0,1)); o.location=(q("ex"),0,q("ez"))
    for i in (1,-1):
        n="p" if i>0 else "t"; p=P["h"+n][f]-[0,0,PZ]; hr=P["r"+n][f]; R=np.array(Euler(hr).to_matrix()); TAY[i].location=p; TAY[i].rotation_euler=hr
        fp=base+Rz@np.array([i*(.0165+.006*q("ngoi")),.001+.030*q("ngoi"),0])+[0,0,q("lift")+q("chan"+n)]; CHAN[i].location=fp; CHAN[i].rotation_euler=(-1.0*q("ngoi"),0,rz-i*(.13+.2*q("ngoi")))
        a_=np.array([i*.0325,0,ZB+.0165-PZ]); d=p+R@[0,-.0005,.011]; out=d-a_; b=a_+[i*.016,0,-.004]+out*.12; k=d+R@[0,0,.017]; h=pB+RB@np.array([i*.0135,0,ZB-.028-PZ]); fR=np.array(Euler((-1.0*q("ngoi"),0,rz)).to_matrix()); e=fp+fR@[0,-.002,.0145]
        for o,L in ((ONG["tay",i],cn.hv(a_,b,k,d,.0050)),(ONG["chan",i],cn.hv(h,h+RB@[0,0,-.009],e+fR@[0,0,.009],e,.0056))): o.data.vertices.foreach_set("co",L.astype("f").ravel()); o.data.update()
def tay_the_gioi(s_):                     # vị trí bàn tay trong thế giới
    bpy.context.view_layer.update(); return TAY[s_].matrix_world.translation.copy()
K=D.cameras.new("Phim"); cam=D.objects.new("Phim",K); s.collection.objects.link(cam); s.camera=cam; K.clip_start=.005; K.dof.use_dof=True
def may(MAY,t):                           # (đầu, cuối, máy0, máy1, nhìn0, nhìn1, ống kính, khẩu, điểm nét) - toạ độ tính từ mặt bàn chỗ Cót
    x=next((x for x in MAY if t<x[1]),MAY[-1]); u=float(cn.ss((t-x[0])/(x[1]-x[0]),0,1)); p=W+V(x[2]).lerp(V(x[3]),u); n=W+V(x[4]).lerp(V(x[5]),u); K.lens=x[6]; K.dof.aperture_fstop=x[7]; K.dof.focus_distance=(W+V(x[8])-p).length; cam.location=p; cam.rotation_euler=(n-p).to_track_quat("-Z","Y").to_euler()
import importlib; truyen=importlib.import_module("truyen_"+TR)
ctx=dict(D=D,s=s,W=W,cn=cn,vl=vl,vat=vat,emp=emp,tien=tien,ong=ong,cau=cau,nguon=nguon,den=den,tay=tay_the_gioi,TAY=TAY,B=B)
P=truyen.lam(ctx); T=P["T"]
r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=int(op.get("ti","30")); c.samples=int(op.get("mau","8")); c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=12; c.use_denoising=True; c.seed=1; r.use_persistent_data=True; r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.threads_mode="FIXED"; r.threads=int(op.get("tho","2"))
F=[int(x) for x in op["khung"].split(",")] if "khung" in op else range(0,T,int(op.get("buoc","2")))
for f in F:
    p=f"{OUT}/{f:04d}.png"
    if os.path.exists(p): continue
    t0=time.time(); s.frame_set(1); cot(P["c"],f); P["canh"](f); may(P["may"],f/24); r.filepath=p+".tam.png"; bpy.ops.render.render(write_still=True); os.replace(p+".tam.png",p); print("KHUNG",f,round(time.time()-t0,1),flush=True)
print("XONG",TR,flush=True)
