"""Hình mẫu: người đồ chơi (thiết kế riêng) trong bếp xếp gạch. 1 đơn vị = 1 núm gạch.  python mau.py ra.png [ti=50] [mau=48] [tho=2]"""
import bpy,bmesh,sys,math,random; from mathutils import Vector as V,Euler
pi=math.pi; op=dict(a.split("=") for a in sys.argv if "=" in a); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; D=bpy.data; C=s.collection
def nhua(n,c,ro=.24,sss=.08,ao=.35):
    m=D.materials.new(n); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); I=b.inputs
    I["Roughness"].default_value=ro; I["Coat Weight"].default_value=ao; I["Coat Roughness"].default_value=.12; I["Subsurface Weight"].default_value=sss; I["Subsurface Radius"].default_value=(.25,.12,.08)
    inf=t.nodes.new("ShaderNodeObjectInfo"); hs=t.nodes.new("ShaderNodeHueSaturation"); mr=t.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=.90; mr.inputs["To Max"].default_value=1.08
    t.links.new(inf.outputs["Random"],mr.inputs["Value"]); t.links.new(mr.outputs[0],hs.inputs["Value"]); hs.inputs["Color"].default_value=(*c,1); t.links.new(hs.outputs[0],I["Base Color"])
    no=t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=2.2; no.inputs["Detail"].default_value=6; tc=t.nodes.new("ShaderNodeTexCoord"); t.links.new(tc.outputs["Object"],no.inputs["Vector"])
    bu=t.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.05; bu.inputs["Distance"].default_value=.05; t.links.new(no.outputs[0],bu.inputs["Height"]); t.links.new(bu.outputs[0],I["Normal"]); return m
KEM=nhua("Kem",(.86,.70,.44)); XANH=nhua("Xanh",(.05,.30,.33)); BAC=nhua("BacHa",(.33,.62,.52)); TRANG=nhua("Trang",(.86,.84,.78)); CAM=nhua("Cam",(.85,.20,.06)); GO=nhua("Go",(.42,.19,.07)); DA=nhua("Da",(.93,.55,.32),.3,.2); TOC=nhua("Toc",(.10,.035,.016),.28); AO=nhua("Ao",(.50,.68,.86)); QUAN=nhua("Quan",(.05,.11,.27)); GIAY=nhua("Giay",(.88,.86,.80)); DEN=nhua("Den",(.012,.011,.012),.2,0); CF=nhua("CaPhe",(.085,.028,.010),.07,.0,.9); XAM=nhua("Xam",(.35,.37,.40)); MIENG=nhua("Mieng",(.30,.02,.02),.3,0); MA=nhua("Ma",(.90,.30,.18),.4,0); MATDEN=nhua("MatDen",(.010,.009,.010),.75,0,0); VANG=nhua("Vang",(.95,.55,.06))
def ob(n,me,m,cha=None,p=(0,0,0),r=(0,0,0)):
    o=D.objects.new(n,me); C.objects.link(o); 
    if not me.materials: me.materials.append(m)
    o.parent=cha; o.location=p; o.rotation_euler=r; return o
def vat(bm,muot=True):
    me=D.meshes.new("m"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth",[muot]*len(me.polygons)); return me
def khoi(sx,sy,sz,bo=.04,k=3,thon=1.):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: f=thon if v.co.z>0 else 1; v.co=(v.co.x*sx*f,v.co.y*sy*f,v.co.z*sz)
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bo,segments=k,profile=.5,affect="EDGES",clamp_overlap=True); return bm
def hop(p,sz,m,bo=.04,k=3,cha=None,r=(0,0,0),thon=1.): return ob("hop",vat(khoi(*sz,bo,k,thon)),m,cha,p,r)
def tru(p,rr,h,m,bo=.03,cha=None,r=(0,0,0),K=40,r2=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=K,radius1=rr,radius2=r2 or rr,depth=h); E=[e for e in bm.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)]
    bmesh.ops.bevel(bm,geom=E,offset=bo,segments=3,affect="EDGES"); return ob("tru",vat(bm),m,cha,p,r)
