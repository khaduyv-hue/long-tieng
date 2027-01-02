"""Bối cảnh tập "Tiệm sửa đồng hồ". dung(tt, canh, bo) biến cảnh Cót đang mở (dien, daycot, vaytay, banhrang...) thành tiệm đồng hồ.
Thử nhanh: nice python tiem.py canh.blend ra.png cam khung mẫu % [tt=0 hoặc 0,1,2] [bo] [canh]      (trong ra.png: % = tên máy, @ = tt; "-" thì chỉ dựng; LUU=tep.blend để lưu lại xem)
Toạ độ: gốc = vật "Goc", mặt bàn z=0, máy quay ở +y nhìn về -y nên +x là bên TRÁI hình.
5 món rời dùng chung cho cảnh lắp: banh_rang() mat_so() bo_kim() qua_lac() chia_khoa(); gốc = tâm món, mặt trước +Y, trên +Z."""
import bpy,bmesh,sys,os,math,random,numpy as np; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mathutils import Vector as V, Matrix as M; import trang_phuc as tp
pi=math.pi; T=192
LAP={"banhrang":(-.300,-.030,.165),"matso":(-.300,-.010,.165),"kim":(-.300,-.006,.165),"quaylac":(-.300,-.020,.090),"chia":(-.300,-.004,.135)}
ROI={"banhrang":(-.200,.045,.030),"matso":(-.155,.015,.064),"kim":(-.150,.060,.012),"quaylac":(-.118,.040,.075),"chia":(-.130,.090,.012)}
MUC={"banhrang":1,"matso":2,"kim":3,"quaylac":4,"chia":4}
# ---------------- vật liệu
def _vl(n,f):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); f(t,b); return m
def _nut(t,k,ins={},**kw):
    n=t.nodes.new(k)
    for a,b in kw.items(): setattr(n,a,b)
    for i,v in ins.items():
        if isinstance(v,bpy.types.NodeSocket): t.links.new(v,n.inputs[i])
        else: n.inputs[i].default_value=v
    return n
def _dai(t,x,a,b,c,d): return _nut(t,"ShaderNodeMapRange",{0:x,1:a,2:b,3:c,4:d}).outputs[0]
def _toan(t,op,a,b=0.): return _nut(t,"ShaderNodeMath",{0:a,1:b},operation=op).outputs[0]
def _tron(t,k,a,b):
    n=_nut(t,"ShaderNodeMix",{0:k},data_type="RGBA")
    for i,c in ((6,a),(7,b)):
        if isinstance(c,bpy.types.NodeSocket): t.links.new(c,n.inputs[i])
        else: n.inputs[i].default_value=(*c,1)
    return n.outputs[2]
def tron_(n,c,ro=.5,me=0.,coat=0.):
    def f(t,b): b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=ro; b.inputs["Metallic"].default_value=me; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.12
    return _vl(n,f)
def dong(n="TD_Dong",c=(.80,.50,.19),ro=.24,cu=.6):             # đồng thau cũ: chỗ xỉn chỗ bóng
    def f(t,b):
        p=_nut(t,"ShaderNodeTexCoord").outputs["Object"]; x=_nut(t,"ShaderNodeTexNoise",{"Vector":p,"Scale":75.,"Detail":6.,"Roughness":.62}).outputs[0]
        t.links.new(_tron(t,_dai(t,x,.42,.70,0,cu),c,[q*.42 for q in c]),b.inputs["Base Color"]); b.inputs["Metallic"].default_value=1; t.links.new(_dai(t,x,.3,.7,ro-.05,ro+.18),b.inputs["Roughness"])
    return _vl(n,f)
def dong_sach(): return tron_("TD_DongSach",(.86,.55,.21),.27,1.)      # đồng không vân: dùng cho bánh răng quay để lặp vòng khít
def go(n,toi,sang,truc=0,ti=1.,ro=.45,coat=0.,mon=0.):          # gỗ có thớ chạy theo trục, mỗi thanh một vân khác nhau
    def f(t,b):
        p=_nut(t,"ShaderNodeTexCoord").outputs["Object"]; r=_nut(t,"ShaderNodeNewGeometry").outputs["Random Per Island"]; d=_nut(t,"ShaderNodeCombineXYZ",{0:_toan(t,"MULTIPLY",r,9.),1:_toan(t,"MULTIPLY",r,5.3),2:_toan(t,"MULTIPLY",r,7.7)}).outputs[0]
        q=_nut(t,"ShaderNodeVectorMath",{0:p,1:d},operation="ADD").outputs[0]; s=[14.*ti]*3; s[truc]=1.5*ti; m1=_nut(t,"ShaderNodeMapping",{0:q,3:s}).outputs[0]; a=_nut(t,"ShaderNodeTexNoise",{"Vector":m1,"Scale":1.7,"Detail":7.,"Roughness":.6,"Distortion":1.1}).outputs[0]
        s=[260.*ti]*3; s[truc]=9.*ti; m2=_nut(t,"ShaderNodeMapping",{0:q,3:s}).outputs[0]; g=_nut(t,"ShaderNodeTexNoise",{"Vector":m2,"Scale":1.,"Detail":3.}).outputs[0]
        w=_toan(t,"SINE",_toan(t,"MULTIPLY",a,30.)); k=_toan(t,"ADD",_dai(t,a,.32,.68,0,.8),_dai(t,w,-1,1,0,.16)); c=_tron(t,k,toi,sang); c=_tron(t,_dai(t,g,.56,.72,0,.5),c,[x*.45 for x in toi]); c=_tron(t,_dai(t,r,0,1,0,.30),c,[x*.7 for x in toi])
        if mon: c=_tron(t,_dai(t,_nut(t,"ShaderNodeTexNoise",{"Vector":p,"Scale":5.5,"Detail":5.}).outputs[0],.5,.72,0,mon),c,[min(1,x*1.5+.02) for x in sang])      # chỗ mòn sáng màu
        t.links.new(c,b.inputs["Base Color"]); t.links.new(_dai(t,g,.3,.75,ro-.06,ro+.16),b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.22
        h=_toan(t,"ADD",_dai(t,g,.55,.75,1,0),_dai(t,a,.3,.7,0,.6)); t.links.new(_nut(t,"ShaderNodeBump",{"Strength":.35,"Distance":.0006,"Height":h}).outputs[0],b.inputs["Normal"])
    return _vl(n,f)
def men(n="TD_Men",c=(.86,.80,.66)):                              # men trắng ngà của mặt số
    def f(t,b):
        p=_nut(t,"ShaderNodeTexCoord").outputs["Object"]; x=_nut(t,"ShaderNodeTexNoise",{"Vector":p,"Scale":28.,"Detail":4.}).outputs[0]; t.links.new(_tron(t,_dai(t,x,.45,.75,0,.55),c,(c[0]*.88,c[1]*.80,c[2]*.66)),b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.30; b.inputs["Coat Weight"].default_value=.35; b.inputs["Coat Roughness"].default_value=.12
    return _vl(n,f)
def sang(n,c,s):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=_nut(t,"ShaderNodeEmission",{0:(*c,1),1:s}); _nut(t,"ShaderNodeOutputMaterial",{0:e.outputs[0]}); return m
thep=lambda:tron_("TD_Thep",(.42,.43,.45),.28,1.); den=lambda:tron_("TD_Muc",(.018,.017,.020),.42); xanh=lambda:tron_("TD_ThepXanh",(.030,.065,.21),.26,.75)
# ---------------- dựng khối
class Khoi:                                                       # gom nhiều mảnh thành một vật
    def __init__(s): s.v=[];s.f=[];s.i=[];s.m=[];s.t=[]
    def add(s,vf,mat,X=None,muot=True):
        k=len(s.v); vs,fs=vf; s.v+=[tuple(X@V(v)) for v in vs] if X else [tuple(v) for v in vs]; s.f+=[tuple(k+q for q in f) for f in fs]
        if mat not in s.m: s.m.append(mat)
        s.i+=[s.m.index(mat)]*len(fs); s.t+=[muot]*len(fs); return s
    def xong(s,ten,col=None,cha=None,loc=(0,0,0),goc=.6):
        me=bpy.data.meshes.new(ten); me.from_pydata(s.v,[],s.f)
        for m in s.m: me.materials.append(m)
        me.polygons.foreach_set("material_index",s.i); me.polygons.foreach_set("use_smooth",s.t); me.update(); me.set_sharp_from_angle(angle=goc); o=bpy.data.objects.new(ten,me); (col or bpy.context.scene.collection).objects.link(o); o.parent=cha; o.location=loc; return o
def phang(ds,y0,y1,vat=.0004,n=2):                                # tấm phẳng trong mặt x-z, có lỗ, cạnh vát; ds=[danh sách điểm (x,z)], đường đầu là viền ngoài
    s2=bpy.data.scenes.new("Tam"); c=bpy.data.curves.new("Tam","CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=max(1e-6,(y1-y0)/2-vat); c.bevel_depth=vat; c.bevel_resolution=n-1; c.offset=-vat
    for P in ds:
        q=c.splines.new("POLY"); q.points.add(len(P)-1); q.points.foreach_set("co",[x for p in P for x in (p[0],p[1],0,1)]); q.use_cyclic_u=True
    o=bpy.data.objects.new("Tam",c); s2.collection.objects.link(o); vl=s2.view_layers[0]; vl.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph)); ym=(y0+y1)/2
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7); vs=[(v.co.x,ym-v.co.z,v.co.y) for v in bm.verts]; bm.verts.index_update(); fs=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(me); bpy.data.scenes.remove(s2); return vs,fs
def vong(r,n=96,x=0,z=0,a0=0): return [(x+r*math.cos(2*pi*i/n+a0),z+r*math.sin(2*pi*i/n+a0)) for i in range(n)]
def cn(x0,x1,z0,z1,r=0,n=6):                                      # chữ nhật bo góc
    if not r: return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    return [(cx+r*math.cos(a+pi/2*k/n),cz+r*math.sin(a+pi/2*k/n)) for cx,cz,a in ((x1-r,z1-r,0),(x0+r,z1-r,pi/2),(x0+r,z0+r,pi),(x1-r,z0+r,1.5*pi)) for k in range(n+1)]
