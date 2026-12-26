"""Trang phục giao thừa cho Cót. mac(bo): 'quyong' mũ chóp + nơ vàng | 'tiec' nón tiệc + dây kim tuyến | 'len' mũ len + khăn xanh đêm sao vàng.
Chạy thử: python trang_phuc.py canh.blend bo ra.png khung mẫu px"""
import bpy,math,random,numpy as np; from mathutils import Vector as V, Matrix as M
pi=math.pi
def vl(n,c,ro=.5,me=0.,sheen=0.,noise=None,bump=0.):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=ro; b.inputs["Metallic"].default_value=me; b.inputs["Sheen Weight"].default_value=sheen; b.inputs["Sheen Roughness"].default_value=.4
    if noise:
        p=T.nodes.new("ShaderNodeTexCoord"); x=T.nodes.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=noise; x.inputs["Detail"].default_value=4; T.links.new(p.outputs["Object"],x.inputs["Vector"]); u=T.nodes.new("ShaderNodeBump"); u.inputs["Distance"].default_value=bump; u.inputs["Strength"].default_value=.8; T.links.new(x.outputs["Fac"],u.inputs["Height"]); T.links.new(u.outputs["Normal"],b.inputs["Normal"])
    return m
def luoi(n,vs,fs,mats,cha,X=M(),mi=None,muot=True,loc=(0,0,0)):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(X@V(v)) for v in vs],[],fs)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index",mi)
    me.polygons.foreach_set("use_smooth",[muot]*len(fs)); me.update(); o=bpy.data.objects.new(n,me); (cha.users_collection[0]).objects.link(o); o.parent=cha; o.location=loc
    if "Robot" in bpy.data.collections and o.name not in bpy.data.collections["Robot"].objects: bpy.data.collections["Robot"].objects.link(o)
    return o
def tien(prof,K=72):                                                 # khối tròn xoay
    vs=[(r*math.cos(2*pi*k/K),r*math.sin(2*pi*k/K),z) for r,z in prof for k in range(K)]; fs=[(i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k) for i in range(len(prof)-1) for k in range(K)]; return vs,fs
def ong(P,R,K=16,kin=True,dep=1.):                                      # ống theo đường cong
    P=[V(p) for p in P]; n=len(P); vs=[]; fs=[]
    for i in range(n):
        t=(P[(i+1)%n]-P[i-1]) if kin else P[min(i+1,n-1)]-P[max(i-1,0)]; t.normalize(); u=V((0,0,1)) if abs(t.z)<.98 else V((1,0,0)); u=(u-t*u.dot(t)).normalized(); w=t.cross(u); r=R[i] if hasattr(R,"__len__") else R
        vs+=[P[i]+(u*math.sin(2*pi*k/K)+w*math.cos(2*pi*k/K)*dep)*r for k in range(K)]
    for i in range(n if kin else n-1): fs+=[(i*K+k,((i+1)%n)*K+k,((i+1)%n)*K+(k+1)%K,i*K+(k+1)%K) for k in range(K)]
    if not kin: fs+=[tuple(range(K))[::-1],tuple((n-1)*K+k for k in range(K))]
    return vs,fs
def cau(c,r,K=28,J=16):
    vs=[(c[0]+r[0]*math.sin(pi*j/J)*math.cos(2*pi*k/K),c[1]+r[1]*math.sin(pi*j/J)*math.sin(2*pi*k/K),c[2]+r[2]*math.cos(pi*j/J)) for j in range(J+1) for k in range(K)]; return vs,[(j*K+k,(j+1)*K+k,(j+1)*K+(k+1)%K,j*K+(k+1)%K) for j in range(J) for k in range(K)]
def soi(diem,rg,dai,rong):                                            # chùm sợi mảnh: [(gốc, hướng)]
    vs=[];fs=[]
    for g,h in diem:
        h=(V(h).normalized()+V([rg.gauss(0,.35) for _ in range(3)])).normalized(); s=h.cross(V([rg.gauss(0,1) for _ in range(3)])).normalized()*rong/2; L=dai*rg.uniform(.65,1.15); q=V([rg.gauss(0,.18) for _ in range(3)])*L; i=len(vs); a=V(g); vs+=[a-s,a+s,a+h*L*.5+s+q*.4,a+h*L*.5-s+q*.4,a+h*L+q]; fs+=[(i,i+1,i+2,i+3),(i+3,i+2,i+4)]
    return vs,fs
