"""Bối cảnh tập Giao thừa: mái nhà phủ tuyết, ống khói, dây đèn, tháp đồng hồ ngoài xóm. python mai_nha.py dien.blend ra.blend trang_phuc gio(22.2) phao(0|1)
Rồi xuất: thêm png mẫu %  -> dựng ảnh thử luôn."""
import bpy,sys,os,math,random,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V, Matrix as M; import cua_so,trang_phuc as tp
pi=math.pi; UP=.36
def dung(bo="len",gio=22.2,phao=0,video=False,canh=""):      # video: tuyết, khói, kim đồng hồ, pháo hoa sẽ vẽ lúc ghép (giao_thua/lop_2d.py)
    sc=bpy.context.scene; D=bpy.data.objects; g=D["Goc"]; PH=bpy.data.collections["Phong"]; rg=random.Random(11)
    giu={"BanSach","Cuon","VoNho","DenDe","BongDe","BC"}; bo_={"Hd","Suon","LanCan","DenHd","Khung6","Cua","Van","Mai"}
    for o in list(D):
        n=o.name.split(".")[0]
        if o.type in("MESH","CURVE") and (o.name in PH.objects and n!="TuyetRoi" or n in bo_ and o.parent==g): D.remove(o)
        elif o.type=="LIGHT" and n not in("Chinh","ChongToi","DeNho","Vien"): D.remove(o)
        elif o.type=="CAMERA": D.remove(o)
        elif n=="Diem" and o.parent==g: D.remove(o)
    for o in D:
        if o.type=="LIGHT" or o==g: o.location.z+=UP
    W=V(g.location); L=lambda x,y,z:W+V((x,y,z)); col=bpy.data.collections.new("Mai"); sc.collection.children.link(col); goc=bpy.data.objects.new("GocMai",None); col.objects.link(goc)
    cua_so.run(sc,None,(1.15,-6.0,2.62))
    for n in ("VienTrang","AmPhong"): D.remove(D[n])
    for m in bpy.data.materials:
        if m.name=="troi":
            for n in m.node_tree.nodes:
                if n.type=="MAP_RANGE": n.inputs[1].default_value=.9; n.inputs[2].default_value=3.0
    vl=tp.vl; tuyet=vl("MN_Tuyet",(.72,.78,.88),.62,0,.25,160,.0012); b=next(x for x in tuyet.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Subsurface Weight"].default_value=.25; b.inputs["Subsurface Radius"].default_value=(.012,.016,.022); b.inputs["Subsurface Scale"].default_value=1.
    gach=[vl("MN_Gach%d"%i,c,.85,0,0,240,.0008) for i,c in enumerate(((.26,.085,.055),(.20,.065,.050),(.32,.12,.075),(.16,.060,.050)))]; vua=vl("MN_Vua",(.30,.28,.27),.95); go=vl("MN_Go",(.16,.085,.045),.6,0,0,90,.0006); dongm=vl("MN_Dong",(.72,.46,.18),.3,1.); den=vl("MN_Den",(.015,.015,.018),.5)
    def sang(n,c,s): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0],o.inputs[0]); return m
    def ve(n,vs,fs,m,mi=None,muot=False,vat=0,sub=0):
        o=tp.luoi(n,vs,fs,m if isinstance(m,list) else [m],goc,mi=mi,muot=muot)
        r=bpy.data.collections["Robot"]
        if o.name in r.objects: r.objects.unlink(o)
        if o.name not in col.objects: col.objects.link(o)
        if vat: q=o.modifiers.new("v","BEVEL"); q.width=vat; q.segments=3
        if sub: q=o.modifiers.new("s","SUBSURF"); q.levels=0; q.render_levels=sub
        return o
    F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    def hop(c,s): return [(c[0]+sx*s[0]/2,c[1]+sy*s[1]/2,c[2]+sz*s[2]/2) for sz in (-1,1) for sy in (-1,1) for sx in (-1,1)]
    # mặt tuyết trên mái: gợn, dốc nhẹ ra mép rồi cong xuống
    f=lambda x,y:.010*math.sin(x*5.1+1)*math.sin(y*4.3+2)+.006*math.sin(x*11+y*7)+.004*math.sin(x*23-y*17+1)
    def cao(x,y):
        d=math.hypot(x/1.2,(y-.0)); k=min(1,max(0,(d-.32)/.20)); k=k*k*(3-2*k); e=max(0,-y-.34); return k*(f(x,y)+.012*(y>0 or abs(x)>.3))-1.1*e*e-2.2*max(0,-y-.55)**2
    NX,NY=220,170; xs=np.linspace(-1.9,1.9,NX); ys=np.linspace(-.92,.95,NY); vs=[tuple(L(x,y,cao(x,y))) for y in ys for x in xs]; ve("MN_Mat",vs,[(j*NX+i,j*NX+i+1,(j+1)*NX+i+1,(j+1)*NX+i) for j in range(NY-1) for i in range(NX-1)],tuyet,muot=True)
    # ống khói gạch bên trái hình
    cx,cy,w,d,h=.470,-.330,.22,.18,.43; bv=[];bf=[];bm=[]; ve("MN_Vua",[tuple(L(*p)) for p in hop((cx,cy,h/2-.05),(w-.006,d-.006,h+.1))],F,vua); r=0; z=-.03
    while z<h-.02:
        for mat_,trai,dai,ngang in (("x",cx-w/2,w,cy+d/2),("x",cx-w/2,w,cy-d/2),("y",cy-d/2,d,cx-w/2),("y",cy-d/2,d,cx+w/2)):
            p=trai-(.032 if r%2 else 0)
            while p<trai+dai-.004:
                a=max(p,trai)+.0015; e=min(p+.064,trai+dai)-.0015; p+=.064
                if e-a<.006: continue
                j=rg.uniform(-.0012,.0012); c=((a+e)/2,ngang+j,z+.0115) if mat_=="x" else (ngang+j,(a+e)/2,z+.0115); s=(e-a,.012,.0205) if mat_=="x" else (.012,e-a,.0205); k=len(bv); bv+=[tuple(L(*q)) for q in hop(c,s)]; bf+=[tuple(k+i for i in q) for q in F]; bm+=[rg.randrange(4)]*6
        z+=.024; r+=1
    ve("MN_Gach",bv,bf,gach,bm,vat=.0016); ve("MN_Vanh",[tuple(L(*p)) for p in hop((cx,cy,h+.004),(w+.035,d+.035,.030))],F,gach[1],vat=.003)
    def mu(cx,cy,z,w,d,t):                              # mũ tuyết phồng
        n=26; vs=[]; 
        for j in range(n+1):
            for i in range(n+1): u,v=2*i/n-1,2*j/n-1; q=max(0,(1-abs(u)**5)*(1-abs(v)**5))**.5; vs.append(tuple(L(cx+u*w/2*(1+.02*math.sin(v*5)),cy+v*d/2*(1+.02*math.sin(u*6)),z+t*q*(1+.12*math.sin(u*3+1)*math.cos(v*4))-.004)))
        ve("MN_MuTuyet",vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],tuyet,muot=True)
    mu(cx,cy,h+.018,w+.040,d+.040,.034); vs,fs=tp.tien([(.062,h),(.060,h+.075),(.066,h+.080),(.066,h+.090),(.050,h+.090),(.050,h)],40); ve("MN_Ong",[tuple(L(cx+.03,cy,0)+V(v)) for v in vs],fs,gach[2],muot=True)
    # cột gỗ + dây đèn vàng từ ống khói sang cột
    px,py,ph=-.50,-.30,.46; vs,fs=tp.tien([(0,-.05),(.0085,-.05),(.0080,ph),(0,ph)],20); ve("MN_Cot",[tuple(L(px,py,0)+V(v)) for v in vs],fs,go,muot=True); mu(px,py,ph,.028,.028,.012)
    bong=sang("MN_Bong",(1.,.47,.13),7.); dv=[];df=[]
    def day(a,b,vong,n):
        P=[a+(b-a)*t+V((0,0,-vong*4*t*(1-t))) for t in np.linspace(0,1,61)]; vs,fs=tp.ong(P,.0014,8,False); ve("MN_Day",[tuple(v) for v in vs],fs,den,muot=True)
        for i in range(n):
            t=(i+.5)/n; p=a+(b-a)*t+V((0,0,-vong*4*t*(1-t))); vs,fs=tp.cau((p.x,p.y,p.z-.016),(.0068,.0068,.0092),20,12); ve("MN_Bong",vs,fs,bong,muot=True); vs,fs=tp.tien([(0,0),(.0042,0),(.0042,-.009),(0,-.009)],14); ve("MN_Duoi",[tuple(p+V(v)) for v in vs],fs,den)
            if i%3==1: l=bpy.data.lights.new("DenDay","POINT"); l.energy=.55; l.color=(1.,.60,.27); l.shadow_soft_size=.012; o=bpy.data.objects.new("DenDay",l); col.objects.link(o); o.location=p+V((0,.004,-.036))
    day(L(cx-.10,cy+d/2+.012,h-.02),L(px,py,ph-.015),.075,11); day(L(px,py,ph-.015),L(-1.25,.05,.50),.07,8); day(L(cx+.10,cy+d/2+.012,h-.02),L(1.15,.15,.46),.06,7)
    # đèn lồng cạnh bàn
    lx,ly=-.215,.055; T=lambda pr,m,**k:ve("MN_Long",[tuple(L(lx,ly,0)+V(v)) for v in tp.tien(pr,40)[0]],tp.tien(pr,40)[1],m,muot=True,**k)
    T([(0,-.004),(.030,-.004),(.030,.006),(.026,.010),(0,.010)],den); T([(.026,.072),(.028,.074),(.012,.092),(.006,.096),(0,.097)],den); T([(0,.012),(.007,.012),(.007,.034),(0,.035)],vl("MN_Nen",(.85,.78,.62),.5)); vs,fs=tp.cau((0,0,.044),(.0042,.0042,.0095),18,12); ve("MN_Lua",[tuple(L(lx,ly,0)+V(v)) for v in vs],fs,sang("MN_Lua",(1.,.50,.14),42.),muot=True)
    for i in range(6): a=2*pi*i/6; vs,fs=tp.ong([(.0265*math.cos(a),.0265*math.sin(a),z) for z in (.008,.040,.074)],.0012,8,False); ve("MN_Long",[tuple(L(lx,ly,0)+V(v)) for v in vs],fs,den,muot=True)
    vs,fs=tp.ong([(.016*math.cos(a),0,.094+.020*math.sin(a)) for a in np.linspace(0,pi,24)],.0012,8,False); ve("MN_Long",[tuple(L(lx,ly,0)+V(v)) for v in vs],fs,den,muot=True)
    l=bpy.data.lights.new("Long","POINT"); l.energy=.42; l.color=(1.,.52,.20); l.shadow_soft_size=.006; o=bpy.data.objects.new("LongL",l); col.objects.link(o); o.location=L(lx,ly,.056)
    # tháp đồng hồ trong xóm
    tx,ty=-.36,-3.15; tz=1.86; m=vl; tuong=bpy.data.materials["tuong2"]; tu2=bpy.data.materials["tuyet"]; toi=bpy.data.materials["toi"]; A=lambda p,mm,fs=F,**k:ve("Thap",p,fs,mm,**k); H=.23
    A(hop((tx,ty,1.0),(.42,.42,1.75)),tuong); A(hop((tx,ty,tz-.27),(.50,.50,.035)),tu2,vat=.01); A(hop((tx,ty,tz),(.46,.46,.50)),tuong); A(hop((tx,ty,tz+.265),(.54,.54,.045)),tu2,vat=.014)
    A([(tx-.25,ty-.25,tz+.285),(tx+.25,ty-.25,tz+.285),(tx+.25,ty+.25,tz+.285),(tx-.25,ty+.25,tz+.285),(tx,ty,tz+.66)],tu2,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
    for k in range(3): 
        for dx in (-.09,.09): A(hop((tx+dx,ty+.212,tz-.42-k*.26),(.055,.012,.11)),bpy.data.materials["cs%d"%(k%3)])
    R=.185; yy=ty+.234; dia=lambda r,y,mm,n=72:A([(tx+r*math.cos(2*pi*i/n),y,tz+r*math.sin(2*pi*i/n)) for i in range(n)],mm,[tuple(range(n))]); dia(R+.018,yy,toi); dia(R,yy+.004,sang("MN_MatDH",(1.,.66,.30),1.9)); kd=sang("MN_Kim",(.03,.018,.015),1.)
    def que(goc_,r0,r1,b,y): u=V((-math.sin(goc_),0,math.cos(goc_))); v=V((u.z,0,-u.x)); c=V((tx,y,tz)); A([tuple(c+u*r0-v*b),tuple(c+u*r0+v*b),tuple(c+u*r1+v*b*.6),tuple(c+u*r1-v*b*.6)],kd,[(0,1,2,3)])      # nhìn từ +y nên x lật ngược
    for i in range(12): que(2*pi*i/12,R*(.80 if i%3 else .72),R*.92,.0042 if i%3 else .0075,yy+.006)
    if gio is not None and not video: que(2*pi*(gio%12)/12,-.02,R*.52,.0095,yy+.008); que(2*pi*(gio%1),-.03,R*.80,.0062,yy+.010); dia(.013,yy+.012,kd)
    # quà nhỏ + tuyết gần
    tp.mac(bo)
    if canh=="nguoituyet": nguoi_tuyet(ve,L,tuyet,den,go,vl)
    mt=sang("MN_Bongt",(.75,.83,1.),.8)                       # tuyết gần: 3 lớp rơi khác tốc độ, đúng 1 chu kỳ trong 192 khung nên lặp không giật
    for lop,(Hr,am,so) in enumerate(((.42,.016,130),(.56,.022,150),(.74,.028,150)) if not video else ()):
        vs=[];fs=[]
        for i in range(so):
            x,y,z0,r=rg.uniform(-1.1,1.1),rg.uniform(-1.5,.35),rg.uniform(0,Hr),rg.uniform(.0012,.0028)
            if y>-.05 and abs(x)<.17: continue
            z=z0-.3
            while z<1.15+Hr: a,b=tp.cau(L(x,y,z),(r,r,r),8,6); k=len(vs); vs+=a; fs+=[tuple(k+q for q in t) for t in b]; z+=Hr
        o=ve("MN_TuyetRoi",vs,fs,mt,muot=True)
        for f in range(1,194,8): t=(f-1)/192; o.location=(am*math.sin(2*pi*t+lop)+.4*am*math.sin(4*pi*t+lop*2),0,-Hr*t); o.keyframe_insert("location",frame=f)
    lua=[x for x in D if x.name.startswith("MN_Lua")][0]; c0=L(lx,ly,.036); lua.data.transform(M.Translation(-c0)); lua.location=c0; ll=D["LongL"].data; e0=ll.energy
    for f in range(1,194,4):                                  # lửa nến lập loè, lặp vòng
        t=2*pi*(f-1)/192; q=.5*math.sin(5*t+1)+.3*math.sin(9*t)+.2*math.sin(16*t+2); ll.energy=e0*(1+.13*q); ll.keyframe_insert("energy",frame=f); lua.scale=(1-.05*q,1-.05*q,1+.13*q); lua.keyframe_insert("scale",frame=f); lua.rotation_euler=(.05*math.sin(7*t),.09*math.sin(4*t+1),0); lua.keyframe_insert("rotation_euler",frame=f)
    if video:
        ll.animation_data_clear(); ll.energy=e0; lua.animation_data_clear(); lua.scale=(1,1,1); lua.rotation_euler=(0,0,0)
        for v in D["troi"].data.vertices: v.co.x*=3
        for o in list(D):
            if o.name.split(".")[0] in("TuyetRoi","Khoi"): D.remove(o)
    if "DauQue" in D:
        l=bpy.data.lights.new("QueL","POINT"); l.color=(1.,.62,.28); l.shadow_soft_size=.012; o=bpy.data.objects.new("QueL",l); col.objects.link(o); o.parent=D["DauQue"]; r2=random.Random(9)
        for f in range(1,193): l.energy=.42*(1+.35*r2.uniform(-1,1)); l.keyframe_insert("energy",frame=f)
    if phao and not video: ban_phao(ve,sang,rg,phao)
    def lt(n,p,t,e,c,s): l=bpy.data.lights.new(n,"AREA"); l.energy=e; l.color=c; l.size=s; o=bpy.data.objects.new(n,l); col.objects.link(o); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler(); return o
    lt("TrangMai",L(1.2,-1.3,1.5),L(0,0,0),15.,(.45,.60,1.),.35); lt("TroiMai",L(0,.4,2.2),L(0,0,0),11.,(.36,.48,1.),2.2)
    if phao: lt("PhaoL",L(-.5,-1.6,1.3),L(0,0,.05),16.,(1.,.55,.30),.5); lt("PhaoL2",L(.7,-1.6,1.4),L(0,0,.05),11.,(.55,.55,1.),.5)
    D["Chinh"].data.energy=.95
    w=sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value=(.05,.08,.20,1) if not w.inputs[0].is_linked else w.inputs[0].default_value
    def cam(n,p,t,lens,fs,foc): c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.005; c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.focus_distance=(L(*foc)-L(*p)).length; o=bpy.data.objects.new(n,c); col.objects.link(o); o.location=L(*p); o.rotation_euler=(L(*t)-L(*p)).to_track_quat("-Z","Y").to_euler(); return o
    cam("M3_TuTren",(-.155,.325,.355),(-.004,.030,.085),31,8.,(.01,.08,.07)); cam("M4_SauLung",(.19,.68,.36),(-.075,-.40,.150),28,8.,(0,.04,.146)); cam("M5_Thap",(-.36,.36,.065),(-.03,-.02,.128),35,6.,(0,.04,.146))
    cam("M6_MepMai",(.02,.36,.255),(-.13,-1.0,.238),27,8.,(.10,-.27,.13)); cam("M7_Nghi",(-.20,.72,.170),(-.052,.06,.117),36,7.,(-.045,.19,.13)); cam("M8_Chao",(-.09,.86,.115),(-.045,-.10,.200),29,8.,(-.045,.19,.13)); gan=cam("M2_Gan",(-.10,.47,.150),(-.006,-.02,.118),46,7.,(0,.04,.146)); sc["CanNen"]=[*L(lx,ly,.044)]; sc["ThapC"]=[tx,yy+.008,tz]; sc["ThapR"]=R; sc.camera=cam("M1_Rong",(-.03,.80,.205),(-.015,-.10,.178),33,7.,(0,.04,.146)); return sc
def nguoi_tuyet(ve,L,tuyet,den,go,vl):                # người tuyết tí hon: nắp chai làm mũ, que diêm làm tay
    x,y=-.083,.240; q=V((.45,.89,0)).normalized(); p=V((q.y,-q.x,0)); dat=lambda vs:[tuple(L(x,y,0)+V(v)) for v in vs]
    for z,r,k in ((.020,.0265,.90),(.058,.0190,.95)): a,b=tp.cau((0,0,z),(r,r,r*k),40,24); ve("NT",dat([(u*(1+.02*math.sin(v*300+w*200)),v,w) for u,v,w in a]),b,tuyet,muot=True)
    for s in (1,-1): a,b=tp.cau(tuple(q*.0172+p*s*.0062+V((0,0,.0625))),(.0021,)*3,14,8); ve("NT",dat(a),b,den,muot=True)
    for z in (.016,.027): a,b=tp.cau(tuple(q*(.0262 if z<.02 else .0250)+V((0,0,z))),(.0021,)*3,14,8); ve("NT",dat(a),b,den,muot=True)
    n=V((0,0,.0575)); a,b=tp.ong([tuple(q*.017+n),tuple(q*.024+n),tuple(q*.031+n-V((0,0,.001)))],[.0026,.0018,.0004],12,False); ve("NT",dat(a),b,vl("MN_CaRot",(.85,.26,.04),.6),muot=True)
    a,b=tp.tien([(0,.0735),(.0118,.0735),(.0122,.0740),(.0114,.0795),(.0105,.0805),(0,.0805)],44); ve("NT",dat([(u*(1+.035*math.cos(math.atan2(v,u)*22)*(w<.075)),v*(1+.035*math.cos(math.atan2(v,u)*22)*(w<.075)),w) for u,v,w in a]),b,vl("MN_Nap",(.55,.05,.04),.35,.4),muot=True)
    for s in (1,-1): c=p*s*.0235+V((0,0,.030)); e=p*s*.049+q*.004+V((0,0,.047 if s>0 else .040)); a,b=tp.ong([tuple(c),tuple(e)],.0012,8,False); ve("NT",dat(a),b,go); a,b=tp.cau(tuple(e),(.0021,.0021,.0026),12,8); ve("NT",dat(a),b,vl("MN_Nap",(.55,.05,.04),.35,.4),muot=True)
def ban_phao(ve,sang,rg,muc):
    for bx,bz,R,c in ((.62,2.42,.60,(1.,.42,.07)),(1.62,2.20,.46,(1.,.10,.16)),(-.22,2.02,.36,(.14,.36,1.)),(-1.55,2.45,.44,(.50,.16,1.)),(1.18,1.82,.26,(.12,.85,.45))):
        M_=sang("Phao",c,1.5); MT=sang("PhaoT",tuple(.25+.75*x for x in c),4.); vs=[];fs=[];mi=[]; n=95
        for i in range(n):
            u=1-2*(i+.5)/n; ph=i*2.39996; d=V((math.sqrt(1-u*u)*math.cos(ph),math.sqrt(1-u*u)*math.sin(ph),u)); K=16; r1=R*rg.uniform(.86,1.05); P=[V((bx,-5.6,bz))+V((d.x*r1*q,d.y*.2*q,d.z*r1*q-.24*R*q*q)) for q in np.linspace(.22,1,K)]; k0=len(vs)
            for j,p in enumerate(P): e=(P[min(j+1,K-1)]-P[max(j-1,0)]); s=V((e.z,0,-e.x)).normalized()*(.0012+.0048*(j/(K-1))**1.5); vs+=[tuple(p-s),tuple(p+s)]
            fs+=[(k0+2*j,k0+2*j+1,k0+2*j+3,k0+2*j+2) for j in range(K-1)]; mi+=[0]*(K-4)+[1]*3
        ve("Phao",vs,fs,[M_,MT],mi)
if __name__=="__main__":
    a=sys.argv; bpy.ops.wm.open_mainfile(filepath=a[1]); CV=os.environ.get("CANH"); sc=dung(a[3],float(a[4]),int(a[5]),CV is not None,CV or ""); sc.cycles.transparent_max_bounces=24; sc.frame_set(int(os.environ.get("KHUNG","60"))); sc.camera=bpy.data.objects[a[9]] if len(a)>9 else sc.camera
    if len(a)>6:
        r=sc.render; r.resolution_percentage=int(a[8]); sc.cycles.samples=int(a[7]); sc.cycles.use_adaptive_sampling=True; r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.filepath=a[6]; bpy.ops.render.render(write_still=True); print("RES",r.resolution_x,r.resolution_y)
    if a[2]!="-": bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
