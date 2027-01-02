"""Phim ngắn độc lập (dọc 9:16): Cót và người tuyết. Diễn từng khung bằng mảng tư thế, không dùng khung khoá.
python dien.py <truyen: lanh|tan> thu_muc_ra [ti=40] [mau=8] [buoc=2] [tho=0/2] [khung=1,50]     chạy lại được, bỏ qua khung đã có"""
import bpy,sys,os,math,numpy as np; G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[G,os.path.dirname(os.path.abspath(__file__))]
from mathutils import Vector as V,Euler,Matrix as M; import mai_nha,canh_nghi as cn,truyen; pi=math.pi; D=bpy.data
a=sys.argv; TR,OUT=a[1],a[2]; op=dict(x.split("=",1) for x in a if "=" in x); os.makedirs(OUT,exist_ok=True)
if TR=="am": import truyen_am; P=truyen_am.lam(cn)
else: P=truyen.lam(TR,cn)
T=P["T"]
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
MT=D.materials["R_Mat"].node_tree; MT.animation_data_clear(); DM=next(x for x in MT.nodes if x.type=="BSDF_PRINCIPLED").inputs["Emission Strength"]; DM0=DM.default_value
PZ,ZB=.042,.0705
def cot(f):
    q=lambda k:P["c"][k][f]; base=np.array([q("x"),q("y"),0]); rz=q("rz"); Rz=np.array(M.Rotation(rz,3,"Z")); E=Euler((q("pitch"),q("roll"),rz)); RB=np.array(E.to_matrix()); pB=base+[q("rung"),0,PZ+q("bob")+q("lift")]
    B.location=pB; B.rotation_euler=E; H.rotation_euler=(q("tl"),q("rl"),q("tn")); A.rotation_euler=(q("ax"),q("ay"),0); KE.rotation_euler=(0,q("key"),0); den=P["c"]["den"][f] if "den" in P["c"] else 1.; DR.default_value=(1.6+8*max(0,q("glow")))*den; DM.default_value=DM0*(.04+.96*den)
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
# khăn len dẹt có vân đan: quét tiết diện dẹt theo đường cong, N_ = pháp tuyến mặt khăn; uv "len" cho chất liệu đan
from scipy.interpolate import CubicSpline
vk=D.materials[KHAN[0].data.materials[0].name]
def muot(L,n): L=np.asarray(L,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L[:,:3],axis=0),axis=1))]; return CubicSpline(u/u[-1],L)(np.linspace(0,1,n))
def dai(P_,N_,hw,ht,kin=False,K_=28):
    P_,N_=np.asarray(P_,float),np.asarray(N_,float); n=len(P_); T_=np.roll(P_,-1,0)-np.roll(P_,1,0)
    if not kin: T_[0]=P_[1]-P_[0]; T_[-1]=P_[-1]-P_[-2]
    T_/=np.linalg.norm(T_,axis=1)[:,None]; N_=N_-(N_*T_).sum(1)[:,None]*T_; N_/=np.linalg.norm(N_,axis=1)[:,None]; B_=np.cross(T_,N_); g_=2*pi*np.arange(K_)/K_; e=lambda x,k:np.sign(x)*abs(x)**k
    cx,cy=e(np.cos(g_),.75)*hw,e(np.sin(g_),.9)*ht; vs=(P_[:,None]+B_[:,None]*cx[None,:,None]+N_[:,None]*cy[None,:,None]).reshape(-1,3); q=np.column_stack([cx,cy]); ch=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]; L_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P_,-1,0)-P_,axis=1))]
    fs,uv=[],[]
    for i in range(n if kin else n-1):
        for j in range(K_): w=(i+1)%n; k=(j+1)%K_; fs.append((i*K_+j,i*K_+k,w*K_+k,w*K_+j)); uv+=[(ch[j],L_[i]),(ch[j+1],L_[i]),(ch[j+1],L_[i+1]),(ch[j],L_[i+1])]
    if not kin: fs+=[tuple(range(K_))[::-1],tuple(range((n-1)*K_,n*K_))]; uv+=[(0,0)]*(2*K_)
    return vs,fs,uv
