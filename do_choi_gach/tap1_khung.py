"""Khung hình duyệt tập 1 "Ordering coffee": 8 ảnh đứng, dùng nhân vật của mau.py.
python tap1_khung.py thu_muc_ra [ti=50] [mau=32] [tho=4] [khung=0,3]"""
import sys,os,math; G=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
src=open(G+"/mau.py").read().split("r.filepath=sys.argv[1]")[0]
exec(src.split("# ---- bàn")[0]+"# "+src[src.index("# ---- người đồ chơi"):])
from mathutils import Matrix
for o in list(DAU.children):
    if o.name.startswith(("in","net")): D.objects.remove(o)
VANG2=nhua("AoCo",(.93,.62,.08)); DO=nhua("TocCo",(.33,.055,.025),.28); BANG=nhua("Bang",(.018,.06,.048),.6,0,0); BANH=nhua("Banh",(.45,.19,.05),.5); GIAYLY=nhua("GiayLy",(.90,.86,.78),.45)
# ---- cô bán hàng: nhân bản anh chàng rồi đổi áo, tóc, thêm tạp dề
BS={}
def sao(o,cha):
    n=o.copy(); C.objects.link(n); BS[o]=n
    if o.data: n.data=o.data.copy()
    n.parent=cha
    for ch in list(o.children): sao(ch,n)
    return n
VAI=[D.objects["Vai"],D.objects["Vai.001"]]; KH=[D.objects["Khuyu"],D.objects["Khuyu.001"]]
sao(NG,None); NG2,T2,DAU2,dau2=BS[NG],BS[T],BS[DAU],BS[dau]; VAI2=[BS[x] for x in VAI]; KH2=[BS[x] for x in KH]
for o in list(NG2.children_recursive):
    if o.type not in("MESH","CURVE") or not o.data.materials: continue
    m=o.data.materials[0]
    if o.parent==T2 and m in(CAM,DEN,VANG): D.objects.remove(o); continue
    if m==AO: o.data.materials[0]=VANG2
    elif m==TOC: o.data.materials[0]=DO
hop((0,-.76,1.05),(1.55,.14,1.75),XANH,.06,4,T2); hop((0,-.70,.22),(2.12,.22,.22),XANH,.07,4,T2)
for i in (1,-1): hop((i*.55,-.76,2.18),(.16,.10,.62),XANH,.04,3,T2)
cau((0,.35,2.55),(.62,.62,.55),DO,DAU2)
for o in D.objects:
    if o.name.startswith(("gach","hop","tru")) and "WN" not in o.modifiers and o.type=="MESH": o.modifiers.new("WN","WEIGHTED_NORMAL").weight=100
# ---- mặt thay được
def mat_(dau_,DAU_):
    global dau,DAU
    giu=(dau,DAU); dau,DAU=dau_,DAU_
    mo=[x for i in (1,-1) for x in (dia(i*.45,1.10,.235,.255,TRANG,.010),dia(i*.45,1.08,.125,.145,MATDEN,.020),dia(i*.45+.04,1.13,.04,.045,TRANG,.030))]
    nham=[net([(i*.45-.22,1.10),(i*.45,1.02),(i*.45+.22,1.10)],.04,TOC,.014) for i in (1,-1)]
    for i in (1,-1): net([(i*.20,1.47),(i*.44,1.60),(i*.76,1.45)],.075,TOC,.012)
    mg={"cuoi":[net([(-.27,.50),(0,.28),(.27,.50)],.045,MIENG,.012)],"o":[dia(0,.42,.17,.20,MIENG,.012)],"ngang":[net([(-.20,.42),(0,.44),(.20,.40)],.045,MIENG,.012)],
        "toe":[dia(0,.42,.31,.17,MIENG,.012),net([(-.25,.50),(0,.50),(.25,.50)],.055,TRANG,.022)],"meu":[net([(-.24,.30),(0,.50),(.24,.30)],.045,MIENG,.012)]}
    dau,DAU=giu
    return mo,nham,mg
M1=mat_(dau,DAU); M2=mat_(dau2,DAU2)
def mat(M,m,nham=False):
    mo,nh,mg=M
    for o in mo: o.hide_render=nham
    for o in nh: o.hide_render=not nham
    for k,L in mg.items():
        for o in L: o.hide_render=k!=m
# ---- quầy, bảng món
for r_ in range(13,16):                       # xây thêm tường vì máy nhìn cao hơn
    for x in range(-11-(r_%2),11,4): gach(x,4,r_*1.2,4,1,1.2,KEM)
