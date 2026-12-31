"""Robot học bài tí hon. python robot.py <canh_phong.blend> <ra.blend> ban|dien|dung|vuonvai|daycot|ngamtuyet|dibo    (ban = ngồi học trên bàn, dien = như ban nhưng có cử động 8 giây, dung = bản thiết kế 3 mặt)"""
import sys,os,math,random,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","hoc-ba-3d"))
import bpy; from mathutils import Vector as V, Matrix as M; import mats; from mats import new,simple
SRC,OUT,MODE=sys.argv[1:4]; NGHI=MODE if MODE in("vuonvai","daycot","ngamtuyet","dibo","vaytay","nhintuyet","mepmai","nguoituyet","phaobong","banhrang","matso","kim","quaylac","ngamdh","vui") else None; DIEN=MODE=="dien" or bool(NGHI); MODE="ban" if DIEN else MODE; G={}; random.seed(5); pi=math.pi
bpy.ops.wm.open_mainfile(filepath=SRC); sc=bpy.context.scene; PH=bpy.data.collections["Phong"]
for o in list(bpy.data.objects):
    if o.name not in PH.objects and o.type in("MESH","CURVE","CURVES","ARMATURE"): bpy.data.objects.remove(o)
C=bpy.data.collections.new("Robot"); sc.collection.children.link(C); ROOT=[None]
def reg(o,mat,smooth=True):
    for c in list(o.users_collection): c.objects.unlink(o)
    C.objects.link(o); o.data.materials.append(mat); o.parent=ROOT[0]
    if smooth and o.type=="MESH": o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    return o
def mesh(n,vs,fs,mat,smooth=True): me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],fs); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return reg(o,mat,smooth)
def sup(n,c,r,mat,e=2.,ez=None,rot=None,K=64,J=40):      # khối tròn vuông mềm (superellipsoid)
    ez=ez or e; f=lambda x,p:math.copysign(abs(x)**(2/p),x); vs=[]
    for j in range(J+1):
        a=-pi/2+pi*j/J
        for i in range(K): b=2*pi*i/K; q=V((r[0]*f(math.cos(a),ez)*f(math.cos(b),e),r[1]*f(math.cos(a),ez)*f(math.sin(b),e),r[2]*f(math.sin(a),ez))); vs.append(V(c)+(rot@q if rot else q))
    return mesh(n,vs,[(j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i) for j in range(J) for i in range(K)],mat)
def tube(n,P,r,mat,cyc=False,uv=False,K=20,flat=1.,up=None):
    P=[V(p) for p in P]; k=len(P); vs=[]; T=[((P[(i+1)%k]-P[i-1]) if cyc else P[min(i+1,k-1)]-P[max(i-1,0)]).normalized() for i in range(k)]; nx=(V(up) if up else T[0].orthogonal()); L=[0]
    for i in range(k):
        nx=(nx-T[i]*nx.dot(T[i])).normalized(); by=T[i].cross(nx); rr=r[i] if hasattr(r,"__len__") else r; L.append(L[-1]+(P[(i+1)%k]-P[i]).length)
        for j in range(K): a=2*pi*j/K; vs.append(P[i]+nx*math.cos(a)*rr*flat+by*math.sin(a)*rr)
    m=k if cyc else k-1; fs=[(i*K+j,i*K+(j+1)%K,((i+1)%k)*K+(j+1)%K,((i+1)%k)*K+j) for i in range(m) for j in range(K)]
    if not cyc: fs+=[tuple(range(K))[::-1],tuple(range((k-1)*K,k*K))]
    o=mesh(n,vs,fs,mat)
    if uv:
        u=o.data.uv_layers.new(name="len"); r0=max(r) if hasattr(r,"__len__") else r
        for p in o.data.polygons:
            if len(p.vertices)!=4: continue
            i,j=divmod(p.index,K)
            for l,(a,b) in zip(p.loop_indices,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): u.data[l].uv=(b/K*2*pi*r0,L[a])
    return o
def bez(a,b,c,d,k=24): a,b,c,d=map(V,(a,b,c,d)); return [a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3 for t in (i/k for i in range(k+1))]
def lathe(n,c,prof,mat,K=64,rot=None):
    vs=[V(c)+((rot@q) if rot else q) for r,z in prof for q in (V((r*math.cos(2*pi*i/K),r*math.sin(2*pi*i/K),z)) for i in range(K))]
    o=mesh(n,vs,[(j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i) for j in range(len(prof)-1) for i in range(K)],mat); bpy.context.view_layer.objects.active=o
    m=o.modifiers.new("b","BEVEL"); m.width=.0004; m.segments=2; m.limit_method="ANGLE"; o.data.set_sharp_from_angle(angle=.6); return o
