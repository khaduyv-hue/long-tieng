"""Căn phòng đêm mưa: python room.py <char.blend> <canh.blend>"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings("ignore")
import bpy,math,random,numpy as np; from mathutils import Vector as V; import mats; from mats import new,simple,N
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc=bpy.context.scene; random.seed(7)
C=bpy.data.collections.new("Phong"); sc.collection.children.link(C)
def put(o): 
    for c in o.users_collection: c.objects.unlink(o)
    C.objects.link(o); return o
def box(n,c,s,mat,bev=.003,rz=0,rx=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(rx,0,rz)); o=put(bpy.context.object); o.name=n; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev: m=o.modifiers.new("b","BEVEL"); m.width=bev; m.segments=3
    o.data.materials.append(mat); return o
def cyl(n,a,b,r,mat,r2=None,v=40):
    a,b=V(a),V(b); bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=(b-a).length,location=(a+b)/2,rotation=(b-a).to_track_quat("Z","Y").to_euler()); o=put(bpy.context.object); o.name=n; bpy.ops.object.shade_smooth_by_angle(); o.data.materials.append(mat); return o
def lathe(n,c,prof,mat):
    K=48; vs=[(r*math.cos(2*math.pi*i/K),r*math.sin(2*math.pi*i/K),z) for r,z in prof for i in range(K)]; fs=[(j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i) for j in range(len(prof)-1) for i in range(K)]
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.polygons.foreach_set("use_smooth",[True]*len(fs)); o=bpy.data.objects.new(n,me); C.objects.link(o); o.location=c; me.materials.append(mat); return o
def plane(n,pts,mat):
    me=bpy.data.meshes.new(n); me.from_pydata(pts,[],[(0,1,2,3)]); u=me.uv_layers.new()
    for l,q in zip(u.data,((0,0),(1,0),(1,1),(0,1))): l.uv=q
    o=bpy.data.objects.new(n,me); C.objects.link(o); me.materials.append(mat); return o
def wood(name,a,b,axis=0,sc_=1.,rough=.45,planks=0):
    mat=bpy.data.materials.new(name); m=N(mat); p=m.n("ShaderNodeNewGeometry").outputs["Position"]; s=[14*sc_]*3; s[axis]=1.1*sc_; mp=m.n("ShaderNodeMapping",{"Vector":p,"Scale":s}); g=m.noise(mp,3,8,.65); f=m.noise(mp,16,5,.7); k=m.mix(m.rng(g,.32,.68,0,1),(*a,1),(*b,1)); k=m.mix(m.rng(f,.5,.7,0,.35),k,tuple(x*.35 for x in a)+(1,)); h=f
    if planks:
        x=m.n("ShaderNodeSeparateXYZ",{0:p}).outputs[1-axis]; fr=m.math("FRACT",m.math("MULTIPLY",x,planks)); e=m.math("LESS_THAN",fr,.018); w=m.n("ShaderNodeTexWhiteNoise",{"W":m.math("FLOOR",m.math("MULTIPLY",x,planks))},noise_dimensions="1D").outputs[0]; k=m.mix(m.rng(w,0,1,0,.45),k,(*[x*.5 for x in a],1)); k=m.mix(e,k,(.005,.003,.002,1))
    m.P(Base_Color=k,Roughness=m.rng(f,.3,.7,rough-.08,rough+.15),Normal=m.bump(h,.0012,.35)); return mat
def tex(name,file,emit=0,rough=.7):
    mat=bpy.data.materials.new(name); m=N(mat); i=m.img(file,"sRGB")
    if emit: m.P(Base_Color=(0,0,0,1),Emission_Color=i,Emission_Strength=emit,Roughness=.2)
    else: m.P(Base_Color=i,Roughness=rough)
    return mat
def glow(name,col,e): return simple(name,(0,0,0),.5,0,Emission_Color=(*col,1),Emission_Strength=e)
walnut=wood("GoOcCho",(.10,.045,.022),(.23,.115,.058)); dark=wood("GoToi",(.045,.022,.013),(.10,.05,.028),2); floor=wood("SanGo",(.075,.035,.018),(.19,.095,.05),1,.8,.35,7)
wm=new("Tuong"); g=wm.n("ShaderNodeNewGeometry").outputs["Position"]; wm.P(Base_Color=wm.mix(wm.rng(wm.noise(g,1.8,6),.35,.65,0,1),(.17,.15,.125,1),(.235,.205,.165,1)),Roughness=.88,Normal=wm.bump(wm.noise(g,60,6),.002,.35)); wall=bpy.data.materials["Tuong"]
trim=simple("Vien",(.055,.05,.047),.45); blk=simple("Den",(.012,.012,.014),.35); met=simple("KimLoai",(.55,.45,.30),.28,1.); steel=simple("Thep",(.10,.10,.11),.35,1.)
Y=-1.18; H=2.75; X=2.4; B=2.7
box("San",(0,(Y+B)/2,-.05),(2*X,B-Y+.4,.1),floor,0); box("Tran",(0,(Y+B)/2,H+.05),(2*X,B-Y+.4,.1),wall,0); box("TuongSau",(0,B+.05,H/2),(2*X,.1,H),wall,0)
for s in (1,-1): box("TuongBen",(s*(X+.05),(Y+B)/2,H/2),(.1,B-Y+.2,H),wall,0)
# tường cửa sổ
wx,ww,z0,z1=.92,.78,.92,2.35
box("T",(0,Y-.06,z0/2),(2*X,.12,z0),wall,0); box("T",(0,Y-.06,(z1+H)/2),(2*X,.12,H-z1),wall,0); box("T",(0,Y-.06,(z0+z1)/2),(2*wx-ww,.12,z1-z0),wall,0)
for s in (1,-1): e=wx+ww/2; box("T",(s*(e+X)/2,Y-.06,(z0+z1)/2),(X-e,.12,z1-z0),wall,0)
gm=bpy.data.materials.new("KinhMua"); m=N(gm); p=m.n("ShaderNodeNewGeometry").outputs["Position"]; dist=m.n("ShaderNodeMix",data_type="VECTOR"); 
v1=m.n("ShaderNodeTexVoronoi",{"Vector":p,"Scale":75.}); r1=m.n("ShaderNodeSeparateColor",{0:v1.outputs["Color"]}).outputs[0]; d1=m.math("SUBTRACT",m.math("MULTIPLY",r1,.42),v1.outputs["Distance"]); drop=m.math("GREATER_THAN",d1,0)
mp=m.n("ShaderNodeMapping",{"Vector":p,"Scale":(42.,42.,2.2)}); st=m.math("GREATER_THAN",m.noise(mp,1,2),.70); mask=m.math("MAXIMUM",drop,m.math("MULTIPLY",st,.6))
gl=m.n("ShaderNodeBsdfGlass",{"Roughness":.0,"IOR":1.12,"Normal":m.bump(m.math("MAXIMUM",d1,0),.02,1.)}); tr=m.n("ShaderNodeBsdfTransparent",{0:(.86,.9,.95,1)}); gs=m.n("ShaderNodeBsdfAnisotropic",{"Roughness":.0}); fr=m.n("ShaderNodeFresnel",{"IOR":1.4}); mx=m.n("ShaderNodeMixShader",{0:m.math("MULTIPLY",fr.outputs[0],.6)}); m.t.links.new(tr.outputs[0],mx.inputs[1]); m.t.links.new(gs.outputs[0],mx.inputs[2]); m2=m.n("ShaderNodeMixShader",{0:mask}); m.t.links.new(mx.outputs[0],m2.inputs[1]); m.t.links.new(gl.outputs[0],m2.inputs[2]); m.t.links.new(m2.outputs[0],m.out.inputs[0])
shade=mats.fabric("Rem",(.40,.36,.33)); iron=simple("LoSuoi",(.20,.19,.175),.4)
for s in (1,-1):
    x=s*wx
    for dx in (-1,1): box("Khung",(x+dx*(ww/2+.03),Y+.012,(z0+z1)/2),(.10,.05,z1-z0+.16),trim,.006); box("Khung",(x+dx*(ww/2-.02),Y-.05,(z0+z1)/2),(.045,.05,z1-z0),trim)
    box("Khung",(x,Y+.012,z1+.05),(ww+.22,.07,.12),trim,.008); box("Be",(x,Y+.03,z0-.02),(ww+.24,.14,.045),trim,.008); box("Song",(x,Y-.045,(z0+z1)/2-.06),(ww,.045,.045),trim)
    plane("Kinh",[(x-ww/2,Y-.055,z0),(x+ww/2,Y-.055,z0),(x+ww/2,Y-.055,z1),(x-ww/2,Y-.055,z1)],gm); box("Rem",(x,Y-.012,z1-.17),(ww-.05,.004,.36),shade,0); cyl("Rem",(x-ww/2+.03,Y-.012,z1-.35),(x+ww/2-.03,Y-.012,z1-.35),.009,shade)
    for i in range(12): cyl("LoSuoi",(x-.33+i*.06,Y+.10,.14),(x-.33+i*.06,Y+.10,.72),.021,iron,v=20)
    for z in (.16,.70): cyl("LoSuoi",(x-.36,Y+.10,z),(x+.36,Y+.10,z),.02,iron,v=20)
plane("ThanhPho",[(-4.3,Y-5,-1.1),(4.3,Y-5,-1.1),(4.3,Y-5,4.3),(-4.3,Y-5,4.3)],tex("ThanhPho","thanhpho.png",3.2))
# mưa
rm=glow("Mua",(.55,.68,1),.35); vs=[];fs=[]
for i in range(3600): x,y,z=random.uniform(-3,3),Y-random.uniform(.3,3),random.uniform(0,12.8); l=random.uniform(.05,.14); w=.0011; k=len(vs); vs+=[(x-w,y,z),(x+w,y,z),(x+w+.012,y,z+l),(x-w+.012,y,z+l)]; fs.append((k,k+1,k+2,k+3))
n_=len(vs); fs+=[tuple(j+n_ for j in q) for q in fs]; vs+=[(x,y,z+12.8) for x,y,z in vs]
me=bpy.data.meshes.new("Mua"); me.from_pydata(vs,[],fs); o=bpy.data.objects.new("Mua",me); C.objects.link(o); me.materials.append(rm)
# bàn
D=.745; box("Ban",(0,-.64,D-.02),(2.0,.80,.04),walnut,.006)
for x in (-.92,.92):
    for y in (-.98,-.30): box("ChanBan",(x,y,(D-.04)/2),(.055,.055,D-.04),walnut)
box("NganKeo",(0,-.99,D-.10),(1.8,.03,.12),walnut)
# vở mở, đúng dưới ngòi bút
def book_page(n,x0,x1,mat,flip):
    K=16; vs=[];y0,y1=-.665,-.375
    for i in range(K+1):
        t=i/K; x=x0+(x1-x0)*t; q=t if not flip else 1-t; z=D+.0118-.0075*math.exp(-q*14)+.0012*math.sin(q*3); vs+=[(x,y0,z),(x,y1,z)]
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(K)]); u=me.uv_layers.new()
    for p in me.polygons:
        for li,vi in zip(p.loop_indices,p.vertices): t=(vi//2)/K; u.data[li].uv=(1-t,1. if vi%2 else 0.)
    for d in u.data: d.uv=(d.uv[0],1-d.uv[1]) if False else (d.uv[0],1-d.uv[1])
    me.polygons.foreach_set("use_smooth",[True]*K); me.materials.append(mat); o=bpy.data.objects.new(n,me); C.objects.link(o); s=o.modifiers.new("d","SOLIDIFY"); s.thickness=.009; s.offset=-1
sp=.085
book_page("Vo",sp,sp+.205,tex("Vo1","vo1.png"),False); book_page("Vo",sp-.205,sp,tex("Vo2","vo2.png"),True); box("BiaVo",(sp,-.52,D+.0013),(.424,.302,.0026),simple("Bia",(.05,.09,.10),.6),.001)
# màn hình, bàn phím
R=math.radians
def monitor(x,y,rz,file):
    e=bpy.data.objects.new("ManHinh",None); C.objects.link(e); e.location=(x,y,D); e.rotation_euler=(0,0,rz); L=[]
    L+=[box("MH",(0,0,.33),(.62,.022,.365),blk,.006),box("MH",(0,-.03,.16),(.05,.02,.32),steel),box("MH",(0,-.02,.006),(.24,.17,.012),steel,.005),plane("MH",[(.302,.0125,.158),(-.302,.0125,.158),(-.302,.0125,.503),(.302,.0125,.503)],tex("ManHinh"+file,file,1.3))]
    for o in L: o.parent=e
monitor(-.62,-.86,R(-24),"manhinh.png")
kb=simple("Phim",(.05,.052,.06),.55); box("BanPhim",(-.60,-.50,D+.008),(.36,.125,.014),blk,.004,R(-14))
e=bpy.data.objects.new("Phim",None); C.objects.link(e); e.location=(-.60,-.50,D+.017); e.rotation_euler=(0,0,R(-14))
for i in range(16):
    for j in range(5): o=box("P",((i-7.5)*.0215,(j-2)*.0225,0),(.018,.018,.007),kb,.002); o.parent=e
# sách
pal=[(.30,.06,.05),(.06,.12,.18),(.10,.17,.12),(.42,.30,.14),(.46,.42,.36),(.13,.08,.12),(.05,.06,.08),(.36,.17,.08)]; bm=[simple(f"Sach{i}",c,.55) for i,c in enumerate(pal)]; paper=simple("Giay",(.72,.66,.54),.85); gold=met
def flat(x,y,z,n,sx=.23,sy=.165):
    for i in range(n): h=random.uniform(.018,.042); a=random.uniform(-.16,.16); w=sx*random.uniform(.85,1.05); box("Sach",(x,y,z+h/2),(w,sy,h),random.choice(bm),.003,a); box("Ruot",(x-math.sin(a)*.004,y+math.cos(a)*.004,z+h/2),(w*.97,sy*1.0,h*.72),paper,.001,a); z+=h
    return z
top=flat(.50,-.86,D,5); flat(.80,-.72,D,3)
def shelf(x,y,z,w,face,dens=.95):
    p=-w/2
    while p<w/2-.03:
        t=random.uniform(.016,.046); h=random.uniform(.19,.27); 
        if random.random()<dens: box("Sach",(x+p+t/2 if face else x,y if face else y+p+t/2,z+h/2),(t,.16,h) if face else (.16,t,h),random.choice(bm),.002)
        p+=t+.001
# kệ giữa hai cửa sổ
for z in (1.45,1.80,2.15): box("Ke",(0,Y+.11,z),(.86,.2,.025),dark)
for x in (-.43,.43): box("Ke",(x,Y+.11,1.86),(.025,.2,.90),dark)
shelf(-.12,Y+.10,1.463,.56,1); shelf(.08,Y+.10,1.813,.62,1); shelf(-.05,Y+.10,2.163,.66,1)
# tủ sách lớn phía sau
bx=-1.05; 
for i in range(6): box("Tu",(bx,B-.17,.08+i*.42),(1.7,.32,.03),dark)
for x in (bx-.85,bx,bx+.85): box("Tu",(x,B-.17,1.13),(.03,.32,2.15),dark)
for i in range(5):
    for k in (-1,1): shelf(bx+k*.425,B-.2,.095+i*.42,random.uniform(.55,.78),1,.97)
# bảng ghim + giường + tủ đầu giường
plane("Bang",[(1.55,B-.012,1.25),(.45,B-.012,1.25),(.45,B-.012,2.05),(1.55,B-.012,2.05)],tex("Bang","bangghim.png",0,.9))
for a,b in (((1.0,B-.01,1.235),(1.16,.03,.04)),((1.0,B-.01,2.065),(1.16,.03,.04)),((.435,B-.01,1.65),(.04,.03,.87)),((1.565,B-.01,1.65),(.04,.03,.87))): box("KhungBang",a,b,walnut)
box("Giuong",(1.55,1.75,.2),(1.5,1.8,.24),dark,.01)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=110,y_subdivisions=120,size=1,location=(1.55,1.72,.52)); o=put(bpy.context.object); o.scale=(1.6,1.75,1); bpy.ops.object.transform_apply(scale=True,location=False)
from mathutils import noise
for v in o.data.vertices:
    x,y,_=v.co; ed=min(.8-abs(x),.875-abs(y)); v.co.z=-.20*math.exp(-max(ed,0)*13)+.05*noise.noise(V((x*2.3,y*2.3,1)))+.035*abs(noise.noise(V((x*5+y*3,y*4,4))))+.012*noise.noise(V((x*14,y*14,2)))
bpy.ops.object.shade_smooth(); o.data.materials.append(mats.fabric("Chan",(.17,.20,.17),500))
for x in (1.2,1.95):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=(x,2.4,.66)); o=put(bpy.context.object); o.scale=(.33,.2,.09); o.rotation_euler=(.35,0,0); bpy.ops.object.shade_smooth(); o.data.materials.append(mats.fabric("Goi",(.5,.46,.4),500))
# đèn tường
def sconce(x,y,z,e):
    lathe("Chao",(x,y,z),[(.075,-.07),(.05,.07)],simple("ChaoDen",(.9,.75,.5),.9,0,Emission_Color=(1,.55,.22,1),Emission_Strength=3.2)); cyl("Den",(x,y,z-.12),(x,y,z-.02),.008,met); 
    l=bpy.data.lights.new("DenTuong","POINT"); l.energy=e; l.color=(1,.60,.30); l.shadow_soft_size=.06; q=bpy.data.objects.new("DenTuong",l); C.objects.link(q); q.visible_glossy=False; q.location=(x,y,z+.10)
sconce(.12,B-.13,1.75,58); sconce(-X+.14,.2,1.75,46); sconce(X-.14,-.2,1.75,28)
# đèn bàn: chiếu xuống vở, hắt lên mặt
lp=(-.24,-.90,D); cyl("DenBan",(lp[0],lp[1],D),(lp[0],lp[1],D+.018),.075,blk); a=V((lp[0],lp[1],D+.02)); b=V((-.37,-.90,D+.30)); c=V((-.17,-.735,D+.485)); cyl("DenBan",a,b,.0065,met); cyl("DenBan",b,c,.0065,met)
for q in (a,b,c): 
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.013,location=q); o=put(bpy.context.object); bpy.ops.object.shade_smooth(); o.data.materials.append(blk)
dr=(V((.04,-.50,D))-c).normalized(); o=lathe("ChoaDen",c,[(.018,-.01),(.03,-.02),(.072,-.10),(.074,-.10),(.032,-.015),(.016,0)],simple("ChoaDen",(.02,.045,.04),.3,.2)); o.rotation_euler=(-dr).to_track_quat("Z","Y").to_euler()
bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,location=c+dr*.06); o=put(bpy.context.object); o.data.materials.append(glow("Bong",(1,.66,.36),30)); o.visible_shadow=False
l=bpy.data.lights.new("DenBan","SPOT"); l.energy=26; l.color=(1,.78,.55); l.spot_size=R(118); l.spot_blend=.7; l.shadow_soft_size=.035; q=bpy.data.objects.new("DenBan",l); C.objects.link(q); q.location=c+dr*.085; q.rotation_euler=dr.to_track_quat("-Z","Y").to_euler()
# cốc, tai nghe, cây, ống bút
mug=simple("Coc",(.62,.56,.47),.35); lathe("Coc",(.42,-.60,D),[(0,.002),(.034,.002),(.039,.008),(.040,.088),(.0375,.088),(.036,.012),(0,.012)],mug); lathe("CaPhe",(.42,-.60,D),[(0,.075),(.0375,.075)],simple("CaPhe",(.03,.012,.006),.08))
def quai(c,mat):          # quai cốc nửa bầu dục, đủ chỗ luồn hai ngón
    K,Q=28,12; vs=[]
    for i in range(K+1):
        a=-math.pi/2+math.pi*i/K; p=V((.038+.034*math.cos(a),0,.030*math.sin(a))); n_=V((math.cos(a)/.034,0,math.sin(a)/.030)).normalized()
        for j in range(Q): b=2*math.pi*j/Q; q=p+n_*.0044*math.cos(b)+V((0,.0062*math.sin(b),0)); vs.append(tuple(q))
    me=bpy.data.meshes.new("QuaiCoc"); me.from_pydata(vs,[],[(i*Q+j,i*Q+(j+1)%Q,(i+1)*Q+(j+1)%Q,(i+1)*Q+j) for i in range(K) for j in range(Q)]); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); o=bpy.data.objects.new("QuaiCoc",me); C.objects.link(o); o.location=c; me.materials.append(mat); return o
quai((.42,-.60,D+.045),mug)
lathe("OngBut",(-.02,-.93,D),[(0,.003),(.036,.003),(.036,.10),(.033,.10),(.033,.01)],simple("Ong",(.10,.13,.12),.5))
for i in range(6): a=random.uniform(0,6.3); cyl("ButChi",(-.02+.01*math.cos(a),-.93+.01*math.sin(a),D+.01),(-.02+.034*math.cos(a),-.93+.034*math.sin(a),D+.165+random.uniform(-.02,.02)),.0036,random.choice(bm+[gold]),v=8)
lathe("Chau",(.96,Y+.06,z0),[(0,.0),(.045,0),(.062,.10),(.056,.10),(.052,.085),(0,.085)],simple("Dat",(.36,.15,.08),.8)); lf=simple("La",(.05,.14,.045),.4)
for i in range(26):
    a=random.uniform(0,6.28); t=random.uniform(.5,1.15); L=random.uniform(.13,.24); vs=[];K=8
    for k in range(K+1): u=k/K; r=L*u*math.sin(t); h=L*u*math.cos(t)-.10*u*u*L*6*math.sin(t); w=.017*math.sin(math.pi*min(1,u*.92+.06)); vs+=[(r*math.cos(a)-w*math.sin(a),r*math.sin(a)*.6+w*math.cos(a),h),(r*math.cos(a)+w*math.sin(a),r*math.sin(a)*.6-w*math.cos(a),h)]
    me=bpy.data.meshes.new("La"); me.from_pydata(vs,[],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(K)]); me.polygons.foreach_set("use_smooth",[True]*K); o=bpy.data.objects.new("La",me); C.objects.link(o); o.location=(.96,Y+.07,z0+.085); me.materials.append(lf)
# ghế
fb=mats.fabric("NemGhe",(.05,.055,.06),700); box("Ghe",(0,.03,.405),(.50,.50,.075),fb,.03); o=box("LungGhe",(0,.295,.70),(.40,.045,.30),fb,.022,0,R(-7)); box("Ghe",(0,.33,.50),(.06,.02,.36),blk); cyl("Ghe",(0,.03,.08),(0,.03,.37),.026,steel)
for i in range(5): a=i*2*math.pi/5+.3; q=(.30*math.cos(a),.03+.30*math.sin(a),.07); cyl("Ghe",(0,.03,.10),q,.02,blk,.014); cyl("Banh",(q[0],q[1]-.012,.03),(q[0],q[1]+.012,.03),.029,blk)
bpy.ops.mesh.primitive_grid_add(size=1,location=(0,.5,.006)); o=put(bpy.context.object); o.scale=(2.4,2.2,1); o.data.materials.append(mats.fabric("Tham",(.20,.09,.07),300))
# ánh sáng xanh ngoài cửa sổ + đèn nền rất nhẹ
for s in (1,-1): l=bpy.data.lights.new("TroiDem","AREA"); l.shape="RECTANGLE"; l.size=ww; l.size_y=1.2; l.energy=62; l.color=(.45,.62,1); q=bpy.data.objects.new("TroiDem",l); C.objects.link(q); q.location=(s*wx,Y-.12,1.6); q.rotation_euler=(R(-90)+math.pi,0,0) if False else (R(90),0,math.pi) ; q.visible_camera=False
if not sc.get("dung"): import animate; animate.run(sc,bpy.data.objects["Mua"])
w=bpy.data.worlds.new("Dem"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.10,.13,.22,1); w.node_tree.nodes["Background"].inputs[1].default_value=.6
def fill(n,p,t,e,c,s):   # đèn phụ kiểu phim trường, không thấy trong khung hình
    l=bpy.data.lights.new(n,"AREA"); l.energy=e; l.color=c; l.size=s; o=bpy.data.objects.new(n,l); C.objects.link(o); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; o.visible_transmission=False; o.visible_glossy=n=="DenPhu"
for nd in bpy.data.materials["Toc"].node_tree.nodes:
    if nd.type=="BSDF_HAIR_PRINCIPLED": nd.inputs["Melanin"].default_value=.84
E_=V(sc["eye"]); fill("DenVien",(-.9,.75,1.9),E_,34,(.50,.66,1),.5); fill("DenPhu",(.9,-1.0,1.75),E_,5.5,(.72,.80,1),.7); fill("DenToc",(.7,.9,2.2),E_,26,(1,.72,.48),.5)
def cam(n,p,t,lens,f,foc):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.02; c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(V(foc)-V(p)).length; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler(); return o
e=V(sc["eye"]); sc.camera=cam("Cam1_ChinhDien",(.80,-1.10,1.22),(-.05,-.22,.985),33,2.5,e); cam("Cam2_CanMat",(.47,-1.02,1.12),(-.03,-.26,1.135),62,2.8,e); cam("Cam3_SauLung",(.10,2.0,1.45),(0,-.7,1.17),27,5.6,(0,-.1,1.0)); cam("Cam4_Tay",(.42,-.70,1.17),(.02,-.44,.80),50,3.2,(.01,-.45,.77))
cam("Cam5_NghiengNguoi",(-1.35,-.62,1.10),(.05,-.30,1.0),42,2.8,e); cam("Cam6_QuaVai",(.52,.50,1.62),(-.14,-.68,.86),34,3.2,(0,-.45,.78))
cam("Cam7_CuaSoMua",(.70,-.10,1.24),(.90,-1.2,1.25),38,2.2,(.93,-1.12,1.05)); cam("Cam8_ToanPhong",(2.05,1.55,1.75),(-.15,-.65,.98),24,6.3,(0,-.2,1.0))
cam("Cam9_TuTrenXuong",(-.02,-.60,2.25),(-.02,-.60,.75),35,4.,(0,-.45,.78)); bpy.data.objects["Cam9_TuTrenXuong"].rotation_euler=(0,0,math.pi); cam("Cam10_NgoaiCuaSo",(1.50,-2.0,1.50),(.30,-.40,1.07),46,3.5,e)
if sc.get("dung"): import nghi; nghi.run(sc,bpy.data.objects["Mua"],C,cam,fill,glow)
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=160; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.02; sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=16; sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False; sc.cycles.sample_clamp_indirect=4; r.resolution_x,r.resolution_y=1920,1080; r.fps=24; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
for i in bpy.data.images:
    if i.filepath and not i.packed_file: i.pack()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=True)
