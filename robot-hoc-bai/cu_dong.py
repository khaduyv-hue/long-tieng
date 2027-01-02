"""Cử động 8 giây của Cót (192 khung, 24 khung/giây, lặp được): đầu, mắt, ăng-ten chạy theo lò xo; tay viết ra chữ."""
import bpy,math,numpy as np; from mathutils import Vector as V
import os; D_=os.path.dirname(os.path.abspath(__file__))+"/"
T=192; FPS=24; TZ=.0605
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def page(x): u=max(0,x/.031); return TZ+.0008+.0024*math.sin(math.pi*min(1,u*1.15))**.7*(1-.35*u)
def spring(tg,f,z,drive=None):        # đuổi theo mục tiêu như lò xo; chạy 3 vòng để đầu và cuối khớp nhau
    w=2*math.pi*f; x=tg[0]; v=0.; out=np.zeros(T); n=8
    for k in range(3*T*n): i=(k//n)%T; a=w*w*(tg[i]-x)-2*z*w*v; v+=a/(FPS*n); x+=v/(FPS*n); out[i]=x
    return out
def run(sc,C,G,tube):
    fr=np.arange(T); sc.frame_start=1; sc.frame_end=T; sc.render.fps=FPS; look=ss(fr,97,108)*(1-ss(fr,150,163))
    # ---- đường bút
    words=[5,8,4,7,6]; gap=2.2; tot=sum(words)+gap*(len(words)-1); X0,X1,YL=.0025,.0215,.0890; WR=90; pos=np.zeros((T,3)); down=np.zeros(T,int)-1; f0=2; cur=0.
    tx=lambda q:X0+(X1-X0)*q/tot
    for f in range(f0): pos[f]=(tx(0),YL,0)
    for i,wl in enumerate(words):
        n=int(round(WR*wl/tot)); 
        for j in range(n): pos[f0+j]=(tx(cur+wl*j/n),YL,0); down[f0+j]=i
        f0+=n; cur+=wl
        if i<len(words)-1:
            n=max(2,int(round(WR*gap/tot))); 
            for j in range(n): pos[f0+j]=(tx(cur+gap*j/n),YL,.0011*math.sin(math.pi*(j+.5)/n))
            f0+=n; cur+=gap
    e=pos[f0-1].copy()
    for f in range(f0,T): u=ss(f,f0+1,f0+13)*(1-ss(f,166,184)); b=ss(f,152,180); pos[f]=(e[0]+(X0-e[0])*b+.002*u,YL-.004*u,.0075*u+.0012*u*math.sin((f-f0)*.16))
    # nét lượn 2 vòng/giây; biên độ vào - ra êm ở đầu và cuối mỗi từ để tay không bị giật về giữa trong 1 khung
    SB=6; ed_=np.repeat((down>=0).astype(float),SB); kn=np.hanning(4*SB+1); kn/=kn.sum(); ev=np.convolve(np.r_[ed_[-60:],ed_,ed_[:60]],kn,"same")[60:-60]; env=lambda t:float(np.interp(t*FPS*SB,np.arange(T*SB),ev))
    wig=lambda t:(env(t)*.00075*math.cos(2*math.pi*2.*t),env(t)*.00120*(.80+.3*math.sin(2.3*t+1))*math.sin(2*math.pi*2.*t+.35*math.sin(4*t)))
    tip=np.zeros((T,3)); ink={}
    for f in range(T):
        x,y,z=pos[f]
        dx,dy=wig(f/FPS); x+=dx; y+=dy
        if down[f]>=0:
            for q in range(6):
                nx=pos[min(f+1,T-1)][0] if down[min(f+1,T-1)]==down[f] else pos[f][0]; a,b=wig((f+q/6)/FPS); X=pos[f][0]+(nx-pos[f][0])*q/6+a; ink.setdefault(down[f],[]).append((X,YL+b,page(X)+.00008))
        tip[f]=(x,y,page(x)+.0002+z)
    lead=bpy.data.materials["R_Chi"]
    for i,P in ink.items():
        o=tube("Muc",P,.00017,lead,K=6); m=o.modifiers.new("hien","BUILD"); f=np.where(down==i)[0]; m.frame_start=f[0]+1; m.frame_duration=len(f)
    # ---- tay phải: bàn tay + bút đi cứng một khối, ống tay kéo theo
    E=bpy.data.objects.new("TayPhai",None); C.objects.link(E); root=G["ong"].parent; E.parent=root; E.location=G["tip"]
    for o in G["tay"]: o.parent=E; o.matrix_parent_inverse.identity(); o.location=-G["tip"]
    ong=G["ong"]; n=len(ong.data.vertices); w=ss(np.arange(n)//20/(n/20-1),.05,.92); ong.shape_key_add(name="goc"); co=np.empty(n*3); ong.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); ks=[]
    for a in range(3): k=ong.shape_key_add(name="xyz"[a]); k.slider_min=-10; k.slider_max=10; q=co.copy(); q[:,a]+=.01*w; k.data.foreach_set("co",q.ravel()); ks.append(k)
    d0=np.array(G["tip"])
    # ---- đầu
    H=bpy.data.objects.new("DauXoay",None); C.objects.link(H); H.parent=root; H.location=(0,0,G["cz"]); A=bpy.data.objects.new("AngTen",None); C.objects.link(A); A.parent=H; A.location=(0,0,.034); eyes=[]
    for o in G["dau"]:
        n_=o.name.split(".")[0]; o.parent=H; o.matrix_parent_inverse.identity()
        if n_ in("Rau","DenRau"): o.parent=A; o.location=(0,0,-.034)
        if n_ in("MatDen","MatTam"):
            m=len(o.data.vertices); c=np.empty(m*3); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); o.shape_key_add(name="goc"); k=o.shape_key_add(name="nham"); q=c.copy(); z0=-.0015 if n_=="MatDen" else -.0003; q[:,2]=-.0022+(c[:,2]-z0)*(.09 if n_=="MatDen" else .02); q[:,0]=c[:,0]; k.data.foreach_set("co",q.ravel()); eyes.append((o,k))
    prog=(tip[:,0]-X0)/(X1-X0); tilt=-.25+.215*look+.010*np.sin(2*math.pi*fr/T*4)*(1-look); turn=.05-.16*np.clip(prog,0,1)*(1-look)+.62*look; roll=.0-.12*ss(fr,112,122)*(1-ss(fr,146,158)); 
    tl,tn,rl=spring(tilt,1.5,.62),spring(turn,1.35,.68),spring(roll,1.3,.6); acc=lambda x:(np.roll(x,-1)-2*x+np.roll(x,1))*FPS*FPS
    ax=spring(-acc(tl)*.010+0*tl,2.7,.13); ay=spring(acc(rl)*.012+acc(tn)*.007,2.5,.13); lk=np.roll(look,-5); ex=spring(-.0006+.0016*(np.clip(prog,0,1)-.5)*(1-lk)-.0034*lk,4.,.8); ez=spring(-.0034*(1-lk)+.0012*lk,4.,.8)
    bl=np.zeros(T)
    for b in (38,104,128,133,168): d=fr-b; bl=np.maximum(bl,ss(d,-2.5,0)*(1-ss(d,1.5,5)))
    idea=ss(fr,118,124)*(1-ss(fr,142,160)); inf=lambda n,p:bpy.data.materials[n].node_tree.nodes[p].inputs["Emission Strength"] ; nd=lambda n:next(x for x in bpy.data.materials[n].node_tree.nodes if x.type=="BSDF_PRINCIPLED").inputs["Emission Strength"]; an,hd=nd("R_DenRau"),nd("R_DenHd"); L=bpy.data.objects["DenHdL"].data; L0=L.energy; dw=bpy.data.objects["DauXoay"]
    for f in range(T):
        k=f+1; d=tip[f]-d0; E.location=tip[f]; wg=wig(f/FPS); E.rotation_euler=(-wg[1]*28,0,-wg[0]*22); E.keyframe_insert("location",frame=k); E.keyframe_insert("rotation_euler",frame=k)
        for a in range(3): ks[a].value=d[a]/.01; ks[a].keyframe_insert("value",frame=k)
        H.rotation_euler=(tl[f],rl[f],tn[f]); H.keyframe_insert("rotation_euler",frame=k); H.location=(0,0,G["cz"]+.0007*math.sin(2*math.pi*f/T*3)); H.keyframe_insert("location",frame=k); A.rotation_euler=(float(np.clip(ax[f],-.4,.4)),float(np.clip(ay[f],-.4,.4)),0); A.keyframe_insert("rotation_euler",frame=k)
        for o,q in eyes: o.location=(ex[f],0,ez[f]); o.keyframe_insert("location",frame=k); q.value=bl[f]; q.keyframe_insert("value",frame=k)
        an.default_value=1.6+.5*math.sin(2*math.pi*f/T*4)+9*idea[f]; an.keyframe_insert("default_value",frame=k); g=1+.35*idea[f]; hd.default_value=9*g; hd.keyframe_insert("default_value",frame=k); L.energy=L0*g; L.keyframe_insert("energy",frame=k)
    # tay trái: ba ngón gõ nhịp nhẹ
    for i,(ob,b0,e) in enumerate(G["ngon"]):
        Q=bpy.data.objects.new("Ngon",None); C.objects.link(Q); Q.parent=root; Q.location=b0; ax_=V((e[1],-e[0],0))
        for o in ob: o.parent=Q; o.matrix_parent_inverse.identity(); o.location=-V(b0)
        up=np.zeros(T)
        for c in (20,68,112,136,178): d=fr-c-i*2.6; up+=ss(d,-4,0)*(1-ss(d,0,3.2))
        Q.rotation_mode="QUATERNION"; from mathutils import Quaternion as Qn
        for f in range(T): Q.rotation_quaternion=Qn(ax_,.30*up[f]); Q.keyframe_insert("rotation_quaternion",frame=f+1)
    # lịch ngòi bút cho phần tiếng: tốc độ thật (m/giây), 6 mẫu mỗi khung; âm thanh đọc từ đây nên luôn khớp hình
    import json; P=np.array([(np.interp(q/SB,np.arange(T),pos[:,0])+wig(q/SB/FPS)[0],np.interp(q/SB,np.arange(T),pos[:,1])+wig(q/SB/FPS)[1]) for q in range(T*SB)]); sp=np.linalg.norm(np.roll(P,-1,0)-P,axis=1)*FPS*SB*ed_; json.dump({"toc_do":[round(float(v),6) for v in sp],"mau_moi_khung":SB,"nhac_tay":[c+i*2.6+3.2 for c in (20,68,112,136,178) for i in range(3)]},open(D_+"but.json","w"))
    st=np.linalg.norm(np.diff(tip,axis=0),axis=1)*1000; print("buoc tay lon nhat (mm/khung)",round(st.max(),2))
    print("lac ang-ten toi da (do)",round(math.degrees(max(abs(ax).max(),abs(ay).max())),1),"| khung viet",f0)