def box(n,c,s,mat,bev=.0006,rz=0.,rx=0.,ry=0.):
    x,y,z=(q/2 for q in s); R=M.Rotation(rz,3,"Z")@M.Rotation(ry,3,"Y")@M.Rotation(rx,3,"X"); vs=[V(c)+R@V((a*x,b*y,d*z)) for a in (-1,1) for b in (-1,1) for d in (-1,1)]
    o=mesh(n,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,False); m=o.modifiers.new("b","BEVEL"); m.width=bev; m.segments=3; return o
def cyl(n,a,b,r,mat,r2=None,bev=0): a,b=V(a),V(b); d=b-a; R=d.to_track_quat("Z","Y").to_matrix(); r2=r if r2 is None else r2; return lathe(n,a,[(0,0),(r,0),(r2,d.length),(0,d.length)],mat,40,R)
def ring(n,c,R_,r,mat,ax="Y",rx=1.,e=2.,k=72):
    f=lambda x:math.copysign(abs(x)**(2/e),x); P=[]
    for i in range(k): a=2*pi*i/k; x,z=R_*rx*f(math.cos(a)),R_*f(math.sin(a)); P.append(V(c)+(V((x,0,z)) if ax=="Y" else V((x,z,0)) if ax=="Z" else V((0,x,z))))
    return tube(n,P,r,mat,True,K=14)
# ---------------- vật liệu
def enamel(n,col,chip=.655,met=(.30,.27,.23)):          # sơn men cũ: xước nhẹ, sứt lộ kim loại
    m=new(n); p=m.n("ShaderNodeTexCoord").outputs["Object"]; a=m.noise(p,95,7,.62); c=m.math("GREATER_THAN",a,chip); d=m.noise(p,38,5,.6); f=m.noise(p,700,3)
    col2=tuple(x*.70 for x in col); b=m.mix(m.rng(d,.40,.72,0,.75),(*col,1),(*col2,1)); b=m.mix(c,b,(*met,1))
    m.P(Base_Color=b,Metallic=m.math("MULTIPLY",c,.85),Roughness=m.rng(d,.3,.7,.26,.48),Normal=m.bump(m.math("ADD",m.math("MULTIPLY",m.rng(a,chip-.012,chip,1,0),1.),m.math("MULTIPLY",f,.12)),.00018,.7),Coat_Weight=m.math("MULTIPLY",m.math("SUBTRACT",1.,c),.35),Coat_Roughness=.18); return bpy.data.materials[n]
def metal(n,col,r=.3):
    m=new(n); p=m.n("ShaderNodeTexCoord").outputs["Object"]; d=m.noise(p,120,6,.65); m.P(Base_Color=m.mix(m.rng(d,.38,.7,0,.8),(*col,1),(*[x*.38 for x in col],1)),Metallic=1.,Roughness=m.rng(d,.3,.7,r-.06,r+.18)); return bpy.data.materials[n]
