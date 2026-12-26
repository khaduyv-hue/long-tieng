"""Phim ngắn độc lập (dọc 9:16): Cót và người tuyết. Diễn từng khung bằng mảng tư thế, không dùng khung khoá.
python dien.py <truyen: lanh|tan> thu_muc_ra [ti=40] [mau=8] [buoc=2] [tho=0/2] [khung=1,50]     chạy lại được, bỏ qua khung đã có"""
import bpy,sys,os,math,numpy as np; G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[G,os.path.dirname(os.path.abspath(__file__))]
from mathutils import Vector as V,Euler,Matrix as M; import mai_nha,canh_nghi as cn,truyen; pi=math.pi; D=bpy.data
a=sys.argv; TR,OUT=a[1],a[2]; op=dict(x.split("=",1) for x in a if "=" in x); os.makedirs(OUT,exist_ok=True)
P=truyen.lam(TR,cn); T=P["T"]
bpy.ops.wm.open_mainfile(filepath="rb/b/nguoituyet.blend"); s=mai_nha.dung("len",None,0,True,"nguoituyet"); W=D.objects["Goc"].location.copy(); r=s.render; c=s.cycles
def emp(n,p,cha=None): e=D.objects.new(n,None); s.collection.objects.link(e); e.location=p; e.parent=cha; return e
def ganvao(os_,e): 
    bpy.context.view_layer.update(); iv=e.matrix_world.inverted()
    for o in os_: o.parent=e; o.matrix_parent_inverse=iv
g=lambda n:D.objects[n]
# ---- Cót
B,H,A,KE=g("Than"),g("DauXoay"),g("AngTen"),g("Khoa"); TAY={1:g("Tay"),-1:g("Tay.001")}; CHAN={1:g("Chan"),-1:g("Chan.002")}; ONG={("tay",1):g("Ong_tay"),("tay",-1):g("Ong_tay.001"),("chan",1):g("Ong_chan"),("chan",-1):g("Ong_chan.001")}
MAT=[o for o in D.objects if o.name.startswith("MatDen")]; KHAN=[o for o in B.children if o.name.split(".")[0] in("Khan","Nut")]
for o in [B,H,A,KE,*TAY.values(),*CHAN.values(),*MAT]: o.animation_data_clear()
for o in MAT: o.data.shape_keys.animation_data_clear()
for o in ONG.values(): o.shape_key_clear()
D.materials["R_DenRau"].node_tree.animation_data_clear(); DR=next(x for x in D.materials["R_DenRau"].node_tree.nodes if x.type=="BSDF_PRINCIPLED").inputs["Emission Strength"]
PZ,ZB=.042,.0705
def cot(f):
    q=lambda k:P["c"][k][f]; base=np.array([q("x"),q("y"),0]); rz=q("rz"); Rz=np.array(M.Rotation(rz,3,"Z")); E=Euler((q("pitch"),q("roll"),rz)); RB=np.array(E.to_matrix()); pB=base+[q("rung"),0,PZ+q("bob")+q("lift")]
    B.location=pB; B.rotation_euler=E; H.rotation_euler=(q("tl"),q("rl"),q("tn")); A.rotation_euler=(q("ax"),q("ay"),0); KE.rotation_euler=(0,q("key"),0); DR.default_value=1.6+8*max(0,q("glow"))
    for o in MAT: o.data.shape_keys.key_blocks["nham"].value=float(np.clip(q("mat"),0,1)); o.location=(q("ex"),0,q("ez"))
    for i in (1,-1):
        n="p" if i>0 else "t"; p=P["c"]["h"+n][f]-[0,0,PZ]; hr=P["c"]["r"+n][f]; R=np.array(Euler(hr).to_matrix()); TAY[i].location=p; TAY[i].rotation_euler=hr; fp=base+Rz@np.array([i*.0165,.001,0])+[0,0,q("lift")+q("chan"+n)]; CHAN[i].location=fp; CHAN[i].rotation_euler=(0,0,rz-i*.13)
        a_=np.array([i*.0325,0,ZB+.0165-PZ]); d=p+R@[0,-.0005,.011]; out=d-a_; b=a_+[i*.016,0,-.004]+out*.12; k=d+R@[0,0,.017]; h=pB+RB@np.array([i*.0135,0,ZB-.028-PZ]); fR=np.array(M.Rotation(rz,3,"Z")); e=fp+fR@[0,-.002,.0145]
        for o,L in ((ONG["tay",i],cn.hv(a_,b,k,d,.0050)),(ONG["chan",i],cn.hv(h,h+RB@[0,0,-.009],e+fR@[0,0,.009],e,.0056))): o.data.vertices.foreach_set("co",L.astype("f").ravel()); o.data.update()
    for o in KHAN: o.hide_render=not q("khan")