def cau(p,r_,m,cha=None): 
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1); [setattr(v,"co",V((v.co.x*r_[0],v.co.y*r_[1],v.co.z*r_[2]))) for v in bm.verts]; return ob("cau",vat(bm),m,cha,p)
def ong(P,r_,m,cha=None,kin=False):
    cv=D.curves.new("ong","CURVE"); cv.dimensions="3D"; cv.bevel_depth=r_; cv.bevel_resolution=8; cv.use_fill_caps=True; cv.resolution_u=16; sp=cv.splines.new("BEZIER"); sp.bezier_points.add(len(P)-1); sp.use_cyclic_u=kin
    for b,p in zip(sp.bezier_points,P): b.co=p; b.handle_left_type=b.handle_right_type="AUTO"
    return ob("ong",cv,m,cha)
KHO={}
def gach(x,y,z,nx,ny,h,m,num=True):        # góc trái-trước-dưới tại (x,y,z)
    k=(nx,ny,h,num,m.name)
    if k not in KHO:
        bm=khoi(nx-.025,ny-.025,h-.02,.045,2)
        if num:
            for i in range(nx):
                for j in range(ny):
                    t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=28,radius1=.30,radius2=.30,depth=.2); E=[e for e in t.edges if any(len(f.verts)>4 and f.normal.z>.5 for f in e.link_faces)]; bmesh.ops.bevel(t,geom=E,offset=.03,segments=2,affect="EDGES"); bmesh.ops.translate(t,verts=t.verts,vec=(i+.5-nx/2,j+.5-ny/2,h/2+.09)); q=D.meshes.new("t"); t.to_mesh(q); t.free(); bm.from_mesh(q)
        me=vat(bm); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.materials.append(m); KHO[k]=me
    return ob("gach",KHO[k],m,None,(x+nx/2,y+ny/2,z+h/2))
# ---- phòng bếp
for i in range(-5,6):
    for j in range(-5,3): gach(i*2-1,j*2-1,-.58,2,2,.4,TRANG if (i+j)%2 else BAC)
CS=(-5,-1.4,7.2,12.0)                       # lỗ cửa sổ x0,x1,z0,z1
for r_ in range(13):
    x=-11-(r_%2); z=r_*1.2
    while x<11:
        n=random.choice((2,3,4,4)); n=min(n,11-x+1)
        for (a,b) in ([(x,x+n)] if not(z+1.1>CS[2] and z<CS[3]) else [(x,min(x+n,-5)),(max(x,-1),x+n)]):
            if b-a>=1: gach(int(a),4,z,int(b-a),1,1.2,KEM if r_>2 else XANH)
        x+=n
for a,b in (((-3,4.3,7.25),(4.1,.9,.3)),((-3,4.3,12.0),(4.1,.9,.3)),((-4.9,4.3,9.6),(.3,.9,4.6)),((-1.1,4.3,9.6),(.3,.9,4.6)),((-3,4.45,9.6),(.2,.3,4.6)),((-3,4.45,9.6),(3.8,.3,.2))): hop(a,b,TRANG)
troi=D.materials.new("Troi"); troi.use_nodes=True; n_=troi.node_tree.nodes; e_=n_.new("ShaderNodeEmission"); e_.inputs[0].default_value=(.55,.80,1,1); e_.inputs[1].default_value=2.2; troi.node_tree.links.new(e_.outputs[0],next(x for x in n_ if x.type=="OUTPUT_MATERIAL").inputs[0]); hop((-3,7,9.6),(9,.1,8),troi)
for a,b in (((-8.5,5.3,8),(7,.2,17)),((5.5,5.3,8),(13,.2,17)),((-3,5.3,3.5),(4.4,.2,7.2)),((-3,5.3,14),(4.4,.2,3.8))): hop(a,b,GO)
# kệ, lọ, đồng hồ bên phải
gach(1,3,8.4,5,1,.4,GO)
for x,c,h in ((1.7,CAM,1.2),(2.9,BAC,.9),(4.1,VANG,1.3)): tru((x,3.5,8.8+h/2),.38,h,c); tru((x,3.5,8.8+h+.1),.30,.2,TRANG)
tru((2.7,3.85,11.6),1.25,.3,CAM,.06,r=(pi/2,0,0),K=64); tru((2.7,3.68,11.6),1.02,.1,TRANG,.02,r=(pi/2,0,0),K=64)
for g_,l in ((.5,.75),(-1.2,.5)): hop((2.7+math.sin(g_)*l/2,3.6,11.6+math.cos(g_)*l/2),(.10,.05,l),DEN,.02,r=(0,g_,0))
tru((2.7,3.57,11.6),.10,.08,DEN,.01,r=(pi/2,0,0))
# tủ bếp sau lưng + máy pha
for x in range(-10,10,2):
    for z in range(3): gach(x,2,z*1.2,2,2,1.2,XANH if z<2 else TRANG,False)
    hop((x+1,1.95,2.9),(.7,.12,.14),VANG,.04)
