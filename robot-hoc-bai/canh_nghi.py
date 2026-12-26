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
def run(name,g):
    global LP; LP=name in("nhintuyet","mepmai")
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
    def mkhand():
        g["hand"]((0,0,0),(0,.05,-1))
        for x,y in ((-.0035,.0045),(.0040,.0045),(0,-.0055)): g["finger"](V((x,y,-.004)),V((x*1.5,y*1.5,-.0095)),V((x,y,-.0150)))
    for s in (1,-1): HE[s]=emp("Tay",(0,0,0),B); grab(mkhand,HE[s],(0,0,0)); FE[s]=emp("Chan",(0,0,0),root); grab(lambda:g["foot"](0,0,0,0),FE[s],(0,0,0))
    # ---- tư thế mặc định
    base=np.zeros((T,3)); rz=np.zeros(T); bob=np.zeros(T); pitch=np.zeros(T); roll=np.zeros(T); tl=np.zeros(T); tn=np.zeros(T); rl=np.zeros(T); ex=np.zeros(T); ez=np.zeros(T); bl=np.zeros(T); key=np.zeros(T); glow=np.zeros(T); hp={s:np.tile([s*.047,.004,.047],(T,1)) for s in (1,-1)}; hr={s:np.zeros((T,3)) for s in (1,-1)}; ct={s:None for s in (1,-1)}; foot={s:None for s in (1,-1)}; fpitch={s:np.zeros(T) for s in (1,-1)}; lift=np.zeros(T); blinks=[1.2,4.1,6.6]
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
    tl,tn,rl=spring(tl,2.4,.62),spring(tn,2.6,.7),spring(rl,2.2,.6); acc=lambda x:(np.roll(x,1)+np.roll(x,-1)-2*x if LP else np.gradient(np.gradient(x)))*FPS*FPS; ax=np.clip(spring(-acc(tl)*.006-acc(bob+lift)*.35-acc(pitch)*.01,2.8,.12),-.4,.4); ay=np.clip(spring(acc(rl+roll)*.010+acc(tn)*.003,2.5,.12),-.4,.4)
    for b in blinks: d=(t-b)*24; bl=np.maximum(bl,ss(d,-2.5,0)*(1-ss(d,1.5,5)))
    ev["chop"]=blinks; ps=g["bpy"].data.materials["R_DenRau"].node_tree.nodes; an=next(x for x in ps if x.type=="BSDF_PRINCIPLED").inputs["Emission Strength"]; hoses={}
    for f in range(T):
        k=f+1; Rz=np.array(M.Rotation(rz[f],3,"Z")); E=Euler((pitch[f],roll[f],rz[f])); RB=np.array(E.to_matrix()); pB=base[f]+[0,0,PZ+bob[f]+lift[f]]; B.location=pB; B.rotation_euler=E; H.rotation_euler=(tl[f],rl[f],tn[f]); A.rotation_euler=(ax[f],ay[f],0); KE.rotation_euler=(0,key[f],0)
        for o,q in ((B,"location"),(B,"rotation_euler"),(H,"rotation_euler"),(A,"rotation_euler"),(KE,"rotation_euler")): o.keyframe_insert(q,frame=k)
        for o,q in eyes: o.location=(ex[f],0,ez[f]); o.keyframe_insert("location",frame=k); q.value=min(1,bl[f]); q.keyframe_insert("value",frame=k)
        an.default_value=1.6+.4*math.sin(2*pi*t[f]/2)+8*glow[f]; an.keyframe_insert("default_value",frame=k)
        for s in (1,-1):
            p=hp[s][f]-[0,0,PZ]; R=np.array(Euler(hr[s][f]).to_matrix()); HE[s].location=p; HE[s].rotation_euler=hr[s][f]; fp=foot[s][f] if foot[s] is not None else base[f]+Rz@np.array([s*.0165,.001,0])+[0,0,lift[f]]; pp=fpitch[s][f]; zz=fp+[0,0,.013*max(0,-math.sin(pp))]; FE[s].location=zz; FE[s].rotation_euler=(pp,0,rz[f]-s*.13)
            for o in (HE[s],FE[s]): o.keyframe_insert("location",frame=k); o.keyframe_insert("rotation_euler",frame=k)
            if f%2==0 or f==T-1:
                a=np.array([s*.0325,0,ZB+.0165-PZ]); d=p+R@[0,-.0005,.011]; out=d-a; b=a+[s*.016,0,-.004]+out*.12; c=d+R@[0,0,.017]
                if ct[s] is not None: q=ct[s][f]; b=b+q*np.array([.022,-.006,-.010]); c=c+q*np.array([.026,-.004,-.004])
                hoses.setdefault(("tay",s),[]).append((k,hv(a,b,c,d,.0050))); h=pB+RB@np.array([s*.0135,0,ZB-.028-PZ]); fR=np.array(Euler((pp,0,rz[f])).to_matrix()); e=zz+fR@[0,-.002,.0145]; hoses.setdefault(("chan",s),[]).append((k,hv(h,h+RB@[0,0,-.009],e+fR@[0,0,.009],e,.0056)))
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
    json.dump(ev,open(g["OUT"].replace(".blend",".json"),"w")); return cm