for z in range(3): gach(1,-3,z*1.2,5,2,1.2,XANH if z<2 else TRANG,False)
hop((3.5,-2.0,3.8),(5.3,2.3,.4),GO,.09,4); MB=4.0
def chu(t,p,cao,m,cha=None,dam=.02):
    c_=D.curves.new("chu","FONT"); c_.body=t; c_.size=cao; c_.align_x=c_.align_y="CENTER"; c_.extrude=dam; c_.offset=cao*.018
    c_.materials.append(m); o=D.objects.new("chu",c_); C.objects.link(o); o.parent=cha; o.location=p; o.rotation_euler=(pi/2,0,0); return o
hop((3.0,2.8,10.25),(3.9,.2,3.4),GO,.08); hop((3.0,2.66,10.25),(3.55,.12,3.05),BANG,.04)
chu("MENU",(3.0,2.57,11.28),.76,VANG)
for i,t in enumerate(("Latte","Mocha","Muffin")): chu(t,(3.0,2.57,10.43-i*.68),.55,TRANG)
for o in list(D.objects):                      # bỏ đồng hồ, kệ lọ sau bảng
    if o.parent is None and o.type=="MESH" and o.location.x>.9 and o.location.y>2.5 and o.location.z>8 and o.data.materials[0] not in(KEM,XANH,BANG,VANG,GO): D.objects.remove(o)
# ---- đạo cụ (mỗi khung chỉ bật món cần)
TROI_=nhua("ManHinh",(.25,.55,.85),.15,0)
DC={}
def nhom(n):
    e=rong(n,(0,0,0),(0,0,0),None); DC[n]=e; return e
def ly(n,k,ten=""):
    e=nhom(n); tru((0,0,0),.40,1.3,GIAYLY,.03,e,r2=.52); tru((0,0,.72),.57,.16,TRANG,.05,e); tru((0,0,.86),.42,.14,TRANG,.04,e); tru((0,0,-.05),.48,.55,CAM,.01,e,r2=.51)
    if ten: chu(ten,(0,-.56,-.05),.36 if len(ten)>1 else .6,TRANG,e)
    e.scale=(k,k,k); return e
ly("lyS",.65,"S"); ly("lyM",.88,"M"); ly("lyL",1.15,"L"); ly("ly7",1.0); ly("lyW",1.25,"WAX")
for n,t,m in (("sua","MILK",TRANG),("yen","OAT",KEM)):
    e=nhom(n); hop((0,0,0),(.95,.7,1.35),m,.08,4,e); hop((0,0,.80),(.55,.5,.30),m,.10,4,e); tru((0,0,1.02),.14,.14,CAM,.02,e); chu(t,(0,-.40,0),.34,DEN,e)
e=nhom("banh"); tru((0,0,.35),.50,.70,CAM,.04,e,r2=.62); cau((0,0,.80),(.78,.78,.52),BANH,e)
for x,y,z in ((-.35,-.55,1.05),(.25,-.66,.95),(.05,-.40,1.24),(.48,-.35,1.07)): cau((x,y,z),(.10,.10,.10),CF,e)
e=nhom("may_the"); hop((0,0,.35),(1.1,.5,.9),DEN,.08,4,e,(-.25,0,0)); hop((0,-.31,.46),(.85,.06,.46),TRANG,.02,2,e,(-.25,0,0)); chu("X",(0,-.40,.46),.46,MIENG,e)
e=nhom("dt"); hop((0,0,0),(.62,.12,1.15),DEN,.09,4,e); hop((0,-.07,0),(.50,.02,.98),TROI_,.01,2,e)
e=nhom("tien"); hop((0,0,0),(1.15,.04,.62),BAC,.015,2,e); chu("$",(0,-.04,0),.46,TRANG,e)
e=nhom("vi"); hop((0,0,0),(1.0,.28,.72),GO,.10,4,e); hop((0,-.15,.08),(.96,.04,.10),DEN,.02,2,e)
e=nhom("but"); tru((0,0,0),.10,1.1,XANH,.02,e,(0,.9,0)); tru((-.47,0,-.375),.055,.22,DEN,.01,e,(0,.9,0))
def an(o,k):
    for x in [o]+list(o.children_recursive): x.hide_render=k
def dat(n,p,r=(0,0,0)):
    e=DC[n]; e.location=p; e.rotation_euler=r; an(e,False)
# ---- tay: cho chỗ cổ tay, tự tính khuỷu
L1,L2=1.12,1.18
def tay_toi(T_,V_,K_2,j,dich,cuc):
    S_=T_.matrix_world@V_[j].location; d=dich-S_; k=min(d.length,L1+L2-.03); u=d.normalized(); a=(L1*L1-L2*L2+k*k)/(2*k); h=math.sqrt(max(0,L1*L1-a*a)); p=cuc-u*cuc.dot(u); p.normalize(); E=S_+u*a+p*h
    RT=T_.matrix_world.to_quaternion(); q=(E-S_).to_track_quat("-Z","Y"); V_[j].rotation_mode=K_2[j].rotation_mode="QUATERNION"; V_[j].rotation_quaternion=RT.inverted()@q; K_2[j].rotation_quaternion=q.inverted()@((S_+u*k-E).to_track_quat("-Z","Y"))
