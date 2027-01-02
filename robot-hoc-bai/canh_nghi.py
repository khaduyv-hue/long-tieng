"""Cảnh nghỉ của Cót: vuonvai, daycot, ngamtuyet, dibo. Mỗi cảnh 192 khung (8 giây). Chân tay ống mềm tính lại theo từng tư thế."""
import bpy,math,json,numpy as np; from mathutils import Vector as V, Euler, Matrix as M
T=192; FPS=24; fr=np.arange(T); t=fr/FPS; pi=math.pi
ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
LP=False     # cảnh lặp vòng: lò xo chạy trước 2 vòng để khung cuối nối êm vào khung đầu
def spring(tg,f,z):
    tg=np.broadcast_to(np.asarray(tg,float),(T,)); w=2*pi*f; x=tg[0]; v=0.; o=np.zeros(T)
    for k in range(T*8*(3 if LP else 1)): i=k//8%T; a=w*w*(tg[i]-x)-2*z*w*v; v+=a/(FPS*8); x+=v/(FPS*8); o[i]=x
    return o
def bump(c,w): return ss(t,c-w,c)*(1-ss(t,c,c+w))
def hv(a,b,c,d,r,k=18,m=20):
    a,b,c,d=(np.array(q,float) for q in (a,b,c,d)); u=np.linspace(0,1,60)[:,None]; P=a*(1-u)**3+b*3*u*(1-u)**2+c*3*u*u*(1-u)+d*u**3; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; K=k*6; s=np.linspace(0,L[-1],K+1); Q=np.column_stack([np.interp(s,L,P[:,i]) for i in range(3)]); Tn=np.gradient(Q,axis=0); Tn/=np.linalg.norm(Tn,axis=1,keepdims=True); n=np.array([.12,1.,.05]); an=2*pi*np.arange(m)/m; o=[]
    for i in range(K+1): n=n-Tn[i]*(n@Tn[i]); n/=np.linalg.norm(n); q=np.cross(Tn[i],n); rr=r*(1-.20*(.5+.5*math.cos(2*pi*i/6))**2); o.append(Q[i]+rr*(np.cos(an)[:,None]*n+np.sin(an)[:,None]*q))
    return np.vstack(o)
# ======== TIỆM SỬA ĐỒNG HỒ: Cót đứng bên phải hình của đồng hồ, lấy linh kiện ở bên trái rồi lùi về chỗ lắp (chi tiết: tiem_dong_ho/GHI_CHU_B.md)
NGON={("quaylac",-1):((-.0036,.0072),(.0036,.0072),(0,-.0050)),("quaylac",1):((-.0035,.0032),(.0040,.0032),(0,-.0035)),("kim",-1):((-.0043,.0046),(.0043,.0046),(.0043,-.0048))}      # độ mở ba ngón theo món đang cầm
DH=("banhrang","matso","kim","quaylac","ngamdh","vui")
LAP={"banhrang":(-.300,-.030,.165),"matso":(-.300,-.010,.165),"kim":(-.300,-.006,.165),"quaylac":(-.300,-.020,.090),"chia":(-.300,-.004,.135)}
ROI={"banhrang":(-.200,.045,.030),"matso":(-.155,.015,.064),"kim":(-.150,.060,.012),"quaylac":(-.118,.040,.075),"chia":(-.130,.090,.012)}
MAY=(.05,.71,.18)      # máy quay, để Cót biết nhìn về đâu
def _khoi(p,c,r,e,ez):                             # khoảng cách gần đúng tới khối tròn vuông (âm = lọt vào)
    p=p-np.array(c,float); a=np.abs(p)/np.array(r,float)+1e-9; k=((a[...,0]**e+a[...,1]**e)**(ez/e)+a[...,2]**ez)**(1/ez); return np.linalg.norm(p,axis=-1)*(1-1/k)
def ho(P,f,KT,RH):                                 # độ hở của các điểm P (toạ độ thân, z từ chân) tới thân + tạp dề, khăn, đầu + mũ, đồng hồ
    pB,RB=KT[f]; q=(P-[0,0,.146])@RH[f]; W=pB+(P-[0,0,.042])@RB.T; x,y,z=W[...,0]+.3,W[...,1],W[...,2]
    d=[_khoi(P,(0,.002,.0705),(.0335,.0325,.036),2.9,2.5),_khoi(P,(0,.002,.047),(.0330,.0340,.022),4.,4.),_khoi(P,(0,.003,.106),(.0235,.0255,.0095),2.,2.),_khoi(q,(0,0,0),(.0425,.0415,.0325),4.2,3.6),_khoi(q,(0,0,-.001),(.0515,.017,.017),2.,2.),_khoi(q,(0,-.001,.028),(.0510,.0440,.0160),4.,3.),_khoi(q,(0,.030,.0190),(.037,.0215,.0055),3.,2.)]
    v=y+.0055; mo=(np.hypot(x,z-.165)<.050)|((np.abs(x)<.045)&(z>.032)&(z<.080)); d.append(np.where((np.abs(x)<.097)&(z<.268)&~mo,v,.1)); return np.min(d,axis=0)