def glow(n,col,e): return simple(n,(0,0,0),.4,0,Emission_Color=(*col,1),Emission_Strength=e)
cream=enamel("R_Kem",(.74,.60,.41)); hcream=simple("R_KemTay",(.70,.565,.385),.5); teal=enamel("R_Xanh",(.075,.19,.17),.665); red=enamel("R_Do",(.42,.075,.045),.67); brass=metal("R_Dong",(.72,.46,.18)); dkm=metal("R_Toi",(.10,.10,.11),.38); rub=simple("R_CaoSu",(.025,.024,.026),.62)
vis=simple("R_KinhMat",(.006,.007,.010),.06,0,Coat_Weight=1.,Coat_Roughness=.03); eye=glow("R_Mat",(1.,.36,.05),1.0); core=glow("R_MatTam",(1.,.50,.12),2.0); gauge=glow("R_Gio",(1.,.42,.08),1.6); off=simple("R_GioTat",(.05,.045,.04),.5); wire=metal("R_Gong",(.95,.66,.28),.2)
scarf=mats.knit("R_Khan",(.23,.028,.016,1),(.50,.085,.045,1),520.); yel=simple("R_But",(.80,.44,.07),.38); woodt=simple("R_GoNhat",(.62,.43,.25),.62); lead=simple("R_Chi",(.03,.03,.035),.35); pink=simple("R_Tay",(.70,.27,.24),.7); paper=simple("R_Giay",(.78,.72,.60),.8); wht=enamel("R_Trang",(.76,.72,.63),.69)
thr=[mats.fabric("R_Chi%d"%i,c,2600) for i,c in enumerate(((.42,.09,.05),(.07,.20,.21),(.62,.40,.12)))]
def hose(P,r,n=None):            # tay chân ống ruột gà
    L=sum((V(a)-V(b)).length for a,b in zip(P,P[1:])); k=int(n or L/(r*.62)); d=np.cumsum([0]+[(V(a)-V(b)).length for a,b in zip(P,P[1:])]); A=np.array([list(p) for p in P]); K=k*6; s=np.linspace(0,d[-1],K+1); Q=[V([np.interp(x,d,A[:,i]) for i in range(3)]) for x in s]
    tube("Ong",Q,[r*(1.-.20*(.5+.5*math.cos(2*pi*i/6))**2) for i in range(K+1)],dkm)
def cap(a,b,r,mat,r2=None): a,b=V(a),V(b); r2=r2 or r; sup("K",a,(r,)*3,mat,K=24,J=16); sup("K",b,(r2,)*3,mat,K=24,J=16); d=(b-a); tube("K",[a+d*i/6 for i in range(7)],[r+(r2-r)*i/6 for i in range(7)],mat,K=24)
def finger(a,m_,b): cap(a,m_,.0026,hcream,.0024); cap(m_,b,.0024,hcream,.0021); sup("Khop",m_,(.0028,)*3,brass,K=24,J=16)
def head(cz,tilt=0.,turn=0.,look=(0,0)):
    n0=set(C.objects); B=sup
    B("Dau",(0,0,0),(.0415,.0335,.0315),cream,4.2,3.6); ring("Vien",(0,.0318,-.001),.0243,.0011,brass,rx=1.36,e=4.); B("Kinh",(0,.0062,-.001),(.0335,.0290,.0240),vis,4.4,4.)
    # đường ghép vỏ + đinh tán
    f=lambda x,p:math.copysign(abs(x)**(2/p),x); tube("Ron",[V((.0417*f(math.cos(a),4.2),.0337*f(math.sin(a),4.2),.0165)) for a in np.linspace(0,2*pi,121)[:-1]],.00045,dkm,True,K=10)
    for s in (1,-1):
        x=s*.0135+look[0]; z=-.0015+look[1]; B("MatDen",(x,.0350,z),(.0056,.0010,.0082),eye,2.3); B("MatDen",(x+.0004,.03585,z+.0012),(.0034,.0006,.0053),core,2.2); ring("KinhTron",(s*.0140,.0405,-.0015),.0124,.00085,wire); tube("KinhTron",bez((s*.0262,.0405,.0008),(s*.031,.0400,.0014),(s*.0415,.0345,.0018),(s*.0440,.014,.0020)),.0007,wire)
        cyl("Tai",(s*.0405,0,-.001),(s*.0455,0,-.001),.0150,brass); cyl("Tai",(s*.0455,0,-.001),(s*.0490,0,-.001),.0118,teal,.0105); cyl("Tai",(s*.0488,0,-.001),(s*.0502,0,-.001),.0042,brass)
        for y in (-.02,.02): B("Dinh",(s*.0374,y,.0212),(.0011,.0011,.0011),brass,K=16,J=10)
    tube("KinhTron",bez((-.0019,.0405,.0012),(-.0010,.0412,.0034),(.0010,.0412,.0034),(.0019,.0405,.0012),12),.0006,wire); tube("Cuoi",bez((-.0040,.0352,-.0160),(-.002,.0354,-.0183),(.002,.0354,-.0183),(.0040,.0352,-.0160),14),.00065,eye)
    lathe("Mu",(0,0,.0305),[(0,0),(.0105,0),(.0105,.0018),(.006,.0034),(.0032,.0042),(0,.0042)],brass); tube("Rau",bez((0,0,.034),(0,0,.042),(.002,-.001,.048),(.0045,-.002,.054)),.0008,dkm); B("DenRau",(.0052,-.0023,.0568),(.0036,)*3,glow("R_DenRau",(1.,.30,.05),2.2) if "R_DenRau" not in bpy.data.materials else bpy.data.materials["R_DenRau"])
    for a in range(5): box("Khe",(-.010+a*.005,-.0337,-.004),(.0022,.0012,.016),dkm,.0003)
    X=M.Translation((0,0,cz))@M.Rotation(turn,4,"Z")@M.Rotation(tilt,4,"X")
    if DIEN: G["dau"]=set(C.objects)-n0; G["cz"]=cz; return
    for o in set(C.objects)-n0: o.data.transform(X)