def tua(P_,N_,hw,l=.0050,so=7):                    # tua rua ở đầu khăn
    P_,N_=np.asarray(P_,float),np.asarray(N_,float); t_=P_[-1]-P_[-2]; t_/=np.linalg.norm(t_); n_=N_[-1]-t_*N_[-1].dot(t_); n_/=np.linalg.norm(n_); b_=np.cross(t_,n_); o_=[]
    for i,x in enumerate(np.linspace(-.82,.82,so)): u=np.linspace(0,1,5)[:,None]; o_.append(dai(P_[-1]+b_*x*hw+t_*(u*l*(1+.12*math.sin(5*i)))+b_*x*hw*.16*u+n_*.0003*math.sin(3*i)*u,np.tile(n_,(5,1)),.00062,.00055,False,8))
    return o_
def luoi(n,ds,cha):
    vs,fs,uv=[],[],[]
    for v,f_,u in ds: k=len(vs); vs+=[tuple(x) for x in v]; fs+=[tuple(k+i for i in w) for w in f_]; uv+=u
    me=D.meshes.new(n); me.from_pydata(vs,[],fs); me.polygons.foreach_set("use_smooth",[True]*len(fs)); me.uv_layers.new(name="len").data.foreach_set("uv",np.asarray(uv,"f").ravel()); o=D.objects.new(n,me); s.collection.objects.link(o); me.materials.append(vk); o.parent=cha; return o
def vong(R,z,hw,ht,ng=0,ph=0,m=72): x=np.linspace(0,2*pi,m+1)[:-1]; d=np.column_stack([np.cos(x),np.sin(x),0*x]); return dai(d*(R+.0005*np.sin(3*x+ph))[:,None]+np.column_stack([0*x,0*x,z+ng*np.sin(x+ph)+.0004*np.sin(4*x+ph)]),d+[0,0,.12],hw,ht,True)
Zc=.0455; KN=emp("KhanNT",(0,0,Zc),NG); q_,p_=np.array(q0),np.array(p0)
def duoi(x,l,ra,n=22):                             # đuôi khăn rủ sát thân
    z=np.linspace(.0015,-l,n); zz=z+Zc; r_=np.maximum(np.sqrt(np.maximum(0,.0265**2-(zz-.020)**2)),.0205*(zz>.036))+ra; u=np.linspace(0,1,n); x_=x*(1+.35*u); y_=np.sqrt(np.maximum(1e-6,r_**2-x_**2)); d=(p_[None]*x_[:,None]+q_[None]*y_[:,None]); return d+np.column_stack([0*z,0*z,z]),d/np.linalg.norm(d,axis=1)[:,None]+[0,0,.1]
d1,d2=duoi(-.0045,.026,.0022),duoi(-.0095,.018,.0040)
khan_nt=luoi("KhanNT",[vong(.0190,.0008,.0060,.0024,.0006),dai(*d2,.0050,.0013),*tua(*d2,.0050),dai(*d1,.0052,.0013),*tua(*d1,.0052)],KN); khan_n2=luoi("KhanNT2",[vong(.0212,-.0010,.0050,.0022,.0014,2.)],KN)
xn=np.array(p_*-.0065+q_*.0222+[0,0,-.0005]); nut_nt=luoi("KhanNut",[dai(xn+np.linspace(.0048,-.0048,9)[:,None]*np.array([0,0,1])+q_*(.0016*np.cos(np.linspace(-1.4,1.4,9)))[:,None],np.tile(q_,(9,1)),.0042,.0020)],KN)
NOI=None
if P.get("noi"):                                   # khăn chung: từ nút khăn của Cót vắt sang, ôm một vòng cổ người tuyết
    (cx_,cy_),(nx_,ny_)=P["noi"]; NOI=emp("Noi",(0,0,0)); th=np.radians(np.linspace(52,292,15)); no=lambda x,y,z,a,b,c:(x,y,z,a,b,c)
    L_=[no(-.0025,.2085,.1065,-.35,1,.1),no(-.0050,.2140,.0960,-.35,1,.1),no(-.0105,.2170,.0810,-.35,1,.12),no(-.0195,.2215,.0640,-.25,1,.25),no(-.0300,.2270,.0515,0,1,.3)]+[no(nx_+.0238*math.cos(q),ny_+.0238*math.sin(q),.0452+.0012*math.cos(q),math.cos(q),math.sin(q),.12) for q in th]
    H_=muot(L_,110); noi=luoi("KhanNoi",[dai(H_[:,:3],H_[:,3:],.0056,.0018)],NOI); NV=np.array([v.co for v in noi.data.vertices]); NW=np.clip((np.repeat(np.linspace(0,1,110),28)-.05)/.40,0,1); NW=(NW*NW*(3-2*NW))[:,None]
    MB0=np.linalg.inv(np.array(M.Translation((cx_,cy_,PZ))@M.Rotation(.12,4,"Z"))); MN0=np.linalg.inv(np.array(M.Translation((nx_,ny_,0)))); TAIL=[o for o in KHAN if o.name in("Khan.002","Khan.003")]
