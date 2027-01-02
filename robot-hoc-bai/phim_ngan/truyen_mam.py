"""Truyện "Hạt mầm" (31 giây): chưa thấy gì không có nghĩa là không có gì đang lớn.
0-6 tưới chậu đất trống | 6-8.5 ngó, chẳng có gì | 8.5-14 ngày qua ngày vẫn vậy | 14-16 ngồi thừ | 16-18.4 bổ đôi chậu: rễ đang mọc dưới đất | 18-22 ôm chậu đem cất
22-25.5 mầm nhú lên | 25.5-31 đặt xuống, hai lá xoè, ngồi cạnh nhau ngắm tuyết"""
import math,numpy as np; from mathutils import Vector as V,Euler; from tu_the import TuThe; pi=math.pi
def lam(k):
    cn,W,vl,emp,tien,ong,cau,D=(k[n] for n in("cn","W","vl","emp","tien","ong","cau","D")); P=TuThe(cn,31); t,S,w,C=P.t,P.S,P.w,P.C
    PX,PY=-.052,.012                      # chỗ đặt chậu (so với chỗ Cót)
    # ---- diễn
    C["x"]=P.em((0,.022),(18.2,.022),(19.45,-.007),(20.1,-.007),(21.8,.050),(25.4,.050),(27.15,-.013),(27.65,-.013),(28.65,.028))
    C["y"]=P.em((0,0),(18.2,0),(19.45,-.022),(20.1,-.022),(21.8,0))
    C["rz"]=P.em((0,.75),(6.0,.75),(6.6,.55),(13.8,.55),(14.6,.25),(18.0,.25),(19.0,1.1),(19.9,1.1),(20.9,-1.2),(21.8,-1.2),(22.6,-.25),(25.6,-.25),(26.4,.75),(28.0,.75),(28.8,.15))
    nghieng=w(1.4,2.2,4.2,4.8)+w(9.0,9.5,10.0,10.5)+w(11.4,11.9,12.4,12.9)
    C["tl"]=-.20*nghieng-.30*w(6.2,6.9,8.0,8.5)-.26*w(14.6,15.4,17.6,18.2)-.10*w(20.4,21.0,22.4,22.9)-.30*w(22.9,23.4,25.4,25.9)-.16*w(26.0,26.6,27.6,28.0)+.14*S(28.8,29.8)
    C["rl"]=.20*w(6.6,7.2,7.9,8.4)+.15*w(13.0,13.4,13.8,14.2)+.12*w(23.6,24.1,25.2,25.6)+.16*S(29.4,30.2)
    C["tn"]=.35*w(21.4,22.0,22.7,23.1)-.45*w(18.6,19.2,19.7,20.3)-.25*w(28.6,29.4,40,41)
    ngoi=S(13.8,14.6)*(1-S(17.8,18.4))+S(28.7,29.6); C["ngoi"]=ngoi; thap=w(18.6,19.2,19.7,20.3)+w(26.6,27.2,27.7,28.2)      # cúi xuống nhấc / đặt chậu
    C["bob"]=-.033*ngoi-.004*w(15.6,16.6,17.4,18.0)-.008*thap
    C["lift"]=.010*P.nhay(23.35)+.006*P.nhay(25.0); C["glow"]=.9*w(23.2,23.6,25.2,25.8)+.4*S(28.8,29.6)
    P.buoc(w(20.2,20.5,21.5,21.9)+w(25.8,26.1,26.7,27.1))
    C["mat"]=np.maximum.reduce([P.chop(1.0,5.0,7.4,10.8,13.4,20.2,27.6),.55*w(14.8,15.6,17.6,18.2),.9*w(29.9,30.3,40,41)])
    # tưới: tay phải (bên trái hình) đưa bình ra rồi nghiêng
    tuoi=w(.4,1.2,4.6,5.4)+w(8.6,9.0,10.2,10.6)+w(11.0,11.4,12.6,13.0); rot=w(1.6,2.1,4.0,4.5)+w(9.2,9.5,9.9,10.2)+w(11.6,11.9,12.3,12.6)
    P.tay(1,tuoi,(.030,.047,.074),np.column_stack([np.full(P.T,.55),.0*t,.0*t]))
    P.tay(1,w(13.5,14.3,14.9,15.4),(.056,.030,.020))                   # ngồi xuống rồi đặt bình cạnh mình (không phải vươn tay dài xuống)
    P.tay(-1,w(13.6,14.2,18.0,18.6),(-.047,-.006,.046))                # ngồi: tay kia chống hơi ra sau, không chạm chân với chậu
    om=S(18.9,19.5)*(1-S(27.6,28.1))       # ôm chậu hai tay (lệch sang một bên để mầm không đè lên đĩa trước ngực)
    for ben in (1,-1):
        d=np.column_stack([np.full(P.T,ben*.031+.018),np.full(P.T,.044),.050-.020*thap])
        P.tay(ben,om,d,(pi/2-.35,0,ben*.75))                   # cổ tay chĩa ra ngoài: ống tay không cắt qua bụng
    P.lo_xo()
    # chỗ đặt bình: đúng nơi tay hạ xuống lúc 14.15 giây
    i_=int(14.75*24); R_=Euler((0,0,float(C["rz"][i_]))).to_matrix(); h_=R_@V((float(C["hp"][i_][0]),float(C["hp"][i_][1])+.010,0)); binh_nghi=W+V((float(C["x"][i_])+h_.x,float(C["y"][i_])+h_.y,.0112)); rz_nghi=float(C["rz"][i_])
    # ---- đạo cụ
    dat_=vl("M_Dat",(.028,.017,.010),.95); gom=vl("M_Gom",(.32,.09,.035),.75); dong=vl("M_Dong",(.62,.40,.14),.34,1.); nuoc=vl("M_Nuoc",(.45,.65,.85),.05,0,.35); than_=vl("M_Than",(.14,.36,.04),.55,0,.10); la=vl("M_La",(.16,.46,.05),.5,0,.10)
    CH=emp("Chau",W+V((PX,PY,0)))
    tien("C_than",[(0,0),(.0175,0),(.0235,.030),(.0262,.030),(.0262,.0375),(.0215,.0375),(.0205,.032),(.0,.032)],gom,CH)
    dat=tien("C_dat",[(.0208,.0318),(.016,.0342),(.007,.0352),(0,.0356)],dat_,CH)
    for i in range(70):                    # hạt đất lổn nhổn
        a_,r_=i*2.399,.019*math.sqrt((i+.5)/70); cau("C_hat",(.0017,.0019,.0012),dat_,CH,(r_*math.cos(a_),r_*math.sin(a_),.0348-.05*r_*r_*10+.0004*math.sin(7*i)),8,6)
    BINH=emp("Binh"); tien("B_than",[(0,-.011),(.0105,-.011),(.0115,.009),(.0100,.011),(.0090,.008),(0,.008)],dong,BINH)
    ong("B_voi",[(.0,.009,-.006),(0,.019,.001),(0,.028,.009),(0,.033,.0095)],[.0030,.0022,.0017,.0024],dong,BINH)
    ong("B_quai",[(0,-.009,.006),(0,-.019,.005),(0,-.020,-.004),(0,-.010,-.008)],.0015,dong,BINH)
    giot=[cau("giot",(.0014,.0014,.0022),nuoc,None,K=8,J=6) for _ in range(14)]
    # mầm: cọng vươn lên, hai lá xoè
    MAM=emp("Mam",(0,0,.0345),CH); ms=1.45; coc=ong("M_cong",[(0,0,0),(.0006,0,.007),(.0000,.0003,.014),(-.0012,0,.020),(-.0008,0,.025)],[.0017,.0015,.0013,.0012,.0011],than_,MAM); LA=[]
    for ben in (1,-1):
        g_=emp("La",(-.0008,0,.0248),MAM); o=cau("M_phien",(.0105,.0058,.0011),la,g_,(ben*.0102,0,0),28,14)
        for v in o.data.vertices: x=ben*v.co.x; v.co.y*=max(.12,1-(x/.0105)**2*.75); v.co.z+=.0028*(x/.0105)**2+.9*v.co.y**2/.0058
        ong("M_gan",[(ben*.0002,0,.0002),(ben*.010,0,.0017),(ben*.019,0,.0036)],[.0005,.0004,.0002],than_,g_,6); LA.append((g_,ben))
    # thùng các tông mở nắp: chỗ Cót định đem chậu đi cất
    bia=vl("M_Bia",(.40,.25,.11),.9); bia2=vl("M_Bia2",(.55,.37,.18),.9); THUNG=emp("Thung",W+V((.172,.065,0)))
    def hop_(n,cx,cy,cz,sx,sy,sz,m,cha,goc=(0,0,0)):
        vs=[(x*sx/2,y*sy/2,z*sz/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
        o=k["vat"](n,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,cha,False); o.location=(cx,cy,cz); o.rotation_euler=goc; return o
    hop_("T_day",0,0,.0015,.062,.062,.003,bia,THUNG)
    for a_ in (1,-1):
        hop_("T_ben",a_*.0295,0,.021,.003,.062,.042,bia,THUNG); hop_("T_mat",0,a_*.0295,.021,.056,.003,.042,bia,THUNG)
        hop_("T_nap",0,a_*.0405,.049,.060,.003,.027,bia2,THUNG,(-a_*.95,0,0))
    # chậu bổ đôi: nửa sau của chậu + mặt cắt đất, thấy hạt nứt ra, rễ bò xuống, mầm đang đội lên
    CAT=emp("Cat",W+V((PX,PY,0))); vat=k["vat"]
    def nua(n,prof,m,K=32):
        vs=[(x*math.cos(pi+pi*i/K),x*math.sin(pi+pi*i/K),z) for x,z in prof for i in range(K+1)]; L=K+1
        return vat(n,vs,[(j*L+i,j*L+i+1,(j+1)*L+i+1,(j+1)*L+i) for j in range(len(prof)-1) for i in range(K)],m,CAT)
    thanh=[(.0175,0),(.0235,.030),(.0262,.030),(.0262,.0375),(.0215,.0375),(.0205,.032),(.0152,.003)]
    nua("X_chau",thanh,gom); nua("X_mat",[(.0205,.0320),(.016,.0342),(.007,.0352),(.0004,.0356)],dat_)
    gom2=vl("M_Gom2",(.55,.20,.08),.8,0,.12); dat2=vl("M_Dat2",(.085,.045,.022),1.,0,.35); re_=vl("M_Re",(.95,.86,.62),.7,0,.55); mm=vl("M_MamDat",(.45,.75,.18),.6,0,.5)
    for a_ in (1,-1): vat("X_cat",[(a_*x,.0001,z) for x,z in thanh],[tuple(range(len(thanh)))],gom2,CAT,False)
    vat("X_day",[(-.0175,.0001,0),(.0175,.0001,0),(.0152,.0001,.003),(-.0152,.0001,.003)],[(0,1,2,3)],gom2,CAT,False)
    vat("X_dat",[(-.0152,0,.003),(.0152,0,.003),(.0205,0,.032),(.016,0,.0342),(.007,0,.0352),(0,0,.0356),(-.007,0,.0352),(-.016,0,.0342),(-.0205,0,.032)],[tuple(range(9))],dat2,CAT,False)
    for i in range(60):
        x_=(math.sin(i*12.9)*.5)*.030; z_=.005+((i*.618)%1)*.027; cau("X_hat",(.0008,.0004,.0006),gom2 if i%7==0 else dat_,CAT,(x_,.0004,z_),8,6)
    cau("X_hatgiong",(.0030,.0018,.0040),vl("M_Giong",(.55,.30,.08),.5,0,.5),CAT,(0,.0012,.0190),20,14)
    def day_(n,P_,r_,m):                # sợi mọc dần (bevel_factor_end)
        cv=D.curves.new(n,"CURVE"); cv.dimensions="3D"; cv.bevel_depth=r_; cv.use_fill_caps=True; sp=cv.splines.new("BEZIER"); sp.bezier_points.add(len(P_)-1)
        for bp,(x,z) in zip(sp.bezier_points,P_): bp.co=(x,.0018,z); bp.handle_left_type=bp.handle_right_type="AUTO"
        cv.materials.append(m); o=D.objects.new(n,cv); k["s"].collection.objects.link(o); o.parent=CAT; return o
    SOI=[(day_("X_re",[(0,.0155),(-.0012,.0115),(.0008,.008),(-.0004,.0045)],.00085,re_),16.1,17.3),
         (day_("X_re1",[(-.0009,.0125),(-.005,.011),(-.0075,.0075),(-.011,.006)],.00055,re_),16.6,17.8),
         (day_("X_re2",[(.0002,.0100),(.0045,.009),(.007,.0062),(.0105,.0055)],.00055,re_),16.9,18.1),
         (day_("X_re3",[(-.0004,.0150),(.0042,.0145),(.0075,.0125)],.0004,re_),17.2,18.2),
         (day_("X_mam",[(0,.0225),(-.0018,.0255),(.0004,.0285),(.0014,.0305),(.0028,.0295)],.00095,mm),17.0,18.3)]
    for o in list(CAT.children): o.hide_render=True
    CHAU_THAT=[o for o in CH.children if o.type=="MESH"]
    soi_den=k["nguon"]("CatL",W+V((PX+.03,PY+.09,.06)),0,(1.,.85,.62),.02); thung_den=k["nguon"]("ThungL",W+V((.14,.17,.12)),0,(1.,.80,.55),.03)
    # tuyết rơi thật (nha.py giữ khung 1 nên tự tính vị trí theo đường chuyển động có sẵn, vòng 8 giây)
    tuyet=[]
    for n_ in ("TuyetRoi","TuyetRoi.001"):
        o=D.objects[n_]; fc=[f for l in o.animation_data.action.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves]
        tuyet.append((o,[(f.array_index,f) for f in fc])); 
    nen_=k["s"].world.node_tree.nodes["Background"].inputs; mau0=np.array(nen_["Color"].default_value[:3]); sang0=nen_["Strength"].default_value
    troi=[o for o in D.objects if o.name.startswith("TroiDem")]; troi0=[np.array(o.data.color) for o in troi]
    m1,m2,mo=S(22.6,24.6),S(24.2,25.4),S(26.8,28.6)
    # ---- đèn: ngày qua ngày = trời ngoài cửa sáng lên rồi tối lại (chậm, không chớp)
    ngay=w(8.5,9.3,10.0,10.6)+w(11.2,11.9,12.4,13.0); dem=w(10.2,10.8,11.0,11.6)+w(12.6,13.2,13.6,14.4); buon=w(14.0,15.2,22.0,23.4); den=k["den"]
    nang=k["nguon"]("Nang",W+V((.45,-.30,.55)),0,(1.,.86,.66),.08); am=k["nguon"]("Am",W+V((-.16,.20,.20)),.7,(1.,.66,.40),.05); mam_=k["nguon"]("MamL",W+V((.10,.11,.12)),0,(1.,.80,.45),.02)
    def canh(f):
        u=float(t[f]); bpy=None
        ng_,de_=float(ngay[f]),float(dem[f])
        for n,e in den.items():
            o=D.objects.get(n)
            if o: o.data.energy=e*((1+3.0*ng_)*(1-.85*de_) if n.startswith("TroiDem") else (1-.45*float(buon[f]))*(1-.75*de_))
        for o,c0 in zip(troi,troi0): o.data.color=tuple(c0*(1-ng_)+np.array((1.,.93,.82))*ng_)
        mau=mau0*(1-ng_-de_)+np.array((.55,.74,1.0))*ng_+np.array((.006,.009,.028))*de_; nen_["Color"].default_value=(*mau,1); nen_["Strength"].default_value=sang0*(1-ng_)+1.5*ng_
        for o,fc in tuyet:
            o.animation_data_clear()
            for i,c_ in fc: o.location[i]=c_.evaluate(1+(f%192))
        nang.data.energy=7.0*ng_; am.data.energy=.55*(1-.5*float(buon[f]))*(1-ng_); mam_.data.energy=.16*float(S(23.0,25.0)[f])
        # chậu: đứng yên, được ôm đi, rồi đặt xuống chỗ mới
        h1,h2=k["tay"](1),k["tay"](-1); giua=(h1+h2)/2+V((0,0,-.022)); goc0=W+V((PX,PY,0)); moi=W+V((-.030,.044,0))
        cam_=float(cn.ss(u,19.5,19.75)); ha=float(cn.ss(u,27.25,27.6)); p=goc0.lerp(giua,cam_)
        if u>=27.25: p=giua.lerp(moi,ha)
        p.z=max(p.z,W.z); CH.location=p
        # bình tưới theo tay phải
        h=k["tay"](1); dat_binh=float(cn.ss(u,14.6,14.9)); rz=float(C["rz"][f])*(1-dat_binh)+rz_nghi*dat_binh; q=Euler((-.75*float(rot[f]),0,rz))
        BINH.rotation_euler=q; BINH.location=(h+Euler((0,0,rz)).to_matrix()@V((0,.010,-.002))).lerp(binh_nghi,dat_binh); thay=u<22.6                # cất bình khỏi tiền cảnh đúng lúc cắt sang cận cảnh mầm
        mieng=BINH.location+q.to_matrix()@V((0,.034,.0095)); chay=float(rot[f])>.75 and thay; day=p.z+.036
        for i,o in enumerate(giot):
            x=(u*2.6+i/len(giot))%1; o.hide_render=not chay; z=mieng.z-(mieng.z-day)*x*x; o.location=V((mieng.x+(p.x-mieng.x)*x*.93+.0012*math.sin(i*7),mieng.y+(p.y-mieng.y)*x*.93+.0012*math.cos(i*5),z))
        for o in BINH.children: o.hide_render=not thay
        # bổ đôi chậu
        cat_=16.0<=u<18.4
        for o in CAT.children: o.hide_render=not cat_
        for o in CHAU_THAT: o.hide_render=cat_
        for o,a0,a1 in SOI: v=float(cn.ss(u,a0,a1)); o.data.bevel_factor_end=v; o.hide_render=(not cat_) or v<.02
        soi_den.data.energy=.05 if cat_ else 0; thung_den.data.energy=.35 if 18.4<=u<22.6 else 0
        # mầm
        a_,b_=float(m1[f]),float(m2[f]); MAM.scale=(ms,ms,ms); MAM.location=(0,0,.0345+.0*a_); coc.scale=(min(1,a_*3),min(1,a_*3),max(.001,.25*a_+.35*b_+.55*float(mo[f])))
        dinh=.025*coc.scale.z
        for o in (coc,): o.hide_render=a_<.01
        for g_,ben in LA:
            g_.location=(-.0008*coc.scale.z,0,dinh-.0002); m=float(mo[f]); g_.scale=(max(.001,.22*b_+.78*m),)*3; g_.rotation_euler=(0,-ben*(1.25-.95*m),0)
            for o in g_.children: o.hide_render=b_<.02
    MAY=[(0,6.0,(-.095,.56,.135),(-.075,.50,.125),(-.010,0,.066),(-.016,0,.060),62,4,(-.02,.02,.06)),
         (6.0,8.5,(-.065,.43,.175),(-.060,.40,.165),(-.012,0,.085),(-.016,0,.080),65,3.5,(PX,PY,.04)),
         (8.5,13.4,(-.005,.66,.165),(-.005,.62,.160),(-.002,-.02,.090),(-.002,-.02,.090),52,5.6,(-.02,.01,.06)),
         (13.4,16.0,(.093,.57,.105),(.076,.51,.095),(0,0,.052),(0,0,.050),60,4,(0,.01,.06)),
         (16.0,18.4,(-.040,.34,.050),(-.048,.27,.042),(-.048,.012,.033),(-.050,.012,.028),70,3.2,(-.052,.014,.022)),
         (18.4,22.6,(.035,.74,.150),(.085,.72,.150),(.060,0,.066),(.098,0,.064),55,4.5,(.04,.02,.06)),
         (22.6,25.6,(.048,.52,.192),(.062,.45,.182),(.068,.02,.092),(.074,.02,.094),66,3.2,(.086,.045,.085)),
         (25.6,31,(.045,.52,.135),(-.020,.68,.175),(.035,.01,.062),(-.012,-.05,.105),56,4.5,(.0,.03,.06))]
    return {"T":P.T,"c":C,"canh":canh,"may":MAY}