for x in range(-10,10,4): gach(x,2,3.6,4,2,.4,GO)
hop((-4.4,3.0,5.0),(1.7,1.5,2.0),CAM,.18,6); hop((-4.4,2.1,5.75),(1.1,.5,.4),XAM,.08); tru((-4.4,2.2,4.45),.42,.8,CF,.05); hop((-4.4,2.2,4.06),(1.3,1.0,.1),DEN,.03)
# ---- bàn
BX,BY,BZ=1.0,-3.2,3.0
for x in (2,6):
    for y in (-3,-1):
        for z in range(2): gach(x,y,z*1.2,1,1,1.2,GO)
        gach(x,y,2.4,1,1,.6,GO,False)
hop((BX+3.5,BY+1.9,BZ+.2),(7,3.8,.4),GO,.09,4); MB=BZ+.4
for i in range(7):
    for y in (BY+3.35,): tru((BX+.5+i,y,MB+.09),.30,.2,GO)
# ly đổ nằm, miệng quay về phía anh chàng
LY=D.objects.new("Ly",None); C.objects.link(LY); LY.location=(3.75,-1.5,MB+.60); LY.rotation_euler=(0,-pi/2-.02,.22)
bm=bmesh.new(); pr=[(0,-.7),(.52,-.7),(.60,-.62),(.60,.66),(.56,.70),(.50,.66),(.50,-.52),(0,-.54)]; K=56; R=[[bm.verts.new((x*math.cos(2*pi*i/K),x*math.sin(2*pi*i/K),z)) for i in range(K)] for x,z in pr]
for a,b in zip(R,R[1:]):
    for i in range(K): bm.faces.new((a[i],a[(i+1)%K],b[(i+1)%K],b[i]))
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); ob("ly",vat(bm),TRANG,LY)
ong([(.56,0,.38),(1.0,0,.30),(1.05,0,-.15),(.56,0,-.38)],.10,TRANG,LY)
for z in (.25,.05): 
    t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=False,segments=56,radius1=.607,radius2=.607,depth=.1); ob("vong",vat(t),CAM,LY,(0,0,z))
# cà phê = miếng nhựa tròn, không miếng nào đè miếng nào
DAT=[]
def dat_(x,y,rr,z): DAT.append((x,y,rr)); tru((x,y,z+.07),rr,.14,CF,.045,K=36)
for _ in range(4000):
    rr=random.choice((.48,.34,.24)) if len(DAT)>3 else .48; u=random.random(); x=2.95-u*1.75+random.gauss(0,.12); y=-2.05+random.gauss(0,.25+.45*u)
    if x-rr<BX+.1 or y-rr<BY+.12 or y+rr>BY+3.0 or x+rr>3.0: continue
    if all(math.hypot(x-a,y-b)>rr+c+.015 for a,b,c in DAT): dat_(x,y,rr,MB)
for x,z,rr in ((.86,2.95,.26),(.80,2.2,.22),(.84,1.35,.24),(.78,.75,.18)): cau((x,-2.1,z),(rr*.85,rr*.85,rr*1.15),CF)
SAN=[]
for _ in range(200):
    rr=random.choice((.42,.3,.2)); x=.85+random.gauss(0,.5); y=-2.2+random.gauss(0,.4)
    if x<1.9 and all(math.hypot(x-a,y-b)>rr+c+.02 for a,b,c in SAN) and len(SAN)<7: SAN.append((x,y,rr)); tru((x,y,.07),rr,.14,CF,.045,K=36)
for x,y,z,rr in (): cau((x,y,z),(rr,rr,rr*1.15),CF)
# ---- người đồ chơi
def rong(n,p,r,cha): e=D.objects.new(n,None); C.objects.link(e); e.parent=cha; e.location=p; e.rotation_euler=r; return e
NG=rong("Nguoi",(-1.25,-1.2,0),(0,0,.2),None)
CAO=3.25
for i in (1,-1):                              # chân: dài, giày da
    h=rong("Hong",(i*.56,0,CAO+.05),(.09 if i>0 else -.13,0,0),NG); hop((0,0,-1.30),(.92,1.0,2.55),QUAN,.30,8,h)
    g=rong("Co",(0,0,-2.72),(-.09 if i>0 else .13,0,0),h); hop((0,-.26,-.20),(.98,1.6,.50),GO,.24,8,g); hop((0,-.26,-.40),(1.04,1.66,.16),DEN,.07,4,g)