TH=P.get("thao")
if TH is not None:                                # dải khăn đang được tháo khỏi cổ Cót rồi đem qua người tuyết
    MK=140; SQ=np.linspace(0,1,MK); ribbon=None
def dai_thao(f):                                 # khăn trong tay Cót: đầu tự do hất một vòng quanh cổ người tuyết
    global ribbon
    g=float(TH["g"][f]); bpy.context.view_layer.update(); NG_=np.array(NG.matrix_world)
    w=lambda v,M_: (np.c_[v,np.ones(len(v))]@M_.T)[:,:3]
    tay_=w((P["c"]["ht"][f]-np.array([0,0,PZ]))[None],np.array(B.matrix_world))[0]
    a0=.15; R_=.0228; z0=Zc+.001; a1=a0+2*pi*1.04*g
    a=np.linspace(a0,a1,max(2,int(80*g)+2)); cung=w(np.c_[R_*np.cos(a),R_*np.sin(a),np.full(len(a),z0)],NG_)
    q=np.linspace(0,1,14)[:,None]; duoi=tay_+(1-q)*np.array([.004,.006,-.034])*(1-float(cn.ss(g,.55,1.)))       # đuôi thòng dưới tay
    noi_=tay_*(1-q)+cung[0]*q
    tt=np.array([-math.sin(a1),math.cos(a1),0])@NG_[:3,:3].T; tt/=np.linalg.norm(tt)
    dau=cung[-1]+q*(1-g)*(tt*.034+np.array([0,0,-.012]))+np.c_[0*q,0*q,.006*np.sin(pi*q)*(1-g)]
    X=np.vstack([duoi,noi_[1:],cung[1:],dau[1:]])
    d_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; X=np.column_stack([np.interp(np.linspace(0,d_[-1],MK),d_,X[:,i]) for i in range(3)])
    tam=w(np.array([[0,0,z0]]),NG_)[0]; Nn=X-tam; Nn[:,2]=0; Nn/=np.maximum(1e-6,np.linalg.norm(Nn,axis=1))[:,None]
    d=dai(X,Nn+[0,0,.08],.0060,.0020)
    if ribbon is None: ribbon=luoi("KhanThao",[d],None)
    else: ribbon.data.vertices.foreach_set("co",np.asarray(d[0],"f").ravel()); ribbon.data.update()