def lam_dh(name):
    A=np.array; Z=np.zeros; D2=math.radians; PZ=.042; I=np.eye(3)
    nz=lambda v:A(v,float)/np.linalg.norm(v)
    rot=lambda ax,a:np.array(M.Rotation(a,3,ax)); Ry=lambda a:rot("Y",a)
    mem=lambda k:t if k is None else k
    ev={}; q=dict(rl=Z(T),ex=Z(T),ez=Z(T),bl=Z(T),key=Z(T),glow=Z(T),lift=Z(T),bob=Z(T),pitch=Z(T),roll=Z(T)); base=Z((T,3)); rz=Z(T); fpitch={1:Z(T),-1:Z(T)}; foot={1:Z((T,3)),-1:Z((T,3))}; frz={1:Z(T),-1:Z(T)}; ev["buoc"]=[]
    def dung(x,y,th): base[:]=(x,y,0); rz[:]=th; [foot[s].__setitem__(slice(None),cho(s,x,y,th)) or frz[s].__setitem__(slice(None),th) for s in (1,-1)]
    cho=lambda s,x,y,th:A([x,y,0])+rot("Z",th)@A([s*.0165,.001,0])
    def buoc(t0,t1,x,y,th,n,s0,cao=.010):            # đi n bước tới (x,y,th), chân đặt xuống là đứng yên
        i0=int(round(t0*FPS)); a=A([*base[-1,:2],rz[-1]]); b=A([x,y,th]); per=(t1-t0)/n; u=lambda x_:float(np.interp(x_,g_,e_)); g_=np.linspace(t0-.12,t1+.12,200); v=ss(g_,t0-.12,t0+per*1.0)*(1-ss(g_,t1-per*1.0,t1+.12)); e_=np.cumsum(v); e_=(e_-e_[0])/(e_[-1]-e_[0])
        for f in range(T):
            if t[f]>=t0-.12: k=a+(b-a)*u(t[f]); base[f,:2]=k[:2]; rz[f]=k[2]
        s=s0
        for i in range(n):
            ta,tb=t0+i*per,t0+(i+1)*per; k=a+(b-a)*(1. if i>=n-2 else u(tb+per*.5)); p1=cho(s,*k); p0=foot[s][-1].copy(); r0=frz[s][-1]; e=ss(t,ta+.02,tb); h=np.sin(pi*np.clip((t-ta-.02)/(tb-ta-.02),0,1)); foot[s]=np.where((t>=ta)[:,None],p0+(p1-p0)*e[:,None]+A([0,0,cao])*h[:,None],foot[s]); frz[s]=np.where(t>=ta,r0+(k[2]-r0)*e,frz[s]); fpitch[s]+=-.16*np.sin(pi*np.clip((t-ta)/(tb-ta),0,1))
            q["roll"]+=s*.050*h; q["bob"]+=.0022*h-.0010*bump(tb,.10); ev["buoc"].append(round(tb,2)); s=-s
    def than(ks,k):                                   # đường gãy êm: ks=[(giây, giá trị)]
        o=np.full(T,float(ks[0][1]))
        for (ta,a),(tb,b) in zip(ks,ks[1:]): o+=(b-a)*ss(t,ta,tb)
        q[k]=q[k]+o
    def nhon(ks): fp=np.zeros(T); [fp.__iadd__((b-a)*ss(t,ta,tb)) for (ta,a),(tb,b) in zip(ks,ks[1:])]; q["bob"]+=.0085*fp; [fpitch[s].__iadd__(-.36*fp) for s in (1,-1)]     # nhón chân 0..1
    def khung_than(): return [(base[f]+A([0,0,PZ+q["bob"][f]+q["lift"][f]]),np.array(Euler((q["pitch"][f],q["roll"][f],rz[f])).to_matrix())) for f in range(T)]
    def sl(Ra,Rb,e):
        a,b=M(Ra).to_quaternion(),M(Rb).to_quaternion()
        if a.dot(b)<0: b.negate()
        return np.array(a.slerp(b,e).to_matrix())
    def duong(ne,s=0):                                    # ne=[(đến, rời, hàm(f)->(p,R), vòng cung khi tới)]
        P=Z((T,3)); R=Z((T,3,3))
        for f in range(T):
            x=t[f]; i=max([k for k,n in enumerate(ne) if x>=n[0]] or [0]); p,r=ne[i][2](f)
            if i+1<len(ne) and x>ne[i][1]:
                a=ne[i][1]; b=ne[i+1][0]; w=(x-a)/(b-a); e=float(w*w*w*(w*(6*w-15)+10)); p2,r2=ne[i+1][2](f); arc=A(ne[i+1][3] if len(ne[i+1])>3 else (0,0,0),float); p=p*(1-e)+p2*e+arc*math.sin(pi*e)**2 if not s else p*(1-e)+p2*e+KT[f][1]@(arc*[s,1,1])*math.sin(pi*e)**2; r=sl(r,r2,e)
            P[f]=p; R[f]=r
        return P,R
    CT=lambda f:(KT[f][0],KT[f][1]); td=lambda f,p:KT[f][0]+KT[f][1]@(A(p,float)-[0,0,PZ])       # điểm theo thân -> bàn
    nghi=lambda s,dx=0,dy=0,dz=0:(lambda f:(td(f,(s*(.047+dx),.004+dy,.047+dz)),KT[f][1]))
    def huong(d,n): z=-nz(d); y=nz(A(n,float)-z*(A(n)@z)); return np.column_stack([np.cross(y,z),y,z])       # ngón chỉ theo d, hai ngón trước về phía n
    def gan(vt,off,R): return lambda f:(VT[vt][0][f]+VT[vt][1][f]@A(off(f) if callable(off) else off,float),VT[vt][1][f]@(R(f) if callable(R) else R))      # tay dính cứng vào món
    VT={}; tinh=lambda p,R=I:(lambda f:(A(p,float),R))
    def vanh(vt,r,go,ho=0.,xo=0.):                    # kẹp vành tròn: go(f)= góc (độ) trong mặt món, xo(f)= tay chếch so với hướng tâm, ho = hở ra
        def fn(f):
            a=D2(gt(go,f)); b_=a+pi+D2(gt(xo,f)); ra=A([math.cos(a),0,math.sin(a)]); d=A([math.cos(b_),0,math.sin(b_)]); off=ra*(r+ho*.25)-d*(.0110+.0040*abs(gt(xo,f))/48+ho*.8)+A([0,.0005,0]); return VT[vt][0][f]+VT[vt][1][f]@off,VT[vt][1][f]@huong(d,(0,1,0))
        return fn
    gt=lambda v,f:v(f) if callable(v) else v
    nut=lambda vt,y,ho=0.,tw=0.,dx=0.,dz=0.,d=(0,-1,0):gan(vt,lambda f:A([dx,0,dz])-nz(gt(d,f))*(y+ho),lambda f:Ry(gt(tw,f))@huong(gt(d,f),(0,0,1)))      # ba đầu ngón chụm vào núm từ phía trước
    mg=lambda fw,z_,dy=-.020:(lambda f:(A([base[f,0]+fw,base[f,1]+dy,td(f,(0,.05,z_))[2]]),R_[0](f)))      # bưng món trước ngực, mặt món luôn cách mặt đồng hồ
    nhin=[]                                           # [(giây, điểm nhìn, thời gian quay)]
    R_=[None]; HP={};HR={};GI={}      # GI: khoảng giây tay đang chạm món
    def xong(blinks,sau=0.):
        for s in (1,-1):
            foot[s][:,2]+=q["lift"]; P,R=HP[s]; HR[s]=np.array([KT[f][1].T@R[f] for f in range(T)]); HP[s]=np.array([KT[f][1].T@(P[f]-KT[f][0])+[0,0,PZ] for f in range(T)])
        ya=Z(T); xa=Z(T); W_=[]
        for i,(g0,di,du) in enumerate(nhin):
            y=Z(T);x=Z(T)
            for f in range(T):
                p=A(di(f) if callable(di) else di,float); v=KT[f][1].T@(p-KT[f][0]-KT[f][1]@A([0,0,.104])); y[f]=math.atan2(-v[0],v[1]); x[f]=math.atan2(v[2],math.hypot(v[0],v[1]))
            y=np.clip((y+pi)%(2*pi)-pi,-1.05,1.05); x=np.clip(x,-.42,.22); e=ss(t,g0,g0+du) if i else 1.; ya=ya*(1-e)+y*e; xa=xa*(1-e)+x*e
        tn=np.clip(ya+q.pop("tn_",0.),-1.12,1.12); tl=xa+q.pop("tl_",0.); RH=[np.array(Euler(v).to_matrix()) for v in zip(spring(tl,2.4,.62),spring(q["rl"],2.2,.6),spring(tn,2.6,.7))]; cui={}
        gs=lambda X,sg:(lambda k:np.column_stack([np.convolve(np.pad(X[:,i],24,mode="wrap" if LP else "edge"),k/k.sum(),"same")[24:-24] for i in range(3)]))(np.exp(-.5*(np.arange(-24,25)/sg)**2))
        for s in (1,-1):
            tu=np.ones(T)                                    # 1 = tay rảnh, được phép né; 0 = đang chạm món
            for u0,u1 in GI.get(s,()): tu=np.minimum(tu,1-ss(t,u0-.16,u0)*(1-ss(t,u1,u1+.16)))
            cq=A([[0,0,.0125],[0,0,.004],[0,0,-.003],[-.004,.0055,-.010],[.004,.0055,-.010],[0,-.0065,-.010],[-.0035,.0045,-.015],[.004,.0045,-.015],[0,-.0055,-.015]]); br=A([.0070,.0085,.0082]+[.0032]*3+[.0025]*3)+.0025
            for _ in range(6):
                dy=Z((T,3))
                for f in range(T):
                    if tu[f]<.02: continue
                    p=HP[s][f].copy(); Rr=HR[s][f]
                    for _i in range(12):
                        g_=lambda p:float(np.min(ho(p+cq@Rr.T,f,KT,RH)-br)); h0=g_(p)
                        if h0>=0: break
                        G_=A([(g_(p+1e-4*v)-h0)/1e-4 for v in np.eye(3)]); n_=np.linalg.norm(G_); p=p+(G_/n_ if n_>.1 else A([s,0,0]))*min(.004,-h0*1.05+2e-4)
                    dy[f]=p-HP[s][f]
                if np.abs(dy).max()<4e-4: break
                HP[s]=HP[s]+gs(dy*1.10,2.4)*tu[:,None]
            L0=A([[a_,b_,c_] for a_ in (0,.007,.014,.021,.028) for b_ in (-.012,-.004,.004,.012,.020) for c_ in (-.020,-.012,-.004,.004)]); u=np.linspace(0,1,26)[:,None]; Bz=[(1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3]; C0=Z((T,len(L0)))
            for f in range(T):
                Rr=HR[s][f]; a_=A([s*.0325,0,.087]); d_=HP[s][f]+Rr@[0,-.0005,.011]; e_=L0*[s,1,1]; b_=a_+[s*.016,0,-.004]+(d_-a_)*.12+e_; c_=d_+Rr@[0,0,.017]+e_*.45; Q=a_*Bz[0][None]+b_[:,None]*Bz[1][None]+c_[:,None]*Bz[2][None]+d_*Bz[3][None]
                nhe=np.clip((np.linalg.norm(Q-a_,axis=-1)-.008)/.008,0,1); h_=np.where(nhe>0,ho(Q,f,KT,RH)-(.0086 if name=='matso' else .0072),.1)*1.; C0[f]=(np.clip(-h_,0,None)*nhe).max(1)*900+(np.clip(-h_,0,None)*nhe).sum(1)*60+(np.linalg.norm(L0-[.006,.002,-.004],axis=1)/.02)**2*.35+np.linalg.norm(np.diff(Q,axis=1),axis=-1).sum(1)*6
            D_=np.linalg.norm(L0[:,None]-L0[None],axis=-1); D_=(D_/.008)**2*.55; V_=C0[0]; vt=[]
            for f in range(1,T): m_=V_[:,None]+D_; j=m_.argmin(0); vt.append(j); V_=m_[j,np.arange(len(L0))]+C0[f]
            j=int(V_.argmin()); o=[j]
            for k_ in vt[::-1]: j=k_[j]; o.append(j)
            cui[s]=gs(L0[o[::-1]],2.5)*[s,1,1]
        q.update(base=base,rz=rz,foot=foot,frz=frz,fpitch=fpitch,hp=HP,HR=HR,tn=tn,tl=tl,cui=cui,blinks=blinks,ev=ev,vat={"CAM_"+k:v for k,v in VT.items()}); return q
    gat=lambda cs,a:-a*sum(bump(c,.17) for c in cs)
    dst=lambda p,th,fw,la:(p[0]+fw*math.sin(th)-la*math.cos(th),p[1]-fw*math.cos(th)-la*math.sin(th),th)      # chỗ đứng để điểm p nằm trước ngực fw, lệch la
    LA,RO=LAP.get(name),ROI.get(name)
    CUOI=(-.392,.078,D2(-50))                          # chỗ lùi về cuối cảnh
    TH=D2(-150)
    if name=="banhrang":
        r=.0275; dung(-.296,.060,D2(-92)); buoc(1.75,3.15,-.366,.0570,D2(-168),4,-1); buoc(5.72,6.90,*CUOI,3,1)
        than([(0,0),(.25,0),(1.0,-.0078),(1.15,-.0078),(1.75,0)],"bob"); than([(0,0),(.2,.03),(1.0,-.18),(1.15,-.18),(1.8,.03),(3.1,.02),(3.8,-.03),(4.6,-.05),(4.98,-.09),(5.4,-.09),(5.95,.02),(6.6,0)],"pitch"); nhon([(0,0),(3.1,0),(3.6,.9),(5.45,.9),(5.85,0)])
        KT=khung_than(); tq=5.10; w=300*ss(t,tq,tq+.30)*(1-np.clip((t-tq-.30)/1.75,0,1))**1.25; w=np.cumsum(w); w=w/w[-1]*300; k_=int((tq+.30)*FPS); wt=w.copy(); wt[k_:]=w[k_]+(w[k_]-w[k_-1])*FPS*.10*(1-np.exp(-(t[k_:]-t[k_])/.10)); quay=-60*ss(t,1.3,3.2); wt=quay-wt; quay=quay-w      # tới chỗ lắp thì khẩy cho quay, cả chuyến vừa trọn 360 độ
        R=lambda f:Ry(D2(quay[f])); g=lambda p:(lambda f:(A(p),R(f))); x,y,z=LA; g1=lambda f:118.; x1=lambda f:-4.; x2=lambda f:-62.*(1-ss(t[f],1.5,3.4)); g2=lambda f:188.+16*ss(t[f],1.4,3.6); GI.update({1:[(1.1,2.75)],-1:[(1.05,4.06),(4.66,5.38)]})
        R_[0]=R; VT[name]=duong([(0,1.25,g(RO)),(1.42,1.43,g((RO[0]-.002,RO[1]+.002,RO[2]+.013))),(1.95,2.6,mg(.094,.088),(0,.010,.012)),(3.62,3.68,g((x,.012,z))),(4.02,4.60,g((x,-.006,z))),(4.98,9,g(LA))])
        cham=lambda ho:(lambda f:(VT[name][0][f]+Ry(D2(wt[f]+60))@(.0190*A([math.cos(D2(238)),0,math.sin(D2(238))]))-nz((.10,-.94,.30))*(.0202+ho),Ry(D2(wt[f]+60)*.6)@huong((.10,-.94,.30),(0,0,1))))
        HP[1]=duong([(0,.25,nghi(1)),(.95,.97,vanh(name,r,g1,.012,x1),(.014,0,.012)),(1.1,2.75,vanh(name,r,g1,0,x1)),(3.06,3.07,vanh(name,r,g1,.022,x1)),(3.95,9,nghi(1),(.016,.004,0))],1)
        HP[-1]=duong([(0,.2,nghi(-1)),(.9,.92,vanh(name,r,g2,.015,x2),(.022,.014,.010)),(1.05,4.06,vanh(name,r,g2,0,x2)),(4.22,4.23,vanh(name,r,g2,.016,x2)),(4.56,4.57,cham(.008),(.006,-.004,0)),(4.66,5.38,cham(0)),(5.58,5.59,cham(.016)),(6.65,9,nghi(-1),(.018,.004,0))],-1)
        nhin[:]=[(0,RO,1),(1.2,lambda f:VT[name][0][f],.5),(1.75,MAY,.55),(2.85,lambda f:VT[name][0][f],.6),(5.2,LA,.4),(5.85,MAY,.85)]; q["tn_"]=.55*(1-ss(t,2.8,3.4)); q["tl_"]=gat((7.1,7.5),.16); q["glow"]+=.7*ss(t,5.2,5.9); q["rl"]+=.08*ss(t,6.6,7.0)
        ev.update(cam=[1.08],lay=[1.28],dat=[4.02],day=[4.98],quay=[5.10,7.0],gat=[7.1,7.5]); return xong([.5,2.2,4.3,6.4,7.75])
    if name=="matso":
        r=.0605; dung(-.281,.061,D2(-112)); buoc(1.85,3.25,-.3620,.0665,D2(-168),4,-1); buoc(6.30,7.40,*CUOI,3,1)
        than([(0,0),(.25,0),(1.0,-.0045),(1.2,-.0045),(1.8,0)],"bob"); than([(0,0),(.2,.03),(1.0,-.05),(1.2,-.05),(1.8,.07),(3.1,.07),(4.0,.05),(4.8,-.02),(6.2,-.02),(6.5,.03),(7.1,0)],"pitch")
        KT=khung_than(); x,y,z=LA; ng=5*ss(t,1.5,2.4)*np.cos(1.6*(t-2.0))*(1-ss(t,3.2,3.7))+6*ss(t,3.0,3.6)-9*ss(t,4.88,5.06)+3*ss(t,5.08,5.2); R=lambda f:Ry(D2(ng[f])); g=lambda p:(lambda f:(A(p),R(f)))
        R_[0]=R; VT[name]=duong([(0,1.3,g(RO)),(1.58,1.59,g((RO[0]-.002,RO[1]+.001,RO[2]+.024))),(2.15,2.6,mg(.124,.100,-.037),(0,.0,.016)),(3.22,3.23,g((x+.004,.015,.122))),(3.76,3.80,g((x,.015,z))),(4.0,4.52,g((x,.0065,z))),(4.86,9,g(LA))])
        x1=lambda f:-25.*(1-ss(t[f],1.5,2.8)); x2=lambda f:-48.*(1-ss(t[f],1.5,2.8)); c1=lambda f:160+16*ss(t[f],1.5,2.3)+51*ss(t[f],2.3,3.1); c2=lambda f:184+22*ss(t[f],1.4,2.3)+58*ss(t[f],2.3,3.2); dm=(.15,-.80,.58); an=lambda go,ho:(lambda f:(VT[name][0][f]+.0490*A([math.cos(D2(go)),0,math.sin(D2(go))])+A([0,.0011,0])-nz(dm)*(.0236+ho),huong(dm,(0,.58,.80))))
        HP[1]=duong([(0,.25,nghi(1)),(1.0,1.02,vanh(name,r,c1,.012,x1),(.010,.004,.042)),(1.16,4.02,vanh(name,r,c1,0,x1)),(4.18,4.19,vanh(name,r,c1,.014,x1)),(4.42,4.43,an(228,.005),(.004,-.002,-.002)),(4.50,5.22,an(228,0)),(5.38,5.39,an(228,.014)),(6.3,9,nghi(1),(.018,.004,0))],1)
        w1=2*pi*1.55*(t-5.42); am=ss(t,5.40,5.62)*(1-ss(t,6.32,6.48)); gl=lambda f:D2(276-36*ss(t[f],5.40,6.40)); GI.update({1:[(1.16,4.02),(4.50,5.22)],-1:[(1.10,4.54),(5.42,6.46)]}); lau=lambda f:A([x,0,z])+.0475*A([math.cos(gl(f)),0,math.sin(gl(f))])+.0085*am[f]*A([math.cos(w1[f]),0,math.sin(w1[f])])
        ap=lambda ho:(lambda f:(lau(f)+A([0,.0034+ho,0]),huong((.42+.10*am[f]*math.sin(w1[f]),0,.9),(0,1,0))))
        HP[-1]=duong([(0,.2,nghi(-1)),(.95,.97,vanh(name,r,c2,.014,x2),(.014,0,.008)),(1.10,4.54,vanh(name,r,c2,0,x2)),(4.72,4.73,vanh(name,r,c2,.016,x2)),(5.28,5.29,ap(.013),(.002,-.004,0)),(5.42,6.46,ap(0)),(6.62,6.63,ap(.016)),(7.6,9,nghi(-1),(.020,.002,0))],-1)
        nhin[:]=[(0,RO,1),(1.3,lambda f:VT[name][0][f],.5),(1.85,MAY,.55),(2.95,lambda f:VT[name][0][f],.6),(5.1,lau,.4),(6.4,MAY,.85)]; q["tn_"]=.62*(1-ss(t,2.9,3.5)); q["tl_"]=gat((7.62,),.12); q["rl"]+=.13*ss(t,6.9,7.4)-.05*ss(t,4.9,5.3)*(1-ss(t,6.3,6.7)); q["glow"]+=.7*ss(t,6.5,7.2)
        ev.update(cam=[1.12],lay=[1.32],dat=[4.0],day=[4.86],chinh=[4.95,5.18],lau=[5.42,6.05,6.46]); return xong([.5,2.4,4.05,6.65,7.8])
    if name=="kim":
        dung(-.209,.086,D2(-98)); buoc(1.55,3.10,-.3765,.0540,D2(-168),5,-1,.015); buoc(5.45,6.75,*CUOI,3,1)
        than([(0,0),(.25,0),(.95,-.0080),(1.1,-.0080),(1.65,0)],"bob"); than([(0,0),(.2,.03),(.95,-.22),(1.1,-.22),(1.7,.02),(3.0,0),(3.8,-.03),(5.0,-.03),(5.5,.02),(6.4,0),(6.7,.05),(7.8,.05)],"pitch"); nhon([(0,0),(3.1,0),(3.6,1),(5.10,1),(5.55,0),(6.75,0),(6.93,.7),(7.11,0),(7.29,.7),(7.47,0)])
        KT=khung_than(); x,y,z=LA; ng=-6*ss(t,1.4,1.9)+5*np.sin(2*pi*(t-1.7)/1.1)*ss(t,1.7,2.0)*(1-ss(t,2.8,3.2))+16*ss(t,3.0,3.6)-16*ss(t,4.35,4.62)+6*ss(t,4.72,4.92); R=lambda f:Ry(D2(ng[f])); g=lambda p:(lambda f:(A(p),R(f)))
        R_[0]=R; VT[name]=duong([(0,1.18,g(RO)),(1.40,1.41,g((RO[0]-.001,RO[1]+.001,RO[2]+.014))),(1.95,2.55,mg(.076,.088,-.004),(0,.004,.010)),(3.70,3.82,g((x,.014,z))),(4.22,9,g(LA))])
        h_=lambda f:A([.35,-.65,-.68])*(1-ss(t[f],1.3,3.0))+A([.16,-.93,.30])*ss(t[f],1.3,3.0)
        GI.update({-1:[(1.05,5.02)]}); kg=lambda ho:nut(name,.0188,ho,0.,dz=.0012,d=h_)
        HP[-1]=duong([(0,.2,nghi(-1)),(.88,.90,kg(.016),(.016,.006,.008)),(1.05,5.02,kg(0)),(5.20,5.21,kg(.016)),(6.0,9,nghi(-1),(.018,.004,0))],-1)
        HP[1]=duong([(0,.3,nghi(1)),(1.1,1.3,nghi(1,.012,-.012,.010)),(2.0,3.2,nghi(1,.002,.004,.004)),(3.9,5.0,nghi(1,.010,-.006,.014)),(5.7,9,nghi(1))],1)
        nhin[:]=[(0,RO,1),(1.2,lambda f:VT[name][0][f],.5),(1.65,MAY,.55),(2.75,lambda f:VT[name][0][f],.6),(5.55,MAY,.9)]; q["tn_"]=.60*(1-ss(t,2.8,3.4)); q["tl_"]=.07*ss(t,6.3,6.8)-.04*ss(t,3.5,4.0)*(1-ss(t,5.0,5.4)); q["rl"]+=-.10*ss(t,3.7,4.2)*(1-ss(t,5.0,5.5))+.10*ss(t,6.4,6.9); q["glow"]+=.8*ss(t,5.6,6.5)
        ev.update(cam=[1.05],lay=[1.20],dat=[4.22],chinh=[4.45,4.82],nhon=[6.93,7.29]); return xong([.45,2.3,3.55,5.5,7.65])
    if name=="quaylac":       # tay xa máy cầm quả lắc, tay gần máy cầm chìa
        dung(-.198,.088,D2(-98)); buoc(1.50,2.95,-.351,.0590,TH,5,-1); buoc(3.74,4.18,-.372,.0555,D2(-164),2,1); buoc(6.35,7.10,-.392,.078,D2(-62),2,1)
        than([(0,0),(.25,0),(.95,-.0080),(1.1,-.0080),(1.6,0)],"bob"); than([(0,0),(.2,.03),(.95,-.20),(1.1,-.20),(1.6,.02),(2.9,0),(3.25,-.05),(3.6,-.05),(4.1,-.03),(6.0,-.03),(6.6,.09),(7.3,.06),(7.9,.06)],"pitch")
        KT=khung_than(); vx=np.gradient(base[:,0])*FPS; ts=6.0; lac=spring(-.45*vx,2.0,.12)*ss(t,1.5,1.9)*(1-ss(t,2.8,3.1))-D2(33)*ss(t,2.75,3.10)*(1-ss(t,3.34,3.56))+D2(11)*np.sin(2*pi*fr/48)*np.where(t<ts,0,1-np.exp(-(t-ts)/.55)); x,y,z=LAP["quaylac"]; R=lambda f:Ry(lac[f]); g=lambda p:(lambda f:(A(p),R(f)))
        R_[0]=R; VT["quaylac"]=duong([(0,1.12,g(RO)),(1.24,1.25,g((RO[0],RO[1]+.0005,RO[2]+.0045))),(1.40,1.41,g((RO[0]-.002,RO[1]+.010,RO[2]+.008))),(1.95,2.55,mg(.078,.118,-.034),(0,.006,.004)),(3.10,3.11,g((x-.010,.012,.0838))),(3.34,3.35,g((x-.004,y,.0840))),(3.58,3.59,g((x,y,z+.0018))),(3.68,9,g((x,y,z)))])
        tw=[4.50,5.08,5.66]; ch=-sum(pi*ss(t,c,c+.38) for c in tw); xk,yk,zk=LAP["chia"]; ck=ROI["chia"]
        VT["chia"]=duong([(0,1.12,lambda f:(A(ck),I)),(1.36,1.37,lambda f:(A(ck)+A([-.001,.013,.001]),I)),(1.95,3.1,lambda f:(td(f,(-.064,.044,.092)),I),(0,.004,.006)),(4.12,4.14,lambda f:(A([xk,yk+.016,zk]),I),(.012,.004,-.010)),(4.34,9,lambda f:(A([xk,yk,zk]),Ry(ch[f])))])
        ed=ss(t,1.3,3.0); dk=lambda f:A([.35,-.80,-.42])*(1-ed[f])+A([0,-1,0])*ed[f]; vg=np.zeros(T)      # góc cổ tay: vặn theo chìa nửa vòng, nhả, xoay về
        for c in tw: vg+=-pi*ss(t,c,c+.38)+(pi*ss(t,c+.43,c+.58) if c<5.5 else pi*ss(t,c+.60,c+1.0))
        GI.update({-1:[(1.05,6.10)],1:[(1.06,3.72)]}); nha=sum(ss(t,c+.37,c+.44)*(1-ss(t,c+.53,c+.60)) for c in tw[:2]); g0=pi/2*ss(t,3.0,3.9)*(1-ss(t,6.25,6.65))
        kc=lambda ho:(lambda f:(VT["chia"][0][f]+(-nz(dk(f)))*(.0226+ho+.011*nha[f]),Ry(vg[f]+g0[f])@huong(dk(f),(0,0,1))))
        HP[-1]=duong([(0,.2,nghi(-1)),(.88,.90,kc(.014),(.016,.006,.008)),(1.05,6.10,kc(0)),(6.24,6.25,kc(.016)),(7.0,9,nghi(-1,.006,.010,.016),(.018,.004,0))],-1)
        dr=lambda f:nz(A([.9,-.25,.1])*(1-ed[f])+A([.60,-.72,.18])*ed[f]); rk=lambda ho:(lambda f:(VT["quaylac"][0][f]+VT["quaylac"][1][f]@A([0,0,-.020])-dr(f)*(.0125+ho),huong(dr(f),(0,1,0))))
        HP[1]=duong([(0,.25,nghi(1)),(.90,.92,rk(.014),(.014,0,.024)),(1.06,3.72,rk(0)),(3.90,3.92,rk(.018)),(4.55,4.57,nghi(1,.016,.044,.016),(.010,.010,0)),(5.25,6.1,nghi(1,.004,.010,.004),(.006,0,0)),(6.8,9,nghi(1,.006,.010,.016))],1)
        nhin[:]=[(0,(-.124,.06,.04),1),(1.3,lambda f:VT["quaylac"][0][f],.5),(1.6,MAY,.55),(2.65,lambda f:VT["quaylac"][0][f],.6),(3.7,LAP["chia"],.4),(6.05,(-.30,-.02,.045),.4),(6.6,MAY,.75)]; q["tn_"]=.60*(1-ss(t,2.7,3.2)); q["tl_"]=.05*ss(t,7.1,7.5); q["glow"]+=1.0*ss(t,6.1,6.8); q["rl"]+=.06*np.sin(2*pi*(t-6)/2)*ss(t,6.4,7.0)+sum(.05*bump(c+.2,.25) for c in tw); q["chay"]=int(ts*FPS)+1
        ev.update(cam=[1.08],lay=[1.25],dat=[3.68],cam_chia=[4.34],van=tw,chay=[ts]); return xong([.45,2.3,3.85,5.5,7.05])
    DUNGXEM=(-.392,.078,D2(-90))
    if name=="ngamdh":        # đứng ngắm đồng hồ, lặp vòng 8 giây
        dung(*DUNGXEM); w1=2*pi*t/8; q["roll"]+=.026*np.sin(w1); q["bob"]+=.0009*np.sin(4*w1)-.0004; q["pitch"]+=.022*np.sin(w1+1.1); rz[:]+=.030*np.sin(w1+.4); KT=khung_than()
        for s in (1,-1): HP[s]=duong([(0,9,lambda f,s=s:(td(f,(s*(.047+.0015*math.sin(2*w1[f])),.004+.005*math.sin(w1[f]+s*.6),.047)),KT[f][1]@rot("X",.09*math.sin(w1[f]+s*.6-.3))))])
        nhin[:]=[(0,(-.300,-.01,.155),1)]; q["tn_"]=.88+.38*np.sin(w1-.5); q["tl_"]=.03+.045*np.sin(2*w1+.6); q["rl"]+=.12*np.sin(w1+1.2); q["glow"]+=.10+.10*np.sin(w1); q["key"]=-pi*t/8; ev={}; ev["buoc"]=[]; return xong([1.7,5.3])
    if name=="vui":           # đồng hồ đổ chuông: giật mình, quay ra nhảy mừng, vỗ tay, vẫy
        dung(*DUNGXEM); buoc(1.15,2.05,-.392,.098,D2(-22),3,-1); nh=[2.50,2.98,3.46,3.94]; hop=Z(T)
        for c in nh: x=np.clip((t-c+.17)/.34,0,1); hop+=4*x*(1-x); q["bob"]+=-.0050*bump(c-.24,.11)-.0045*bump(c+.23,.12)
        gm=bump(.52,.16); q["lift"]+=.0045*np.clip(1-((t-.50)/.10)**2,0,1)+.013*hop; than([(0,0),(.36,0),(.50,.12),(1.0,.03),(2.0,0)],"pitch"); q["roll"]+=.05*np.sin(2*pi*(t-2.5)/.96)*ss(t,2.3,2.6)*(1-ss(t,4.0,4.4)); q["pitch"]+=-.05*sum(bump(c-.22,.13) for c in nh); q["bob"]+=.0016*np.abs(np.sin(2*pi*(t-4.4)/.8))*ss(t,4.4,4.6)*(1-ss(t,6.6,7.0)); q["roll"]+=.035*np.sin(2*pi*(t-4.4)/1.6)*ss(t,4.4,4.7)*(1-ss(t,6.6,7.2)); KT=khung_than()
        def len_(s,a0=2.62,r0=.080,fw=.012,wg=lambda f:0.):
            def fn(f): a=a0+wg(f); return td(f,(s*(.0325+r0*math.sin(a)),.004+fw,.087-r0*math.cos(a))),KT[f][1]@Ry(-s*(a+.12))
            return fn
        gio=lambda s:len_(s,wg=lambda f:.16*math.sin(2*pi*(t[f]-2.5)/.48+.8)); vo=[4.62,4.94,5.26]; mo=Z(T)+1
        for c in vo: mo=np.minimum(mo,1-ss(t,c-.13,c)*(1-ss(t,c+.02,c+.16)))
        chap=lambda s:(lambda f:(td(f,(s*(.0114+.020*mo[f]),.057,.092+.003*mo[f])),KT[f][1]@huong((-s*.25*mo[f],.55,.80),(s,0,0))))
        vay=lambda f:.24*math.sin(2*pi*1.45*(t[f]-5.95))*float(ss(t[f],5.85,6.15)*(1-ss(t[f],6.85,7.15)))
        HP[1]=duong([(0,.36,nghi(1)),(.58,.64,nghi(1,.014,.014,.020)),(1.15,1.7,nghi(1,.002,.004,.004)),(2.46,4.02,gio(1),(.012,.012,0)),(4.46,5.36,chap(1),(.010,.012,0)),(5.95,9,nghi(1),(.012,.006,0))],1)
        HP[-1]=duong([(0,.36,nghi(-1)),(.58,.64,nghi(-1,.014,.014,.020)),(1.15,1.7,nghi(-1,.002,.004,.004)),(2.46,4.02,gio(-1),(.012,.012,0)),(4.46,5.36,chap(-1),(.010,.012,0)),(5.95,6.95,len_(-1,2.45,.066,.020,vay),(.012,.012,0)),(7.72,9,nghi(-1),(.014,.008,0))],-1)
        nhin[:]=[(0,(-.300,-.01,.155),1),(1.0,MAY,.8)]; q["tn_"]=.70*(1-ss(t,.34,.85)); q["tl_"]=.10*bump(.55,.22)+.05*ss(t,2.2,2.5)*(1-ss(t,4.0,4.4)); q["rl"]+=.10*np.sin(2*pi*(t-2.5)/.96)*ss(t,2.4,2.8)*(1-ss(t,4.0,4.4))+.15*ss(t,5.7,6.1)*(1-ss(t,7.0,7.6)); q["glow"]+=.10+.9*ss(t,.36,.46)*(1-.45*ss(t,7.0,7.8)); q["bl"]+=.92*bump(.47,.10)+.75*ss(t,4.5,4.7)*(1-ss(t,5.35,5.55))
        ev.update(chuong=[.36],giat=[.42],nhay=[round(c+.17,2) for c in nh],vo=vo,vay=[5.95,6.95]); return xong([1.5,3.2,7.4])
def run(name,g):
    global LP; LP=name in("nhintuyet","mepmai","ngamdh")
    sc,C,ROOT,G=g["sc"],g["C"],g["ROOT"],g["G"]; root=ROOT[0]; sc.frame_start=1; sc.frame_end=T; sc.render.fps=FPS; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"; W=np.array(root.location); ev={}
    def emp(n,p,par): e=bpy.data.objects.new(n,None); C.objects.link(e); e.parent=par; e.location=p; return e
    def grab(fn,e,off):
        n0=set(C.objects); ROOT[0]=e; fn(); ROOT[0]=root
        for o in set(C.objects)-n0: o.location=[-q for q in off]
        return set(C.objects)-n0
    PZ=.042; ZB=.0705; B=emp("Than",(0,0,PZ),root)
    def bd(): g["body"](ZB,12); g["neckscarf"](ZB+.0365)
    parts=grab(bd,B,(0,0,PZ)); kc=(0,-.041,ZB-.006); KE=emp("Khoa",(0,kc[1],kc[2]-PZ),B)
    for o in parts:
        if o.name.startswith("KhoaDay"): o.parent=KE; o.location=[-q for q in kc]
    H=emp("DauXoay",(0,0,ZB+.0755-PZ),B); A=emp("AngTen",(0,0,.034),H); eyes=[]; ROOT[0]=H; g["head"](0); ROOT[0]=root
    for o in G["dau"]:
        n_=o.name.split(".")[0]
        if n_ in("Rau","DenRau"): o.parent=A; o.location=(0,0,-.034)
        if n_ in("MatDen","MatTam"):
            m=len(o.data.vertices); c=np.empty(m*3); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); o.shape_key_add(name="goc"); k=o.shape_key_add(name="nham"); z0=-.0015 if n_=="MatDen" else -.0003; c[:,2]=-.0022+(c[:,2]-z0)*(.09 if n_=="MatDen" else .02); k.data.foreach_set("co",c.ravel()); eyes.append((o,k))
    HE={};FE={}
    def mkhand(ng=((-.0035,.0045),(.0040,.0045),(0,-.0055))):
        g["hand"]((0,0,0),(0,.05,-1))
        for x,y in ng: g["finger"](V((x,y,-.004)),V((x*1.5,y*1.5,-.0095)),V((x,y,-.0150)))
    for s in (1,-1): HE[s]=emp("Tay",(0,0,0),B); grab((lambda:mkhand(NGON[name,s])) if (name,s) in NGON else mkhand,HE[s],(0,0,0)); FE[s]=emp("Chan",(0,0,0),root); grab(lambda:g["foot"](0,0,0,0),FE[s],(0,0,0))
    # ---- tư thế mặc định
    base=np.zeros((T,3)); rz=np.zeros(T); bob=np.zeros(T); pitch=np.zeros(T); roll=np.zeros(T); tl=np.zeros(T); tn=np.zeros(T); rl=np.zeros(T); ex=np.zeros(T); ez=np.zeros(T); bl=np.zeros(T); key=np.zeros(T); glow=np.zeros(T); hp={s:np.tile([s*.047,.004,.047],(T,1)) for s in (1,-1)}; hr={s:np.zeros((T,3)) for s in (1,-1)}; ct={s:None for s in (1,-1)}; foot={s:None for s in (1,-1)}; fpitch={s:np.zeros(T) for s in (1,-1)}; lift=np.zeros(T); blinks=[1.2,4.1,6.6]; frz=None; HR=None; VAT={}
    if name=="vuonvai":
        base[:]=(-.045,.190,0); rz[:]=.30; u=spring(ss(t,.9,2.1)*(1-ss(t,5.0,5.35)),1.6,.62); 
        for s in (1,-1): a=.34+2.42*u; R=.044+.040*np.clip(u,0,1.1); hp[s]=np.column_stack([s*(.0325+R*np.sin(a)),.004+0*u,.087-R*np.cos(a)]); hr[s][:,1]=-s*2.9*u
        w=ss(t,2.1,2.7)*(1-ss(t,4.6,5.0)); roll=spring(.17*np.sin(2*pi*(t-2.1)/2.6)*w,1.4,.7); bob=.0065*np.clip(u,0,1.2)*w-.006*bump(5.45,.22); pitch=-.07*u
        for s in (1,-1): fpitch[s]=-.30*w
        tl=.20*w-.16*bump(5.5,.3)-.04; rl=-.25*roll+.05*np.sin(2*pi*t/4); sh=ss(t,5.9,6.1)*(1-ss(t,6.7,7.2)); tn=.30*np.sin(2*pi*3.1*(t-5.9))*sh; bl=.93*ss(t,2.0,2.3)*(1-ss(t,4.9,5.1))+.9*sh; blinks=[.6,7.5]; ev={"ket":[1.0,2.3,3.4,4.5],"tha":[5.2],"lac":[6.0]}
    if name=="vaytay":      # chào tạm biệt: nhìn thẳng, giơ tay vẫy, nghiêng đầu, hạ tay
        base[:]=(-.045,.190,0); rz[:]=.22; s=-1; up=spring(ss(t,.9,1.8)*(1-ss(t,5.9,6.8)),1.7,.62); vay=np.sin(2*pi*1.35*(t-1.9))*ss(t,1.8,2.3)*(1-ss(t,5.3,5.9)); a=.34+2.21*up+.17*vay; R=.044+.014*up
        hp[s]=np.column_stack([s*(.0325+R*np.sin(a)),.004+.018*up,.087-R*np.cos(a)]); hr[s][:,1]=2.75*up+.42*vay; rl=.17*up+.035*np.sin(2*pi*t/4); tn=-.06*up+.05*np.sin(2*pi*t/8); tl=-.03*up+.02*np.sin(2*pi*t/4+1); roll=-.05*up+.012*vay; bob=.0010*np.sin(2*pi*t/2); glow=.5*up; blinks=[1.1,3.6,6.6]; ev={"vay":[1.0,6.0]}
    if name=="daycot":
        base[:]=(-.045,.190,0); rz[:]=.34+2.05; go=ss(t,.5,1.2)*(1-ss(t,5.9,6.5)); tw=[1.35+.86*i for i in range(5)]; ph=np.zeros(T); key=np.zeros(T)
        for c in tw: q=ss(t,c,c+.42); key-=1.9*q; ph-=1.9*q-1.9*ss(t,c+.46,c+.80)
        r0=hp[1].copy(); beh=np.tile([.0,-.0600,ZB-.006],(T,1)); arc=np.sin(pi*go)[:,None]*np.array([.040,-.012,.004]); hp[1]=r0*(1-go[:,None])+beh*go[:,None]+arc; hr[1][:,0]=pi/2*go; hr[1][:,1]=ph*go; ct[1]=go
        jolt=sum(bump(c+.25,.2) for c in tw); hop=np.zeros(T)
        for c in (6.75,7.25): x=np.clip((t-c+.18)/.36,0,1); hop+=4*x*(1-x)
        lift=.011*hop; bob=-.0016*jolt-.003*(bump(6.52,.1)+bump(7.02,.1)); roll=spring(.05*jolt-.02*go,2.2,.4); tn=-1.42*ss(t,.3,1.0)+.10*np.sin(2*pi*t/3); tl=-.10*go+.10*ss(t,6.2,6.6); rl=.10*go+.06*jolt; glow=sum(ss(t,c+.2,c+.5) for c in tw)/5; ez=-.002*go; ex=.0015*go; hp[-1][:,2]+=.006*hop; hp[-1][:,0]-=.012*hop; hp[1][:,0]+=.012*hop; blinks=[.9,3.0,5.6]; ev={"cot":tw,"nhay":[6.93,7.43]}
    if name=="ngamtuyet":
        base[:]=(.205,-.140,.1062); rz[:]=pi+.12; roll=.045*np.sin(2*pi*t/4); tl=spring(.26-.34*ss(t,1.0,3.0)+.30*ss(t,3.4,4.2)-.05*np.sin(2*pi*t/4),1.2,.8); tn=spring(.30*np.sin(2*pi*(t+.4)/5.5)+.18*ss(t,3.4,4.4),1.1,.8); rl=.13*np.sin(2*pi*t/4+.6); up=spring(ss(t,3.2,4.1)*(1-ss(t,6.2,7.0)),1.6,.6); s=-1; a=.34+1.75*up; R=.044+.022*up; hp[s]=np.column_stack([s*(.0325+R*np.sin(a)*(1-.35*up)),.004+.040*up,.087-R*np.cos(a)]); hr[s][:,0]=.7*up; hr[s][:,1]=1.75*up+.35*np.sin(2*pi*2.2*t)*up*ss(t,4.0,4.4); bob=.0008*np.sin(2*pi*t/2); glow=.35*up; ev={"ket":[3.3,6.3]}
    if name=="mepmai":         # giao thừa: đứng ở mép mái nhìn xuống xóm, lặp vòng 8 giây
        base[:]=(.10,-.27,0); rz[:]=pi+.10; w1=2*pi*t/8; roll=.034*np.sin(2*w1); bob=.0012*np.sin(4*w1); key=-pi*t/8; tl=-.02+.06*np.sin(w1+.5); tn=.26*np.sin(w1)+.05*np.sin(2*w1+1); rl=.10*np.sin(w1+1.2); hp[1][:,1]+=.004*np.sin(2*w1); hp[-1][:,1]-=.004*np.sin(2*w1); blinks=[1.6,5.2]
    if name=="nguoituyet":     # vỗ vỗ đầu người tuyết tí hon rồi nhún vui
        base[:]=(-.02,.19,0); rz[:]=.90; s=1; go=ss(t,.6,1.35)*(1-ss(t,4.5,5.2)); pt=[1.7,2.5,3.3,4.1]; hi=np.ones(T)
        for c in pt: hi=np.minimum(hi,1-ss(t,c-.20,c)*(1-ss(t,c+.10,c+.42)))
        hoi=sum(bump(c+.06,.24) for c in pt); r0=hp[s].copy(); d1=np.column_stack([np.full(T,.012),np.full(T,.064),.0895+.017*hi]); hp[s]=r0*(1-go[:,None])+d1*go[:,None]+np.sin(pi*go)[:,None]*np.array([.020,-.004,.004]); hr[s][:,0]=(pi/2-.12+.25*(1-hi))*go
        hop=np.zeros(T)
        for c in (5.75,6.2): x=np.clip((t-c+.16)/.32,0,1); hop+=4*x*(1-x)
        lift=.010*hop; bob=-.0018*hoi*go-.003*(bump(5.54,.1)+bump(5.99,.1)); pitch=-.07*go; tl=-.20*ss(t,.3,1.0)*(1-ss(t,4.6,5.3))+.05*ss(t,5.4,5.8)-.05*hoi*go; rl=.10*np.sin(2*pi*t/2.4)*go+.14*ss(t,6.4,6.9); tn=.10*ss(t,.3,.9)-.62*ss(t,6.4,7.1); glow=.25*go+.6*ss(t,5.4,5.9); hp[-1][:,2]+=.008*hop; hp[-1][:,0]-=.014*hop; hp[1][:,2]+=.008*hop; hp[1][:,0]+=.014*hop; blinks=[.5,2.9,5.0,7.2]; ev={"vo":pt,"nhay":[5.9,6.35]}
    if name=="phaobong":       # cầm pháo bông que vẽ vòng trong không khí
        base[:]=(-.045,.190,0); rz[:]=.26; s=-1; up=spring(ss(t,.2,1.2),1.5,.7); w1=2*pi*t/2.6; am=ss(t,1.2,2.0)*(1-ss(t,7.2,7.9)); hp[s]=np.column_stack([s*(.047+.018*up+.013*np.sin(w1)*am),.004+.034*up+.004*np.cos(w1)*am,.047+.050*up+.010*np.sin(2*w1)*am]); hr[s][:,0]=(pi/2-.15)*up; hr[s][:,1]=(-.30-.42*np.sin(w1)*am)*up*s*-1
        tn=.30*up+.16*np.sin(w1)*am; tl=.05*up+.05*np.sin(2*w1)*am; rl=.10*np.sin(w1)*am+.05*up; roll=.05*np.sin(w1-.6)*am; bob=.0025*np.abs(np.sin(w1))*am; hp[1][:,0]+=.006*np.abs(np.sin(w1))*am; glow=.6*up; blinks=[.7,3.4,6.1]; ev={"que":[0.]}
    if name=="nhintuyet":      # đứng trên bệ cửa nhìn ra xóm tuyết, lặp vòng 8 giây; chìa khoá sau lưng quay chậm nửa vòng
        base[:]=(.24,-.53,.1788); rz[:]=pi; w1=2*pi*t/8; roll=.030*np.sin(2*w1); bob=.0012*np.sin(4*w1); key=-pi*t/8; up=spring(ss(t,2.2,3.2)*(1-ss(t,5.8,6.8)),1.3,.8)*(0 if __import__("os").environ.get("DUNGYEN") else 1); tl=-.13+.05*np.sin(w1+.5)+.05*up; tn=.24*np.sin(w1)+.05*np.sin(2*w1+1); rl=.09*np.sin(w1+1.2); s=-1
        hp[s]=np.column_stack([s*(.047-.006*up+.016*np.sin(pi*np.clip(up,0,1))),.004+.058*up,.047+.047*up]); hr[s][:,0]=2.5*up; glow=.30*up; hp[1][:,1]+=.004*np.sin(2*w1); blinks=[1.6,5.2]; ev={}
    if name=="dibo":
        ST=.50; ln=.0405; x0=.330; base[:,0]=x0-ln/ST*t; base[:,1]=.215; rz[:]=pi/2; roll=.085*np.sin(pi*t/ST+pi/2); bob=.0032*np.abs(np.sin(pi*t/ST))-.0015; pitch=np.full(T,-.05); rl=-.05*np.sin(pi*t/ST+pi/2); lk=ss(t,3.0,3.6)*(1-ss(t,5.0,5.7)); tl=spring(-.03+.02*np.sin(2*pi*t/ST)+.05*lk,2,.6); tn=spring(-1.0*lk+.05*np.sin(pi*t/ST),1.5,.7); steps=[]
        for s in (1,-1):
            ph=t/(2*ST)+(0 if s>0 else .5); n=np.floor(ph); q=ph-n; sw=ss(q,.5,1.); cx=x0-ln*2*(n-(0 if s>0 else .5))-ln*.5; foot[s]=np.column_stack([cx-2*ln*sw+ln*.5,base[:,1]-(-s)*.0165*-1,.0125*np.sin(pi*np.clip((q-.5)*2,0,1))]); fpitch[s]=.35*np.sin(2*pi*np.clip((q-.5)*2,0,1)); hp[s]=np.column_stack([np.full(T,s*.049),.004+s*.020*np.sin(pi*t/ST+pi/2),.049+.004*np.abs(np.sin(pi*t/ST))]); hr[s][:,0]=s*.5*np.sin(pi*t/ST+pi/2); steps+=[(k+1-(0 if s>0 else .5))*2*ST for k in range(9)]
        ev={"buoc":sorted(x for x in steps if 0<x<8)}; blinks=[1.5,4.2,6.4]
    if name in DH:             # tiệm sửa đồng hồ: tay tính trong toạ độ bàn, xem lam_dh
        q=lam_dh(name); base,rz,bob,pitch,roll,lift,tl,tn,rl,ex,ez,bl,key,glow,hp,HR,foot,frz,fpitch,blinks,ev,VAT=(q[k] for k in "base rz bob pitch roll lift tl tn rl ex ez bl key glow hp HR foot frz fpitch blinks ev vat".split())
        CUI=q["cui"]
        for n in VAT: e=emp(n,(0,0,0),root); e.rotation_mode="QUATERNION"
        for i in (1,-1): HE[i].rotation_mode="QUATERNION"
        if "chay" in q: sc["TD_chay"]=q["chay"]
    tl,tn,rl=spring(tl,2.4,.62),spring(tn,2.6,.7),spring(rl,2.2,.6); acc=lambda x:(np.roll(x,1)+np.roll(x,-1)-2*x if LP else np.gradient(np.gradient(x)))*FPS*FPS; ax=np.clip(spring(-acc(tl)*.006-acc(bob+lift)*.35-acc(pitch)*.01,2.8,.12),-.4,.4); ay=np.clip(spring(acc(rl+roll)*.010+acc(tn)*.003,2.5,.12),-.4,.4)
    for b in blinks: d=(t-b)*24; bl=np.maximum(bl,ss(d,-2.5,0)*(1-ss(d,1.5,5)))
    ev["chop"]=blinks; ps=g["bpy"].data.materials["R_DenRau"].node_tree.nodes; an=next(x for x in ps if x.type=="BSDF_PRINCIPLED").inputs["Emission Strength"]; hoses={}
    for f in range(T):
        k=f+1; Rz=np.array(M.Rotation(rz[f],3,"Z")); E=Euler((pitch[f],roll[f],rz[f])); RB=np.array(E.to_matrix()); pB=base[f]+[0,0,PZ+bob[f]+lift[f]]; B.location=pB; B.rotation_euler=E; H.rotation_euler=(tl[f],rl[f],tn[f]); A.rotation_euler=(ax[f],ay[f],0); KE.rotation_euler=(0,key[f],0)
        for o,q in ((B,"location"),(B,"rotation_euler"),(H,"rotation_euler"),(A,"rotation_euler"),(KE,"rotation_euler")): o.keyframe_insert(q,frame=k)
        for o,q in eyes: o.location=(ex[f],0,ez[f]); o.keyframe_insert("location",frame=k); q.value=min(1,bl[f]); q.keyframe_insert("value",frame=k)
        an.default_value=1.6+.4*math.sin(2*pi*t[f]/2)+8*glow[f]; an.keyframe_insert("default_value",frame=k)
        for s in (1,-1):
            p=hp[s][f]-[0,0,PZ]; R=np.array(Euler(hr[s][f]).to_matrix()) if HR is None else HR[s][f]; HE[s].location=p; HE[s].rotation_euler=hr[s][f]; qz=rz[f] if frz is None else frz[s][f]; fp=foot[s][f] if foot[s] is not None else base[f]+Rz@np.array([s*.0165,.001,0])+[0,0,lift[f]]; pp=fpitch[s][f]; zz=fp+[0,0,.013*max(0,-math.sin(pp))]; FE[s].location=zz; FE[s].rotation_euler=(pp,0,qz-s*.13)
            for o in (HE[s],FE[s]): o.keyframe_insert("location",frame=k); o.keyframe_insert("rotation_euler",frame=k)
            if f%2==0 or f==T-1:
                a=np.array([s*.0325,0,ZB+.0165-PZ]); d=p+R@[0,-.0005,.011]; out=d-a; b=a+[s*.016,0,-.004]+out*.12; c=d+R@[0,0,.017]
                if HR is not None: b=b+CUI[s][f]; c=c+CUI[s][f]*.45
                if ct[s] is not None: q=ct[s][f]; b=b+q*np.array([.022,-.006,-.010]); c=c+q*np.array([.026,-.004,-.004])
                hoses.setdefault(("tay",s),[]).append((k,hv(a,b,c,d,.0050))); h=pB+RB@np.array([s*.0135,0,ZB-.028-PZ]); fR=np.array(Euler((pp,0,qz)).to_matrix()); e=zz+fR@[0,-.002,.0145]; hoses.setdefault(("chan",s),[]).append((k,hv(h,h+RB@[0,0,-.009],e+fR@[0,0,.009],e,.0056)))
        if HR is not None:     # khoá quay bằng quaternion để không lật trục
            for e,p,R in [(HE[s],hp[s][f]-[0,0,PZ],HR[s][f]) for s in (1,-1)]+[(bpy.data.objects[n],*(x[f] for x in q_)) for n,q_ in VAT.items()]:
                e.location=p; u=M(R).to_quaternion(); 
                if f and u.dot(e.rotation_quaternion)<0: u.negate()
                e.rotation_quaternion=u; e.keyframe_insert("location",frame=k); e.keyframe_insert("rotation_quaternion",frame=k)
    for (n,s),L in hoses.items():
        m=20; nr=len(L[0][1])//m; fs=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(nr-1) for j in range(m)]; ROOT[0]=B if n=="tay" else root; o=g["mesh"]("Ong_"+n,L[0][1],fs,g["dkm"]); ROOT[0]=root; o.shape_key_add(name="goc")
        for i,(k,P) in enumerate(L[1:],1):
            q=o.shape_key_add(name=str(k)); q.data.foreach_set("co",P.astype("f").ravel()); q.value=0; q.keyframe_insert("value",frame=L[i-1][0]); q.value=1; q.keyframe_insert("value",frame=k)
            if i+1<len(L): q.value=0; q.keyframe_insert("value",frame=L[i+1][0])
    if name=="phaobong":       # que + đầu cháy gắn vào tay trái; mai_nha.py gắn đèn vào "DauQue"
        ROOT[0]=HE[-1]; g["cyl"]("Que",(0,-.012,-.0125),(0,.070,-.0125),.00065,g["dkm"]); g["sup"]("Que",(0,.062,-.0125),(.0012,.0105,.0012),g["glow"]("R_Que",(1.,.62,.25),30.),2,K=16,J=12); ROOT[0]=root; emp("DauQue",(0,.071,-.0125),HE[-1])
    c=g["cam"]; cm=c("N_"+name,(1,1,2),(0,0,1),40,8.,(0,0,1)); Lc=lambda p:V(W)+V(p)
    if name in("vuonvai","daycot","vaytay"): f0=Lc((-.045,.19,.13)); cm=c("N_"+name,Lc((-.20,.70,.150)),Lc((-.044,.10,.106)),43,7.,f0)
    if name=="ngamtuyet": cm=c("N_"+name,Lc((.045,.30,.335)),Lc((.190,-.30,.218)),42,7.,Lc((.205,-.14,.25)))
    if name=="dibo": cm=c("N_"+name,Lc((-.05,.86,.150)),Lc((-.02,.12,.088)),42,7.,Lc((0,.215,.1)))
    if name=="nhintuyet": cm=c("N_"+name,V((.85,-.46,1.24)),V((.84,-1.24,1.15)),30,5.6,V((.86,-1.24,1.0)))
    if name in DH: cm=c("N_"+name,Lc((-.10,.72,.170)),Lc((-.27,.02,.115)),42,8.,Lc((-.33,.05,.13)))
    json.dump(ev,open(g["OUT"].replace(".blend",".json"),"w")); return cm