def body(z0,lit=8):
    sup("Than",(0,0,z0),(.0300,.0255,.0335),teal,2.9,2.5); f=lambda x,p:math.copysign(abs(x)**(2/p),x); tube("Dai",[V((.0302*f(math.cos(a),2.9),.0257*f(math.sin(a),2.9),z0-.012)) for a in np.linspace(0,2*pi,121)[:-1]],.0011,brass,True,K=12)
    c=(0,.0245,z0+.0075); cyl("DongHo",(0,.0215,c[2]),(0,.0262,c[2]),.0118,brass); cyl("DongHo",(0,.0255,c[2]),(0,.0265,c[2]),.0104,vis)
    for i in range(12): a=pi/2-2*pi*(i+.5)/12; sup("Vach",(-.0080*math.cos(a)*-1,.0267,c[2]+.0080*math.sin(a)),(.0013,.0004,.0013),gauge if i<lit else off,2,K=16,J=10)
    sup("Vach",(0,.0267,c[2]),(.0028,.0004,.0028),gauge,2,K=20,J=10); cyl("Co",(0,0,z0+.030),(0,0,z0+.045),.0085,dkm)
    for s in (1,-1): sup("Vai",(s*.0300,0,z0+.0165),(.0082,)*3,brass,K=32,J=20)
    box("Lung",(0,-.0262,z0+.002),(.030,.007,.034),cream,.0025); box("Lung",(0,-.0300,z0+.008),(.018,.0015,.010),dkm,.0004); cyl("KhoaDay",(0,-.028,z0-.006),(0,-.041,z0-.006),.0018,brass)      # chìa khoá lên dây cót
    for s in (1,-1): ring("KhoaDay",(s*.0062,-.0425,z0-.006),.0052,.0014,brass)
def neckscarf(z):
    P=[V((.0205*math.cos(a),.0185*math.sin(a)+.001,z+.0016*math.sin(2*a+.6))) for a in np.linspace(0,2*pi,73)[:-1]]; tube("Khan",P,.0066,scarf,True,True,K=28,flat=1.15,up=(0,0,1)); P=[V((.0195*math.cos(a),.0185*math.sin(a)+.002,z+.0062+.0012*math.cos(3*a))) for a in np.linspace(0,2*pi,73)[:-1]]; tube("Khan",P,.0052,scarf,True,True,K=28,up=(0,0,1))
    sup("Nut",(-.0135,.0205,z+.001),(.0072,.0058,.0072),scarf,2.2)
    for d,l in ((-.004,.030),(.0035,.024)): tube("Khan",bez((-.0135+d*.4,.0225,z-.001),(-.015+d,.0290,z-.008),(-.0165+d*1.4,.0295,z-l*.6),(-.0175+d*1.8,.0290,z-l)),[.0040+.0014*min(1,i/8) for i in range(25)],scarf,uv=True,K=24,flat=.42,up=(0,1,.2))
def spool(c,h,r,th): lathe("Cuon",c,[(0,0),(r,0),(r,h*.13),(r*.62,h*.22),(r*.62,h*.78),(r,h*.87),(r,h),(0,h)],woodt); lathe("Cuon",c,[(r*.6,h*.2),(r*.80,h*.24),(r*.84,h*.5),(r*.80,h*.76),(r*.6,h*.8)],th)
def foot(x,y,z,rz=0.): R=M.Rotation(rz,3,"Z"); sup("Chan",(x,y+.004,z+.0062),(.0122,.0178,.0082),cream,2.6,2.3,R); sup("De",(x,y+.004,z+.0022),(.0128,.0186,.0024),rub,2.6,3,R); sup("MatCa",(x,y-.002,z+.0140),(.0060,)*3,brass,K=28,J=18)
def hand(p,d,mat=hcream): p,d=V(p),V(d).normalized(); cyl("CoTay",p-d*.0125,p-d*.0055,.0062,brass,.0068); sup("Ban",p,(.0078,.0078,.0066),mat,2.4)
def pencil(tip,d,L=.058,r=.0030):
    tip,d=V(tip),V(d).normalized(); at=lambda t:tip+d*t; cyl("BC",tip,at(.0022),.0002,lead,.0009); cyl("BC",at(.0022),at(.0085),.0009,woodt,r); q=d.to_track_quat("Z","Y").to_matrix(); lathe("BC",at(.0085),[(r,0),(r,L-.0165)],yel,6,q).data.set_sharp_from_angle(angle=.3); cyl("BC",at(L-.008),at(L-.004),r*1.06,brass); cyl("BC",at(L-.004),at(L),r*.95,pink)
