"""Phim hài stop motion "Cà phê" (16 giây, 12 hình/giây), dùng nhân vật và bếp của mau.py.
python phim.py thu_muc_ra [ti=50] [mau=12] [tho=3] [khung=0,40]"""
import sys,os,math,random; G=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
exec(open(G+"/mau.py").read().split("r.filepath=sys.argv[1]")[0])
from mathutils import Matrix
for o in list(D.objects):                      # bỏ cà phê đổ sẵn trong hình mẫu
    if o.type=="MESH" and o.data.materials and o.data.materials[0]==CF and o.location.y<0: D.objects.remove(o)
for o in [o for o in DAU.children if o.name.startswith(("in","net"))]: D.objects.remove(o)
ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
def kf(t,K):
    if t<=K[0][0]: return V(K[0][1])
    for a,b in zip(K,K[1:]):
        if t<b[0]: return V(a[1]).lerp(V(b[1]),ss(a[0],b[0],t))
    return V(K[-1][1])
# ---- mặt: nhiều miệng để thay, con ngươi dời được
TR=[dia(i*.45,1.10,.235,.255,TRANG,.010) for i in (1,-1)]; NGUOI=[(dia(i*.45,1.08,.125,.145,MATDEN,.020),dia(i*.45+.04,1.13,.04,.045,TRANG,.030)) for i in (1,-1)]
NHAM=[net([(i*.45-.22,1.10),(i*.45,1.02),(i*.45+.22,1.10)],.04,TOC,.014) for i in (1,-1)]; MAY_=[net([(i*.20,1.47),(i*.44,1.60),(i*.76,1.45)],.075,TOC,.012) for i in (1,-1)]
MG={"cuoi":[net([(-.27,.50),(0,.28),(.27,.50)],.045,MIENG,.012)],"o":[dia(0,.42,.17,.20,MIENG,.012),dia(0,.32,.10,.06,CAM,.022)],"ngang":[net([(-.20,.42),(0,.44),(.20,.40)],.045,MIENG,.012)],
    "toe":[dia(0,.42,.31,.17,MIENG,.012),net([(-.25,.50),(0,.50),(.25,.50)],.055,TRANG,.022)],"meo":[net([(-.28,.40),(-.02,.52),(.26,.34)],.045,MIENG,.012)]}
# ---- tay: cho chỗ cổ tay, tự tính khuỷu
VAI=[D.objects["Vai"],D.objects["Vai.001"]]; KH=[D.objects["Khuyu"],D.objects["Khuyu.001"]]
for a in VAI: a.scale=(1,1,1)
L1,L2=1.12,1.18
def tay_toi(j,dich,cuc):
    S_=T.matrix_world@VAI[j].location; d=dich-S_; k=min(d.length,L1+L2-.03); u=d.normalized(); a=(L1*L1-L2*L2+k*k)/(2*k); h=math.sqrt(max(0,L1*L1-a*a)); p=cuc-u*cuc.dot(u); p.normalize(); E=S_+u*a+p*h
    RT=T.matrix_world.to_quaternion(); q=(E-S_).to_track_quat("-Z","Y"); VAI[j].rotation_mode=KH[j].rotation_mode="QUATERNION"; VAI[j].rotation_quaternion=RT.inverted()@q; KH[j].rotation_quaternion=q.inverted()@((S_+u*k-E).to_track_quat("-Z","Y"))