def vom(w,z0,zt,n=48): return [(-w,z0),(w,z0)]+[(w*math.cos(pi*i/n),zt+w*math.sin(pi*i/n)) for i in range(n+1)]      # vòm: thân thẳng, đỉnh nửa tròn
def dich(P,x,z=0): return [(a+x,b+z) for a,b in P]
def tien_y(pr,K=72): vs,fs=tp.tien(pr,K); return [(x,z,-y) for x,y,z in vs],fs          # khối xoay quanh trục +Y: (bán kính, y)
tien_z=tp.tien
def hop(c,s,vat=.001,X=None):                                     # hộp cạnh vát
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    if vat: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=vat,segments=2,profile=.6,affect="EDGES")
    bmesh.ops.translate(bm,vec=c,verts=bm.verts); vs=[tuple(X@v.co) if X else tuple(v.co) for v in bm.verts]; bm.verts.index_update(); fs=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return vs,fs
def rang(r,n,cao,nua=0.):                                         # viền bánh răng n răng, răng đầu ở góc nua
    P=[]
    for i in range(n):
        for d,q in ((-.27,r-cao/2),(-.15,r+cao/2),(.15,r+cao/2),(.27,r-cao/2)): a=nua+2*pi*(i+d)/n; P.append((q*math.cos(a),q*math.sin(a)))
    return P
def nan(r0,r1,k,b,a0=0.):                                         # các lỗ giữa nan hoa
    L=[]
    for i in range(k):
        m=a0+2*pi*(i+.5)/k; h=pi/k; L.append([(r1*math.cos(m+(h-b/r1)*u),r1*math.sin(m+(h-b/r1)*u)) for u in np.linspace(-1,1,13)]+[(r0*math.cos(m+max(.05,h-b/r0)*u),r0*math.sin(m+max(.05,h-b/r0)*u)) for u in np.linspace(1,-1,7)])
    return L
LM=("XII","I","II","III","IIII","V","VI","VII","VIII","IX","X","XI")
def chu_la_ma(s,h):                                               # nét chữ số La Mã trong hệ (phải,lên) nhìn từ trước
    b=h*.16; e=h*.055; rong={"I":h*.30,"V":h*.68,"X":h*.68}; x=-sum(rong[c] for c in s)/2; L=[]; ch=lambda x0,x1,z0,z1,w:[(x0-w/2,z0),(x0+w/2,z0),(x1+w/2,z1),(x1-w/2,z1)]
    for c in s:
        w=rong[c]; m=x+w/2; x+=w; q=w*.30
        if c=="I": L+=[ch(m,m,-h/2,h/2,b)]
        if c=="V": L+=[ch(m,m-q,-h/2,h/2,b),ch(m,m+q,-h/2,h/2,b*.55)]
        if c=="X": L+=[ch(m+q,m-q,-h/2,h/2,b),ch(m-q,m+q,-h/2,h/2,b*.55)]
        for z in ((-h/2,h/2) if c!="V" else (h/2,)): L+=[ch(m,m,z-e,z+e,w*.94)]
    return L
def _day(k,Qs,y,day,mat):                                         # các mảnh 4 cạnh nổi trên mặt số
    vs=[];fs=[]
    for Q in Qs:
        if sum(Q[i][0]*Q[(i+1)%4][1]-Q[(i+1)%4][0]*Q[i][1] for i in range(4))>0: Q=Q[::-1]
        j=len(vs); vs+=[(x,y,z) for x,z in Q]+[(x,y+day,z) for x,z in Q]; fs+=[(j+4,j+5,j+6,j+7)]+[(j+(q+1)%4,j+q,j+4+q,j+4+(q+1)%4) for q in range(4)]
    k.add((vs,fs),mat,muot=False)
def so_la_ma(k,r,h,y,mat,day=.0004):                              # vòng số, đầu chữ hướng ra ngoài
    _day(k,[[(-(u*math.cos(a)+(r+w)*math.sin(a)),-u*math.sin(a)+(r+w)*math.cos(a)) for u,w in P] for i,s in enumerate(LM) for a in (2*pi*i/12,) for P in chu_la_ma(s,h)],y,day,mat)
def vach(k,r0,r1,b,n,y,mat,bo=lambda i:False,day=.0003):
    _day(k,[[(-(u*math.cos(a)+w*math.sin(a)),-u*math.sin(a)+w*math.cos(a)) for u,w in ((-b/2,r0),(b/2,r0),(b/2,r1),(-b/2,r1))] for i in range(n) if not bo(i) for a in (2*pi*i/n,)],y,day,mat)
def kim_(k,a,dai,b,duoi,y0,y1,mat,kieu=0):                        # kim đồng hồ kiểu Breguet (kieu=1) hoặc lá (0), a = góc theo chiều kim đồng hồ
    R=lambda P:[(-(u*math.cos(a)+w*math.sin(a)),-u*math.sin(a)+w*math.cos(a)) for u,w in P]
    if kieu:
        rr=b*1.35; c=dai*.68; g=.32; cung=[(rr*math.sin(t),c-rr*math.cos(t)) for t in np.linspace(g,pi-g,14)]; L=[R([(-b*.36,-duoi),(b*.36,-duoi)]+cung+[(b*.22,c+rr),(0,dai),(-b*.22,c+rr)]+[(-x,z) for x,z in cung[::-1]]),R([(rr*.58*math.cos(t),c+rr*.58*math.sin(t)) for t in np.linspace(0,2*pi,25)[:-1]])]
    else: L=[R([(-b*.35,-duoi),(b*.35,-duoi),(b*.3,0),(b*.62,dai*.55),(0,dai),(-b*.62,dai*.55),(-b*.3,0)])]
    k.add(phang(L,y0,y1,min(.00015,(y1-y0)*.3)),mat)
# ---------------- 5 món rời của đồng hồ chính (lỗ giữa .0032 luồn vừa trục .003)
def banh_rang(ten="BanhRang1",col=None,cha=None,loc=(0,0,0)):      # 24 răng, 6 nan
    k=Khoi(); d=dong_sach(); k.add(phang([rang(.0265,24,.0036)]+nan(.0088,.0200,6,.0015)+[vong(.0036,32)],-.0018,.0018,.0003),d); k.add(phang([rang(.0084,12,.0022,pi/12),vong(.0036,32)],.0016,.0044,.0002),d)
    k.add(tien_y([(.0032,.0060),(.0045,.0060),(.0050,.0055),(.0050,-.0034),(.0032,-.0034),(.0032,.0060)],36),d); return k.xong(ten,col,cha,loc)
def mat_so(ten="MatSo1",col=None,cha=None,loc=(0,0,0)):            # vành men trắng, hở giữa
    k=Khoi(); d=dong(); k.add(tien_y([(.0365,-.0016),(.0610,-.0016),(.0610,.0006),(.0600,.0011),(.0375,.0011),(.0365,.0006),(.0365,-.0016)],128),men()); k.add(tien_y([(.0368,-.0015),(.0368,-.0020),(.0606,-.0020),(.0606,-.0015)],96),dong("TD_DongDo",(.55,.27,.13),.38)); k.add(tien_y([(.0350,-.0018),(.0350,.0016),(.0357,.0022),(.0370,.0022),(.0377,.0014),(.0377,.0010),(.0368,-.0018),(.0350,-.0018)],128),d); k.add(tien_y([(.0594,.0010),(.0597,.0018),(.0606,.0021),(.0612,.0014),(.0612,-.0018),(.0600,-.0020),(.0594,-.0014)],128),d)
    so_la_ma(k,.0470,.0092,.00108,den()); vach(k,.0545,.0575,.00045,60,.00108,den(),lambda i:i%5==0); vach(k,.0540,.0580,.0011,12,.00108,den())
    X=M.Translation((0,0,-.030)); k.add(tien_y([(.0022,-.0028),(.0022,.0024),(.0028,.0030),(.0046,.0028),(.0052,.0020),(.0052,-.0014),(.0040,-.0028),(.0022,-.0028)],40),d,X); return k.xong(ten,col,cha,loc)
def bo_kim(ten="Kim1",col=None,cha=None,loc=(0,0,0)):              # 9:00
    k=Khoi(); x=xanh(); kim_(k,pi*1.5,.0335,.0034,.0085,-.0014,-.0004,x,1); kim_(k,0.,.0520,.0028,.0100,.0004,.0014,x,1); k.add(tien_y([(.0032,-.0030),(.0040,-.0030),(.0043,-.0018),(.0043,.0018),(.0038,.0022),(.0032,.0022),(.0032,-.0030)],36),dong()); return k.xong(ten,col,cha,loc)