T=rong("Than",(0,0,CAO),(.08,0,0),NG); hop((0,0,.10),(2.0,1.15,.55),QUAN,.24,7,T); hop((0,0,1.48),(2.10,1.25,2.45),AO,.48,10,T,thon=1.18)
hop((0,-.01,.40),(2.06,1.22,.20),DEN,.08,4,T); hop((0,-.63,.40),(.36,.10,.26),VANG,.04,3,T)
tru((0,0,2.72),.46,.34,DA,.06,T,K=48)
for i in (1,-1): hop((i*.27,-.50,2.66),(.50,.42,.16),TRANG,.06,4,T,(.55,i*.50,i*.25))       # cổ áo
hop((0,-.74,2.44),(.34,.20,.30),CAM,.08,5,T); hop((0,-.735,1.62),(.40,.12,1.45),CAM,.055,4,T,(-.05,0,0),.72)   # cà vạt
DAU=rong("Dau",(0,0,2.84),(.05,.08,.12),T); DAU.scale=(.80,.80,.84); dau=hop((0,0,1.02),(2.35,2.1,2.05),DA,.72,14,DAU)
for i in (1,-1): tru((i*1.17,.05,.95),.30,.26,DA,.10,DAU,(0,pi/2,0))
def in_(P,m,cao):                             # hình in lên mặt: chiếu lưới dày lên đầu
    o=P; o.data.materials.clear(); o.data.materials.append(m); w=o.modifiers.new("S","SHRINKWRAP"); w.target=dau; w.wrap_method="PROJECT"; w.use_project_y=True; w.use_project_x=w.use_project_z=False; w.use_positive_direction=True; w.use_negative_direction=False; w.offset=cao; return o
def dia(x,z,a,b,m,cao):
    bm=bmesh.new(); R_=[[bm.verts.new((x+a*r/8*math.cos(2*pi*i/48),-2,z+b*r/8*math.sin(2*pi*i/48))) for i in range(48)] for r in range(1,9)]; c=bm.verts.new((x,-2,z))
    for i in range(48): bm.faces.new((c,R_[0][i],R_[0][(i+1)%48]))
    for p,q in zip(R_,R_[1:]):
        for i in range(48): bm.faces.new((p[i],q[i],q[(i+1)%48],p[(i+1)%48]))
    return in_(ob("in",vat(bm),m,DAU),m,cao)
def net(P,w,m,cao):
    bm=bmesh.new(); N=40; L=[]
    for i in range(N+1):
        u=i/N; p=(1-u)**2*V(P[0])+2*u*(1-u)*V(P[1])+u*u*V(P[2]); t=(2*(1-u)*(V(P[1])-V(P[0]))+2*u*(V(P[2])-V(P[1]))).normalized(); n=V((-t.y,t.x)); ww=w*min(1,math.sqrt(max(0,1-abs(2*u-1)**6))+.02)
        L.append([bm.verts.new((p.x+n.x*ww*k,-2,p.y+n.y*ww*k)) for k in (-1,-.33,.33,1)])
    for a,b in zip(L,L[1:]):
        for k in range(3): bm.faces.new((a[k],a[k+1],b[k+1],b[k]))
    return in_(ob("net",vat(bm),m,DAU),m,cao)
for i in (1,-1):
    dia(i*.45,1.10,.235,.255,TRANG,.010); dia(i*.45+.05,1.06,.125,.145,MATDEN,.020); dia(i*.45+.085,1.11,.04,.045,TRANG,.030)
    net([(i*.20,1.47),(i*.44,1.62),(i*.76,1.45)],.075,TOC,.012)
hop((0,-1.07,.86),(.20,.20,.34),DA,.09,7,DAU)
dia(0,.42,.20,.17,MIENG,.012); net([(-.15,.515),(0,.53),(.15,.515)],.035,TRANG,.022)
# tóc đúc một miếng: gộp nhiều khối rồi làm mịn
bm=bmesh.new()
def them(p,r,g=(0,0,0)):
    t=bmesh.new(); bmesh.ops.create_uvsphere(t,u_segments=28,v_segments=18,radius=1); E=Euler(g).to_matrix()
    for v in t.verts: v.co=E@V((v.co.x*r[0],v.co.y*r[1],v.co.z*r[2]))+V(p)
    q=D.meshes.new("t"); t.to_mesh(q); t.free(); bm.from_mesh(q)