RAY=[(0,(.34,-1.80,3.66)),(1.3,(.34,-1.80,3.66)),(1.75,(.25,-2.3,4.6)),(2.2,(.9,-1.7,5.1)),(2.6,(1.25,-1.0,4.85)),(2.7,(1.35,-.95,4.75)),(2.84,(1.0,-1.5,5.4)),(3.3,(1.25,-1.9,6.5)),(4.5,(1.25,-1.9,6.5)),(5.0,(.05,-2.55,5.0)),(6.4,(.05,-2.55,5.0)),(6.9,(.8,-2.8,5.5)),(9.0,(.8,-2.8,5.5)),(9.4,(1.35,-2.1,5.1)),(10.05,(1.35,-2.1,5.1)),(10.45,(.40,-1.45,4.1)),(11.0,(.40,-1.45,4.1)),(11.5,(.9,-1.7,4.6)),(12.9,(.9,-1.7,4.6)),(13.4,(-.20,-1.35,7.0)),(15.0,(-.20,-1.35,7.0)),(15.5,(.3,-2.3,5.2))]
LAY=[(0,(-3.0,-1.45,3.5)),(2.6,(-3.0,-1.45,3.5)),(2.72,(-3.5,-1.7,4.1)),(2.85,(-3.8,-1.9,4.5)),(3.3,(-3.65,-1.9,6.4)),(4.5,(-3.65,-1.9,6.4)),(5.0,(-2.45,-2.55,5.0)),(6.4,(-2.45,-2.55,5.0)),(6.9,(-1.9,-3.0,5.4)),(9.0,(-1.9,-3.0,5.4)),(9.4,(-3.8,-2.1,6.0)),(10.9,(-3.8,-2.1,6.0)),(11.5,(-3.55,-1.8,4.6)),(12.8,(-3.55,-1.8,4.6)),(13.1,(-3.7,-1.5,6.0)),(13.4,(-2.30,-1.35,7.0)),(15.0,(-2.30,-1.35,7.0)),(15.5,(-2.8,-2.3,5.2))]
# ---- ly và cà phê
CHAN_LY=V((2.55,-.75,MB+.012)); HG=V((.45,-.89,0)).normalized(); TRUC=V((-HG.y,HG.x,0)); MEP=CHAN_LY+HG*.60; LY.rotation_mode="QUATERNION"; MIENG_LY=MEP+HG*1.4+V((0,0,.5))
trong=tru((0,0,.50),.49,.06,CF,.01,LY,K=48); Q0=V((0,0,1)).rotation_difference(V((0,0,1)))
def dat_ly(g):                                  # g=0 đứng, 1 nằm
    q=Matrix.Rotation(g*pi/2,3,TRUC); tam=CHAN_LY+V((0,0,.70)); LY.location=MEP+q@(tam-MEP); LY.rotation_quaternion=q.to_quaternion()@Euler((0,0,.5)).to_quaternion()
random.seed(8); MIENGCF=[]
def xa_ly(x,y):                                 # khoảng cách tới trục ly đang nằm
    d=V((x,y))-V(MEP[:2]); k=min(1.4,max(0,d.dot(V(HG[:2])))); return (d-V(HG[:2])*k).length
for _ in range(6000):
    san=len(MIENGCF)>=6; rr=random.choice((.34,.28,.22)); z=.03 if san else MB
    if len(MIENGCF)>=13: break
    x,y=(random.uniform(3.3,5.2),random.uniform(-5.2,-3.9)) if san else (random.uniform(3.4,5.4),random.uniform(-3.0,-1.5))
    if (not san and (y-rr<BY+.02 or xa_ly(x,y)<.68+rr)) or any(math.hypot(x-a,y-b)<rr+c_+.03 and z==z2 for _,a,b,z2,c_ in MIENGCF): continue
    MIENGCF.append((tru((x,y,z+.07),rr,.14,CF,.045,K=32),x,y,z,rr))