def gear(c,r,th,mat,k=12,rot=None):
    pr=[]; 
    for i in range(k*4): a=2*pi*i/(k*4); q=r*(1.16 if i%4 in(0,1) else .94); pr.append((q*math.cos(a),q*math.sin(a)))
    n=len(pr); inn=[(r*.36*math.cos(2*pi*i/n),r*.36*math.sin(2*pi*i/n)) for i in range(n)]; vs=[V((x,y,z)) for z in (0,th) for S_ in (pr,inn) for x,y in S_]; vs=[V(c)+((rot@v) if rot else v) for v in vs]; fs=[]
    for i in range(n): j=(i+1)%n; fs+=[(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j),(2*n+i,2*n+j,3*n+j,3*n+i),(j,i,n+i,n+j)]
    o=mesh("BanhRang",vs,fs,mat,False); m=o.modifiers.new("b","BEVEL"); m.width=.0003; m.segments=2; return o
def match(a,b,burn=False): a,b=V(a),V(b); q=(b-a).to_track_quat("Z","Y").to_matrix(); L=(b-a).length; o=lathe("Diem",a,[(0,0),(.0014,0),(.0014,L),(0,L)],woodt,4,q); sup("Diem",b,(.0021,.0021,.0032),red,2,rot=q,K=20,J=14)
def lighthouse(x,y,done=.62):
    H=.150; r=lambda z:.0265-.0095*(z/H)**.8
    lathe("Hd",(x,y,0),[(0,0),(.040,0),(.0405,.003),(.039,.008),(0,.008)],woodt); z0=.008; k=8
    for i in range(k):
        a,b=i/k,(i+1)/k
        if b<=done+.01: lathe("Hd",(x,y,z0),[(r(a*H),a*H+.0003),(r(b*H),b*H-.0003)],red if i%2 else wht); 
    zt=z0+int(done*k+.01)/k*H; lathe("Hd",(x,y,zt),[(r(done*H)+.0008,0),(r(done*H)+.0008,.0012),(0,.0012)],woodt)
    for i in range(9): a=2*pi*i/9; p=r(done*H)*.93; q=r(H)*.93; tube("Suon",[(x+(p+(q-p)*t)*math.cos(a),y+(p+(q-p)*t)*math.sin(a),zt+(z0+H-zt)*t) for t in np.linspace(0,1,5)],.0011,woodt,K=8)
    for t in (.5,): ring("Suon",(x,y,zt+(z0+H-zt)*t),(r(done*H)+r(H))/2*.95,.0009,woodt,"Z")
    zz=z0+H; lathe("Hd",(x,y,zz),[(0,0),(.0245,0),(.0245,.0028),(0,.0028)],woodt); 
    for i in range(12): a=2*pi*i/12; cyl("LanCan",(x+.0225*math.cos(a),y+.0225*math.sin(a),zz+.0025),(x+.0225*math.cos(a),y+.0225*math.sin(a),zz+.011),.0005,brass)
    ring("LanCan",(x,y,zz+.011),.0225,.0006,brass,"Z"); lathe("Hd",(x,y,zz+.0028),[(0,0),(.009,0),(.009,.004),(0,.004)],brass); sup("DenHd",(x,y,zz+.0145),(.0058,.0058,.0082),glow("R_DenHd",(1.,.66,.30),16.),2)
    for i in range(6): a=2*pi*i/6; cyl("Khung6",(x+.0125*math.cos(a),y+.0125*math.sin(a),zz+.0028),(x+.0125*math.cos(a),y+.0125*math.sin(a),zz+.0275),.0007,brass)
    ring("Khung6",(x,y,zz+.0275),.0125,.0009,brass,"Z")
    ang=math.radians(62); d=V((math.cos(ang),math.sin(ang),0)); box("Cua",(x+d.x*.0262,y+d.y*.0262,z0+.0085),(.004,.0095,.017),dkm,.001,rz=ang); 
    for h in (.052,.082): box("Cua",(x+d.x*(r(h)-.0006),y+d.y*(r(h)-.0006),z0+h),(.0035,.0055,.008),dkm,.0008,rz=ang)
    # giàn giáo que diêm
    s=V((-.6,.8,0)); t=V((.8,.6,0)); o=V((x,y,0))+s*.038
    for a in (-1,1):
        for b in (0,1): match(o+t*a*.017+s*b*.014,o+t*a*.017+s*b*.014+V((0,0,.128)))
    for h in (.040,.082,.120): box("Van",o+s*.007+V((0,0,h)),(.044,.020,.0022),woodt,.0004,rz=math.atan2(t.y,t.x))
    cr=.017; lathe("Mai",(x+.052,y+.052,.0),[(cr,0),(cr*1.02,.0015),(.0025,.019),(.0025,.022),(0,.023)],red); sup("Mai",(x+.052,y+.052,.0245),(.0028,)*3,brass,K=24,J=16)