def pom(cha,X,c,r,mat,rg,n=2600,rong=.00045):
    D=[]
    for _ in range(n): h=V([rg.gauss(0,1) for _ in range(3)]).normalized(); D.append((V(c)+h*r*.55,h))
    luoi("TP_Pom",*soi(D,rg,r*.5,rong),[mat],cha,X,muot=False); luoi("TP_Pom",*cau(c,(r*.72,)*3),[mat],cha,X)
def mac(bo):
    rg=random.Random(3); D=bpy.data.objects; H=D["DauXoay"]; k0=D["Khan"]; N=k0.parent; zs=[v.co.z for v in k0.data.vertices]; zk=(min(zs)+max(zs))/2; L=k0.location
    vang=vl("TP_Vang",(.86,.52,.13),.24,1.); kim=vl("TP_KimTuyen",(1.,.80,.46),.24,1.); den=vl("TP_Den",(.012,.013,.020),.62,0,.35,900,.00012); dem=vl("TP_Dem",(.018,.040,.120),.42,0,.4,900,.0001)
    an=lambda *t:[setattr(o,"hide_render",True) or setattr(o,"hide_viewport",True) for o in D if o.name.split(".")[0] in t]
    if bo=="quyong":
        X=M.Translation((.0205,-.001,.0302))@M.Rotation(.30,4,"Y")@M.Rotation(-.05,4,"X")
        vs,fs=tien([(0,.0004),(.0170,.0004),(.0193,.0016),(.0203,.0032),(.0200,.0040),(.0188,.0030),(.0165,.0020),(.0134,.0021),(.0126,.0030),(.0122,.0090),(.0124,.0170),(.0133,.0262),(.0131,.0274),(.0122,.0279),(0,.0281)]); luoi("TP_Mu",vs,fs,[den],H,X)
        vs,fs=tien([(.0131,.0028),(.0131,.0077),(.0126,.0080),(.0125,.0026)]); luoi("TP_Dai",vs,fs,[vang],H,X)
        ngoisao(H,X@M.Translation((-.002,.0136,.0056))@M.Rotation(-.10,4,"Z"),.0044,kim)
        an("Khan","Nut"); P=[V((.0190*math.cos(a),.0170*math.sin(a)+.001,zk+.001)) for a in np.linspace(0,2*pi,73)[:-1]]; vs,fs=ong(P,.0042,dep=.6); luoi("TP_Co",vs,fs,[den],N,loc=L)
        for s in (1,-1):                                            # nơ to có nếp
            vs=[];fs=[];A,B=20,14
            for i in range(A+1):
                u=i/A; h=.0030+.0088*u**.75-.0012*max(0,u-.85)/.15; x=s*(.0022+.0190*u)
                for j in range(B*2): g=2*pi*j/(B*2); z=math.sin(g)*h; y=math.cos(g)*(.0015+.0032*math.sin(pi*min(1,u*1.02))**.8)+.0009*math.cos(z/h*7)*(1-.5*u); vs.append((x,.0245+y,zk-.0015+z))
            K=B*2; fs=[(i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k) for i in range(A) for k in range(K)]+[tuple(A*K+k for k in range(K))]; luoi("TP_No",vs,fs,[vang],N,loc=L)
        luoi("TP_No",*cau((0,.0262,zk-.0015),(.0036,.0034,.0044)),[vang],N,loc=L)
    if bo=="tiec":
        X=M.Translation((.0195,-.001,.0296))@M.Rotation(.32,4,"Y")@M.Rotation(-.06,4,"X"); hh=.040; R=.0170; K=96; J=48; vs=[];fs=[];mi=[]
        for j in range(J+1):
            for k in range(K): u=j/J; r=R*(1-u)+.0006; vs.append((r*math.cos(2*pi*k/K),r*math.sin(2*pi*k/K),hh*u))
        for j in range(J):
            for k in range(K): fs.append((j*K+k,j*K+(k+1)%K,(j+1)*K+(k+1)%K,(j+1)*K+k)); mi.append(int(((k/K*2+j/J*2.2)*2)%2<.8))
        luoi("TP_Non",vs,fs,[dem,kim],H,X,mi); pom(H,X,(0,0,hh+.002),.0068,kim,rg,1500,.0007)
        G=[]
        for _ in range(1100): a=rg.uniform(0,2*pi); b=rg.uniform(0,2*pi); G.append((V((R*math.cos(a),R*math.sin(a),.001)),V((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)))))
        luoi("TP_Vien",*soi(G,rg,.0040,.0006),[kim],H,X,muot=False)
        an("Khan","Nut"); day(N,L,zk,kim,rg)
    if bo=="len":
        lenm=D["Khan"].data.materials[0].copy(); lenm.name="TP_Len"
        for n in lenm.node_tree.nodes:
            for i in list(n.inputs):
                if i.type=="RGBA" and not i.is_linked:
                    c=i.default_value; 
                    if c[0]>c[2]*2 and c[0]>.1: l=c[0]; i.default_value=(l*.16,l*.36,l*.95,1)
        dv=D["Dau"]; f=lambda x,p:math.copysign(abs(x)**(2/p),x); vs=[];fs=[];K=160;Q=30              # mũ len ôm theo khối đầu
        for j in range(Q+1):
            u=j/Q; z=.0130+.0320*math.sin(u*pi/2); s=(1-u**3.0)**.5 if u<1 else 0
            for k in range(K): a=2*pi*k/K; g=1+.022*abs(math.sin(a*20)); vs.append((.0440*f(math.cos(a),3.2-.9*u)*s*g,(.0362*f(math.sin(a),3.2-.9*u))*s*g-.0005,z))
        fs=[(j*K+k,j*K+(k+1)%K,(j+1)*K+(k+1)%K,(j+1)*K+k) for j in range(Q) for k in range(K)]; luoi("TP_MuLen",vs,fs,[lenm],H)
        kem=vl("TP_Kem",(.80,.70,.52),.85,0,.6); P=[V((.0432*f(math.cos(a),3.4),.0356*f(math.sin(a),3.4),.0150)) for a in np.linspace(0,2*pi,181)[:-1]]; vs,fs=ong(P,.0052,K=20,dep=.55); luoi("TP_ViengLen",vs,fs,[vl("TP_VienKem",(.80,.70,.52),.9,0,.6,1400,.0006)],H)
        pom(H,M(),(.0200,-.004,.0465),.0108,kem,rg,3200,.0005)
        for o in D:
            if o.name.split(".")[0] in("Khan","Nut"): o.data.materials[0]=lenm
        for i in range(9): a=.25+pi*(i%5+.5*(i>4))/5; z=.0255 if i<5 else .0335; r=1.0 if i<5 else .86; p=V((.0458*r*f(math.cos(a),3.0),.0382*r*f(math.sin(a),3.0),z)); q=V((p.x*.6,p.y,.012)).to_track_quat("Y","Z").to_matrix().to_4x4(); ngoisao(H,M.Translation(p)@q,.0040,vl("TP_Sao",(1.,.74,.34),.45,.35))
        an("Mu")
