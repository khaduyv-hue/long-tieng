"""Truyện "Cái bóng" (29 giây): thứ mình sợ thường nhỏ hơn cái bóng của nó.
0-4 đèn bàn đang sáng, phụt tắt | 4-8 bật nến | 8-13 bóng quái vật trên vách, giật mình | 13-19 rón rén lại gần
19-23 hoá ra cái cốc với cái thìa | 23-29 tự làm bóng mình to đùng, vẫy tay"""
import math,numpy as np; from mathutils import Vector as V; from tu_the import TuThe; pi=math.pi
def lam(k):
    cn,W,vl,vat,emp,tien,ong,cau,D=(k[n] for n in("cn","W","vl","vat","emp","tien","ong","cau","D")); P=TuThe(cn,29); t,S,w,C=P.t,P.S,P.w,P.C
    # ---- đạo cụ: vách giấy (bìa sách mở) làm màn bóng, nến, cốc, thìa
    giay=vl("B_Giay",(.74,.66,.50),.9); gom=vl("B_Su",(.11,.23,.32),.6); bac=vl("B_Bac",(.75,.74,.72),.22,1.); sap=vl("B_Sap",(.86,.80,.66),.5); lua=vl("B_Lua",(1.,.50,.12),.5,0,26.); den_=vl("B_Tim",(.02,.015,.01),.8)
    Y=-.115
    vat("B_vach",[tuple(W+V((x,Y-.012*(x/.30)**2,z))) for z in (0,.52) for x in np.linspace(-.30,.30,13)],[(i,i+1,i+14,i+13) for i in range(12)],giay)
    CX,CY=-.052,.058                      # nến: trước mặt cốc
    NEN=emp("Nen",W+V((.030,.070,0)))
    tien("N_dia",[(0,0),(.020,0),(.023,.004),(.020,.005),(0,.003)],bac,NEN); tien("N_than",[(0,.003),(.0068,.003),(.0068,.034),(.0050,.0352),(0,.034)],sap,NEN); ong("N_bac",[(0,0,.034),(.0004,0,.040)],.0006,den_,NEN,6)
    LUA=emp("Lua",(0,0,.046),NEN); cau("N_lua",(.0026,.0026,.0062),lua,LUA)
    COC=emp("Coc",W+V((.055,-.015,0)))
    tien("K_than",[(0,0),(.026,0),(.030,.004),(.031,.058),(.028,.058),(.027,.008),(0,.007)],gom,COC); ong("K_quai",[(.029,0,.046),(.044,0,.044),(.048,0,.031),(.042,0,.018),(.029,0,.016)],.0048,gom,COC)
    THIA=[]
    for x,ng in ((-.010,-.34),(.012,.30)):                # hai cái thìa chĩa lên như hai cái sừng
        TH=emp("Thia",(x,0,.012),COC); THIA.append(TH); TH.rotation_euler=(0,ng,0); ong("T_can",[(0,0,0),(0,0,.060),(0,0,.072)],[.0022,.0018,.0028],bac,TH,10); cau("T_dau",(.0095,.0025,.014),bac,TH,(0,0,.084),20,12)
    # que diêm: đầu que đi theo mốc, tay Cót cầm đuôi que
    go_=vl("B_Go",(.72,.52,.30),.7); thuoc=vl("B_Thuoc",(.35,.04,.02),.6)
    QUE=emp("Que"); q_=[ong("Q_can",[(0,0,0),(.030,0,0)],.0011,go_,QUE,8), cau("Q_dau",(.0026,.0019,.0019),thuoc,QUE,(.030,0,0))]
    LD=emp("LuaDiem"); q2=cau("Q_lua",(.0030,.0030,.0068),lua,LD,(0,0,.0045))
    # ---- diễn (Cót đứng giữa, quay lưng lại vách)
    C["x"]=P.em((0,-.045),(13.4,-.045),(15.0,-.042),(16.4,-.042),(17.9,-.036),(22.8,-.036),(24.6,-.060))
    C["y"]=P.em((0,.070),(8.9,.070),(9.35,.100),(13.4,.100),(15.0,.045),(16.4,.045),(17.9,-.028),(22.8,-.028),(24.6,.068))
    # rz âm = quay về phía +x (nến, cốc); rz≈-2.5 = nhìn lên vách
    C["rz"]=P.em((0,.25),(4.2,.25),(4.9,-1.45),(7.3,-1.45),(7.9,.15),(8.7,.15),(9.2,-2.55),(13.4,-2.55),(14.4,-2.25),(16.8,-2.25),(18.2,-1.35),(22.6,-1.35),(23.4,.35),(24.6,.25))
    C["lift"]=.014*P.nhay(9.05,d=.34)+.007*P.nhay(22.75)
    C["tl"]=-.16*w(.4,1.0,2.4,2.8)+.20*w(3.0,3.4,4.0,4.4)-.20*w(5.0,5.6,6.9,7.4)+.28*w(8.9,9.2,12.2,13.0)-.14*w(13.6,14.4,16.0,16.6)+.18*w(16.8,17.4,18.2,18.8)+.12*w(19.4,19.9,22.0,22.6)+.08*S(24.0,25.0)
    C["tn"]=.40*w(3.2,3.6,4.0,4.4)+.35*w(12.2,12.6,13.2,13.6)-.45*w(20.5,20.9,21.0,21.4)
    C["rl"]=.18*w(15.0,15.6,16.6,17.2)+.10*w(20.4,20.9,22.2,22.6)+.14*np.sin(2*pi*(t-24.6)/1.5)*w(24.8,25.2,27.4,27.8)
    run=np.sin(2*pi*2.3*t); C["rung"]=.0008*run*w(9.5,9.9,12.4,13.2); C["pitch"]=-.10*w(13.8,14.4,17.6,18.2)
    P.buoc(w(13.4,13.8,14.7,15.0)+w(16.4,16.8,17.6,17.9)+w(22.9,23.3,24.3,24.6))
    def than_(p):                          # điểm trên mặt bàn -> toạ độ thân Cót
        dx,dy,cz,sz=p[:,0]-C["x"],p[:,1]-C["y"],np.cos(C["rz"]),np.sin(C["rz"])
        return np.column_stack([cz*dx+sz*dy,-sz*dx+cz*dy,p[:,2]])
    def moc(*L): return np.column_stack([P.em(*[(a,p[k]) for a,p in L]) for k in range(3)])
    # châm nến: giơ que diêm, quẹt, đưa lửa tới bấc, rút về
    DAU=moc((0,(-.002,.098,.052)),(5.30,(-.002,.098,.052)),(5.55,(.010,.096,.062)),(5.80,(.010,.096,.062)),(6.30,(.0295,.071,.040)),(6.75,(.0295,.071,.040)),(7.20,(.002,.094,.060)))
    HUONG=np.array([.027,-.008,.006]); HUONG/=np.linalg.norm(HUONG); TAYQ=DAU-.030*HUONG
    P.tay(-1,w(4.8,5.3,7.35,7.9),than_(TAYQ-[.003,0,0]),(pi/2-.2,0,0))
    # giật mình: hai tay bật lên; ôm người khi sợ
    giat=w(8.95,9.15,10.2,10.9)
    for b in (1,-1): P.tay(b,giat,(b*.070,.012,.108),(0,-b*2.0,0)); P.tay(b,w(10.2,10.9,13.0,13.6),(b*.016,.040,.066),(pi/2,0,b*1.2))
    # hoá ra: nắm cán thìa, nhấc lên hạ xuống hai lần - "cái sừng" trên vách nhúc nhích theo
    nhac=.030*(S(19.4,20.0)-S(20.3,20.8)+S(21.1,21.55)-S(21.75,22.2))
    NAM=np.column_stack([np.full(P.T,.055-.010-math.sin(.34)*.060),np.full(P.T,-.015),.012+math.cos(.34)*.060+nhac])
    P.tay(-1,w(18.3,19.1,22.3,22.8),than_(NAM-[.004,0,0]),(pi/2,0,0))
    gio=S(25.0,25.8); vay=np.sin(2*pi*1.3*t)*S(25.9,26.4)*(1-S(28.0,28.4))
    for b in (1,-1): P.tay(b,gio,np.column_stack([b*(.066+.010*vay),np.full(P.T,.006),.118+.004*vay*b]),np.column_stack([0*t,-b*2.4-.25*vay,0*t]))
    C["mat"]=np.maximum.reduce([P.chop(1.4,7.6,11.0,14.6,19.6,23.6),.85*w(21.4,21.8,22.4,22.8),.9*w(27.6,28.0,40,41)])
    C["glow"]=.5*w(3.0,3.2,4.8,5.6)+.9*w(9.0,9.2,10.6,11.4)+.7*w(20.2,20.6,28,29); P.lo_xo()
    # ---- đèn: đèn bàn tắt phụt ở 3s; nến sáng lên ở 6s và là nguồn đổ bóng
    den=k["den"]; am=k["nguon"]("Am",W+V((-.20,.22,.24)),.9,(1.,.68,.42),.06); nen=k["nguon"]("NenL",W+V((.030,.070,.046)),0,(1.,.56,.20),.0025); bong=k["nguon"]("Bong",W+V((.066,.050,.016)),0,(1.,.62,.28),.0016); xanh=k["nguon"]("Xanh",W+V((.25,.25,.35)),.45,(.42,.56,1.),.2); diem=k["nguon"]("Diem",W,0,(1.,.55,.20),.004)
    # đoạn "quái vật": Cót không đổ bóng (bóng trên vách chỉ là cốc + thìa); đoạn cuối chuyển mềm sang đèn "BongMinh"
    minh=k["nguon"]("BongMinh",V((-.030,.235,.045)),0,(1.,.62,.28),.0016); minh.location=W+V((-.030,.235,.045))
    kb=D.collections.new("B_khongbong")
    for o in D.collections["Robot"].all_objects: kb.objects.link(o)
    for x in kb.collection_objects: x.light_linking.link_state="EXCLUDE"
    bong.light_linking.blocker_collection=kb; nen.light_linking.blocker_collection=kb
    def canh(f):
        u=float(t[f]); tat=1-float(S(3.0,3.08)[f]); chay=float(S(6.35,6.75)[f])
        xanh.data.energy=.45+.75*(1-tat)*(1-.6*chay)
        lom=float(S(5.48,5.62)[f]*(1-S(7.15,7.40)[f])); co=4.97<=u<7.78
        h=C["ht"][f]; cz,sz=math.cos(C["rz"][f]),math.sin(C["rz"][f])          # que đi theo đúng bàn tay, cả lúc rút về
        goc=V((C["x"][f]+cz*h[0]-sz*h[1]+.003,C["y"][f]+sz*h[0]+cz*h[1],h[2])); d=goc+V(HUONG)*.030; QUE.location=W+goc; QUE.scale=(float(S(4.95,5.2)[f]*(1-S(7.45,7.8)[f])),)*3; QUE.rotation_euler=V(HUONG).to_track_quat("X","Z").to_euler()
        for o in q_: o.hide_render=not co
        LD.location=W+d; LD.scale=(lom,)*3; q2.hide_render=lom<.03; diem.location=W+d+V((0,0,.010)); diem.data.energy=.055*lom
        THIA[0].location.z=.012+float(nhac[f])
        for n,e in den.items():
            o=D.objects.get(n)
            if o: o.data.energy=e*(tat if not n.startswith("TroiDem") else .35+.65*tat)*(1 if not n.startswith("Den") else tat)
        am.data.energy=.9*tat
        q=1+.025*math.sin(2*pi*.8*u)+.015*math.sin(2*pi*1.7*u+1)          # lửa thở chậm, không chớp
        cuoi=float(S(23.0,25.0)[f])                                       # cuối: ánh nến chuyển sang phía trước Cót để bóng nó to trên vách
        nen.data.energy=chay*q*.085; bong.data.energy=chay*q*.55*(1-cuoi); minh.data.energy=chay*q*1.25*cuoi
        LUA.scale=(chay*(1-.03*(q-1)*10),)*2+(chay*q,)
        for o in LUA.children: o.hide_render=chay<.02
    MAY=[(0,4.2,(-.055,.52,.130),(-.055,.48,.125),(-.030,0,.080),(-.032,0,.078),55,4,(-.045,.07,.08)),
         (4.2,8.4,(-.010,.64,.160),(-.012,.58,.150),(-.016,.05,.075),(-.016,.05,.075),60,4,(.00,.08,.05)),
         (8.4,13.2,(-.085,.66,.150),(-.070,.60,.145),(.015,-.08,.115),(.015,-.08,.115),46,6,(-.04,.09,.08)),
         (13.2,18.8,(-.130,.68,.185),(-.060,.60,.165),(.020,-.06,.105),(.035,-.05,.095),50,5.6,(.02,.02,.07)),
         (18.8,23.0,(.070,.60,.180),(.060,.55,.170),(.018,-.04,.108),(.018,-.04,.108),54,5.6,(.02,-.015,.08)),
         (23.0,29,(-.020,.56,.150),(-.030,.74,.185),(-.030,-.05,.110),(-.050,-.05,.125),44,6,(-.04,.05,.08))]
    return {"T":P.T,"c":C,"canh":canh,"may":MAY}
