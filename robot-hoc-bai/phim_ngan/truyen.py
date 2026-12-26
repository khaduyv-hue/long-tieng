"""Hai truyện: lanh (người tuyết bị lạnh), tan (người bạn tan mất). Mỗi truyện trả về mảng tư thế từng khung (24 hình/giây)."""
import math,numpy as np; pi=math.pi
def lam(ten,cn):
    T={"lanh":24*24,"tan":27*24}[ten]; cn.T=T; cn.t=t=np.arange(T)/24; cn.LP=False; ss=cn.ss; S=lambda a,b:ss(t,a,b); w=lambda a,b,c,d:S(a,b)*(1-S(c,d)); buoc=lambda *L:np.array([[v for t0,v in L if x>=t0-1e-6][-1] for x in t],float); Z=lambda v=0.:np.full(T,float(v)); bump=cn.bump; spr=cn.spring
    nhay=lambda *cs,d=.32:sum(4*x*(1-x) for c in cs for x in [np.clip((t-c)/d,0,1)])
    C={k:Z() for k in("x","y","rz","pitch","roll","rung","bob","lift","tl","tn","rl","ax","ay","key","glow","mat","ex","ez","chanp","chant")}; C["khan"]=Z(1); tn_=lambda s:np.tile([s*.047,.004,.047],(T,1)).astype(float); C["hp"],C["ht"]=tn_(1),tn_(-1); C["rp"],C["rt"]=np.zeros((T,3)),np.zeros((T,3))
    N={k:Z() for k in("x","y","z","rung","ng","nghieng","rz","tan","dgat","dlac","dx","mux","muy","muz","mun","tay1","tay2","mat","kx","ky","kz","khan","noi","kmo")}; N["sq"]=Z(1); N["co"]=Z(1); N["cmu"]=Z(1); N["dai"]=Z(1); N["hien"]=Z(1)
    L={"x":Z(-.215 if ten=="tan" else -.34),"y":Z(.055),"z":Z(),"lac":Z(),"sang":Z(1)}; R={"T":T,"c":C,"n":N,"d":L}
    def tay(s,go,dich,xoay): k="p" if s>0 else "t"; go=np.asarray(go)[:,None]; C["h"+k]=C["h"+k]*(1-go)+np.asarray(dich,float)*go; C["r"+k]=C["r"+k]*(1-go)+np.asarray(xoay,float)*go
    def toi(wx,wy,wz):                      # điểm ngoài cảnh -> toạ độ của Cót
        dx,dy=wx-C["x"],wy-C["y"]; c,s=np.cos(C["rz"]),np.sin(C["rz"]); return np.column_stack([c*dx+s*dy,-s*dx+c*dy,np.broadcast_to(wz,(T,))])
    chop=lambda *cs:np.max([ss((t-c)*24,-2.5,0)*(1-ss((t-c)*24,1.5,5)) for c in cs],0)
    run=lambda f=5.3:np.sin(2*pi*f*t)*.6+.4*np.sin(2*pi*f*1.63*t+1)
    if ten=="lanh":
        # 0-4 người tuyết run | 4-8.6 quàng khăn cho nó | 8.6-13 tới lượt Cót run | 13-19 nó nhích lại gần | 19-24 chung một cái khăn
        C["x"]=buoc((0,.012),(4,-.018),(8.6,.012)); C["y"]=Z(.19); nx=-.105; N["x"]=Z(nx); N["y"]=Z(.225)
        r1=1-S(6.6,7.2); N["rung"]=.0013*run()*r1; N["nghieng"]=.05*run(4.6)*r1; N["dx"]=.05*run(6.1)*r1; N["mun"]=.05*run(7.)*r1; N["mat"]=np.maximum(chop(1.1,2.3,3.4)*.9,.75*w(7.1,7.4,8.4,8.6))
        # Cót: đang ngắm trời, nghe lạch cạch, nhìn xuống, giật mình
        C["rz"]=.10+.62*S(1.0,1.5)*(t<4)+buoc((0,0),(4,.80),(8.6,.35)); C["tl"]=.16*(1-S(.8,1.2))-.24*S(1.1,1.5)*(t<8.6); C["tn"]=.30*w(.7,1.0,1.2,1.7)+.12*(t<4)*S(1.7,2.); C["lift"]=.010*nhay(1.75); C["rl"]=.20*w(2.3,2.8,3.7,4.)
        C["glow"]=.9*w(3.0,3.2,3.7,4.)
        tay(1,w(3.1,3.6,3.9,4.),np.tile([.024,.026,.104],(T,1)),np.tile([pi/2+.7,0,-.4],(T,1))); tay(-1,w(3.1,3.6,3.9,4.),np.tile([-.024,.026,.104],(T,1)),np.tile([pi/2+.7,0,.4],(T,1)))      # hai tay lên cổ gỡ khăn
        # quàng: vòng khăn ở giữa hai tay hạ xuống cổ người tuyết
        C["khan"]=buoc((0,1),(4,0),(19,1)); N["khan"]=buoc((0,0),(4,1)); hk=1-S(4.7,6.0); mo=1-S(5.75,6.35); N["kmo"]=.36*mo*(t>=4); N["kz"]=.052*hk+.004*np.sin(2*pi*t/1.1)*hk; vx,vy=N["x"]+N["kx"],N["y"]; vz=.043+N["kz"]+.004; go=(t>=4)*(1-S(6.5,7.0)); sr=.80; ox,oy=math.cos(sr)*(.024+.009*mo),math.sin(sr)*(.024+.009*mo)
        tay(1,go,toi(vx+ox*1.,vy+oy*1.-.010,vz),np.tile([pi/2-.25,0,.3],(T,1))); tay(-1,go,toi(vx-ox*1.+.010,vy-oy*1.-.004,vz),np.tile([pi/2-.25,0,-.3],(T,1))); C["pitch"]=-.10*w(3.9,4.,6.4,7.); C["tl"]+=-.05*w(4,4.1,6.6,7.)
        N["sq"]=1-.16*bump(6.05,.12)+.10*bump(6.3,.14)-.10*bump(7.35,.1)-.10*bump(7.85,.1); N["z"]=.012*nhay(7.4,7.9,d=.36); C["rl"]+=.16*w(7.2,7.5,8.3,8.6)
        # Cót lạnh: gió thổi, ôm người run lập cập
        r2=S(9.6,10.2)*(1-S(18.6,19.)); C["rung"]=.0011*run(5.7)*r2; C["roll"]=.022*run(4.9)*r2; C["ay"]=.35*run(6.3)*r2; C["bob"]=-.0035*r2; C["tl"]+=.06*w(8.6,8.8,9.4,9.7)-.12*r2; C["mat"]=np.maximum(chop(.5,2.6,5.2,9.2),.55*w(9.9,10.3,12.2,12.6)+.55*w(13.6,13.9,14.7,14.9)+.55*w(16.,16.2,16.8,17.))
        tay(1,r2,np.tile([-.012,.036,.070],(T,1)),np.tile([pi/2,0,1.3],(T,1))); tay(-1,r2,np.tile([.012,.040,.060],(T,1)),np.tile([pi/2,0,-1.3],(T,1)))
        # quay đi rồi ngoái lại, nó nhích từng nấc
        C["rz"]+=(t>=13)*(-.75)+0; quay=w(14.9,15.15,15.9,16.2)+w(17.1,17.3,18.7,19.); C["tn"]+=1.15*quay+.25*(1-quay)*(-1)*(t>=13)*(t<19); C["tl"]+=-.10*quay
        d1=S(14.1,14.5); d2=S(16.35,16.62); d3=S(16.72,17.0); N["x"]+=.018*d1+.012*d2+.012*d3; N["z"]+=.011*(nhay(14.12,d=.36)+nhay(16.36,16.72,d=.3)); N["sq"]+=-.10*(bump(14.5,.09)+bump(16.66,.07)+bump(17.04,.08)); N["dx"]+=.25*w(13.3,13.6,14.8,14.95)+.25*w(16.1,16.3,17.05,17.15); N["mat"]=np.maximum(N["mat"],chop(15.55,17.75,18.1))
        C["lift"]+=.006*nhay(17.45,d=.26)
        # kết: chung khăn
        e=t>=19; C["x"][e]=.014; C["y"][e]=.185; C["rz"][e]=.12; N["x"][e]=-.058; N["y"][e]=.208; N["khan"][e]=1; N["noi"][e]=1; C["tn"]+=e*.28*S(19.4,20.3); C["rl"]+=e*.26*S(20.,21.2); C["tl"]+=e*(-.18*S(19.4,20.3)); N["nghieng"]+=e*(-.12*S(20.4,21.3)); C["mat"]=np.maximum(C["mat"],.92*S(21.3,21.7)); N["mat"]=np.maximum(N["mat"],.8*S(21.6,21.9)); C["roll"]+=e*.012*np.sin(2*pi*t/3.2); C["glow"]+=e*.8*S(20.8,21.6); tay(-1,e*S(20.,21.),np.tile([-.060,-.006,.062],(T,1)),np.tile([.3,.6,0],(T,1)))
        R["noi"]=((.014,.185),(-.058,.208))
        f=(-.04,.20,.10); R["may"]=[(0,4,(-.17,.70,.135),(-.16,.65,.125),(-.010,.10,.098),(-.016,.10,.095),47,7,f),(4,8.6,(-.20,.55,.115),(-.19,.52,.105),(-.046,.18,.088),(-.052,.18,.084),50,8,(-.09,.22,.07)),(8.6,13,(-.10,.68,.125),(-.09,.62,.130),(-.024,.10,.098),(-.020,.10,.102),45,7,(.01,.2,.12)),(13,19,(-.12,.66,.110),(-.115,.62,.108),(-.012,.10,.094),(-.010,.10,.092),47,7,f),(19,24,(-.10,.56,.100),(-.14,.84,.150),(.004,.10,.092),(.002,-.10,.150),48,7,(-.02,.2,.10))]
        cut=[4,8.6,13,19]
    else:
        # 0-3.6 đội mũ cho bạn mới | 3.6-8 đem đèn tới cho ấm, ngủ quên | 8-13 tan | 13-18 tỉnh dậy, buồn | 18-22 có gì to phía sau | 22-27 bạn khổng lồ vỗ đầu lại
        C["x"]=Z(-.022); C["y"]=Z(.180); C["rz"]=Z(.85); N["x"]=Z(-.092); N["y"]=Z(.232); d=t<3.6
        # tay phải thả nắp chai xuống đầu người tuyết rồi vỗ ba cái
        ha=S(.3,1.0); pt=[1.45,1.95,2.45]; hi=np.ones(T)
        for c in pt: hi=np.minimum(hi,1-ss(t,c-.16,c)*(1-ss(t,c+.08,c+.32)))
        N["muz"]=.030*(1-ha)*d; N["sq"]=1-.12*sum(bump(c+.05,.13) for c in [1.0]+pt)*d; go=d*(1-S(2.75,3.2)); z=np.where(t<1.05,.0885+N["muz"],.0885+.016*hi); tay(1,go,toi(N["x"],N["y"]-.003,z),np.tile([pi/2-.15,0,0],(T,1))); C["pitch"]=-.07*go; C["tl"]=-.20*d; C["rl"]=.10*np.sin(2*pi*t/1.9)*go+.12*d*S(2.9,3.2); C["glow"]=.7*d*S(2.7,3.0); C["lift"]=.010*nhay(3.0,d=.34); N["mat"]=np.maximum(chop(1.2,2.75),0); N["z"]=.008*nhay(3.05,d=.36)
        # đem đèn lồng lại gần
        e=(t>=3.6); C["x"][e]=.030; C["y"][e]=.185; C["rz"][e]=.95; N["x"][e]=-.112; ha=S(3.7,4.7); lx,ly=-.052,.158; L["x"]=np.where(e,lx,-.215); L["y"]=np.where(e,ly,.055); L["z"]=.030*(1-ha)*e; L["lac"]=.10*np.sin(2*pi*t/.9)*(1-S(4.7,5.4))*e; L["sang"]=1+.9*e*S(4.5,5.2); L["sang"]*=1+.06*np.sin(2*pi*3.1*t)+.04*np.sin(2*pi*5.3*t+1)
        tay(1,e*(1-S(4.9,5.4)),toi(L["x"],L["y"]-.004,L["z"]+.122),np.tile([.35,0,0],(T,1))); C["pitch"]+=-.06*e*(1-S(4.8,5.3)); C["tl"]+=-.16*w(3.6,3.7,5.2,5.6); C["rl"]+=.16*w(5.4,5.8,6.3,6.7); N["mat"]=np.maximum(N["mat"],.7*w(5.3,5.6,6.6,6.8)); N["dlac"]=.10*w(5.3,5.7,6.8,7.2)
        ngu=S(6.5,7.4)*(1-S(13.5,13.7)); C["mat"]=np.maximum(chop(.8,4.4,5.9),.96*ngu); C["tl"]+=-.30*ngu*(1+.12*np.sin(2*pi*t/2.6)); C["bob"]=-.003*ngu+.0010*np.sin(2*pi*t/2.6)*ngu; C["rl"]+=.13*ngu; C["mat"]=np.maximum(C["mat"],.6*w(6.2,6.4,6.45,6.6))
        # tan
        N["tan"]=np.where(t<18,S(8.7,12.2)*.35+S(9.6,12.4)*.65,0); N["mat"]=np.maximum(N["mat"],chop(8.4,8.9)); N["dgat"]+=.10*w(8.5,9.,18,18.1); N["dlac"]+=.10*np.sin(2*pi*t/1.4)*w(8.7,9.,10.5,11.5)
        # tỉnh dậy: ngơ ngác, tìm, rồi gục đầu
        g=(t>=13)&(t<18); C["lift"]+=.012*nhay(14.0,d=.30); C["tl"]+=g*(-.20*S(13.7,13.9)-.26*S(16.,16.9)); C["tn"]+=g*(-.75*w(14.5,14.75,15.1,15.35)+.55*w(15.2,15.45,15.7,16.)); C["ay"]+=.5*np.sin(2*pi*4*t)*np.exp(-np.maximum(0,t-14.)*2.5)*(t>14)*g; C["mat"]=np.maximum(C["mat"],g*(.42*S(16.2,16.9))+0); C["mat"]=np.maximum(C["mat"],chop(14.6,15.3)); C["bob"]+=-.004*g*S(16.,16.9); C["pitch"]+=-.06*g*S(16.,16.9); C["glow"]-=.15*g*S(16.,16.9)
        # hôm sau: ngủ đứng, sau lưng có gì to; quay lại
        k=t>=18; C["x"][k]=np.where(t[k]<20.9,-.030,-.048); C["y"][k]=.215; C["rz"]=np.where(k,.05+.95*S(20.6,21.3),C["rz"]); C["mat"]=np.where(k,np.maximum(.96*(1-S(19.4,19.6)),chop(20.2,22.7,26.2)),C["mat"]); C["tl"]=np.where(k,-.30*(1-S(19.4,19.8))+.10*w(19.9,20.1,20.4,20.6)+.52*S(20.9,21.5)-.34*S(24.3,24.7),C["tl"]); C["tn"]=np.where(k,.85*S(20.3,20.8)-.25*S(20.9,21.4),C["tn"]); C["rl"]=np.where(k,.10*(1-S(19.4,19.7))+.14*S(25.7,26.2),C["rl"]); C["pitch"]=np.where(k,.0,C["pitch"]); C["lift"]+=.012*nhay(21.45,d=.3)+.010*k*nhay(26.0,26.4,d=.34)
        N["co"]=np.where(k,4.6,1); N["x"]=np.where(k,-.235,N["x"]); N["y"]=np.where(k,.105,N["y"]); N["cmu"]=np.where(k,.42,1); N["muz"]=np.where(k,.0022,N["muz"]); N["rz"]=np.where(k,-.55,0); N["mat"]=np.where(k,chop(22.6,23.2,25.7),N["mat"]); L["x"]=np.where(k,.42,L["x"]); L["y"]=np.where(k,-.25,L["y"]); N["dgat"]=np.where(k,-.10*S(23.2,23.9),N["dgat"]); N["dlac"]=np.where(k,.0+.16*S(23.2,23.9),N["dlac"]); N["nghieng"]=np.where(k,.10*S(23.2,24.),N["nghieng"]); N["sq"]=np.where(k,1.,N["sq"])
        vo=[24.55,25.05,25.55]; ho=np.ones(T)
        for c in vo: ho=np.minimum(ho,1-ss(t,c-.18,c)*(1-ss(t,c+.08,c+.34)))
        N["dai"]=np.where(k,1.75,1); N["tay1"]=np.where(k,np.where(t<20.9,-.12,.85-1.03*S(23.3,24.2)+.30*(1-ho)+.55*S(26.0,26.6)),0); C["bob"]+=-.0035*k*sum(bump(c+.05,.14) for c in vo); C["glow"]+=.9*k*S(25.8,26.2)
        f=(-.06,.21,.10); m=(-.09,.24,.05); R["may"]=[(0,3.6,(-.21,.58,.120),(-.20,.54,.112),(-.044,.17,.084),(-.046,.17,.084),50,8,m),(3.6,8,(-.16,.70,.135),(-.155,.66,.125),(-.024,.10,.094),(-.026,.10,.092),45,7,f),(8,13,(-.17,.52,.075),(-.165,.47,.065),(-.066,.20,.066),(-.072,.20,.054),48,8,(-.10,.23,.04)),(13,18,(-.15,.66,.130),(-.14,.60,.140),(-.026,.10,.088),(-.018,.10,.092),45,7,(.02,.18,.12)),(18,20.9,(-.06,.60,.115),(-.065,.56,.115),(-.045,.10,.105),(-.050,.10,.105),50,5,(-.03,.23,.13)),(20.9,27,(-.23,1.08,.080),(-.22,1.01,.095),(-.135,.10,.190),(-.130,.10,.192),45,7,(-.03,.22,.13))]
        cut=[3.6,8,13,18]
    # làm mềm bằng lò xo từng đoạn, không để dư chấn băng qua chỗ cắt cảnh
    for k,fq,z in (("tl",2.4,.62),("tn",2.6,.7),("rl",2.2,.6)):
        x=C[k].copy(); o=np.empty(T); ds=[0,*[int(c*24) for c in cut],T]
        for a,b in zip(ds,ds[1:]): cn.T=b-a; o[a:b]=cn.spring(x[a:b],fq,z)
        C[k]=o
    cn.T=T; C["key"]=-.5*t; return R