# ---- người tuyết: gốc ở chân, đầu xoay riêng, tan được
N0=W+V((-.083,.240,0)); nt=sorted([o for o in D.objects if o.name.split(".")[0]=="NT"],key=lambda o:o.name); NG=emp("NTgoc",N0); NN=emp("NTthan",(0,0,0),NG); ND=emp("NTdau",(0,0,.043),NG); NM=emp("NTmu",(0,0,.0735),NG); NC=emp("NTmui",(0,0,.0575),NG); NX=[]
q0=V((.45,.89,0)).normalized(); bpy.context.view_layer.update(); than,dau,m1,m2,c1,c2,rot,mu,q1,d1,q2,d2=nt
ganvao([than,c1,c2],NN); ganvao([dau],ND); ganvao([rot],NC); ganvao([mu],NM)
p0=V((q0.y,-q0.x,0)); VT=[emp("NTvai%d"%i,p0*i*.0235+V((0,0,.030)),NG) for i in (1,-1)]; bpy.context.view_layer.update(); ganvao([q1,d1],VT[0]); ganvao([q2,d2],VT[1])
ME=[emp("NTmat%d"%i,q0*.0172+p0*i*.0062+V((0,0,.0195)),ND) for i in (1,-1)]; bpy.context.view_layer.update(); ganvao([m1],ME[0]); ganvao([m2],ME[1])
# khăn: một vòng thả từ trên xuống cổ người tuyết + dải nối khăn chung
vk=D.materials[KHAN[0].data.materials[0].name]
def luoi(n,ds,cha,vl=vk):
    vs=[];fs=[]
    for P_,rr,kin in ds: v,f_=mai_nha.tp.ong([tuple(x) for x in P_],rr,18,kin); k=len(vs); vs+=list(v); fs+=[tuple(k+i for i in w) for w in f_]
    me=D.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],fs); me.polygons.foreach_set("use_smooth",[True]*len(fs)); o=D.objects.new(n,me); s.collection.objects.link(o); o.data.materials.append(vk); o.parent=cha; return o