def rig(pose):
    if pose=="ngoi":
        zb=.071; body(zb); neckscarf(zb+.0365); head(zb+.0755,-.24,.10,(0,0) if DIEN else (-.0008,-.0032)); tz=.0605
        for s in (1,-1): hose(bez((s*.0135,.010,.044),(s*.016,.040,.050),(s*.020,.066,.050),(s*.0215,.066,.016)),.0056); foot(s*.0215,.068,0,-s*.12)
        tip=V((.0095,.0890,tz+.0031)); d=V((.40,-.50,.95)).normalized(); n1=set(C.objects); pencil(tip,d); g=tip+d*.0165; h=V((.0285,.0745,tz+.0135)); hose(bez((.0325,.001,zb+.0165),(.060,.006,zb+.006),(.060,.040,tz+.006),h+V((.011,-.0085,.0020))),.0050); G["ong"]=[o for o in set(C.objects)-n1 if o.name.startswith("Ong")][0]; hand(h,(-.75,.60,-.1))
        finger(h+V((-.004,.0055,.002)),h+V((-.0075,.0105,.0032)),g+V((-.0006,.0050,-.0012))); finger(h+V((-.0045,.006,-.0035)),h+V((-.010,.0110,-.0035)),g-d*.004+V((-.0020,.0046,-.002))); finger(h+V((-.006,-.0035,.002)),h+V((-.0130,-.0045,.0040)),g+V((-.0044,-.0022,.0008)))
        G["tay"]=set(C.objects)-n1-{G["ong"]}; G["tip"]=tip
        h=V((-.0300,.0800,tz+.0085)); hose(bez((-.0325,.001,zb+.0165),(-.060,.008,zb+.004),(-.056,.050,tz+.012),h+V((-.0085,-.0105,.0010))),.0050); hand(h,(.55,.8,-.1))
        G["ngon"]=[]
        for a,q in ((-.30,.0165),(.22,.0180),(.95,.0135)): e=V((math.sin(a+.35),math.cos(a+.35),0)); n2=set(C.objects); finger(h+e*.006,h+e*.0115+V((0,0,.0008)),h+e*q+V((0,0,-.0032))); G["ngon"].append((set(C.objects)-n2,h+e*.006,e))
    else:
        zb=.0705; body(zb,12); neckscarf(zb+.0365); head(zb+.0755,0,0)
        for s in (1,-1):
            hose(bez((s*.0135,.0,zb-.028),(s*.014,.0,.034),(s*.0165,.0,.026),(s*.0165,-.001,.016)),.0056); foot(s*.0165,.001,0,-s*.14)
        h=V((-.0445,.004,.047)); hose(bez((-.0325,0,zb+.0165),(-.046,0,zb+.012),(-.0475,.002,.075),h+V((0,-.0005,.011))),.0050); hand(h,(0,.05,-1))
        for x,y in ((-.0035,.0045),(.0040,.0045),(0,-.0055)): finger(h+V((x,y,-.004)),h+V((x*1.5,y*1.5,-.0095)),h+V((x*1.0,y*1.0,-.0150)))
        h=V((.0560,.022,.0880)); hose(bez((.0325,0,zb+.0165),(.050,-.002,zb+.008),(.064,.004,.066),h+V((.0015,-.0030,-.0115))),.0050); hand(h,(-.1,.25,.95)); d=V((-.30,.25,.95)).normalized(); tp=h+V((.0055,.0085,-.022)); 
        pencil(h+V((.0040,.0085,.034)),V((.05,-.05,-1)),.060); 
        for x,zf in ((.0085,.006),(.0085,.0005)): finger(h+V((.0055,.004,zf*.6)),h+V((.0105,.0095,zf)),h+V((.0050,.0128,zf)))
        finger(h+V((-.005,.004,.002)),h+V((-.0065,.0095,.003)),h+V((-.0002,.0126,.0035)))