them((0,.24,1.66),(1.24,1.02,.60)); them((0,.66,1.10),(1.20,.60,.95))
for i in (1,-1): them((i*1.06,.10,1.42),(.20,.46,.52))
for k in range(9):                              # tóc chải lệch: rẽ ngôi một bên, vuốt sang bên kia
    u=k/8; them((-.62+1.45*u,-.46-.12*math.sin(pi*u),2.10-.26*u*u),(.34,.62,.27),(.35,.15+.5*u,-.35))
for k in range(4): them((-.80-.06*k,-.50+.34*k,1.96),(.24,.34,.26),(.2,-.6,.2))
toc=ob("Toc",vat(bm),TOC,DAU); w=toc.modifiers.new("R","REMESH"); w.mode="VOXEL"; w.voxel_size=.035; w.use_smooth_shade=True; w=toc.modifiers.new("M","SMOOTH"); w.iterations=5; w.factor=.5
# tay: khớp cầu, cánh tay, cẳng tay, bàn tay có ngón cái
def tay(i,vai,khuyu,co):
    a=rong("Vai",(i*1.30,0,2.26),vai,T); a.scale=(.92,.92,1.08); cau((0,0,0),(.42,.42,.42),AO,a); hop((0,0,-.55),(.66,.68,1.25),AO,.30,8,a); k=rong("Khuyu",(0,0,-1.12),khuyu,a); cau((0,0,0),(.335,.335,.335),AO,k); hop((0,0,-.45),(.60,.62,.95),AO,.27,8,k); tru((0,0,-.90),.335,.16,TRANG if i>0 else DEN,.05,k); i<0 and tru((0,-.34,-.90),.19,.10,VANG,.03,k,(pi/2,0,0)); tru((0,0,-1.0),.2,.3,DA,.04,k)
    b=rong("Ban",(0,0,-1.18),co,k); hop((0,0,-.26),(.62,.40,.62),DA,.19,8,b); hop((0,0,-.62),(.56,.34,.42),DA,.16,7,b); hop((-i*.36,-.04,-.22),(.24,.26,.52),DA,.115,6,b,(0,i*.55,0))
tay(1,(-.55,-1.15,0),(-.35,-1.35,0),(0,0,0)); tay(-1,(-.45,.75,0),(-.35,1.85,0),(0,0,0))
for o in D.objects:                           # cạnh sắc như nhựa đúc
    if o.name.startswith(("gach","hop","tru")): o.modifiers.new("WN","WEIGHTED_NORMAL").weight=100
# ---- đèn, máy
def den(p,nhin,e,c,sz):
    l=D.lights.new("L","AREA"); l.energy=e; l.color=c; l.size=sz; o=D.objects.new("L",l); C.objects.link(o); o.location=p; o.rotation_euler=(V(nhin)-V(p)).to_track_quat("-Z","Y").to_euler()
den((-7,-9,13),(-.5,-1,4),1500,(1,.86,.68),4); den((9,-10,7),(0,-1,4),420,(.72,.84,1),7); den((-3,3.6,10),(-1,-1.5,4),420,(.75,.88,1),3); den((3,1.5,13),(-1.2,-1,6),420,(1,.8,.55),2)
w=D.worlds.new("W"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.72,.68,1); w.node_tree.nodes["Background"].inputs[1].default_value=.35
K_=D.cameras.new("K"); cam=D.objects.new("K",K_); C.objects.link(cam); s.camera=cam; cam.location=(1.3,-22,8.6); nh=V((.0,-.6,5.2)); cam.rotation_euler=(nh-cam.location).to_track_quat("-Z","Y").to_euler(); K_.lens=49; K_.dof.use_dof=True; K_.dof.focus_distance=(V((-1.4,-2.2,5.5))-cam.location).length; K_.dof.aperture_fstop=.055*10
r=s.render; r.engine="CYCLES"; c=s.cycles; c.device="CPU"; c.samples=int(op.get("mau","48")); c.use_denoising=True; c.max_bounces=6; c.adaptive_threshold=.02; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=int(op.get("ti","50")); r.threads_mode="FIXED"; r.threads=int(op.get("tho","2")); s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.view_settings.exposure=.25
r.filepath=sys.argv[1]; r.image_settings.file_format="PNG"; bpy.ops.render.render(write_still=True); print("XONG")