def cung(a,b,u,cao): p=a.lerp(b,u); p.z+=cao*4*u*(1-u); return p
def dien(f):
    t=f/12; rg=random.Random(f); rung=lambda k:rg.uniform(-k,k)
    # thân
    nga=kf(t,[(0,(.02,0,0)),(1.5,(.02,0,0)),(2.6,(.10,.08,.10)),(2.85,(.12,.12,.12)),(3.2,(-.12,-.05,0)),(4.5,(-.10,-.04,0)),(5.0,(.06,0,0)),(6.4,(.06,0,0)),(6.9,(.14,.04,.14)),(9.0,(.14,.04,.14)),(9.4,(-.07,0,0)),(10.9,(-.07,0,0)),(11.5,(.02,0,0)),(16,(.02,0,0))])
    T.rotation_euler=(nga.x+rung(.005),nga.y+rung(.005),nga.z); T.location.z=CAO-.05*abs(math.sin(pi*t*1.2))*(t<1.5)
    bpy.context.view_layer.update()
    r1,l1=kf(t,RAY),kf(t,LAY)
    if 6.8<t<9.0: w=.22*math.sin(t*11); r1+=V((w*.5,0,w)); l1+=V((w*.5,0,-w))
    if 13.3<t<15.0: w=.28*abs(math.sin((t-13.3)*6)); r1+=V((.25*math.sin(t*4),0,-w)); l1+=V((.25*math.sin(t*4),0,-.28+w))
    if 3.2<t<4.5: r1.z+=.06*math.sin(t*25); l1.z-=.06*math.sin(t*25)
    cuc=V((.5,.3,-1)) if t<13.0 or t>15.2 else V((1,.1,-.2)); tay_toi(0,r1,V((.12,.8,-.5)).lerp(cuc,ss(1.3,2.0,t))); tay_toi(1,l1,V((-cuc.x,cuc.y,cuc.z)))
    # đầu
    dq=kf(t,[(0,(.02,0,.10)),(.7,(.10,0,.45)),(2.7,(.18,0,.42)),(3.1,(.08,0,.30)),(4.5,(.16,0,.32)),(4.8,(0,0,-.65)),(5.4,(0,0,-.65)),(5.7,(0,0,.65)),(6.2,(0,0,.65)),(6.7,(.12,0,.35)),(9.0,(.12,0,.35)),(9.4,(-.06,0,.05))])
    if t<10.5:
        if t>9.5: n_=(t-9.5); dq.x+=.34*n_*max(0,math.sin(n_*2*pi*2.0))*.9; dq.y+=.10*n_*math.sin(n_*13)
        DAU.parent=T; DAU.matrix_parent_inverse.identity(); DAU.location=(0,0,2.84); DAU.rotation_euler=(dq.x+rung(.006),dq.y+rung(.006),dq.z)
    else:                                        # rớt đầu: nảy hai cái rồi nằm yên
        a=NG.matrix_world@V((0,-.1,CAO+2.84)); b=V((4.05,-2.0,MB+.02)); c0=V((3.80,-2.1,MB+.02)); DAU.parent=None
        if t<11.0: u=(t-10.5)/.5; p=a.lerp(c0,u); p.z=a.z+(c0.z-a.z)*u*u+.9*4*u*(1-u)*.5; p.y-=1.9*math.sin(pi*u); g=(.0,u*2*pi,.2)
        elif t<11.35: u=(t-11.0)/.35; p=cung(c0,b,u,.55); g=(0,.35*math.sin(pi*u),.1)
        else: p=b.copy(); k=math.exp(-(t-11.35)*3.2); w=.28*k*math.sin((t-11.35)*14); g=(0,w,0); p.z+=abs(w)*.55; 
        gz=kf(t,[(11.3,(0,0,.0)),(11.8,(0,0,-.10)),(12.9,(0,0,-.10)),(14.6,(0,0,-.10)),(14.9,(0,0,.10))]).z
        DAU.location=p; DAU.rotation_euler=(g[0],g[1],g[2]+gz)
    # mặt
    nhin=kf(t,[(0,(0,0,0)),(.5,(.07,0,-.03)),(2.7,(.08,0,-.06)),(3.0,(.08,0,-.05)),(4.5,(.07,0,-.06)),(4.75,(-.09,0,0)),(5.4,(-.09,0,0)),(5.65,(.09,0,0)),(6.2,(.09,0,0)),(6.5,(.07,0,-.05)),(9.0,(.07,0,-.05)),(9.3,(0,0,0)),(11.5,(0,0,0)),(11.75,(-.09,0,.02)),(12.3,(-.09,0,.05)),(14.5,(-.09,0,.05)),(14.8,(0,0,0))])
    for c_ in NGUOI:
        for o in c_: o.location=(nhin.x,0,nhin.z)
    nh_=any(a<=t<a+.17 for a in (1.0,4.55,6.3,9.15,11.35,12.2,13.9,15.3)) or 10.5<=t<11.0
    for o in TR+[x for c_ in NGUOI for x in c_]: o.hide_render=nh_
    for o in NHAM: o.hide_render=not nh_
    mg="cuoi" if t<2.75 else "o" if t<4.6 else "ngang" if t<6.6 else "cuoi" if t<9.2 else "toe" if t<10.5 else "o" if t<11.5 else "ngang" if t<14.9 else "meo"
    for k,L in MG.items():
        for o in L: o.hide_render=k!=mg
    for o in MAY_: o.location.z=.10 if (2.75<t<4.6 or 10.4<t<11.4) else (.05 if t>14.9 else 0)
    # ly: bị quẹt lảo đảo rồi ngã; 6.9 giây tự dựng dậy
    g_=ss(2.75,3.05,t)**1.5*(1-ss(6.95,7.35,t)); dat_ly(g_+(.05*math.sin((t-7.35)*18)*math.exp(-(t-7.35)*6) if t>7.35 else 0)*0)
    trong.hide_render=3.0<t<8.95
    for i,(o,x,y,z,rr) in enumerate(MIENGCF):
        nha=V((x,y,z+.082)); t0=3.0+i*.045; t1=7.45+i*.115; mi=CHAN_LY+V((0,0,1.0)); dur=.35 if z>1 else .5
        o.hide_render=not(t0<=t<t1+.36); u=min(1,(t-t0)/dur)
        if t<t1: o.location=cung(MIENG_LY+HG*.75,nha,u,.5 if z>1 else 1.4); o.rotation_euler=(0,(1-u)*4,0)
        else: u=(t-t1)/.36; o.location=cung(nha,mi+V((0,0,.25)),u,1.3 if z>1 else 3.4); o.rotation_euler=(u*2*pi,0,0); o.scale=(1-.35*u,)*3
        if t<t1: o.scale=(1,1,1)
    # máy
    if 11.45<=t<12.95: cam.location=(3.0,-13.5,5.6); nh=V((3.35,-1.9,4.55)); K_.lens=54; fo=V((4.05,-2.7,4.2))
    else: cam.location=(1.6,-22,8.6); nh=V((.42,-.6,4.9)); K_.lens=45; fo=V((0,-2.2,5.5))
    cam.rotation_euler=(nh-cam.location).to_track_quat("-Z","Y").to_euler(); K_.dof.focus_distance=(fo-cam.location).length
    den1.data.energy=1500*(1+rung(.012))