def root(p,rz): e=bpy.data.objects.new("Goc",None); C.objects.link(e); e.location=p; e.rotation_euler=(0,0,rz); ROOT[0]=e
def light(n,p,t,e,col,s,typ="AREA"):
    l=bpy.data.lights.new(n,typ); l.energy=e; l.color=col; 
    if typ=="AREA": l.size=s
    else: l.shadow_soft_size=s
    if typ=="SPOT": l.spot_size=2.1; l.spot_blend=.9
    o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler(); return o
def cam(n,p,t,lens,f,foc):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.005; c.dof.use_dof=f>0; c.dof.aperture_fstop=f or 8; c.dof.focus_distance=(V(foc)-V(p)).length; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler(); return o
for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
if MODE=="ban":
    W=V((.62,-.62,.7452)); root(W,0); NGHI or rig("ngoi"); spool((0,-.004,0),.0375,.0215,thr[1])
    B=bpy.data.materials; tz=.0605
    for s in (1,-1): spool((s*.066,.085,0),.0450,.0155,thr[0] if s>0 else thr[2])
    box("BanSach",(0,.0865,.0462),(.178,.084,.0022),red,.0008); box("BanSach",(0,.0865,.0592),(.178,.084,.0022),red,.0008); box("BanSach",(0,.0880,.0527),(.172,.0785,.0110),paper,.0003); box("BanSach",(0,.0445,.0527),(.178,.0024,.0152),red,.0009)
    for s,mn in ((1,"R_Giay" if DIEN else "Vo1"),(-1,"Vo2")):
        vs=[];uv=[];n_=14
        for i in range(n_+1): u=i/n_; x=s*u*.031; z=tz+.0008+.0024*math.sin(pi*min(1,u*1.15))**.7*(1-.35*u); vs+=[(x-.002,.068,z),(x-.002,.110,z)]; uv+=[u if s>0 else 1-u]*2
        o=mesh("VoNho",vs,[(2*i,2*i+2,2*i+3,2*i+1) if s>0 else (2*i,2*i+1,2*i+3,2*i+2) for i in range(n_)],B[mn]); l=o.data.uv_layers.new()
        for q in o.data.loops: l.data[q.index].uv=(uv[q.vertex_index],q.vertex_index%2)
    box("VoNho",(-.002,.089,tz+.0004),(.066,.045,.0008),teal,.0003)
    # đèn bàn làm từ cái đê khâu
    lathe("DenDe",(.070,.104,tz),[(0,0),(.0125,0),(.0125,.0018),(.004,.0036),(0,.0036)],brass); tube("DenDe",bez((.070,.104,tz+.002),(.078,.104,tz+.040),(.074,.104,tz+.072),(.052,.104,tz+.066)),.0011,dkm); ax=V((-.45,-.12,-1)).normalized(); q=ax.to_track_quat("Z","Y").to_matrix(); hc=V((.052,.104,tz+.066)); lathe("DenDe",hc-ax*.002,[(0,0),(.0062,.0005),(.0078,.003),(.0100,.0175),(.0108,.018),(.0094,.0172),(.0072,.0035),(0,.0025)],brass,48,q); sup("BongDe",hc+ax*.0095,(.0044,)*3,glow("R_BongDe",(1.,.66,.33),45.),2,K=24,J=16)
    lighthouse(-.142,-.030)
    for c,r,m_ in (((-.060,.150,0),.0085,brass),((-.078,.166,0),.0055,dkm),((.112,.135,0),.0070,brass)): gear(c,r,.0024,m_,12 if r>.006 else 9)
    for a,b in (((-.110,.140,.0015),(-.072,.128,.0015)),((-.120,.118,.0015),(-.092,.146,.0045)),((.030,.158,.0015),(.068,.150,.0015))): match(a,b)
    # dời đồ to của người cho hợp khung
    for o in PH.objects:
        n=o.name.split(".")[0]
        if n in("Vo","BiaVo","Muc"): o.hide_render=True
        if n in("Coc","CaPhe","QuaiCoc"): o.location+=V((.425,-.022,0))
        if n in("Sach","Ruot") and o.location.z<1. and o.location.x>.5: o.location+=V((.06,-.05,0))
        if n in("La","Chau"): o.location.x+=.17
    for o in bpy.data.objects:
        if o.type!="LIGHT": continue
        k={"DenPhu":0,"DenToc":.10,"DenVien":.10,"TroiDem":.42,"TroiDem.001":.4,"DenTuong":.7}.get(o.name); 
        if k is not None: o.data.energy*=k; o.hide_render=k==0
    L=lambda p:W+V(p); l=light("DeNho",L(hc+ax*.014),L((.0,.090,tz)),.80,(1.,.60,.28),.005,"SPOT"); light("Chinh",L((-.42,.34,.36)),L((0,.03,.12)),1.25,(1.,.70,.42),.14); light("ChongToi",L((.30,.42,.22)),L((0,.03,.12)),.35,(.62,.74,1.),.30); light("Vien",L((.26,-.34,.34)),L((0,0,.12)),2.6,(.42,.62,1.),.14); light("DenHdL",L((-.142,-.030,.185)),L((0,0,0)),.10,(1.,.62,.28),.006,"POINT")
    f=L((0,.04,.146)); cam("R1_Chinh",L((-.185,.585,.140)),L((-.012,.0,.103)),41,9. if DIEN else 5.,f); cam("R2_CanMat",L((-.17,.40,.128)),L((-.014,.0,.132)),62,8.,f); cam("R3_TuTren",L((-.13,.325,.325)),L((.004,.030,.088)),37,9.,L((.01,.08,.07))); cam("R4_SauLung",L((.18,-.32,.200)),L((-.014,.03,.112)),34,8.,L((0,-.03,.12)))["phoi_sang"]=.8
