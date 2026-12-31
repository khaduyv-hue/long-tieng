"""Trang phục giao thừa cho Cót. mac(bo): 'quyong' mũ chóp + nơ vàng | 'tiec' nón tiệc + dây kim tuyến | 'len' mũ len + khăn xanh đêm sao vàng | 'tho' thợ đồng hồ: mũ nồi dạ, kính lúp đồng, tạp dề da.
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
    if bo=="tho": an("Khan","Nut"); tho(H,N,L,rg)
# ---------------- bộ "tho": thợ sửa đồng hồ
def _nut(T,loai,**k):
    x=T.nodes.new("ShaderNode"+loai)
    for a,b in k.items():
        if hasattr(x,a): setattr(x,a,b)
        else: x.inputs[a.replace("_"," ")].default_value=b
    return x
def da(n,c,sang):                                                      # da thuộc: vân hạt, loang màu, mép sờn sáng (thuộc tính "mep")
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=vl(n,c,.5); T=m.node_tree; K=T.links.new; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); p=_nut(T,"TexCoord").outputs["Object"]
    lo=_nut(T,"TexNoise",Scale=70.,Detail=5.,Roughness=.62); K(p,lo.inputs["Vector"]); hat=_nut(T,"TexVoronoi",Scale=1500.); K(p,hat.inputs["Vector"]); nhan=_nut(T,"TexNoise",Scale=420.,Detail=3.); K(p,nhan.inputs["Vector"])
    r=_nut(T,"MapRange"); r.inputs[1].default_value=.34; r.inputs[2].default_value=.70; K(lo.outputs["Fac"],r.inputs[0]); x=_nut(T,"Mix",data_type="RGBA"); x.inputs[6].default_value=(*[q*.62 for q in c],1); x.inputs[7].default_value=(*[q*1.35 for q in c],1); K(r.outputs[0],x.inputs[0])
    a=_nut(T,"Attribute",attribute_name="mep"); mu=_nut(T,"Math",operation="MULTIPLY"); K(a.outputs["Fac"],mu.inputs[0]); K(nhan.outputs["Fac"],mu.inputs[1]); mu2=_nut(T,"Math",operation="MULTIPLY",use_clamp=True); K(mu.outputs[0],mu2.inputs[0]); mu2.inputs[1].default_value=1.25
    y=_nut(T,"Mix",data_type="RGBA"); K(mu2.outputs[0],y.inputs[0]); K(x.outputs[2],y.inputs[6]); y.inputs[7].default_value=(*sang,1); K(y.outputs[2],b.inputs["Base Color"])
    r2=_nut(T,"MapRange"); r2.inputs[1].default_value=.3; r2.inputs[2].default_value=.7; r2.inputs[3].default_value=.40; r2.inputs[4].default_value=.62; K(lo.outputs["Fac"],r2.inputs[0]); K(r2.outputs[0],b.inputs["Roughness"])
    u=_nut(T,"Bump",Strength=.55,Distance=.00010); K(hat.outputs["Distance"],u.inputs["Height"]); u2=_nut(T,"Bump",Strength=.6,Distance=.00016); K(nhan.outputs["Fac"],u2.inputs["Height"]); K(u.outputs["Normal"],u2.inputs["Normal"]); K(u2.outputs["Normal"],b.inputs["Normal"]); return m
def da_xuong_ca(n,toi,sang):                                           # dạ dệt xương cá theo UV (mét): sọc rộng 3,4 mm, gân chéo đảo chiều
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=vl(n,toi,.92,0,.45); T=m.node_tree; K=T.links.new; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); uv=_nut(T,"UVMap",uv_map="vai").outputs[0]; sp=_nut(T,"SeparateXYZ"); K(uv,sp.inputs[0])
    def M2(op,a,b_,**k):
        x=_nut(T,"Math",operation=op,**k)
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if hasattr(v,"links"): K(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[0]
    zz=M2("PINGPONG",sp.outputs[0],.0034); g=M2("SINE",M2("MULTIPLY",M2("ADD",sp.outputs[1],zz),2*pi/.00115),None); g=M2("ADD",M2("MULTIPLY",g,.5),.5)
    p=_nut(T,"TexCoord").outputs["Object"]; soi_=_nut(T,"TexNoise",Scale=2600.,Detail=2.); K(p,soi_.inputs["Vector"]); lo=_nut(T,"TexNoise",Scale=85.,Detail=4.); K(p,lo.inputs["Vector"])
    f=M2("ADD",M2("MULTIPLY",g,.62),M2("MULTIPLY",M2("SUBTRACT",soi_.outputs["Fac"],.5),1.5),use_clamp=True); x=_nut(T,"Mix",data_type="RGBA"); K(f,x.inputs[0]); x.inputs[6].default_value=(*toi,1); x.inputs[7].default_value=(*sang,1)
    y=_nut(T,"Mix",data_type="RGBA",blend_type="MULTIPLY"); y.inputs[0].default_value=1.; K(x.outputs[2],y.inputs[6]); r=_nut(T,"MapRange"); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.72; r.inputs[4].default_value=1.18; K(lo.outputs["Fac"],r.inputs[0]); K(r.outputs[0],y.inputs[7]); K(y.outputs[2],b.inputs["Base Color"])
    dom=_nut(T,"TexVoronoi",Scale=620.); K(p,dom.inputs["Vector"]); d1=M2("LESS_THAN",dom.outputs["Distance"],.13); z=_nut(T,"Mix",data_type="RGBA"); K(M2("MULTIPLY",d1,.7),z.inputs[0]); K(y.outputs[2],z.inputs[6]); z.inputs[7].default_value=(.42,.20,.07,1); K(z.outputs[2],b.inputs["Base Color"])      # đốm len lốm đốm
    u=_nut(T,"Bump",Strength=.8,Distance=.00016); K(f,u.inputs["Height"]); K(u.outputs["Normal"],b.inputs["Normal"]); return m
def gan_uv(o,uvs):
    l=o.data.uv_layers.new(name="vai"); l.data.foreach_set("uv",np.array(uvs,float).ravel())
def se(p,K,a=1.,b=1.):                                                 # siêu elip chia đều theo độ dài, bắt đầu ở +y rồi sang +x
    t=np.linspace(0,pi/2,1500); x=np.sin(t)**(2/p)*a; y=np.cos(t)**(2/p)*b; Q=np.column_stack([x,y]); Q=np.vstack([Q,(Q*[1,-1])[::-1][1:],(-Q)[1:],(Q*[-1,1])[::-1][1:]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; s=np.linspace(0,d[-1],K+1); return np.column_stack([np.interp(s,d,Q[:,0]),np.interp(s,d,Q[:,1])])[:-1],d[-1]
def tam(n,vien,anh,day_,mat,cha,loc,buoc=.0008,nen=lambda s,t:.0004,phong=None):   # tấm da/vải cắt theo đường viền 2D rồi phủ lên mặt cong; mép bo tròn
    from mathutils.geometry import delaunay_2d_cdt; from mathutils.kdtree import KDTree
    B=[]
    for a,b in zip(vien,vien[1:]+vien[:1]): a,b=V(a),V(b); k=max(1,int((b-a).length/(buoc*.6)+.5)); B+=[a+(b-a)*i/k for i in range(k)]
    kd=KDTree(len(B)); [kd.insert((p.x,p.y,0),i) for i,p in enumerate(B)]; kd.balance(); xs=[p.x for p in B]; ys=[p.y for p in B]; I=[]; lop=[.00012,.0003,.0006]
    from mathutils import geometry as ge
    def trong(q):
        c=False
        for a,b in zip(B,B[1:]+B[:1]):
            if (a.y>q.y)!=(b.y>q.y) and q.x<(b.x-a.x)*(q.y-a.y)/(b.y-a.y)+a.x: c=not c
        return c
    for i,p in enumerate(B):                                          # các vòng sát mép để bo tròn
        e=(B[(i+1)%len(B)]-B[i-1]).normalized(); nv=V((-e.y,e.x))
        for h in lop:
            for sg in (1,-1):
                q=p+nv*h*sg
                if trong(q) and kd.find((q.x,q.y,0))[2]>h*.8: I.append(q)
    y=min(ys); j=0
    while y<max(ys):
        x=min(xs)+(j%2)*buoc/2
        while x<max(xs):
            q=V((x,y))
            if kd.find((x,y,0))[2]>.0009 and trong(q): I.append(q)
            x+=buoc
        y+=buoc*.87; j+=1
    m=len(B); P,_,Fc,*_=delaunay_2d_cdt(B+I,[(i,(i+1)%m) for i in range(m)],[],1,1e-7); dd=[kd.find((q.x,q.y,0))[2] for q in P]; n0=len(P); vs=[];e=1e-4
    for q,d in zip(P,dd):
        o_=V(anh(q.x,q.y)); nn=(V(anh(q.x-e,q.y))-V(anh(q.x+e,q.y))).cross(V(anh(q.x,q.y+e))-V(anh(q.x,q.y-e))).normalized(); w=min(1,d/.0007); h=day_*(.5+.5*(1-(1-w)**2)**.5); g=nen(q.x,q.y)+(phong(q.x,q.y,d) if phong else 0); vs.append((o_+nn*(g+h),o_+nn*(g+day_*.5-(h-day_*.5))))
    tr=[a for a,b in vs]; du=[b for a,b in vs]; F1=[tuple(f) for f in Fc]
    def thuan(f): a,b,c=(P[i] for i in f[:3]); return (b-a).cross(c-a)>0
    F1=[f if thuan(f) else f[::-1] for f in F1]; bien={}
    for f in F1:
        for a,b in zip(f,f[1:]+f[:1]): bien[a,b]=1
    r=[(a,b) for a,b in bien if (b,a) not in bien]; F=[f[::-1] for f in F1]+[tuple(i+n0 for i in f) for f in F1]+[(a,b,b+n0,a+n0) for a,b in r]
    o=luoi(n,tr+du,F,[mat],cha,loc=loc); at=o.data.attributes.new("mep","FLOAT","POINT"); at.data.foreach_set("value",[max(0,1-d/.0011) for d in dd]*2); U=[]
    for f in F: U+=[tuple(P[i%n0]) for i in f]
    gan_uv(o,U); return o
def chi(n,duong,anh,cao,mat,cha,loc,b=.0021,r=.00022):                 # đường chỉ khâu nổi: mũi dài 2/3 bước
    d=[0]
    for a,c in zip(duong,duong[1:]): d.append(d[-1]+math.dist(a,c))
    n_=max(1,int(d[-1]/b)); vs=[];fs=[]; at=lambda q:(np.interp(q,d,[p[0] for p in duong]),np.interp(q,d,[p[1] for p in duong])); e=1e-4
    for i in range(n_):
        Q=[]
        for u,h in ((.17,-.0001),(.27,.00012),(.5,.00022),(.73,.00012),(.83,-.0001)):
            s,t=at((i+u)*d[-1]/n_); o_=V(anh(s,t)); nn=(V(anh(s-e,t))-V(anh(s+e,t))).cross(V(anh(s,t+e))-V(anh(s,t-e))).normalized(); Q.append(o_+nn*(cao(s,t)+h))
        a,f=ong(Q,[r*.6,r,r*1.05,r,r*.6],6,False); k=len(vs); vs+=a; fs+=[tuple(k+q for q in g) for g in f]
    return luoi(n,vs,fs,[mat],cha,loc=loc)
def bo_goc(P,R,n=6):                                                  # bo tròn các góc của đa giác 2D; R: bán kính từng góc
    o=[]
    for i,p in enumerate(P):
        r=R[i] if hasattr(R,"__len__") else R; p=V(p)
        if r<=0: o.append(tuple(p)); continue
        a=V(P[i-1])-p; b=V(P[(i+1)%len(P)])-p; k=min(r,a.length*.49,b.length*.49); a=p+a.normalized()*k; b=p+b.normalized()*k; o+=[tuple(a*(1-t)**2+p*2*t*(1-t)+b*t*t) for t in (j/n for j in range(n+1))]
    return o
def tho(H,N,L,rg):
    from mathutils import noise; D=bpy.data.objects
    than=next(o for o in D if o.type=="MESH" and o.name.split(".")[0]=="Than"); zz=[v.co.z for v in than.data.vertices]; zb=(min(zz)+max(zz))/2; ngoi=N.name.split(".")[0]!="Than"
    DA=da("TP_Da",(.215,.088,.034),(.50,.27,.12)); DT=da("TP_DaToi",(.075,.032,.016),(.24,.12,.055)); DA2=da("TP_DaTui",(.165,.064,.025),(.46,.24,.10)); VAI=da_xuong_ca("TP_Da_XC",(.070,.038,.019),(.370,.235,.122)); CH=vl("TP_ChiKhau",(.74,.60,.38),.75,0,.2); DG=vl("TP_DongTho",(.74,.47,.17),.27,1.,0,160,.00004); TH=vl("TP_ThepTho",(.55,.55,.56),.24,1.); DEN=vl("TP_DenTho",(.014,.013,.013),.55,0,.1,900,.00005); GO=vl("TP_CanGo",(.30,.075,.035),.32); LL=vl("TP_LotToi",(.020,.013,.009),.9)
    # ---- mũ nồi dạ: vành ôm đầu + chóp 8 múi phồng + lưỡi trai ngắn hếch để không che mắt
    RX,RY=.0441,.0374; Z0=lambda y:.0166+.034*y; K=400
    def vong(k,p,dz,lech=0.): q,_=se(p,K,RX*k,RY*k); return [V((x,y-lech,Z0(y)+dz)) for x,y in q]
    bf=[(.972,.0002),(.972,-.0003),(.985,-.0006),(1.002,-.0005),(1.010,.0002),(1.013,.0025),(1.008,.0056),(.99,.0062)]; vs=[];fs=[];U=[]; _,ch=se(4.,K,RX,RY)
    for k,z in bf: vs+=vong(k,4.,z)
    for j in range(len(bf)-1):
        for i in range(K): i2=(i+1)%K; fs.append((j*K+i,(j+1)*K+i,(j+1)*K+i2,j*K+i2)); U+=[(i*ch/K,j*.0011),(i*ch/K,(j+1)*.0011),((i+1)*ch/K,(j+1)*.0011),((i+1)*ch/K,j*.0011)]
    gan_uv(luoi("TP_MuTho",vs,fs,[VAI],H),U)
    pf=[(.975,.0044,3.9),(1.012,.0050,3.8),(1.050,.0062,3.6),(1.092,.0084,3.4),(1.118,.0114,3.2),(1.120,.0148,3.05),(1.095,.0184,2.9),(1.035,.0213,2.8),(.93,.0234,2.7),(.78,.0248,2.6),(.60,.0254,2.5),(.42,.0254,2.4),(.27,.0249,2.2),(.175,.0243,2.0),(.138,.0240,2.0),(.136,.0205,2.0)]
    q=np.array(pf); d=np.r_[0,np.cumsum(np.hypot(np.diff(q[:,0])*.04,np.diff(q[:,1])))]; J=74; sj=np.linspace(0,d[-1],J+1)
    def mem(c): 
        x=np.interp(sj,d,q[:,c])
        for _ in range(5): x[1:-1]=(x[:-2]+2*x[1:-1]+x[2:])/4
        return x
    kk,zk_,pp=mem(0),mem(1),mem(2); vs=[];fs=[];U=[]; tro=1-np.clip(np.abs(sj/d[-1]-.25)/.30,0,1); MU=8; T_=[]
    for j in range(J+1):
        u=sj[j]/d[-1]; w=float(np.clip((sj[j]-.0004)/.004,0,1)*np.clip((d[-1]-.0035-sj[j])/.006,0,1)); q2,per=se(pp[j],K,RX*kk[j],RY*kk[j]); T_.append(per)
        for i,(x,y) in enumerate(q2):
            a=(i*MU/K)%1; dm=min(a,1-a)*per/MU; phi=2*pi*i/K; no=V((x,y,0)).normalized(); nz=float(np.clip((u-.30)/.25,0,1))
            nh=noise.noise(V((x*62,y*62,zk_[j]*62+3)))*.0011+noise.noise(V((x*150+9,y*150,zk_[j]*170)))*.00042
            dep=w*(-.00085*math.exp(-(dm/.00075)**2)+.00075*math.sin(pi*a)**.7+nh); keo=.0013*tro[j]*(math.cos(phi-2.5)); h=dep+keo
            vs.append(V((x,y-.0016*nz*(1-u),Z0(y)*(1-.0*u)+zk_[j]-.0016*tro[j]*max(0,math.cos(phi))**2+.0016*nz*math.cos(phi-2.5)*min(1,kk[j])))+no*h*(1-nz)+V((0,0,1))*h*nz)
    for j in range(J):
        for i in range(K):
            i2=(i+1)%K; fs.append((j*K+i,(j+1)*K+i,(j+1)*K+i2,j*K+i2)); m_=i*MU//K; f=lambda i_,j_:((i_*MU/K-m_-.5)*T_[j_]/MU+m_*.0136,sj[j_]); U+=[f(i,j),f(i,j+1),f(i+1,j+1),f(i+1,j)]
    gan_uv(luoi("TP_ChopTho",vs,fs,[VAI],H),U); rq=[V(p) for p in vs]
    tam_=sum((vs[(J-1)*K+i] for i in range(K)),V((0,0,0)))/K                                                       # khoen đồng quanh ăng-ten
    P=[V((tam_.x+.0058*math.cos(a),tam_.y+.0056*math.sin(a),Z0(.0056*math.sin(a))+.0243)) for a in np.linspace(0,2*pi,49)[:-1]]; a,b=ong(P,.00085,12); luoi("TP_Khoen",a,b,[DG],H)
    q2,per=se(4.,4000,RX*1.004,RY*1.004); hw=.0355; QN=96; A_=[]                                                  # lưỡi trai
    def trai(s,v):
        i=int(round(s/per*4000)); x,y=q2[i%4000]; w=s/hw; dai=.0128*max(0,1-abs(w)**3.)**.85; yy=y+v*dai; return V((x*(1+.035*v*(1-abs(w)**6)),yy,Z0(y)+.0010-.0024*w*w*(.35+.65*v)+.0016*v*(1-w*w)-.0006*v*v))
    va=[[trai(-hw*math.cos(pi*(.12+.76*i/QN))/math.cos(pi*.12),j/14*1.0-.06) for i in range(QN+1)] for j in range(15)]; vs=[];fs=[];U=[]; W=QN+1
    for mt in (1,-1):
        for j in range(15):
            for i in range(W): e=min((14-j)/14*.0128,min(i,QN-i)*.0005); g=.00095*(1-(1-min(1,e/.0012))**2)**.5*(.12+.88*min(1,(1-abs(math.cos(pi*(.12+.76*i/QN))/math.cos(pi*.12)))*hw/.010)**.7); vs.append(va[j][i]+V((0,0,g*mt)))
    for j in range(14):
        for i in range(QN):
            a=(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i); fs.append(a[::-1]); fs.append(tuple(15*W+k for k in a)); uv=[(2*hw*(k%W)/QN,(k//W)*.00104) for k in a]; U+=uv[::-1]+uv
    gan_uv(luoi("TP_LuoiTrai",vs,fs,[VAI],H),U)
    a=lambda s,t:trai(s,t); chi("TP_ChiMu",[(-hw*.74+1.48*hw*i/60,.80) for i in range(61)],lambda s,t:trai(s,t),lambda s,t:-.00088,CH,H,(0,0,0),.0020,.00017)
    # dây da quanh vành + kính lúp gạt lên mũ (đuôi cao su, thân đồng, thấu kính)
    vs=[];fs=[]; dp=[(1.010,.0016),(1.023,.0015),(1.027,.0019),(1.027,.0037),(1.023,.0041),(1.010,.0040)]
    for k,z in dp: vs+=vong(k,4.,z)
    fs=[(j*K+i,(j+1)*K+i,(j+1)*K+(i+1)%K,j*K+(i+1)%K) for j in range(len(dp)-1) for i in range(K)]; luoi("TP_DayMu",vs,fs,[DT],H)
    G=V((-.0262,.0362,.0312)); h=V((-.40,.80,.36)).normalized(); X=M.Translation(G)@h.to_track_quat("Z","Y").to_matrix().to_4x4()
    a,b=tien([(0,-.0010),(.0062,-.0010),(.0066,.0002),(.0060,.0022),(.0057,.0032),(0,.0032)],64); luoi("TP_LupDuoi",a,b,[DEN],H,X)
    a,b=tien([(.0050,.0030),(.0061,.0030),(.0063,.0033),(.0063,.0047),(.0060,.0050),(.0060,.0074),(.0063,.0077),(.0071,.0079),(.0073,.0083),(.0073,.0099),(.0070,.0103),(.0063,.0104),(.0060,.0101),(.0059,.0092),(.0057,.0045)],96)
    a=[(x*(1+(.018 if .0080<z<.0101 and i%4<2 else 0)*(math.hypot(x,y)>.0068)),y*(1+(.018 if .0080<z<.0101 and i%4<2 else 0)*(math.hypot(x,y)>.0068)),z) for i,(x,y,z) in enumerate(a)]; luoi("TP_LupThan",a,b,[DG],H,X)
    a,b=tien([(0,.0050),(.0057,.0050)],48); luoi("TP_LupLot",a,b,[LL],H,X); kg=vl("TP_LupKinh",(.80,.90,.98),.02); kb=next(x for x in kg.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); kb.inputs["Transmission Weight"].default_value=.92; kb.inputs["IOR"].default_value=1.5; kb.inputs["Coat Weight"].default_value=1.
    r0=.0059; a,b=tien([(1e-5 if i==12 else r0*math.cos(pi/2*i/12),.0089+.0015*math.sin(pi/2*i/12)) for i in range(13)][::1]+[(1e-5,.0084),(r0,.0084)],64); luoi("TP_LupKinh",a,b,[kg],H,X)
    P=[(X@V((.0064*math.cos(t),.0064*math.sin(t),.0040))) for t in np.linspace(0,2*pi,49)[:-1]]; a,b=ong(P,.00055,8); luoi("TP_LupVong",a,b,[TH],H)
    # ---- áp tấm da lên thân: s = độ dài theo vòng ngang (0 = giữa ngực), t = độ dài dọc thân (0 = giữa thân)
    qs,_=se(2.9,4000,.0300,.0255); per=_; vv=np.linspace(0,.9999,3000); rr=(1-vv**2.5)**(1/2.5); mt=np.r_[0,np.cumsum(np.hypot(np.diff(rr*.0270),np.diff(vv*.0335)))]; ZL=-.0135
    dui=lambda x:-.0158-.0016*math.exp(-(x/.0065)**2)-.0100*float(np.clip((abs(x)-.0215)/.011,0,1))**1.4       # mặt đùi khi ngồi
    def anh(s,t):
        i=s/per*4000; i0=math.floor(i); f=i-i0; x,y=qs[i0%4000]*(1-f)+qs[(i0+1)%4000]*f
        if t>0: v=float(np.interp(t,mt,vv)); r=float(np.interp(t,mt,rr)); return V((x*r,y*r,zb+.0335*v))
        l=max(0,-t+ZL)
        if l==0: return V((x,y,zb+t))
        if ngoi:
            q=1-math.exp(-l/.0030); return V((x*(1+.04*q),y+.93*max(0,l-.0030*q*.8)*float(np.clip(y/.020,.15,1)),zb+ZL+(dui(x)-ZL+.0010)*q))
        w=min(1,l/.022); song=.0011*w*math.sin(s*330+.6)+.0006*w*math.sin(s*170-1); fl=1+.045*w; n_=V((x,y,0)).normalized()*song; return V((x*fl+n_.x,y*fl+n_.y+.0012*w,zb+t))
    nen=lambda s,t:.0004+.0011*float(np.clip((-t+.001)/.007,0,1)); dy=.0013; day_t=-.0262 if ngoi else -.0420; RD=.0140; cd=.0075
    U_=[(RD*math.cos(a),cd-RD*math.sin(a)) for a in np.linspace(0,pi,37)]; phai=[(.0126,.0215),(.0118,.0330),(.0118,.0385),(.0182,.0385),(.0186,.0320),(.0208,.0240),(.0246,.0130),(.0268,.0020),(.0305,-.0070),(.0345,-.0095),(.0350,day_t)]
    ph=bo_goc([(RD,.012)]+phai+[(0,day_t-.0008)],[0,.004,.004,0,0,.004,.006,.006,.006,.005,.003,.0075,0],8)[1:-1]; VT=U_[::-1]+ph+[(0,day_t-.0008)]+[(-x,y) for x,y in ph[::-1]]; luoi_=tam("TP_TapDe",VT,anh,dy,DA,N,L,.0008,nen)
    # chỉ khâu chạy song song mép
    def lui(P,h):
        o=[]
        for i,p in enumerate(P): e=(V(P[min(i+1,len(P)-1)])-V(P[max(i-1,0)])).normalized(); o.append((p[0]+e.y*h,p[1]-e.x*h))
        return o
    tren=lambda s,t:nen(s,t)+dy-.00002; mep=U_[::-1]+ph; bat=next(i for i,p in enumerate(ph) if p[1]>.0325); ket=next(i for i,p in enumerate(ph) if i>bat and p[1]<.0325 and p[0]>.015)
    trai_=[(-x,y) for x,y in ph[:bat][::-1]]+U_[::-1]+ph[:bat]; chi("TP_ChiDa",lui(trai_,.0016),anh,tren,CH,N,L)
    ng=ph[ket:]+[(0,day_t-.0008)]; ng2=ng+[(-x,y) for x,y in ng[::-1][1:]]; chi("TP_ChiDa",lui(ng2,.0016),anh,tren,CH,N,L)
    # túi ngực nhỏ bên trái cắm tua vít, túi hộp ở vạt dưới (chỉ thấy khi đứng)
    def tui(s0,s1,t0,t1,phong_,mat=DA2):
        P=bo_goc([(s0,t0),(s1,t0),(s1,t1),(s0,t1)],[.0018,.0018,.0004,.0004]); c=(s0+s1)/2; w=(s1-s0)/2
        ph_=lambda s,t,d:phong_*max(0,1-((s-c)/w)**2)**.5*float(np.clip((t-t0)/(t1-t0)*1.6,0,1))**.5; ne=lambda s,t:nen(s,t)+dy*.8; tam("TP_Tui",P,anh,.0010,mat,N,L,.0006,ne,ph_)
        e=.0009; chi("TP_ChiDa",[(s0+e,t1-.0004),(s0+e,t0+.0022),(s0+.0022,t0+e),(s1-.0022,t0+e),(s1-e,t0+.0022),(s1-e,t1-.0004)],anh,lambda s,t:ne(s,t)+.00098+ph_(s,t,0),CH,N,L,.0016,.00018); chi("TP_ChiDa",[(s0+e*1.6,t1-.0013),(s1-e*1.6,t1-.0013)],anh,lambda s,t:ne(s,t)+.00098+ph_(s,t,0),CH,N,L,.0016,.00018)
    tui(-.0246,-.0158,-.0052,.0072,.0030)
    e=1e-4
    def dung_(s,t,cao): o_=anh(s,t); nn=(anh(s-e,t)-anh(s+e,t)).cross(anh(s,t+e)-anh(s,t-e)).normalized(); return o_+nn*(nen(s,t)+dy+cao)
    def cay(p,q,pr,mat,n="TP_TuaVit",K=28): d_=(q-p).normalized(); X=M.Translation(p)@d_.to_track_quat("Z","Y").to_matrix().to_4x4(); a,b=tien(pr,K); luoi(n,a,b,[mat],N,X,loc=L)
    p=dung_(-.0204,.0012,.0011); q_=dung_(-.0192,.0180,.0024); cay(p,q_,[(0,0),(.0009,0),(.0009,.0100),(0,.0100)],TH); cay(p,q_,[(0,.0090),(.0014,.0090),(.0017,.0095),(.0017,.0108),(.0013,.0113),(0,.0113)],DG); cay(p,q_,[(0,.0110),(.0013,.0110),(.0021,.0122),(.0021,.0165),(.0017,.0176),(.0017,.0182),(.0020,.0188),(.0020,.0196),(.0014,.0201),(0,.0202)],GO)
    if not ngoi:
        tui(.0040,.0215,-.0355,-.0215,.0032)
        for s0,s1,m_ in ((.0095,.0080,TH),(.0113,.0122,TH)): p=dung_(s0,-.0280,.0010); q_=dung_(s1,-.0110,.0016); cay(p,q_,[(0,0),(.0004,0),(.0008,.0060),(.0009,.0150),(0,.0152)],m_,"TP_Nhip",10)
        cay(dung_(.0165,-.0270,.0011),dung_(.0172,-.0110,.0019),[(0,0),(.0010,0),(.0010,.0110),(.0015,.0112),(.0015,.0126),(.0020,.0132),(.0020,.0172),(.0014,.0180),(0,.0181)],DG)
    # đai lưng da ôm trùm vòng đồng, vòng qua hộp lưng (dưới chìa khoá)
    PD=[]; zd=-.0116
    for s in np.linspace(.0300,per-.0300,220):
        p=anh(s,0)-V((0,0,zb)); 
        if p.y<-.018 and abs(p.x)<.0190: f=float(np.clip((.0190-abs(p.x))/.0036,0,1)); f=f*f*(3-2*f); p.y=p.y*(1-f)-.0298*f if p.y>-.0298 else p.y
        PD.append(p)
    vs=[];fs=[];m_=len(PD); mc=[(.0012,-.0021),(.0019,-.0025),(.0024,-.0021),(.0026,0),(.0024,.0021),(.0019,.0025),(.0012,.0021)]; k7=len(mc)
    for i,p in enumerate(PD): t_=(PD[min(i+1,m_-1)]-PD[max(i-1,0)]).normalized(); n_=V((-t_.y,t_.x,0)); n_=n_ if n_.dot(V((p.x,p.y,0)))>0 else -n_; vs+=[p+n_*(a+.0000)+V((0,0,zb+zd+b)) for a,b in mc]
    fs=[(i*k7+j,i*k7+(j+1)%k7,(i+1)*k7+(j+1)%k7,(i+1)*k7+j) for i in range(m_-1) for j in range(k7)]+[tuple(range(k7))[::-1],tuple((m_-1)*k7+j for j in range(k7))]; luoi("TP_Dai",vs,fs,[DT],N,loc=L)
    for sg in (1,-1):                                                 # đinh tán đồng giữ đai và quai
        for s,t in ((.0318,-.0116),(.0154,.0300)): p=dung_(sg*s,t,.0 if t>0 else .0010); q_=dung_(sg*s,t,.01); cay(p,q_,[(.0016,-.0004),(.0016,.0002),(.0012,.0007),(.0006,.0009),(1e-5,.0010)],DG,"TP_Dinh",20)
    # ---- khăn cổ vải mỏng thay khăn len (dáng gọn, che cổ, quai da chui xuống dưới)
    KH=vl("TP_KhanCo",(.36,.052,.030),.82,0,.35,1500,.00008); A,B_=240,72; vs=[]; zc=zb+.0358
    for i in range(A):
        a=2*pi*i/A
        for j in range(B_):
            g=2*pi*j/B_; nep=abs(math.sin(2.5*g+1.3*math.sin(a+.4)+.5*a))**.6; r=.0061*(.77+.23*nep)+.0010*noise.noise(V((math.cos(a)*2.2+math.cos(g)*.7,math.sin(a)*2.2,math.sin(g)*.9+4)))
            vs.append(V(((.0156+r*math.cos(g))*math.cos(a),(.0148+r*math.cos(g))*math.sin(a),zc+r*.86*math.sin(g)+.0008*math.sin(2*a+.6))))
    luoi("TP_KhanCo",vs,[(i*B_+j,((i+1)%A)*B_+j,((i+1)%A)*B_+(j+1)%B_,i*B_+(j+1)%B_) for i in range(A) for j in range(B_)],[KH],N,loc=L)
    a,b=cau((0,0,0),(.0050,.0040,.0045),64,40); a=[tuple(V(q)*(1+.10*abs(math.sin(q[0]*420+q[2]*260))**.5-.05+.9*noise.noise(V(q)*330)*.12)) for q in a]; luoi("TP_KhanNut",a,b,[KH],N,M.Translation((0,.0212,zc-.0030)),loc=L)
    for sg in (1,-1):
        P=[(sg*.0004,.0340),(sg*.0044,.0340),(sg*.0118,.0268),(sg*.0088,.0205),(sg*.0036,.0238)]; P=P if sg<0 else P[::-1]
        tam("TP_KhanDuoi",bo_goc(P,[.0006]*5),anh,.0007,KH,N,L,.0006,lambda s,t:.0010,lambda s,t,d:.0013*float(np.clip((t-.0215)/.010,0,1))+.0007*math.sin(s*sg*800+t*500))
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