den1=D.objects["L"]; r.use_persistent_data=True; c.samples=int(op.get("mau","12")); c.adaptive_threshold=.05; r.image_settings.file_format="PNG"; c.seed=1
if "do" in op:                                  # đo va chạm từng khung, không dựng
    from mathutils.bvhtree import BVHTree
    ca=lambda e:[o for o in e.children_recursive if o.type=="MESH" and not o.name.startswith(("in","net"))]
    tay_=lambda j:[o for o in ca(KH[j])]; than_=[o for o in T.children if o.type=="MESH" and o.data.materials[0]==AO]; ban_=[o for o in D.objects if o.type=="MESH" and o.name.startswith("hop") and abs(o.location.x-BX-3.5)<.01 and abs(o.location.z-BZ-.2)<.01]
    N={"tay P":tay_(0),"tay T":tay_(1),"thân":than_,"đầu":ca(DAU),"ly":[o for o in LY.children if o.type in("MESH","CURVE") and o!=trong],"bàn":ban_,"cà phê":[m[0] for m in MIENGCF]}
    def cay(L,dg):
        vs,fs=[],[]
        for o in L:
            if o.hide_render: continue
            e=o.evaluated_get(dg); me=e.to_mesh(); n=len(vs); M=e.matrix_world; vs+=[M@v.co for v in me.vertices]; fs+=[[n+i for i in q.vertices] for q in me.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(vs,fs,epsilon=0) if fs else None
    kq={}
    for f in range(192):
        dien(f); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); B={k:cay(v,dg) for k,v in N.items()}
        for a,b in (("tay P","tay T"),("tay P","thân"),("tay T","thân"),("tay P","đầu"),("tay T","đầu"),("tay P","ly"),("tay P","bàn"),("đầu","ly"),("đầu","bàn"),("ly","bàn"),("cà phê","bàn"),("cà phê","tay P"),("cà phê","ly")):
            if B[a] and B[b]:
                n=len(B[a].overlap(B[b]))
                if n: kq.setdefault(a+" x "+b,[]).append((f,n))
    for k,v in kq.items(): print("LOI",k,v)
    print("DO XONG"); sys.exit(0)
F=[int(x) for x in op["khung"].split(",")] if "khung" in op else range(192)
for f in F:
    p=f"{OUT}/{f:04d}.png"
    if os.path.exists(p): continue
    dien(f); r.filepath=p+".tam.png"; bpy.ops.render.render(write_still=True); os.replace(p+".tam.png",p); print("KHUNG",f,flush=True)
print("XONG PHIM",flush=True)