# vũng tuyết còn lại sau khi tan
tp=mai_nha.tp; v,f_=tp.cau((0,0,0),(.040,.036,.0050),40,16); me=D.meshes.new("Vung"); me.from_pydata([(x*(1+.09*math.sin(3*math.atan2(y,x)+1)),y*(1+.07*math.sin(4*math.atan2(y,x))),z) for x,y,z in v],[],f_); me.polygons.foreach_set("use_smooth",[True]*len(f_)); VU=D.objects.new("Vung",me); s.collection.objects.link(VU); me.materials.append(than.data.materials[0])
def tuyet(f):
    q=lambda k:P["n"][k][f]; m=q("tan"); k=q("co"); NG.location=W+V((q("x")+q("rung"),q("y"),q("z")-.006*m)); NG.rotation_euler=(q("ng"),q("nghieng"),q("rz")); sq=q("sq"); NG.scale=(k/math.sqrt(sq),k/math.sqrt(sq),k*sq)
    NN.scale=(1+.25*m,1+.25*m,max(.04,1-.97*m)); zd=.043*(1-m)**.9; ND.location=(0,.004*m,zd); ND.scale=(1-.45*m**2,)*2+(max(.05,1-.95*m**1.6),); ND.rotation_euler=(q("dgat")+.35*m,q("dlac"),q("dx"))
    RH=Euler(ND.rotation_euler).to_matrix(); o=ND.location; sz=ND.scale.z; h=RH@V((q("mux"),q("muy"),.0305*sz)); NM.scale=(q("cmu"),)*3; NM.location=o+h+V((.010*m,.006*m,q("muz")+.0105*m)); NM.rotation_euler=(RH@Euler((q("mun")-.45*m,.40*m**2,0)).to_matrix()).to_euler()
    NC.location=o+RH@V((0,0,.0145*sz))+V((0,.012*m**2,.0085*m)); NC.rotation_euler=(RH@Euler((-.9*min(1,m*1.6)*q0.y,.9*min(1,m*1.6)*q0.x,0)).to_matrix()).to_euler()
    for i,e in enumerate(VT): e.scale=(q("dai")/NG.scale[0]*k,)*2+(q("dai")/NG.scale[2]*k,); e.location.z=.030*(1-m)+.012*m; e.rotation_euler=(0,(1 if i==0 else -1)*(.6*m)+q("tay%d"%(i+1)),0)
    for e in ME: e.scale=(1,1,max(.12,1-q("mat")))
    KN.location=(q("kx"),q("ky"),Zc+q("kz")); KN.scale=(1+q("kmo"),1+q("kmo"),1); khan_nt.hide_render=nut_nt.hide_render=not q("khan"); khan_n2.hide_render=not q("khan") or bool(q("noi")); VU.location=NG.location.copy(); VU.location.z=W.z+.001; VU.scale=(max(.01,m),)*2+(max(.01,m),); VU.hide_render=bool(m<.02)
    if NOI:
        noi.hide_render=not q("noi")
        if q("noi"):
            for o in TAIL: o.hide_render=True
            bpy.context.view_layer.update(); k1=np.column_stack([NV,np.ones(len(NV))]); A1=np.array(B.matrix_world)@MB0; A2=np.array(NG.matrix_world)@MN0; X=(k1@A1.T)[:,:3]*(1-NW)+(k1@A2.T)[:,:3]*NW
            gk=P["n"]["noik"][f] if "noik" in P["n"] else 1.
            if gk<1:                                   # khăn vắt dần từ người tuyết sang cổ Cót
                Y=X.reshape(110,28,3); i0=int(round((1-gk)*108)); u=np.clip((np.arange(110)-i0)/(109-i0),0,1); Y=Y.copy(); Y[:i0]=Y[i0]; Y[:,:,2]+=(.045*(1-gk)*(1-u))[:,None]; X=Y.reshape(-1,3)
            noi.data.vertices.foreach_set("co",X.astype("f").ravel()); noi.data.update()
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
bpy.context.view_layer.update(); DUOI=[]
for o in D.objects:
    if o.name in("Khan.002","Khan.003"):
        M_=np.array(B.matrix_world.inverted()@o.matrix_world); v0=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",v0); v0=v0.reshape(-1,3).astype(float)
        zb=(np.c_[v0,np.ones(len(v0))]@M_.T)[:,2]; DUOI.append((o,v0,np.linalg.inv(M_[:3,:3]),np.clip((.064-zb)/.026,0,1)**1.3))
for f in F:
    p=f"{OUT}/{f:04d}.png"
    if os.path.exists(p): continue
    t0=time.time(); s.frame_set(1); cot(f); tuyet(f); long(f)
    if TH is not None:
        for o_,v0,Mi,wt in DUOI: o_.data.vertices.foreach_set("co",(v0+wt[:,None]*(Mi@np.array([-.009,.003,-.006])*float(TH["k"][f]))).astype("f").ravel()); o_.data.update()
        if TH["on"][f]: dai_thao(f); ribbon.hide_render=False
        elif ribbon is not None: ribbon.hide_render=True
    may(f/24); r.filepath=p; bpy.ops.render.render(write_still=True); print("KHUNG",f,round(time.time()-t0,1),flush=True)
print("XONG",TR,flush=True)
