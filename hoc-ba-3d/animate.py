"""Vòng lặp 8 giây (192 khung, 24 fps). Ngòi bút chạy theo nét chữ, tay tính ngược từ ngòi bút (IK). Khung cuối nối liền khung đầu."""
import bpy,math,numpy as np
from mathutils import Matrix,Quaternion,Vector as V
N=192
def path(seed=11):
    """Quỹ đạo ngòi bút theo từng khung: (tiến dọc dòng, nét chữ x, nét chữ y, nhấc bút), đơn vị mét. Viết từ trái sang phải của nhân vật (-x)."""
    r=np.random.default_rng(seed); adv=[];sx=[];sy=[];up=[];an=[]; words=[4,3,5,4]; x=0.
    for n in words:
        i0=len(adv); xs=x
        for _ in range(n):
            T=int(r.integers(6,9)); A=.0023 if r.random()<.62 else .0044; A*=-1 if r.random()<.12 else 1; w=.0031*r.uniform(.85,1.2)
            for k in range(T): p=2*math.pi*k/T; h=A*(.5-.5*math.cos(p)); sy.append(h); sx.append(.0008*math.sin(p)+.28*h); adv.append(x+w*k/T); up.append(0)
            x+=w
        c_=(xs+x)/2; an+=[c_]*(len(adv)-i0)
        an+=[None]*6
        for k in range(6): u=(k+.5)/6; adv.append(x+.0052*u); sx.append(0); sy.append(0); up.append(.0022*math.sin(math.pi*u))
        x+=.0052
    m=len(adv); rest=N-m; think=rest-20
    assert think>10,(m,rest)
    for k in range(think): u=k/think; adv.append(x+.002*math.sin(math.pi*u)); an.append(x-.006); sx.append(0); sy.append(0); up.append(.006*min(1,u*4))
    for k in range(20): u=k/20; e=u*u*(3-2*u); adv.append(x*(1-e)); an.append(None); sx.append(0); sy.append(0); up.append(.006*(1-e)+.007*math.sin(math.pi*u))
    ok=[i for i,v in enumerate(an) if v is not None]; ii=ok+[N+ok[0]]; vv=[an[i] for i in ok]+[an[ok[0]]]   # bàn tay đứng yên trong một từ, nhích sang giữa hai từ
    for i in range(N):
        if an[i] is None: j=max(q for q in range(len(ii)) if ii[q]<i); u=(i-ii[j])/(ii[j+1]-ii[j]); u=u*u*(3-2*u); an[i]=vv[j]*(1-u)+vv[j+1]*u
    a=np.array([adv,sx,sy,up,an]).T; f=lambda q:(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4
    a[:,3]=f(f(a[:,3])); a[:,0]=f(f(a[:,0])); a[:,4]=f(f(a[:,4])); a[:,1:3]=.7*a[:,1:3]+.3*f(a[:,1:3]); return a,m,m+think,x
def ink(sc,a,L,tip,k=8,w=.00021):
    """Nét mực hiện dần đúng chỗ ngòi bút vừa đi qua (mặt phẳng nhỏ, bộ sửa Build hiện theo khung hình)."""
    from mathutils.bvhtree import BVHTree
    pages=[BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in bpy.data.objects if o.name.startswith("Vo") and o.type=="MESH"]
    def zp(x,y):
        h=[t.ray_cast(V((x,y,1.)),V((0,0,-1)))[0] for t in pages]; h=[q.z for q in h if q]; return max(h) if h else tip.z
    X=tip.x+L*.55-a[:,0]-a[:,1]; Y=tip.y-a[:,2]; up=a[:,3]; vs=[];fs=[]
    def cr(q,i,u):                      # Catmull-Rom
        p0,p1,p2,p3=(q[min(N-1,max(0,i+j))] for j in (-1,0,1,2)); return .5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3)
    for i in range(N-1):
        for j in range(k):
            A=V((cr(X,i,j/k),cr(Y,i,j/k),0)); B=V((cr(X,i,(j+1)/k),cr(Y,i,(j+1)/k),0)); d=(B-A); on=max(up[i],up[i+1])<.0004 and d.length>1e-6; e=V((-d.y,d.x,0)).normalized()*w if on else V((0,0,0)); d=d.normalized()*w*.5 if on else V((0,0,0))
            n=len(vs)
            for q in ((A-e-d),(B-e+d),(B+e+d),(A+e-d)): vs.append((q.x,q.y,zp(q.x,q.y)+.00022) if on else (A.x,A.y,.70))
            fs.append((n,n+1,n+2,n+3))
    me=bpy.data.meshes.new("Muc"); me.from_pydata(vs,[],fs); o=bpy.data.objects.new("Muc",me); sc.collection.objects.link(o); m=bpy.data.materials.new("Muc"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(.012,.016,.05,1); b.inputs["Roughness"].default_value=.5; me.materials.append(m)
    q=o.modifiers.new("Hien","BUILD"); q.frame_start=1; q.frame_duration=N-1; print("mat giay duoi ngoi but",round(zp(tip.x,tip.y),5),"ngoi but",round(tip.z,5))
def run(sc,rain):
    sc.frame_start,sc.frame_end=1,N; arm=bpy.data.objects["Xuong"]; pb=arm.pose.bones; B=arm.data.bones; tau=2*math.pi
    for p in pb: p.rotation_mode="QUATERNION"
    X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1)); I=Matrix.Identity(4)
    about=lambda c,q:Matrix.Translation(c)@q.to_matrix().to_4x4()@Matrix.Translation(-c)
    def key(b,D,Dp,f,loc=False):            # D: phép dời của xương so với gốc, Dp: của xương cha
        R=B[b].matrix_local; M=R.inverted()@Dp.inverted()@D@R; pb[b].rotation_quaternion=M.to_quaternion(); pb[b].keyframe_insert("rotation_quaternion",frame=f)
        if loc: pb[b].location=M.to_translation(); pb[b].keyframe_insert("location",frame=f)
    def rot(b,axd,f):
        q=Quaternion()
        for a,d in axd: q=Quaternion(a,math.radians(d))@q
        key(b,about(B[b].head_local,q),I,f)
    sw=bpy.data.objects["AoLen"]; sw.shape_key_add(name="Basis"); k=sw.shape_key_add(name="Tho"); n=len(sw.data.vertices); co=np.empty(n*3); sw.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); no=np.empty(n*3); sw.data.vertices.foreach_get("normal",no); no=no.reshape(-1,3)
    w=np.exp(-((co[:,2]-.90)/.13)**2-(co[:,0]/.17)**2); k.data.foreach_set("co",(co+no*(.0055*w)[:,None]+np.array([0,0,.0028])*w[:,None]).ravel())
    H=lambda b:B[b].head_local.copy(); tip=V(sc["pen_tip"]); S0,E0,W0,M0=H("upperarm01.R"),H("lowerarm01.R"),H("wrist.R"),H("finger2-1.R"); la,lb=(E0-S0).length,(W0-E0).length
    fw=tip-W0; fw.z=0; fw.normalize(); sd=V((-fw.y,fw.x,0)); flexax=fw.cross(Z).normalized(); lev=(M0.z-tip.z); arml=V((tip.x-W0.x,tip.y-W0.y)).length
    a,wr_end,th_end,L=path(); blink=(th_end+3,); err=0; eyes=[o for o in bpy.data.objects if o.name in("Mat.L","Mat.R")]; ey0=[(o,o.matrix_world.copy(),o.matrix_basis.copy()) for o in eyes]
    print("dong",round(L,4),"viet den khung",wr_end,"nghi den",th_end)
    pulse=lambda f,a_,b_:max(0.,min(1.,(f-a_)/9,(b_-f)/9)); sm=lambda u:u*u*(3-2*u)
    for f in range(1,N+2):
        i=(f-1)%N; t=(f-1)/N; adv,sx,sy,up,anc=a[i]; line=L*.55-adv; base=L*.55-anc              # + là phía trái nhân vật
        goal=tip+V((line-sx,-sy,up)); st=V((-sx+line-base,-sy,0))                       # chữ đứng thẳng với nhân vật: lên = -y
        flex=st.dot(fw)/lev; yaw=st.dot(sd)/arml+.5*base/lb
        for s in (1,-1):                                                       # chọn chiều co ngón đúng
            Gm=about(M0,Quaternion(flexax,s*flex))
            if (Gm@tip-tip).dot(fw)*flex>=0: break
        Rw=Quaternion(Z,yaw).to_matrix(); Wn=goal-Rw@(Gm@tip-W0)
        d=Wn-S0; Ln=min(d.length,(la+lb)*.999); u=d.normalized(); x=(la*la-lb*lb+Ln*Ln)/(2*Ln); h=math.sqrt(max(0,la*la-x*x)); po=E0-S0; po=(po-u*po.dot(u)).normalized(); En=S0+u*x+po*h
        D1=about(S0,(E0-S0).rotation_difference(En-S0)); D2=Matrix.Translation(En)@(W0-E0).rotation_difference(Wn-En).to_matrix().to_4x4()@Matrix.Translation(-E0); D3=Matrix.Translation(Wn)@Rw.to_4x4()@Matrix.Translation(-W0)
        key("upperarm01.R",D1,I,f); key("lowerarm01.R",D2,D1,f); key("wrist.R",D3,D2,f,True)
        for b,g in (("finger1-1.R",1),("finger2-1.R",1),("finger3-1.R",1),("finger4-1.R",.45),("finger5-1.R",.3)):
            G=Gm if g==1 else about(H(b),Quaternion(flexax,s*flex*g)); p=B[b].parent.name; key(b,D3@G,D3,f,True)
        err=max(err,(D3@Gm@tip-goal).length,(D2@W0-Wn).length)
        th=sm(pulse(f,wr_end-2,th_end+8)); lk=line/L*2                         # đầu và mắt dõi theo ngòi bút, lúc nghĩ thì ngẩng nhẹ
        k.value=.5-.5*math.cos(tau*2*t); k.keyframe_insert("value",frame=f)
        rot("neck02",((X,-1.2*th+.35*math.sin(tau*2*t+.6)),(Z,.8*lk)),f); rot("head",((X,-2.6*th+.3*math.sin(tau*t+1.1)),(Z,1.0*lk-2.5*th),(Y,.5*math.sin(tau*t+2))),f)
        for o,w0,b0 in ey0:
            c=w0.translation; W=about(c,Quaternion(Z,math.radians(2.5*lk-5*th))@Quaternion(X,math.radians(-4*th)))@w0; m_=(w0@b0.inverted()).inverted()@W
            o.rotation_mode="QUATERNION"; o.rotation_quaternion=m_.to_quaternion(); o.keyframe_insert("rotation_quaternion",frame=f)
        b=max(math.exp(-((f-c)/(1.6 if f<c else 2.6))**2) for c in blink)
        for s_ in "LR": rot("orbicularis03."+s_,((X,24*b if b>.01 else 0),),f)
        rain.location.z=-12.8*(((f-1)%48)/48); rain.keyframe_insert("location",index=2,frame=f)
    ink(sc,a,L,tip)
    print("sai so ngoi but (mm)",round(err*1000,3)); sc.frame_set(1)
