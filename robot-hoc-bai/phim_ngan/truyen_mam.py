"""Truyện "Hạt mầm" (31 giây): chưa thấy gì không có nghĩa là không có gì đang lớn.
0-6 tưới chậu đất trống | 6-8.5 ngó, chẳng có gì | 8.5-14 ngày qua ngày vẫn vậy | 14-18 ngồi thừ | 18-22 ôm chậu đem cất
22-25.5 mầm nhú lên | 25.5-31 đặt xuống, hai lá xoè, ngồi cạnh nhau ngắm tuyết"""
import math,numpy as np; from mathutils import Vector as V,Euler; from tu_the import TuThe; pi=math.pi
def lam(k):
    cn,W,vl,emp,tien,ong,cau,D=(k[n] for n in("cn","W","vl","emp","tien","ong","cau","D")); P=TuThe(cn,31); t,S,w,C=P.t,P.S,P.w,P.C
    PX,PY=-.052,.012                      # chỗ đặt chậu (so với chỗ Cót)
    # ---- diễn
    C["x"]=P.em((0,.012),(18.4,.012),(19.2,-.008),(19.8,-.008),(21.6,.060),(25.6,.060),(27.2,.020),(28.4,.030))
    C["rz"]=P.em((0,.75),(6.0,.75),(6.6,.55),(13.8,.55),(14.6,.25),(18.0,.25),(18.6,.85),(19.5,.85),(20.0,-1.2),(21.8,-1.2),(22.6,-.25),(25.6,-.25),(26.4,.75),(28.0,.75),(28.8,.15))
    nghieng=w(1.4,2.2,4.2,4.8)+w(9.0,9.5,10.0,10.5)+w(11.4,11.9,12.4,12.9)
    C["tl"]=-.20*nghieng-.30*w(6.2,6.9,8.0,8.5)-.26*w(14.6,15.4,17.6,18.2)-.10*w(20.4,21.0,22.4,22.9)-.30*w(22.9,23.4,25.4,25.9)-.16*w(26.0,26.6,27.6,28.0)+.14*S(28.8,29.8)
    C["rl"]=.20*w(6.6,7.2,7.9,8.4)+.15*w(13.0,13.4,13.8,14.2)+.12*w(23.6,24.1,25.2,25.6)+.16*S(29.4,30.2)
    C["tn"]=.35*w(21.4,22.0,22.7,23.1)-.25*w(28.6,29.4,40,41)
    ngoi=S(14.0,14.8)*(1-S(17.8,18.4))+S(28.4,29.2); C["ngoi"]=ngoi; C["bob"]=-.022*ngoi-.004*w(15.6,16.6,17.4,18.0)
    C["lift"]=.010*P.nhay(23.35)+.006*P.nhay(25.0); C["glow"]=.9*w(23.2,23.6,25.2,25.8)+.4*S(28.8,29.6)
    P.buoc(w(19.9,20.3,21.4,21.8)+w(25.8,26.2,27.0,27.4))
    C["mat"]=np.maximum.reduce([P.chop(1.0,5.0,7.4,10.8,13.4,20.2,27.6),.55*w(14.8,15.6,17.6,18.2),.9*w(29.9,30.3,40,41)])
    # tưới: tay phải (bên trái hình) đưa bình ra rồi nghiêng
    tuoi=w(.4,1.2,4.6,5.4)+w(8.6,9.0,10.2,10.6)+w(11.0,11.4,12.6,13.0); rot=w(1.6,2.1,4.0,4.5)+w(9.2,9.5,9.9,10.2)+w(11.6,11.9,12.3,12.6)
    P.tay(1,tuoi,(.030,.047,.074),np.column_stack([np.full(P.T,.55),.0*t,.0*t]))
    om=S(19.0,19.6)*(1-S(27.2,27.8))       # ôm chậu hai tay
    for ben in (1,-1): P.tay(ben,om,(ben*.033,.044,.052),(pi/2-.35,0,0))
    P.lo_xo()
    # ---- đạo cụ
    dat_=vl("M_Dat",(.028,.017,.010),.95); gom=vl("M_Gom",(.32,.09,.035),.75); dong=vl("M_Dong",(.62,.40,.14),.34,1.); nuoc=vl("M_Nuoc",(.45,.65,.85),.05,0,.35); than_=vl("M_Than",(.10,.22,.03),.55); la=vl("M_La",(.13,.34,.045),.5)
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
    m1,m2,mo=S(22.6,24.6),S(24.2,25.4),S(26.8,28.6)
    # ---- đèn: ngày qua ngày = trời ngoài cửa sáng lên rồi tối lại (chậm, không chớp)
    ngay=w(8.5,9.6,9.8,10.9)+w(10.9,12.0,12.2,13.3); buon=w(14.0,15.2,22.0,23.4); den=k["den"]
    nang=k["nguon"]("Nang",W+V((.45,-.30,.55)),0,(1.,.86,.66),.08); am=k["nguon"]("Am",W+V((-.16,.20,.20)),.7,(1.,.66,.40),.05); mam_=k["nguon"]("MamL",W+V((.04,.10,.09)),0,(1.,.80,.45),.02)
    def canh(f):
        u=float(t[f]); bpy=None
        for n,e in den.items():
            o=D.objects.get(n)
            if o: o.data.energy=e*(1+ (2.2*ngay[f] if n.startswith("TroiDem") else 0))*(1-.45*buon[f] if not n.startswith("TroiDem") else 1)
        nang.data.energy=5.5*float(ngay[f]); am.data.energy=.55*(1-.5*float(buon[f])); mam_.data.energy=.16*float(S(23.0,25.0)[f])
        # chậu: đứng yên, được ôm đi, rồi đặt xuống chỗ mới
        h1,h2=k["tay"](1),k["tay"](-1); giua=(h1+h2)/2+V((0,0,-.020)); goc0=W+V((PX,PY,0)); moi=W+V((-.030,.030,0))
        cam_=float(cn.ss(u,19.4,19.9)); ha=float(cn.ss(u,26.9,27.5)); p=goc0.lerp(giua,cam_)
        if u>=26.9: p=giua.lerp(moi,ha)
        CH.location=p
        # bình tưới theo tay phải
        h=k["tay"](1); thay=tuoi[f]>.04 and u<13.6; rz=float(C["rz"][f]); q=Euler((-.75*float(rot[f]),0,rz)); BINH.rotation_euler=q; BINH.location=h+Euler((0,0,rz)).to_matrix()@V((0,.010,-.002))
        for o in BINH.children: o.hide_render=not thay
        mieng=BINH.location+q.to_matrix()@V((0,.034,.0095)); chay=float(rot[f])>.75 and thay; day=p.z+.036
        for i,o in enumerate(giot):
            x=(u*2.6+i/len(giot))%1; o.hide_render=not chay; z=mieng.z-(mieng.z-day)*x*x; o.location=V((mieng.x+(p.x-mieng.x)*x*.65+.0012*math.sin(i*7),mieng.y+(p.y-mieng.y)*x*.65+.0012*math.cos(i*5),z))
        # mầm
        a_,b_=float(m1[f]),float(m2[f]); MAM.scale=(ms,ms,ms); MAM.location=(0,0,.0345+.0*a_); coc.scale=(min(1,a_*3),min(1,a_*3),max(.001,.25*a_+.35*b_+.55*float(mo[f])))
        dinh=.025*coc.scale.z
        for o in (coc,): o.hide_render=a_<.01
        for g_,ben in LA:
            g_.location=(-.0008*coc.scale.z,0,dinh-.0002); m=float(mo[f]); g_.scale=(max(.001,.22*b_+.78*m),)*3; g_.rotation_euler=(0,-ben*(1.25-.95*m),0)
            for o in g_.children: o.hide_render=b_<.02
    MAY=[(0,6.0,(-.105,.56,.135),(-.085,.50,.125),(-.020,0,.066),(-.026,0,.060),62,4,(-.02,.02,.06)),
         (6.0,8.5,(-.075,.43,.175),(-.070,.40,.165),(-.022,0,.085),(-.026,0,.080),65,3.5,(PX,PY,.04)),
         (8.5,13.4,(-.015,.66,.165),(-.015,.62,.160),(-.012,-.02,.090),(-.012,-.02,.090),52,5.6,(-.02,.01,.06)),
         (13.4,18.4,(.075,.55,.105),(.055,.47,.095),(-.018,0,.052),(-.020,0,.050),60,4,(0,.01,.06)),
         (18.4,22.6,(.020,.74,.150),(.030,.70,.145),(.020,0,.068),(.035,0,.068),60,4.5,(.02,.02,.06)),
         (22.6,25.6,(.020,.52,.155),(.030,.45,.140),(.042,.02,.098),(.046,.02,.100),66,3.2,(.058,.048,.088)),
         (25.6,31,(-.030,.46,.120),(-.020,.68,.175),(-.012,.01,.062),(-.012,-.05,.105),56,4.5,(-.01,.02,.06))]
    return {"T":P.T,"c":C,"canh":canh,"may":MAY}