vong=lambda R,z,r_:([V((R*math.cos(x),R*math.sin(x),z+.0012*math.sin(2*x))) for x in np.linspace(0,2*pi,49)[:-1]],r_,True)
KN=emp("KhanNT",(0,0,.043),NG); duoi=lambda x,l:([V((x,0,0))+q0*(.0225+.004*math.sin(u*3))+V((0,0,-.002-l*u)) for u in np.linspace(0,1,14)],.0036,False)
khan_nt=luoi("KhanNT",[vong(.0205,0,.0056),vong(.0195,.0050,.0044),duoi(-.004,.021),duoi(.004,.016)],KN)
NOI=None
if P.get("noi"): x,y=P["noi"]; b_=V((x[0],x[1],.108)); e_=V((y[0],y[1],.046)); u=(e_-b_); hh=[b_+u*w+V((0,.012*math.sin(pi*w)+.018,-.012*math.sin(pi*w))) for w in np.linspace(.12,.98,30)]; NOI=emp("Noi",W); noi=luoi("KhanNoi",[(hh,.0064,False),([p+V((.002,-.004,.009)) for p in hh],.0052,False)],NOI)
# vũng tuyết còn lại sau khi tan
tp=mai_nha.tp; v,f_=tp.cau((0,0,0),(.040,.036,.0050),40,16); me=D.meshes.new("Vung"); me.from_pydata([(x*(1+.09*math.sin(3*math.atan2(y,x)+1)),y*(1+.07*math.sin(4*math.atan2(y,x))),z) for x,y,z in v],[],f_); me.polygons.foreach_set("use_smooth",[True]*len(f_)); VU=D.objects.new("Vung",me); s.collection.objects.link(VU); me.materials.append(than.data.materials[0])
def tuyet(f):
    q=lambda k:P["n"][k][f]; m=q("tan"); k=q("co"); NG.location=W+V((q("x")+q("rung"),q("y"),q("z")-.006*m)); NG.rotation_euler=(q("ng"),q("nghieng"),q("rz")); sq=q("sq"); NG.scale=(k/math.sqrt(sq),k/math.sqrt(sq),k*sq)
    NN.scale=(1+.25*m,1+.25*m,max(.04,1-.97*m)); zd=.043*(1-m)**.9; ND.location=(0,.004*m,zd); ND.scale=(1-.45*m**2,)*2+(max(.05,1-.95*m**1.6),); ND.rotation_euler=(q("dgat")+.35*m,q("dlac"),q("dx"))
    RH=Euler(ND.rotation_euler).to_matrix(); o=ND.location; sz=ND.scale.z; h=RH@V((q("mux"),q("muy"),.0305*sz)); NM.scale=(q("cmu"),)*3; NM.location=o+h+V((.010*m,.006*m,q("muz")+.0105*m)); NM.rotation_euler=(RH@Euler((q("mun")-.45*m,.40*m**2,0)).to_matrix()).to_euler()
    NC.location=o+RH@V((0,0,.0145*sz))+V((0,.012*m**2,.0085*m)); NC.rotation_euler=(RH@Euler((-.9*min(1,m*1.6)*q0.y,.9*min(1,m*1.6)*q0.x,0)).to_matrix()).to_euler()
    for i,e in enumerate(VT): e.scale=(q("dai")/NG.scale[0]*k,)*2+(q("dai")/NG.scale[2]*k,); e.location.z=.030*(1-m)+.012*m; e.rotation_euler=(0,(1 if i==0 else -1)*(.6*m)+q("tay%d"%(i+1)),0)
    for e in ME: e.scale=(1,1,max(.12,1-q("mat")))
    KN.location=(q("kx"),q("ky"),.043+q("kz")); khan_nt.hide_render=not q("khan"); VU.location=NG.location.copy(); VU.location.z=W.z+.001; VU.scale=(max(.01,m),)*2+(max(.01,m),); VU.hide_render=bool(m<.02)
    if NOI: noi.hide_render=not q("noi")
    for o in nt: o.hide_render=not q("hien")
# ---- đèn lồng dời được
LG=[o for o in D.objects if o.name.split(".")[0] in("MN_Long","MN_Nen","MN_Lua","LongL")]; EL=emp("LongGoc",W+V((-.215,.055,0))); bpy.context.view_layer.update(); ganvao(LG,EL); LE=D.objects["LongL"].data.energy; NEN0={}
def long(f): q=lambda k:P["d"][k][f]; EL.location=W+V((q("x"),q("y"),q("z"))); EL.rotation_euler=(0,q("lac"),0); D.objects["LongL"].data.energy=LE*q("sang")
# ---- máy quay
K=D.cameras.new("Phim"); cam=D.objects.new("Phim",K); s.collection.objects.link(cam); s.camera=cam; K.clip_start=.005; K.dof.use_dof=True
def may(t):
    x=next((x for x in P["may"] if t<x[1]),P["may"][-1]); u=(t-x[0])/(x[1]-x[0]); u=float(cn.ss(u,0,1)); p=W+V(x[2]).lerp(V(x[3]),u); n=W+V(x[4]).lerp(V(x[5]),u); K.lens=x[6]; K.dof.aperture_fstop=x[7]; K.dof.focus_distance=(W+V(x[8])-p).length; cam.location=p; cam.rotation_euler=(n-p).to_track_quat("-Z","Y").to_euler()
r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=int(op.get("ti","40")); c.samples=int(op.get("mau","8")); c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=12; c.use_denoising=True; c.seed=1; r.use_persistent_data=True; r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"
i,n=map(int,op.get("tho","0/1").split("/")); F=[int(x) for x in op["khung"].split(",")] if "khung" in op else range(0,T,int(op.get("buoc","2")))
if n>1 and "khung" not in op: L=len(F); F=F[i*L//n:(i+1)*L//n]
import time
for f in F:
    p=f"{OUT}/{f:04d}.png"
    if os.path.exists(p): continue
    t0=time.time(); s.frame_set(1); cot(f); tuyet(f); long(f); may(f/24); r.filepath=p; bpy.ops.render.render(write_still=True); print("KHUNG",f,round(time.time()-t0,1),flush=True)
print("XONG",TR,flush=True)