else:
    for o in list(PH.objects): bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.type=="LIGHT"]: bpy.data.objects.remove(o)
    bg=simple("R_Phong",(.30,.235,.18),.85); ROOT[0]=None; P=[(-1.2,.7,0),(-1.2,-.28,0)]+[(-1.2,-.28-.2*math.sin(a),.2-.2*math.cos(a)) for a in np.linspace(.2,pi/2,10)]+[(-1.2,-.48,1.4)]; vs=[V((x,p[1],p[2])) for p in P for x in (-1.2,1.2)]; mesh("Nen",vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)],bg)
    for x,r in ((.155,-.42),(0.012,-pi/2-.12),(-.135,pi-.40)): root((x,0,0),r); rig("dung")
    light("a",(-.5,.7,.75),(0,0,.09),9.,(1.,.82,.62),.4); light("b",(.7,.5,.4),(0,0,.09),2.6,(.70,.82,1.),.5); light("c",(.35,-.32,.6),(0,0,.1),5.,(.62,.78,1.),.25); cam("T_BaMat",(0,1.0,.145),(0.015,0,.094),70,0,(0,0,.1))
if MODE=="ban": import mua_dong; mua_dong.run(sc,PH)
if NGHI: import canh_nghi; pencil(V((-.022,.074,.0660)),(1,.38,.0)); CN=canh_nghi.run(NGHI,globals())
if NGHI=="nhintuyet": import cua_so; cua_so.run(sc,CN)
if NGHI: pass
elif DIEN:
    import cu_dong; cu_dong.run(sc,C,G,tube)
    cam("R5_CanTay",L((-.105,.245,.178)),L((.014,.082,.066)),60,9.,L((.012,.088,.066)))
w=sc.world.node_tree.nodes["Background"]; w.inputs[1].default_value*=(.6 if MODE=="ban" else 1)
sc.camera=CN if NGHI else next(o for o in bpy.data.objects if o.type=="CAMERA" and o.name[1:3] in("1_","_B")); sc.cycles.samples=64; sc.cycles.use_denoising=True; bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True); print("XONG",MODE,len(C.objects))