def qua_lac(ten="QuaLac1",col=None,cha=None,loc=(0,0,0)):          # gốc = chốt treo
    k=Khoi(); d=dong_sach(); k.add(phang([vong(.0030,28),vong(.0016,20)],-.0008,.0008,.0002),d); k.add(phang([cn(-.0008,.0008,-.0520,-.0024)],-.0005,.0005,.0001),d); X=M.Translation((0,0,-.0510)); k.add(tien_y([(0,-.0025),(.0080,-.0022),(.0117,-.0010),(.0125,0),(.0117,.0010),(.0095,.0021),(.0088,.0021),(.0080,.0026),(0,.0033)],72),d,X); k.add(hop((0,0,-.0640),(.0022,.0022,.0026),.0004),d); return k.xong(ten,col,cha,loc)
def chia_khoa(ten="Chia1",col=None,cha=None,loc=(0,0,0)):          # thân đâm về -Y, cánh bướm ở +Y
    k=Khoi(); d=dong(); k.add(tien_y([(0,-.0090),(.0014,-.0090),(.0017,-.0085),(.0017,.0050),(.0024,.0058),(.0024,.0084),(0,.0092)],24),d)
    for s in (1,-1): k.add(phang([[(s*(.0068+.0044*math.cos(t)),.0052*math.sin(t)) for t in np.linspace(0,2*pi,29)[:-1]],[(s*(.0071+.0022*math.cos(t)),.0027*math.sin(t)) for t in np.linspace(0,2*pi,21)[:-1]]],.0060,.0080,.0004),d)
    return k.xong(ten,col,cha,loc)
MON={"banhrang":banh_rang,"matso":mat_so,"kim":bo_kim,"quaylac":qua_lac,"chia":chia_khoa}
def goc_lac(f): return math.radians(11)*math.sin(2*pi*(f-1)/48)
def goc_rang(f):                                                  # nhích từng răng một, mỗi nửa nhịp lắc một răng; 192 khung = 8 răng = 120 độ (nan 60 độ nên khít vòng)
    k,q=divmod(f-1,24); q=min(1,q/6); return math.radians(15)*(k+q*q*(3-2*q))
def dat_tt(tt):                                                   # đổi trạng thái đồng hồ chính: hiện/ẩn món, đặt chuyển động
    sc=bpy.context.scene; D=bpy.data.objects; g2=sc["TD_goc2"]; br,nho,q=D["DHC_1_banhrang"],D["DHC_0_RangNho"],D["DHC_4_quaylac"]
    for m,n in MUC.items(): e="CAM_"+m in D; D["DHC_%d_%s"%(n,m)].hide_render=tt<n or e; D["ROI_%d_%s"%(n,m)].hide_render=tt>=n or e
    for o in (br,nho,q): o.animation_data_clear(); o.rotation_euler=(0,0,0)
    nho.rotation_euler=(0,-g2,0); f0=1 if tt>=4 else sc.get("TD_chay"); sc["TD_dhc"]=",".join(o.name for o in (br,nho,q)) if f0 is not None else ""
    if f0 is not None:
        for f in range(1,194):
            h=goc_rang(max(1,f-int(f0)+1)); br.rotation_euler=(0,h,0); nho.rotation_euler=(0,-g2-2*h,0); q.rotation_euler=(0,goc_lac(f),0)
            for o in (br,nho,q): o.keyframe_insert("rotation_euler",frame=f)
    c=D.get("CAM_banhrang")
    if c and f0 is None:                                          # bánh nhỏ quay theo bánh răng Cót đang khẩy
        L=[]; p0=D["GocTiem"].location+V(LAP["banhrang"])
        for f in range(1,194): sc.frame_set(min(f,192)); m=c.matrix_world; u=m.to_3x3()@V((1,0,0)); L.append(math.atan2(-u.z,u.x) if (m.translation-p0).length<.004 else None)
        h=next((x for x in L if x is not None),0.); t=h
        for f,x in enumerate(L,1):
            if x is not None: h+=(x-t+pi)%(2*pi)-pi; t=x
            nho.rotation_euler=(0,-g2-2*h,0); nho.keyframe_insert("rotation_euler",frame=f)
        sc["TD_dhc"]="DHC_0_RangNho"