for a in VAI+VAI2: a.scale=(1,1,1)
NG.location=(-2.0,-1.9,0); NG.rotation_euler=(0,0,.16); NG2.location=(2.7,.15,0); NG2.rotation_euler=(0,0,-.16)
def tay1(j,p,cuc=None): tay_toi(T,VAI,KH,j,V(p),V(cuc or ((.6,.3,-1) if j==0 else (-.6,.3,-1))))
def tay2(j,p,cuc=None): tay_toi(T2,VAI2,KH2,j,V(p),V(cuc or ((.8,.2,-1) if j==0 else (-.8,.2,-1))))
# tay số 0 ở bên phải màn hình, số 1 ở bên trái
def dien(i):
    for e in DC.values(): an(e,True)
    T.rotation_euler=(.03,0,0); T2.rotation_euler=(.04,0,0); DAU.rotation_euler=(.02,0,.12); DAU2.rotation_euler=(.04,0,-.22)
    bpy.context.view_layer.update()
    tay1(0,(-.35,-2.1,3.55)); tay1(1,(-3.65,-2.1,3.55)); tay2(0,(4.0,-.55,4.2)); tay2(1,(1.4,-.55,4.2))
    mat(M1,"cuoi"); mat(M2,"cuoi")
    if i==0:                                   # đang coi điện thoại thì tới lượt
        mat(M1,"o"); DAU.rotation_euler=(.16,0,.30); tay1(0,(-1.45,-3.0,4.75),(1,.2,-.5)); dat("dt",(-1.45,-3.4,5.35),(-.2,0,.25)); tay2(0,(4.6,-.9,6.1),(1,.1,-.6))
    if i==1:
        mat(M1,"toe"); DAU.rotation_euler=(-.05,0,.25); tay1(0,(.15,-2.5,6.3),(.4,.2,-1))
    if i==2:
        mat(M1,"toe")
        dat("lyS",(1.5,-2.6,MB+.47)); dat("lyM",(2.75,-2.6,MB+.62)); dat("lyL",(4.15,-2.6,MB+.80)); tay1(0,(.15,-2.8,4.9),(.4,.2,-1))
    if i==3:
        mat(M1,"ngang"); DAU.rotation_euler=(.06,.14,.15); tay2(0,(4.25,-.9,5.6),(1,.1,-.5)); tay2(1,(1.15,-.9,5.6),(-1,.1,-.5))
        dat("sua",(1.0,-1.35,6.55)); dat("yen",(4.45,-1.35,6.55)); tay1(0,(-1.25,-3.2,5.0),(1,.1,-.6))
    if i==4:
        mat(M1,"o"); DAU.rotation_euler=(.12,0,.35); dat("banh",(1.9,-2.5,MB)); tay1(1,(-2.25,-3.2,3.9),(-1,0,-.3)); tay1(0,(.1,-2.8,4.75))
    if i==5:                                   # thẻ bị từ chối, móc ví trả tiền mặt
        mat(M1,"ngang"); mat(M2,"meu"); dat("may_the",(1.55,-2.7,MB)); tay1(0,(.0,-2.9,4.8),(.5,.2,-1)); dat("tien",(.45,-3.35,5.0),(0,-.2,0)); tay1(1,(-2.3,-3.0,4.2),(-1,.3,-.5)); dat("vi",(-2.15,-3.4,4.15),(0,.15,0))
    if i==6:
        tay2(1,(1.3,-1.6,5.0),(-1,.2,-.6)); tay2(0,(2.7,-1.7,4.9),(1,.2,-.6)); dat("ly7",(1.05,-2.15,5.25)); dat("but",(2.15,-2.55,5.05))
    if i==7:
        mat(M1,"ngang"); mat(M2,"toe"); DAU.rotation_euler=(.2,0,.1); dat("lyW",(-1.75,-3.55,4.25))
        tay1(0,(-.85,-3.35,4.2),(1,.4,-.5)); tay1(1,(-2.7,-3.35,4.2),(-1,.4,-.5))
    bpy.context.view_layer.update()
cam.location=(.4,-23,8.6); nh=V((.4,-.9,6.2)); cam.rotation_euler=(nh-cam.location).to_track_quat("-Z","Y").to_euler(); K_.lens=46; K_.dof.focus_distance=(V((0,-2,5))-cam.location).length; K_.dof.aperture_fstop=1.0
c.samples=int(op.get("mau","32")); c.adaptive_threshold=.03; r.image_settings.file_format="PNG"; r.use_persistent_data=True
for i in ([int(x) for x in op["khung"].split(",")] if "khung" in op else range(8)):
    dien(i); r.filepath=f"{OUT}/{i}.png"; bpy.ops.render.render(write_still=True); print("KHUNG",i,flush=True)