def ngoisao(cha,X,R,mat):
    vs=[(0,.0010,0)]+[(( R if i%2==0 else R*.45)*math.sin(pi*i/5),0,(R if i%2==0 else R*.45)*math.cos(pi*i/5)) for i in range(10)]+[(0,-.0010,0)]; luoi("TP_Sao",vs,[(0,1+i,1+(i+1)%10) for i in range(10)]+[(11,1+(i+1)%10,1+i) for i in range(10)],[mat],cha,X,muot=False)
def day(N,L,zk,mat,rg):                                               # dây kim tuyến quàng cổ
    T=[V((.0205*math.cos(a),.0190*math.sin(a)+.0015,zk+.002+.002*math.sin(2*a+.6))) for a in np.linspace(0,2*pi,121)[:-1]]
    for x,l in ((-.0125,.036),(-.0055,.029)): T+=[V((x-.004*u,.0215+.0085*math.sin(pi*min(1,u*1.3)/2),zk-l*u)) for u in np.linspace(0,1,40)]
    G=[]
    for _ in range(6200): h=V([rg.gauss(0,1) for _ in range(3)]).normalized(); G.append((rg.choice(T),h))
    luoi("TP_Day",*soi(G,rg,.0072,.0007),[mat],N,muot=False,loc=L)
if __name__=="__main__":
    import sys; a=sys.argv; bpy.ops.wm.open_mainfile(filepath=a[1]); s=bpy.context.scene; mac(a[2]); s.frame_set(int(a[4])); W=V((.62,-.62,.7452)); p=W+V((-.17,.66,.150)); t=W+V((-.045,.190,.098)); c=bpy.data.cameras.new("K"); o=bpy.data.objects.new("K",c); s.collection.objects.link(o); o.location=p; o.rotation_euler=(t-p).to_track_quat("-Z","Y").to_euler(); c.lens=66; c.clip_start=.005; c.dof.use_dof=True; c.dof.aperture_fstop=9; c.dof.focus_distance=(W+V((-.045,.225,.13))-p).length; s.camera=o
    r=s.render; px=int(a[6]); r.resolution_x,r.resolution_y=int(px*.9),px; r.resolution_percentage=100; s.cycles.samples=int(a[5]); r.use_motion_blur=False; s.view_settings.exposure+=.3; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.filepath=a[3]; bpy.ops.render.render(write_still=True)