# ---------------- dựng tiệm
def dung(tt=0,canh="",bo="tho"):
    sc=bpy.context.scene; D=bpy.data.objects; g=D["Goc"]; PH=bpy.data.collections["Phong"]; rg=random.Random(7); W=V(g.location); L=lambda x,y,z:W+V((x,y,z))
    bo_={"Hd","Suon","LanCan","DenHd","Khung6","Cua","Van","Mai","Diem","BanhRang"}
    for o in list(D):
        n=o.name.split(".")[0]
        if o.type in("MESH","CURVE") and (o.name in PH.objects or n in bo_ and o.parent==g): D.remove(o)
        elif o.type=="LIGHT" and n not in("Chinh","ChongToi","DeNho","Vien"): D.remove(o)
        elif o.type=="CAMERA" or o.type=="EMPTY" and n in("ManHinh","Phim"): D.remove(o)
    import cua_so; cua_so.run(sc,None,(-9.,-6.,3.4))                 # xóm tuyết ngoài cửa sổ, trăng để ngoài hình
    for n in ("VienTrang","AmPhong"): D.remove(D[n])
    for o in list(D):
        if o.name.split(".")[0]=="Khoi" or o.type=="MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name=="sao": D.remove(o)      # sao nhìn như tuyết đứng yên
        elif o.name.split(".")[0]=="troi": o.scale.x=3
    for m in bpy.data.materials:
        if m.name=="troi":
            for n in m.node_tree.nodes:
                if n.type=="MAP_RANGE": n.inputs[1].default_value=.8; n.inputs[2].default_value=2.9
    col=bpy.data.collections.new("Tiem"); sc.collection.children.link(col); goc=D.new("GocTiem",None); col.objects.link(goc); goc.location=W; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
    X_=lambda x,y,z,rz=0.,s=1.:M.Translation((x,y,z))@M.Rotation(rz,4,"Z")@M.Scale(s,4)
    xong=lambda k,n,cha=goc,loc=(0,0,0),goc_=.6:k.xong(n,col,cha,loc,goc_)
    br=dong(); brs=dong_sach(); st=thep(); mu=den(); me=men()
    oc=go("TD_GoOc",(.045,.017,.008),(.165,.070,.030),2,1.6,.36,.30); oct=go("TD_GoOcNgang",(.045,.017,.008),(.165,.070,.030),0,1.6,.36,.30); soi=go("TD_GoSoi",(.12,.055,.022),(.30,.155,.068),2,1.4,.42,.15); ban=go("TD_GoBan",(.115,.052,.022),(.275,.142,.066),0,1.,.46,.08,.35); nhat=go("TD_GoNhat",(.27,.15,.07),(.50,.31,.16),0,2.6,.5); do=go("TD_GoDo",(.085,.022,.010),(.27,.085,.032),2,2.2,.26,.45)
    # mặt bàn thợ: ván dọc
    k=Khoi(); ys=np.linspace(-.50,.50,8)
    for i in range(7): k.add(hop((.0,(ys[i]+ys[i+1])/2,-.016),(1.90,ys[i+1]-ys[i]-.0010,.032),.0016),ban)
    for x in (-.94,.94): k.add(hop((x,0,-.05),(.04,.98,.034),.002),ban)
    xong(k,"TD_Ban"); k=Khoi(); k.add(hop((0,-.505,.012),(1.9,.014,.070),.002),oct); xong(k,"TD_GoChan")
    # tường có khoét cửa sổ
    def tuong(t,b):
        p=_nut(t,"ShaderNodeTexCoord").outputs["Object"]; x=_nut(t,"ShaderNodeTexNoise",{"Vector":p,"Scale":3.2,"Detail":6.,"Roughness":.6}).outputs[0]; y=_nut(t,"ShaderNodeTexNoise",{"Vector":p,"Scale":60.,"Detail":4.}).outputs[0]
        t.links.new(_tron(t,_dai(t,x,.36,.66,0,1),(.050,.074,.066),(.082,.112,.098)),b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.85; t.links.new(_nut(t,"ShaderNodeBump",{"Strength":.4,"Distance":.0015,"Height":y}).outputs[0],b.inputs["Normal"])
    wl=_vl("TD_Tuong",tuong); x0,x1,z0,z1=.29,.75,.135,.60; k=Khoi(); k.add(phang([cn(-1.7,1.7,-.5,1.5),cn(x0,x1,z0,z1)],-.66,-.60,.001),wl,muot=False); xong(k,"TD_Tuong")
    k=Khoi(); y=-.592
    for a,b,c,d in ((x0-.024,x0,z0-.004,z1+.024),(x1,x1+.024,z0-.004,z1+.024),(x0-.030,x1+.030,z1,z1+.028)): k.add(phang([cn(a,b,c,d)],-.60,-.582,.002),oc if b-a<.1 else oct)
    k.add(hop(((x0+x1)/2,-.580,z0-.008),(x1-x0+.075,.062,.014),.003),oct); xm=(x0+x1)/2; zm=z0+(z1-z0)*.60
    for a,b,c,d in ((x0,x0+.016,z0,z1),(x1-.016,x1,z0,z1),(xm-.009,xm+.009,z0,z1)): k.add(phang([cn(a,b,c,d)],-.628,-.606,.0016),oc)
    for c in (z0,z1-.016,zm-.005): k.add(phang([cn(x0,x1,c,c+(.016 if c!=zm-.005 else .010))],-.627,-.607,.0016),oct)
    k.add(tien_y([(.0,.0),(.006,.0),(.006,.003),(.0035,.005),(.0045,.012),(0,.013)],24),br,M.Translation((xm,-.606,z0+.13))); xong(k,"TD_KhungCua")
    def kinh(t,b):                                                 # kính mờ sương ở góc dưới
        o=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL"); p=_nut(t,"ShaderNodeTexCoord").outputs["Object"]; s=_nut(t,"ShaderNodeSeparateXYZ",{0:p}); n=_nut(t,"ShaderNodeTexNoise",{"Vector":p,"Scale":26.,"Detail":5.}).outputs[0]
        a=_dai(t,_toan(t,"ADD",s.outputs[2],_toan(t,"MULTIPLY",n,-.085)),z0-.03,z0+.045,.55,0.); tr=_nut(t,"ShaderNodeBsdfTransparent",{0:(.94,.97,1,1)}); gl=_nut(t,"ShaderNodeBsdfAnisotropic",{0:(1,1,1,1)}); gl.inputs["Roughness"].default_value=.03; m=_nut(t,"ShaderNodeMixShader",{0:.045,1:tr.outputs[0],2:gl.outputs[0]}); e=_nut(t,"ShaderNodeEmission",{0:(.26,.36,.62,1),1:.8}); m2=_nut(t,"ShaderNodeMixShader",{0:a,1:m.outputs[0],2:e.outputs[0]}); t.links.new(m2.outputs[0],o.inputs[0])
    k=Khoi(); k.add(([(x0,-.617,z0),(x1,-.617,z0),(x1,-.617,z1),(x0,-.617,z1)],[(3,2,1,0)]),_vl("TD_Kinh",kinh)); xong(k,"TD_Kinh")
    ty=tron_("TD_TuyetBe",(.50,.60,.80),.7); k=Khoi(); n=40; f=lambda u:.010+.016*(.5+.5*math.sin(u*9+1))*(.5+.5*math.sin(u*23)); vs=[(x0+(x1-x0)*i/n,-.632-.05*(1-math.cos(pi*j/12))/2,z0-.004+f(i/n)*math.sin(pi*(j/12)**.7)**.8) for i in range(n+1) for j in range(13)]; k.add((vs,[(i*13+j,i*13+j+1,(i+1)*13+j+1,(i+1)*13+j) for i in range(n) for j in range(12)]),ty); xong(k,"TD_TuyetBe")
    # ---- đồng hồ treo tường
    LAC=[]                                                         # vật lắc trên tường (tên, bán kính vùng)
    def mat_nho(k,r,y,X,gio,m=None,so=False):                     # mặt + vạch + kim cho đồng hồ nhỏ
        q=Khoi(); q.add(tien_y([(r,y-.002),(r,y),(0,y+.0006)],64),m or me); vach(q,r*.80,r*.93,r*.045,12,y+.0004,mu,lambda i:i%3==0); vach(q,r*.72,r*.93,r*.075,4,y+.0004,mu)
        kim_(q,2*pi*(gio%12)/12,r*.52,r*.10,r*.12,y+.0012,y+.0020,mu); kim_(q,2*pi*(gio%1),r*.80,r*.075,r*.15,y+.0024,y+.0032,mu); q.add(tien_y([(0,y),(r*.06,y),(r*.06,y+.0042),(0,y+.005)],20),br)
        for i,m_ in enumerate(q.m): ii=[j for j in range(len(q.f)) if q.i[j]==i]; k.add((q.v,[q.f[j] for j in ii]),m_,X)
    P=lambda x,z:M.Translation((x,-.60,z))
    def tron_dh(x,z,r,gio,vo=None,ten="TD_DhTron"):                # vỏ đồng tròn
        k=Khoi(); vo=vo or br; k.add(tien_y([(r*1.10,0),(r*1.12,.010),(r*1.10,.020),(r*1.03,.024),(r*.97,.022),(r*.96,.014),(r*.96,.010)],72),vo,P(x,z)); mat_nho(k,r*.97,.013,P(x,z),gio); k.add(phang([vong(r*.12,24,0,r*1.20),vong(r*.07,20,0,r*1.20)],.006,.010,.0006),vo,P(x,z)); xong(k,ten)
    def tia(x,z,r,gio):                                            # mặt trời đồng
        k=Khoi(); n=24; S=[]
        for i in range(n): a=2*pi*i/n; b=pi/n; R=r*(1.95 if i%2 else 1.62); S+=[(r*1.02*math.cos(a-b*.62),r*1.02*math.sin(a-b*.62)),(R*math.cos(a),R*math.sin(a)),(r*1.02*math.cos(a+b*.62),r*1.02*math.sin(a+b*.62))]
        k.add(phang([S],.004,.0072,.0006),br,P(x,z)); k.add(tien_y([(r*1.12,.003),(r*1.14,.012),(r*1.02,.017),(r*.95,.014),(r*.95,.008)],64),br,P(x,z)); mat_nho(k,r*.96,.010,P(x,z),gio); xong(k,"TD_DhTia")
    def lac_nho(x,z,y,dai,r,pha,ten):                              # con lắc treo tường, chu kỳ 48 khung
        k=Khoi(); k.add(phang([cn(-.0011,.0011,-dai,0)],-.0006,.0006,.0002),brs); k.add(tien_y([(0,-.0024),(r*.85,-.0018),(r,0),(r*.85,.0018),(r*.6,.0030),(0,.0036)],40),brs,M.Translation((0,0,-dai))); o=xong(k,ten,goc,(x,y,z)); LAC.append(o.name)
        for f in range(1,194): o.rotation_euler=(0,math.radians(7.5)*math.sin(2*pi*(f-1)/48+pha),0); o.keyframe_insert("rotation_euler",frame=f)
    def cao(x,z,gio,pha,w=.036,h=.105):                            # đồng hồ quả lắc hộp dài
        k=Khoi(); zc=z+h-.046; k.add(phang([cn(-w,w,-h,h,.004),cn(-w+.009,w-.009,-h+.012,-.002+h-.086,.002)],0,.034,.0016),oc,P(x,z)); k.add(phang([cn(-w+.004,w-.004,-h+.004,h-.004)],0,.006,.0005),oct,P(x,z)); k.add(hop((0,.018,h+.006),(w*2+.018,.044,.012),.003),oct,P(x,z)); k.add(hop((0,.018,-h-.005),(w*2+.012,.042,.010),.003),oct,P(x,z)); k.add(phang([[(-w*.9,h+.011),(w*.9,h+.011),(w*.55,h+.020),(0,h+.030),(-w*.55,h+.020)]],.010,.026,.001),oc,P(x,z))
        X=P(x,zc); k.add(tien_y([(w*.86,.030),(w*.87,.036),(w*.80,.0385),(w*.74,.036),(w*.74,.033)],64),br,X); mat_nho(k,w*.75,.0345,X,gio); xong(k,"TD_DhCao"); lac_nho(x,z+h-.092,-.60+.018,h*.95,.0105,pha,"LAC_Cao")
    def bat(x,z,r,gio,pha):                                        # trường học: khung tám cạnh + hộp quả lắc
        k=Khoi(); X=P(x,z); o8=vong(r*1.36,8,0,0,pi/8); k.add(phang([o8,vong(r*1.02,64)],.004,.024,.003),soi,X); k.add(phang([vong(r*1.28,8,0,0,pi/8)],0,.010,.001),soi,X); k.add(tien_y([(r*1.06,.022),(r*1.06,.027),(r*.99,.029),(r*.95,.025),(r*.95,.014)],64),br,X); mat_nho(k,r*.96,.018,X,gio)
        h=r*1.15; zz=-r*1.12; k.add(phang([[(-r*.62,zz),(r*.62,zz),(r*.62,zz-h*.62),(0,zz-h),(-r*.62,zz-h*.62)],vong(r*.40,40,0,zz-h*.42)],.003,.022,.0016),soi,X); k.add(phang([cn(-r*.55,r*.55,zz-h*.6,zz)],0,.005,.0006),oct,X); k.add(tien_y([(r*.40,.021),(r*.44,.024),(r*.47,.0215)],48),br,M.Translation((x,-.60,z+zz-h*.42))); xong(k,"TD_DhBat"); lac_nho(x,z+zz+r*.25,-.60+.012,h*.42+r*.25,r*.20,pha,"LAC_Bat")
    def nha_chim(x,z,gio,pha,s=1.):                                # cúc cu: nhà gỗ, mái dốc, quả lắc lá, hai quả thông
        k=Khoi(); X=P(x,z)@M.Scale(s,4); k.add(phang([[(-.042,-.045),(.042,-.045),(.042,.030),(0,.068),(-.042,.030)]],0,.034,.0016),oc,X); 
        for d in (1,-1): k.add(phang([[(0,.078),(0,.066),(d*.060,.012),(d*.064,.019)][::d]],-.0,.046,.0014),oct,X)
        k.add(phang([cn(-.050,.050,-.051,-.043,.002)],0,.042,.001),oct,X); k.add(tien_y([(.026,.033),(.0265,.037),(.0235,.039),(.022,.036),(.022,.034)],56),br,X@M.Translation((0,0,-.008))); mat_nho(k,.0225,.0355,X@M.Translation((0,0,-.008)),gio); k.add(phang([[(-.009,.027),(.009,.027),(.009,.040),(0,.050),(-.009,.040)]],.033,.036,.0006),nhat,X); k.add(tien_y([(0,.036),(.0013,.036),(.0013,.0385),(0,.039)],14),br,X@M.Translation((.005,0,.035)))
        for d,l in ((-.031,.100),(.031,.135)):
            k.add(tp.ong([(d,.020,-.046),(d,.020,-l)],.0006,8,False),br,X); vs,fs=tp.tien([(0,.0),(.003,-.002),(.0060,-.009),(.0066,-.016),(.0045,-.025),(.0,-.030)],16); k.add(([(a*(1+.12*math.sin(c*900+math.atan2(b,a)*8)),b*(1+.12*math.sin(c*900+math.atan2(b,a)*8)),c) for a,b,c in vs],fs),oct,X@M.Translation((d,.020,-l)))
        xong(k,"TD_DhChim"); lac_nho(x,z-.040*s,-.60+.012*s,.062*s,.0095*s,pha,"LAC_Chim")
    def vuong(x,z,r,gio):
        k=Khoi(); X=P(x,z); k.add(phang([cn(-r*1.28,r*1.28,-r*1.28,r*1.28,.008),vong(r*1.0,64)],.004,.024,.0025),do,X); k.add(phang([cn(-r*1.2,r*1.2,-r*1.2,r*1.2)],0,.008,.001),do,X); k.add(tien_y([(r*1.04,.022),(r*1.03,.027),(r*.95,.026),(r*.94,.014)],64),br,X); mat_nho(k,r*.95,.017,X,gio); xong(k,"TD_DhVuong")
    # đồng hồ lớn: để trống kim (vẽ lúc ghép)
    tx,tz,R=-.205,.425,.088; k=Khoi(); X=P(tx,tz); k.add(tien_y([(R*1.30,0),(R*1.31,.012),(R*1.27,.024),(R*1.20,.031),(R*1.12,.030),(R*1.07,.024),(R*1.05,.016)],120),do,X); k.add(tien_y([(R*1.075,.018),(R*1.085,.026),(R*1.05,.030),(R*1.005,.027),(R*1.0,.015)],120),br,X); xong(k,"TD_DhLon"); mt=men("TD_MatTuong"); mk=tron_("TD_MatTuongSo",(.018,.017,.020),.42); k=Khoi(); k.add(tien_y([(R*1.01,.014),(R*1.01,.0155),(0,.0165)],120),mt,X); 
    q=Khoi(); so_la_ma(q,R*.735,R*.17,.0158,mk,.0010); vach(q,R*.885,R*.945,R*.009,60,.0158,mk,lambda i:i%5==0,.0008); vach(q,R*.875,R*.955,R*.022,12,.0158,mk,day=.0008); k.add((q.v,q.f),mk,X,False); xong(k,"TD_MatTuong"); sc["TuongC"]=[*L(tx,-.60+.020,tz)]; sc["TuongR"]=R
    cao(.205,.415,10.2,0.); tron_dh(.075,.475,.040,4.1); tia(.085,.345,.022,1.45); vuong(-.035,.375,.030,7.62); tron_dh(-.045,.530,.026,11.3,tron_("TD_MenXanh",(.030,.095,.085),.3,0,.5)); nha_chim(-.395,.475,2.75,1.9); bat(-.535,.475,.040,5.35,3.6); tron_dh(-.665,.520,.034,8.8); tia(-.665,.405,.021,3.3)
    vuong(.115,.655,.032,9.7); bat(-.085,.720,.036,2.1,.8); tron_dh(-.33,.665,.044,6.4); cao(-.50,.715,12.8,2.6,.032,.095); tron_dh(-.66,.665,.030,10.6,do); tia(-.80,.590,.030,7.1); tron_dh(.22,.72,.036,1.2); tia(.93,.37,.030,4.6); cao(.99,.60,8.2,1.2); tron_dh(.875,.46,.034,2.6)
    # kệ + hũ bánh răng + tủ ngăn kéo
    kh=dong("TD_KimLoaiToi",(.16,.15,.14),.35)
    def banh_(k,X,r,m,n=14): k.add(phang([rang(r,n,r*.16)]+nan(r*.34,r*.74,4,r*.07)+[vong(r*.14,14)],-r*.09,r*.09,r*.02,1),m,X)
    def kinh_hu(t,b):
        o=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL"); fr=_nut(t,"ShaderNodeLayerWeight",{0:.32}).outputs["Facing"]; tr=_nut(t,"ShaderNodeBsdfTransparent",{0:(.93,.97,.95,1)}); gl=_nut(t,"ShaderNodeBsdfAnisotropic",{0:(.9,1,.97,1)}); gl.inputs["Roughness"].default_value=.06; t.links.new(_nut(t,"ShaderNodeMixShader",{0:_dai(t,fr,.1,1,.05,.55),1:tr.outputs[0],2:gl.outputs[0]}).outputs[0],o.inputs[0])
    kk=_vl("TD_Hu",kinh_hu)
    def hu(x,y,z,r,h,day_=.6,mat_=None):                           # hũ thuỷ tinh đựng bánh răng
        k=Khoi(); X=M.Translation((x,y,z)); k.add(tien_z([(0,.0008),(r*.9,.0008),(r,r*.12),(r,h*.80),(r*.80,h*.90),(r*.80,h)],48),kk,X); xong(k,"TD_HuKinh"); k=Khoi(); k.add(tien_z([(0,h*1.10),(r*.80,h*1.10),(r*.88,h*1.07),(r*.88,h*.94),(r*.80,h*.93)],48),mat_ or nhat,X); 
        n=int(26*day_)
        for i in range(n): zz=r*.12+h*.72*day_*i/n; a=i*2.4; q=r*rg.uniform(.26,.42); d=(r*.94-q)*rg.uniform(.55,1.) ; banh_(k,X@M.Translation((d*math.cos(a),d*math.sin(a),zz+q*.35))@M.Rotation(rg.uniform(-.5,.5)+pi/2,4,"X")@M.Rotation(rg.uniform(-.5,.5),4,"Y"),q*.92,rg.choice((brs,brs,br,st,kh)),rg.choice((10,12,14)))
        xong(k,"TD_HuRang")
    def ke(x0,x1,z,d=.085):
        k=Khoi(); k.add(hop(((x0+x1)/2,-.60+d/2,z-.007),(x1-x0,d,.014),.002),oct)
        for x in (x0+.05,x1-.05): k.add(phang([[(0,0),(.060,0),(.060,-.008),(.012,-.052),(0,-.058)]],-.004,.004,.001),br,M.Translation((x,-.60,z-.014))@M.Rotation(pi/2,4,"Z"))
        xong(k,"TD_Ke")
    ke(-1.18,-.735,.40); hu(-.79,-.552,.40,.026,.070,.7); hu(-.855,-.555,.40,.021,.055,.8,br); hu(-.925,-.552,.40,.028,.085,.55); hu(-1.01,-.555,.40,.024,.060,.7)
    def tu(x,y,w,d,h,nx,nz):                                       # tủ ngăn kéo tí hon
        k=Khoi(); X=M.Translation((x,y,0)); k.add(hop((0,0,h/2+.004),(w,d,h-.004),.0025),oc,X); k.add(hop((0,.002,h+.006),(w+.016,d+.012,.011),.003),oct,X); k.add(hop((0,.002,.005),(w+.010,d+.008,.010),.002),oct,X); a=(w-.012)/nx; b=(h-.020)/nz
        for i in range(nx):
            for j in range(nz):
                c=(-w/2+.006+a*(i+.5),d/2+.0012,.014+b*(j+.5)); k.add(hop(c,(a-.004,.007,b-.004),.0014),soi,X); k.add(tien_y([(0,0),(.0022,0),(.0020,.003),(.0042,.0055),(.0038,.0085),(0,.0092)],18),br,X@M.Translation((c[0],c[1]+.0034,c[2]-b*.14))); k.add(hop((c[0],c[1]+.0036,c[2]+b*.20),(a*.42,.0008,b*.20),0),me,X)
        xong(k,"TD_Tu")
    tu(-.735,-.395,.200,.120,.225,4,5); hu(-.695,-.395,.2365,.024,.062,.7); hu(-.760,-.400,.2365,.020,.050,.8,br)
    # đồng hồ báo thức + sách cạnh cửa sổ, đèn thợ
    k=Khoi(); z=0
    for w,d,h,c,r in ((.120,.085,.020,(.055,.085,.075),.10),(.108,.078,.016,(.26,.060,.035),-.08),(.098,.074,.018,(.30,.19,.075),.16)): X=X_(.560,-.400,z+h/2,r); k.add(hop((0,0,0),(w-.004,d-.004,h-.004),0),tron_("TD_Giay",(.70,.61,.45),.85),X); m=tron_("TD_Bia%d"%int(z*1000),c,.6); k.add(hop((0,0,h/2-.0012),(w,d,.0024),.0006),m,X); k.add(hop((0,0,-h/2+.0012),(w,d,.0024),.0006),m,X); k.add(hop((0,-d/2+.0012,0),(w,.0024,h),.0006),m,X); z+=h
    X=X_(.560,-.395,z+.036,-.25); k.add(tien_y([(0,-.020),(.022,-.020),(.028,-.012),(.0285,.010),(.026,.014),(.0245,.010)],56),tron_("TD_MenDo",(.33,.055,.035),.28,0,.5),X); mat_nho(k,.0250,.008,X,7.1)
    for d in (1,-1): k.add(tp.cau((d*.0125,0,.031),(.0095,.0095,.0075),24,14),br,X); k.add(tp.ong([(d*.012,0,-.022),(d*.019,0,-.0350)],.0022,10,False),br,X)
    k.add(tp.ong([(-.006,0,.036),(-.005,0,.043),(.005,0,.043),(.006,0,.036)],.0010,8,False),br,X); xong(k,"TD_Sach"); hu(.665,-.42,0,.030,.075,.6)
    lx,ly=.268,-.400; k=Khoi(); X=M.Translation((lx,ly,0)); k.add(tien_z([(0,.0),(.044,.0),(.045,.004),(.040,.009),(.012,.013),(.006,.020),(.0045,.030)],56),br,X); hx,hz=-.062,.252; P1=[V((0,0,.02)),V((0,0,.12)),V((.004,0,.20))]+[V((.004+(-.030)*(1-math.cos(a)),0,.215+.052*math.sin(a))) for a in np.linspace(.15,2.45,18)]; k.add(tp.ong(P1,.0036,14,False),br,X); e=P1[-1]; ax=V((-.42,.18,-1)).normalized(); q=(-ax).to_track_quat("Z","Y").to_matrix().to_4x4(); H=M.Translation(e+ax*.012)@q      # chao đèn: trục z hướng ngược chiều sáng
    k.add(tien_z([(0,.016),(.009,.014),(.012,.004),(.014,.0)],40),br,X@H); chao=tron_("TD_Chao",(.020,.085,.062),.25,0,.6); trongc=tron_("TD_ChaoTrong",(.90,.82,.66),.5); pr=[(.014,.002),(.024,-.004),(.036,-.020),(.043,-.040),(.0445,-.043)]; k.add(tien_z(pr,64),chao,X@H); k.add(tien_z([(r-.0012,z-.0008) for r,z in pr[::-1]]+[(0,.0)],64),trongc,X@H); k.add(tp.ong([(.0442*math.cos(a),.0442*math.sin(a),-.043) for a in np.linspace(0,2*pi,49)[:-1]],.0011,8),br,X@H); xong(k,"TD_Den")
    k=Khoi(); k.add(tp.cau((0,0,-.021),(.0115,.0115,.0140),32,18),sang("TD_Bong",(1.,.60,.26),16.),X@H); bg_=xong(k,"TD_Bong"); bg_.visible_shadow=False; pb=X@H@V((0,0,-.021)); sc["CanNen"]=[*(W+pb)]
    def den_(n,kieu,p,t,e,c,s,**kw):
        l=bpy.data.lights.new(n,kieu); l.energy=e; l.color=c
        if kieu=="AREA": l.size=s
        else: l.shadow_soft_size=s
        for a,b in kw.items(): setattr(l,a,b)
        o=D.new(n,l); col.objects.link(o); o.location=L(*p); o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; return o
    den_("TD_DenThoL","SPOT",tuple(pb+ax*.018),tuple(pb+ax),2.6,(1.,.62,.30),.013,spot_size=2.0,spot_blend=.7); den_("TD_DenThoP","POINT",tuple(pb+ax*.016),(0,0,0),.30,(1.,.60,.28),.013)
    # đồ nghề: khối gỗ cắm tua vít, nhíp, kính lúp, khay ốc
    k=Khoi(); bx,by=-.545,-.215; X=X_(bx,by,0,.15); k.add(hop((0,0,.017),(.090,.040,.034),.003),nhat,X); mau=[(.33,.055,.035),(.030,.095,.085),(.55,.33,.08),(.06,.075,.13)]
    for i in range(4): 
        x=-.033+.022*i; hh=(.052,.046,.056,.043)[i]; Y=X@M.Translation((x,.004*(i%2),.034)); k.add(tien_z([(.0018,-.01),(.0018,hh*.45)],14),st,Y); k.add(tien_z([(0,hh*.42),(.0045,hh*.42),(.0050,hh*.5),(.0042,hh*.62),(.0056,hh*.8),(.0056,hh*1.18),(.0035,hh*1.28),(0,hh*1.30)],20),tron_("TD_Can%d"%i,mau[i],.35,0,.4),Y)
    xong(k,"TD_DoNghe")
    k=Khoi(); X=X_(-.555,-.02,0,.5); k.add(tien_z([(0,.0012),(.030,.0012),(.034,.008),(.0352,.008),(.0312,0),(0,0)],56),br,X)
    for i in range(9): a=i*2.4; d=.0065*math.sqrt(i); banh_(k,X@M.Translation((d*math.cos(a)*1.25,d*math.sin(a)*1.25,.0026+.0012*(i%3)))@M.Rotation(rg.uniform(-.10,.10),4,"Y")@M.Rotation(pi/2,4,"X"),rg.uniform(.004,.0078),rg.choice((brs,st,br)),12)
    xong(k,"TD_Khay")
    k=Khoi(); X=X_(.225,.085,.0042,.9); k.add(tp.ong([(.024*math.cos(a),.024*math.sin(a),0) for a in np.linspace(0,2*pi,49)[:-1]],.0030,12),br,X); k.add(tien_z([(0,.0016),(.0225,0),(0,-.0016)],48),kk,X); k.add(tp.ong([(.026,0,0),(.036,0,0)],.0022,12,False),br,X); k.add(tp.ong([(.034,0,.0004),(.046,0,.0008),(.074,0,.0010)],[.0036,.0046,.0040],18,False),oct,X); xong(k,"TD_KinhLup")
    k=Khoi(); X=X_(.215,-.035,.0024,-.35)
    for d in (1,-1): k.add(tp.ong([(.040,0,0),(.010,d*.0030,0),(-.020,d*.0042,0),(-.044,d*.0010,0)],[.0018,.0022,.0018,.0005],10,False,.6),st,X)
    xong(k,"TD_Nhip")
    # ---- đồng hồ chính
    k=Khoi(); cx,cy=-.300,-.060; X=M.Translation((cx,0,0)); A=.093; zt=.170
    k.add(phang([vom(A,.016,zt),vom(A-.009,.022,zt)],-.108,-.0165,.0010),do,X); k.add(phang([vom(A-.004,.018,zt)],-.107,-.101,.0005),oc,X); k.add(phang([vom(A,.016,zt),vong(.0615,96,0,.165),cn(-.055,.055,.023,.088,.006)],-.0160,-.0100,.0008),do,X)
    k.add(phang([vom(A-.0005,.0175,zt),vom(A-.0055,.0222,zt)],-.0102,-.0072,.0009),do,X); k.add(hop((0,-.0575,.0125),(.198,.107,.013),.0022),do,X); k.add(hop((0,-.0575,.0205),(.190,.101,.004),.0012),do,X)
    for a in (-.085,.085):
        for b in (-.100,-.015): k.add(tp.cau((a,b,.0045),(.0075,.0075,.0046),24,12),br,X)
    xong(k,"DHC_0_Vo"); k=Khoi(); C=M.Translation((cx,0,.165)); k.add(tien_y([(.0612,-.0128),(.0612,-.0085),(.0618,-.0068),(.0640,-.0058),(.0662,-.0068),(.0668,-.0095),(.0668,-.0102)],120),br,C); k.add(tien_y([(.0585,-.0150),(.0585,-.0130),(.0618,-.0130),(.0618,-.0150),(.0585,-.0150)],120),br,C)
    k.add(phang([cn(-.0565,.0565,.0215,.0895,.007),cn(-.0545,.0545,.0235,.0875,.0055)],-.0102,-.0082,.0005),br,X); k.add(tien_y([(0,-.0585),(.0560,-.0585),(.0570,-.0575),(.0560,-.0555),(.0530,-.0550),(.0524,-.0556),(.0516,-.0556),(.0510,-.0550),(.0400,-.0550),(.0394,-.0555),(.0386,-.0555),(.0380,-.0550),(0,-.0550)],96),tron_("TD_DongMay",(.17,.12,.085),.40,1.),C)      # bệ máy phía sau
    k.add(tien_y([(0,-.0560),(.0070,-.0555),(.0062,-.0500),(.0030,-.0490),(.0030,-.0044),(.0026,-.0040),(0,-.0040)],32),br,C); 
    for i in range(4): a=pi/4+pi/2*i; k.add(tien_y([(0,-.0555),(.0032,-.0550),(.0032,-.0528),(0,-.0522)],18),st,C@M.Translation((.048*math.cos(a),0,.048*math.sin(a)))); k.add(hop((0,0,0),(.0052,.0006,.0008),0),kh,C@M.Translation((.048*math.cos(a),-.0521,.048*math.sin(a)))@M.Rotation(i*.9,4,"Y"))
    k.add(tp.ong([(cx,-.104,.0930),(cx,-.0300,.0930),(cx,-.0215,.0908),(cx,-.0172,.0908),(cx,-.0168,.0925)],.0013,10,False),br)
    na=math.radians(38); r1,r2=.0265,.01325; nx,nz=(r1+r2+.0002)*math.cos(na),(r1+r2+.0002)*math.sin(na); k.add(tien_y([(0,-.0555),(.0050,-.0550),(.0045,-.0500),(.0020,-.0495),(.0020,-.0255),(0,-.0250)],24),st,C@M.Translation((nx,0,nz))); xong(k,"DHC_0_May")
    k=Khoi(); k.add(phang([rang(r2,12,.0034,0)]+[vong(.0021,12,.0068*math.cos(2*pi*i/6),.0068*math.sin(2*pi*i/6)) for i in range(6)]+[vong(.0021,18)],-.0018,.0018,.0002),brs); nho=xong(k,"DHC_0_RangNho",goc,(cx+nx,-.030,.165+nz))
    # pha ăn khớp: răng lớn tại góc na có răng hay khe -> bánh nhỏ lệch nửa bước (quay quanh +Y nên góc trong mặt x-z đổi dấu)
    b1=2*pi/24; b2=2*pi/12; lech=(na/b1)%1
    goc2=(na+pi)-b2*(.5-lech)                                       # một răng nhỏ phải nằm ở góc này
    # giá đỡ món rời
    k=Khoi(); x,y,_=ROI["banhrang"]; k.add(hop((x,y,.0007),(.030,.016,.0013),.0003),oct); 
    for d in (1,-1): k.add(hop((x,y+d*.0060+(.0006 if d>0 else -.0002),.0045),(.030,.0036,.0090),.0008),oct)
    x,y,_=ROI["matso"]; k.add(hop((x,y,.0012),(.064,.013,.0024),.0006),br); k.add(hop((x,y+.0048,.0040),(.064,.0024,.0066),.0008),br)
    for d in (-.022,.022): k.add(tp.ong([(x+d,y-.0042,.001),(x+d*.75,y-.0042,.085)],.0015,10,False),br); k.add(tp.ong([(x+d*.75,y-.0046,.083),(x+d,y-.0125 if d>0 else y-.0125,.0014)],.0012,10,False),br)
    k.add(tp.ong([(x-.0165,y-.0044,.083),(x+.0165,y-.0044,.083)],.0013,10,False),br)
    x,y,_=ROI["kim"]; k.add(hop((x,y,.0006),(.020,.0125,.0011),.0003),oct)
    for d in (1,-1): k.add(hop((x,y+(.0040 if d>0 else -.0046),.0042),(.020,.0026,.0084),.0006),oct)
    x,y,z=ROI["quaylac"]; X=M.Translation((x,y-.0110,0)); k.add(tien_z([(0,0),(.0125,0),(.0125,.0018),(.0040,.0034),(0,.0036)],36),br,X); k.add(tp.ong([(x,y-.0110,.002),(x,y-.0110,z+.0030),(x,y-.0080,z+.0040),(x,y-.0020,z+.0012),(x,y+.0022,z+.0005),(x,y+.0032,z+.0026)],.0012,12,False),br)
    x,y,_=ROI["chia"]; k.add(hop((x,y-.0035,.0050),(.014,.011,.0100),.0009),oct); xong(k,"DHC_0_Gia")
    for m,f in MON.items():
        n=MUC[m]; e=D.get("CAM_"+m); f("DHC_%d_%s"%(n,m),col,goc,LAP[m]); f("ROI_%d_%s"%(n,m),col,goc,ROI[m])
        if e: f("CAMX_"+m,col,e)
    sc["TD_goc2"]=goc2; sc["TD_lac"]=",".join(LAC); dat_tt(tt)
    # phía trước tiệm (chỉ thấy ở máy sau lưng và trong ánh phản chiếu): tối, hai ô cửa kính xanh đêm, đèn treo nhoè
    k=Khoi(); tr=tron_("TD_TuongTruoc",(.075,.105,.092),.9); gt=tron_("TD_GoTruoc",(.16,.062,.028),.5); san=tron_("TD_San",(.085,.045,.024),.6)
    for m,c,e in ((tr,(.075,.105,.088),.30),(gt,(.16,.062,.026),.42),(san,(.085,.042,.020),.35)): b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=e
    yt=2.1; cx0,cx1,cz0,cz1=-1.12,-.40,-.14,.95
    k.add(phang([cn(-5,5,-.9,2.4),cn(cx0,cx1,cz0,cz1)],yt,yt+.06,.001),tr,muot=False); k.add(([(-5,.6,-.86),(5,.6,-.86),(5,yt,-.86),(-5,yt,-.86)],[(0,1,2,3)]),san)
    k.add(hop((0,yt-.02,-.62),(10,.05,.50),.004),gt); k.add(hop((0,yt-.04,-.36),(10,.09,.035),.006),gt)      # ốp gỗ chân tường
    for x in np.arange(-4.6,4.6,.42): k.add(hop((x,yt-.05,-.62),(.33,.02,.34),.012),gt)
    for a,b_,c,d in ((cx0-.07,cx0,cz0-.07,cz1+.07),(cx1,cx1+.07,cz0-.07,cz1+.07),(cx0,cx1,cz1,cz1+.07),(cx0-.10,cx1+.10,cz0-.07,cz0),((cx0+cx1)/2-.018,(cx0+cx1)/2+.018,cz0,cz1),(cx0,cx1,.30,.33)): k.add(hop(((a+b_)/2,yt-.02,(c+d)/2),(b_-a,.08,d-c),.005),gt)      # khung cửa sổ
    def dem(t,b):
        o=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL"); s=_nut(t,"ShaderNodeSeparateXYZ",{0:_nut(t,"ShaderNodeTexCoord").outputs["Object"]}); c=_tron(t,_dai(t,s.outputs[2],-.2,.9,0,1),(.16,.22,.42),(.022,.045,.16)); t.links.new(_nut(t,"ShaderNodeEmission",{0:c,1:.50}).outputs[0],o.inputs[0])
    dm=_vl("TD_Dem",dem); am=sang("TD_DenXa",(1.,.56,.24),3.); k.add(([(cx0,yt+.05,cz0),(cx1,yt+.05,cz0),(cx1,yt+.05,cz1),(cx0,yt+.05,cz1)],[(0,1,2,3)]),dm,muot=False)
    mx=tron_("TD_MenXa",(.80,.72,.56),.5); b=next(n for n in mx.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value=(.80,.68,.48,1); b.inputs["Emission Strength"].default_value=.30
    for x0_,x1_ in ((-.20,1.30),(-2.9,-1.35)):                     # kệ dài bày đồng hồ để bàn + sách
        k.add(hop(((x0_+x1_)/2,yt-.10,-.085),(x1_-x0_,.20,.030),.004),gt); x=x0_+.14; i=0
        while x<x1_-.08:
            q=i%4
            if q in(0,2): r=(.085,.062)[q//2]; k.add(phang([vom(r,0,r*1.15)],yt-.15,yt-.05,.004),(gt,br)[q//2],M.Translation((x,0,-.070))); k.add(tien_y([(0,.004),(r*.72,.003),(r*.72,0)],28),mx,M.Translation((x,yt-.15,-.070+r*1.15))@M.Rotation(pi,4,"Z"))
            elif q==1:
                for j,(w,h) in enumerate(((.030,.17),(.036,.15),(.028,.18),(.034,.14))): k.add(hop((x-.055+j*.037,yt-.10,-.070+h/2),(w,.12,h),.002),tron_("TD_Gay%d"%j,((.26,.06,.035),(.05,.09,.08),(.30,.19,.075),(.10,.06,.13))[j],.7))
            else: k.add(tien_z([(0,0),(.045,0),(.050,.01),(.050,.10),(.036,.12),(.036,.14),(0,.145)],24),br,M.Translation((x,yt-.10,-.070)))
            x+=.24; i+=1
    for x,y,z,r in ((.52,1.85,.16,.040),(-1.75,1.85,.17,.040)): k.add(tp.cau((x,y,z),(r,r,r*1.1),24,14),am); k.add(tien_z([(.012,.10),(.07,.03),(.085,-.01),(.080,-.01),(.066,.025),(.010,.09)],28),gt,M.Translation((x,y,z))); k.add(tp.ong([(x,y,z+.1),(x,y,z+1.6)],.005,6,False),kh)      # đèn treo
    xong(k,"TD_Truoc").visible_glossy=False      # không để đèn xa soi vào kính cửa sổ thành đốm lạ
    # ---- trang phục, ánh sáng, máy
    try: tp.mac(bo)
    except Exception as e: print("LOI TRANG PHUC",e)
    if not any(o.name.startswith("TP_") for o in D): tp.mac("len")
    den_("TD_DenTuongL","AREA",(-.10,-.05,1.00),(-.20,-.60,.38),9.,(1.,.66,.36),.18); den_("TD_CuaSoL","AREA",(.62,-.82,.62),(-.02,.05,.08),9.,(.42,.60,1.),.30); den_("TD_DhcL","AREA",(-.52,.42,.52),(-.30,-.02,.13),1.0,(1.,.74,.46),.16)
    D["Chinh"].data.energy=1.7; next(o for o in D if o.type=="LIGHT" and o.name.split(".")[0]=="Vien").data.energy=2.0; D["ChongToi"].data.energy=.6; sc.view_settings.exposure=.15
    w=sc.world.node_tree.nodes["Background"]
    for l in list(w.inputs[0].links): sc.world.node_tree.links.remove(l)
    w.inputs[0].default_value=(.10,.085,.095,1); w.inputs[1].default_value=.55
    def cam(n,p,t,lens,fs,foc): c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.005; c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.focus_distance=(L(*foc)-L(*p)).length; o=D.new(n,c); col.objects.link(o); o.location=L(*p); o.rotation_euler=(L(*t)-L(*p)).to_track_quat("-Z","Y").to_euler(); return o
    fc=(0,.04,.146); cam("G2",(.035,.50,.165),(-.070,-.02,.124),42,7.,fc); cam("G3",(-.155,.325,.355),(-.050,.010,.084),31,8.,(.01,.08,.07)); cam("G4",(.13,-.36,.265),(-.070,.12,.095),33,4.5,(0,0,.14)); cam("G5",(-.43,.385,.112),(-.132,-.016,.126),34,6.,fc)
    nc=(-.34,.03,.13); cam("N_",(.05,.71,.18),(-.264,.02,.120),49,7.5,nc); cam("CHAO",(-.035,.86,.130),(-.075,-.10,.184),32,7.,(-.045,.19,.13)); cam("T",(-.07,.88,.20),(-.115,.0,.187),32,7.,nc); sc.camera=cam("G1",(-.06,.80,.205),(-.055,-.10,.172),33,6.,fc)
    for m in bpy.data.materials:                                    # vật tự sáng ở xa không cần lấy mẫu như đèn: nhanh hơn, ít nhiễu
        if not m.name.startswith("R_") and not m.name.startswith("TP_"): m.cycles.emission_sampling="NONE"
    sua_chan(sc,D)
    sc.cycles.transparent_max_bounces=24; return sc
# ---------------- sửa chỗ chân xuyên nhau (đo bằng kiem_tiem.py)
def sua_chan(sc,D):
    chan=sorted((o for o in D if o.type=="EMPTY" and o.name.split(".")[0]=="Chan"),key=lambda o:o.name)
    if not chan: chan_duoi_sach(D); return
    N=192; P=np.zeros((2,N,3)); yaw=np.zeros((2,N)); pit=np.zeros((2,N))
    for f in range(N):
        sc.frame_set(f+1)
        for i,o in enumerate(chan): P[i,f]=o.location; pit[i,f],_,yaw[i,f]=o.rotation_euler
    nhac=P[:,:,2]-P[:,:,2].min()
    dung_yen=nhac<.0014                                            # đế sát bàn thì độ dời phải giữ nguyên (không trượt)
    doan=[[],[]]; buoc=[[],[]]
    for i in range(2):
        f=0
        while f<N:
            g=f
            while g<N and dung_yen[i,g]==dung_yen[i,f]: g+=1
            (doan if dung_yen[i,f] else buoc)[i].append((f,g)); f=g
    def gan(i,f):                                                  # đoạn thẳng dọc lòng bàn chân (bán kính .0132), toạ độ mặt bàn
        d=np.array((-math.sin(yaw[i,f]),math.cos(yaw[i,f]))); c=P[i,f,:2]+off[i,f]
        return [c+d*u for u in np.linspace(-.0030,.0110,12)]
    off=np.zeros((2,N,2))
    ben=[[None]*len(buoc[i]) for i in range(2)]                    # mỗi bước chân vòng tránh về một phía cố định: vuông góc với đường đi
    for i in range(2):
        for n,(a_,b_) in enumerate(buoc[i]):
            v=P[i,min(b_,N-1),:2]-P[i,max(a_-1,0),:2]
            if np.linalg.norm(v)<.003: continue
            q=np.array((-v[1],v[0]))/np.linalg.norm(v); m=(a_+b_)//2
            ben[i][n]=q if q@(P[i,m,:2]-P[1-i,m,:2])>=0 else -q
    for lan in range(300):
        can=np.zeros((2,N,2)); xau=0
        for f in range(N):
            A=np.array(gan(0,f)); B=np.array(gan(1,f)); d=A[:,None]-B[None]; r=np.linalg.norm(d,axis=2); j=np.unravel_index(r.argmin(),r.shape); k=.0264-r[j]
            if k<=1e-4: continue
            u=d[j]/max(r[j],1e-6); xau+=1; bay=[not dung_yen[i,f] for i in (0,1)]
            w=(1.,0.) if bay[0] and not bay[1] else (0.,1.) if bay[1] and not bay[0] else (.5,.5)
            for i,sg in ((0,1),(1,-1)):
                h=sg*u; n=next((n for n,(a_,b_) in enumerate(buoc[i]) if a_<=f<b_),None)
                if n is not None and ben[i][n] is not None: h=h+2*ben[i][n]; h/=max(np.linalg.norm(h),1e-6)
                can[i,f]=h*k*w[i]
        if not xau: break
        for i in range(2):
            off[i]+=.35*can[i]
            for a_,b_ in doan[i]:
                q=off[i,a_:b_]; c=can[i,a_:b_]; v=q.mean(0) if not c.any() else q[np.linalg.norm(c,axis=1).argmax()]; off[i,a_:b_]=v
            m=off[i].copy(); m[1:-1]=.25*off[i,:-2]+.5*off[i,1:-1]+.25*off[i,2:]; off[i][~dung_yen[i]]=m[~dung_yen[i]]
            r_=np.linalg.norm(off[i],axis=1,keepdims=True); off[i]*=np.minimum(1,.018/np.maximum(r_,1e-9))
    print("SUA CHAN: con",xau,"khung sat nhau")
    nang=np.clip(-np.sin(pit),0,None)*(.0226-.013)                  # nhón chân: mũi giày không được lún xuống bàn
    for f in range(N):
        sc.frame_set(f+1)
        for i,o in enumerate(chan): o.location=V(P[i,f])+V((off[i,f,0],off[i,f,1],nang[i,f])); o.keyframe_insert("location",frame=f+1)
    sc.frame_set(1)
    for o in [o for o in D if o.type=="MESH" and o.name.split(".")[0]=="Ong_chan"]:    # ống chân đi theo cổ chân
        kb=o.data.shape_keys.key_blocks; m=20; n=len(o.data.vertices); nr=n//m
        c=np.empty(n*3,np.float32); kb[0].data.foreach_get("co",c); dau=c.reshape(-1,3)[-m:].mean(0)
        i=min((0,1),key=lambda i:np.linalg.norm(dau[:2]-P[i,0,:2])); w=np.clip((np.arange(nr)/(nr-1)-.15)/.85,0,1); w=np.repeat(w*w*(3-2*w),m)[:,None]
        for k,key in enumerate(kb):
            f=0 if k==0 else int(key.name)-1; c=np.empty(n*3,np.float32); key.data.foreach_get("co",c); q=c.reshape(-1,3)
            q+=(w*np.array((off[i,f,0],off[i,f,1],nang[i,f]))).astype(np.float32); key.data.foreach_set("co",q.ravel())
        o.data.update()
    print("SUA CHAN: doi toi da %.1f mm"%(np.linalg.norm(off,axis=2).max()*1000),flush=True)
def chan_duoi_sach(D):                                             # cảnh ngồi học: ống chân phải luồn DƯỚI cuốn sách đỏ, không đâm qua mép sách
    for o in D:
        if o.type!="MESH" or o.name.split(".")[0]!="Ong" or o.data.shape_keys: continue
        n=len(o.data.vertices); c=np.empty(n*3,np.float32); o.data.vertices.foreach_get("co",c); q=c.reshape(-1,3)
        if q[:,2].max()>.062 or np.abs(q[:,0]).max()>.035: continue          # không phải ống chân
        a=np.clip((q[:,1]-.026)/.017,0,1); b=np.clip((q[:,2]-.016)/.030,0,1); q[:,2]-=(.0118*a*a*(3-2*a)*b).astype(np.float32); o.data.vertices.foreach_set("co",q.ravel()); o.data.update()
if __name__=="__main__":
    a=sys.argv; bpy.ops.wm.open_mainfile(filepath=a[1]); q=a[7:]+["0","tho",""][len(a[7:]):]; TS=[int(x) for x in q[0].split(",")]; sc=dung(TS[0],q[2],q[1]); r=sc.render
    if len(a)>2 and a[2]!="-":
        for n,p in [(n,p) for n in a[3].split(",") for p in TS]:
            dat_tt(p); sc.frame_set(int(a[4])); sc.camera=bpy.data.objects[n]; r.threads_mode="FIXED"; r.threads=2; r.resolution_x,r.resolution_y=1920,1080; r.resolution_percentage=int(a[6]); sc.cycles.samples=int(a[5]); sc.cycles.use_adaptive_sampling=True; sc.cycles.max_bounces=5; r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; v=os.environ.get("VUNG"); r.use_border=r.use_crop_to_border=bool(v); r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,(v or "0,1,0,1").split(",")); r.filepath=a[2].replace("%",n).replace("@",str(p)); bpy.ops.render.render(write_still=True)
    if "LUU" in os.environ: bpy.ops.wm.save_as_mainfile(filepath=os.environ["LUU"],compress=True)
