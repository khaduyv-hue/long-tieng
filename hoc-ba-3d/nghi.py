"""Cảnh nghỉ (nhân vật đứng): vươn vai, đứng dậy, đi, uống nước bên cửa sổ, ghế trống. Mỗi cảnh 96 khung, bắt đầu ở khung 1+200*k."""
import bpy,math,numpy as np
from mathutils import Matrix,Quaternion,Vector as V
SHOTS=["Nghi1_VuonVai","Nghi2_DungDay","Nghi3_DiLayNuoc","Nghi4_UongNuoc","Nghi5_GheTrong"]; LEN=96
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1)); rad=math.radians
def ss(x,a,b): u=max(0.,min(1.,(x-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
def mix(a,b,u): return V(a)*(1-u)+V(b)*u
class Rig:
    """Động học thuận gọn: D[b] là phép dời toàn cục của xương so với tư thế gốc."""
    def __init__(s,arm):
        s.B=arm.data.bones; s.H={b.name:b.head_local.copy() for b in s.B}; s.sub={b.name:[b.name]+[c.name for c in b.children_recursive] for b in s.B}; s.used=set(); s.reset()
        for k in "LR": s.H["f"+k],s.H["n"+k]=s._fr(k,lambda b:s.H[b])
    def reset(s): s.D={b.name:Matrix.Identity(4) for b in s.B}
    def p(s,b): return s.D[b]@s.H[b]
    def app(s,b,T):
        s.used.add(b)
        for c in s.sub[b]: s.D[c]=T@s.D[c]
    def rot(s,b,q,at=None): at=at or s.p(b); s.app(b,Matrix.Translation(at)@q.to_matrix().to_4x4()@Matrix.Translation(-at))
    def ax(s,b,a,deg): s.rot(b,Quaternion(a,rad(deg)))
    def ik(s,a,m,e,T,pole):
        S0=s.p(a); l1=(s.p(m)-S0).length; l2=(s.p(e)-s.p(m)).length; d=T-S0; L=max(abs(l1-l2)+.001,min(d.length,(l1+l2)*.998)); u=d.normalized(); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); q=V(pole); q=(q-u*q.dot(u)).normalized(); M=S0+u*x+q*h
        s.rot(a,(s.p(m)-S0).rotation_difference(M-S0)); s.rot(m,(s.p(e)-s.p(m)).rotation_difference(S0+u*L-s.p(m)))
    def _fr(s,k,g):
        w=g("wrist."+k); f=(g("finger3-1."+k)-w).normalized(); n=f.cross(g("finger2-1."+k)-g("finger5-1."+k)).normalized()*(1 if k=="L" else -1); return f,n
    def hand(s,k,fwd,palm):
        fo=(s.p("wrist."+k)-s.p("lowerarm01."+k)).normalized(); f,n=s._fr(k,s.p); t=V(palm); pr=lambda v:(v-fo*v.dot(fo)).normalized(); a,b=pr(n),pr(t); g=math.atan2(fo.dot(a.cross(b)),a.dot(b)); s.rot("lowerarm01."+k,Quaternion(fo,g*.25)); s.rot("lowerarm02."+k,Quaternion(fo,g*.4))
        f,n=s._fr(k,s.p); f2=V(fwd).normalized(); n2=(t-f2*t.dot(f2)).normalized(); A=Matrix((f,n,f.cross(n))).transposed(); C=Matrix((f2,n2,f2.cross(n2))).transposed(); s.rot("wrist."+k,(C@A.transposed()).to_quaternion())
    def curl(s,k,i,an):
        n=s._fr(k,s.p)[1]; d=(s.p(f"finger{i}-2.{k}")-s.p(f"finger{i}-1.{k}")).normalized(); a=d.cross(n).normalized()
        for j,g in enumerate(an): s.rot(f"finger{i}-{j+1}.{k}",Quaternion(a,rad(g)))
    def point(s,b,d):         # xoay xương cho nó chỉ về hướng d
        v=s.D[b].to_3x3()@(s.B[b].tail_local-s.B[b].head_local); s.rot(b,v.rotation_difference(V(d)))
    def foot(s,k,ank,pitch=0,yaw=0):
        s.ik("upperleg01."+k,"lowerleg01."+k,"foot."+k,ank,(.12 if k=="L" else -.12,-1,.05)); R=(Quaternion(Z,rad(yaw))@Quaternion(X,rad(pitch))).to_matrix(); s.rot("foot."+k,(R@s.D["foot."+k].to_3x3().inverted()).to_quaternion())
    def spine(s,deg,ax=X):
        for b in ("spine05","spine04","spine03","spine02","spine01"): s.ax(b,ax,deg/5)
    def head(s,p=0,y=0,r=0):
        for b in ("neck02","head"): s.ax(b,X,p/2); s.ax(b,Z,y/2); s.ax(b,Y,r/2)
def run(sc,rain,C,cam,fill,glow):
    arm=bpy.data.objects["Xuong"]; pb=arm.pose.bones; R=Rig(arm); SOLE=sc["sole"]; HIP=R.H["upperleg01.L"].z; ANK={k:R.H["foot."+k].copy() for k in "LR"}; UP=-SOLE; eye=V(sc["eye"]); mouth=eye+V((0,-.030,-.071))
    for p in pb: p.rotation_mode="QUATERNION"
    # ghế và cốc gắn vào điểm neo để di chuyển
    def anchor(n,at,obs): e=bpy.data.objects.new(n,None); C.objects.link(e); e.location=at; bpy.context.view_layer.update(); [(setattr(o,"parent",e),setattr(o,"matrix_parent_inverse",e.matrix_world.inverted())) for o in obs]; e.rotation_mode="QUATERNION"; return e
    ch=anchor("NeoGhe",(0,.03,0),[o for o in C.objects if o.name.split(".")[0] in("Ghe","LungGhe","Banh")]); mg=[o for o in C.objects if o.name.split(".")[0] in("Coc","CaPhe") or (o.name.startswith("Torus") and abs(o.location.x-.465)<.01)]; print("coc gom",[o.name for o in mg]); m0=V((.42,-.60,.745+.045)); cup=anchor("NeoCoc",m0,mg)
    char=[o for o in bpy.data.objects if o.name not in C.objects and o.type in("MESH","CURVES","CURVE")]; cams=[]
    # bút nằm trên vở, hơi nước trên cốc
    bk,gd=(next(m for m in bpy.data.materials if m.name.startswith(n)) for n in ("Den","KimLoai")); a,b=V((-.03,-.50,.7625)),V((.085,-.44,.7625)); d=(b-a).normalized()
    for p,q,r1,r2,m in ((a,a+d*.012,.0004,.003,gd),(a+d*.012,b,.0043,.0043,bk)): bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r1,radius2=r2,depth=(q-p).length,location=(p+q)/2,rotation=(q-p).to_track_quat("Z","Y").to_euler()); o=bpy.context.object; o.data.materials.append(m); [c.objects.unlink(o) for c in o.users_collection]; C.objects.link(o)
    st=bpy.data.materials.new("Hoi"); st.use_nodes=True; nt=st.node_tree; nt.nodes.clear(); n=lambda t,**k:(lambda o:([setattr(o,a,b) for a,b in k.items()],o)[1])(nt.nodes.new(t)); L=nt.links.new
    tc=n("ShaderNodeTexCoord"); mp=n("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(3.2,1.5,1); nz=n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.6; nz.inputs["Distortion"].default_value=1.3; L(tc.outputs["UV"],mp.inputs[0]); L(mp.outputs[0],nz.inputs[0]); cr=n("ShaderNodeMapRange"); cr.inputs[1].default_value=.50; cr.inputs[2].default_value=.72; cr.inputs[4].default_value=.30; L(nz.outputs[0],cr.inputs[0]); sx=n("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"],sx.inputs[0])
    def M(op,a_,b_): m=n("ShaderNodeMath",operation=op); [L(v,m.inputs[i]) if hasattr(v,"links") else setattr(m.inputs[i],"default_value",v) for i,v in enumerate((a_,b_))]; return m.outputs[0]
    wx=M("MULTIPLY",M("MULTIPLY",sx.outputs[0],M("SUBTRACT",1.,sx.outputs[0])),4.); wy=M("MULTIPLY",M("MULTIPLY",sx.outputs[1],M("SUBTRACT",1.,sx.outputs[1])),4.); al=M("MULTIPLY",cr.outputs[0],M("MULTIPLY",M("MULTIPLY",wx,wx),wy)); em=n("ShaderNodeEmission"); em.inputs[0].default_value=(1,.88,.75,1); em.inputs[1].default_value=.55; tr=n("ShaderNodeBsdfTransparent"); mx=n("ShaderNodeMixShader"); L(al,mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); ou=n("ShaderNodeOutputMaterial"); L(mx.outputs[0],ou.inputs[0])
    me=bpy.data.meshes.new("Hoi"); me.from_pydata([(-.055,0,0),(.055,0,0),(.055,0,.20),(-.055,0,.20)],[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(l,"uv",q) for l,q in zip(u.data,((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(st); steam=bpy.data.objects.new("Hoi",me); C.objects.link(steam); steam.location=(.42,-.60,.745+.075); steam.visible_shadow=False
    HANG={k:R.H["wrist."+k].copy() for k in "LR"}; FH={k:(R.H["f"+k],R.H["n"+k]) for k in "LR"}; sg={"L":1,"R":-1}
    def arms(k,W,pole,f,n_): R.ik("upperarm01."+k,"lowerarm01."+k,"wrist."+k,V(W),pole); R.hand(k,f,n_)
    def hold(k,ce,tilt):          # ôm cốc; ce: tâm cốc trong hệ người, tilt: nghiêng về miệng
        m=-sg[k]; Q=Quaternion(X,rad(-tilt)); f=Q@V((m*.62,-.78,0)); n_=Q@V((m*.78,.62,0)); up=Q@Z; W=V(ce)-f*.083-n_*.060-up*.004; arms(k,W,(-m*.45,.3,-1),f,n_)
        for i,a_ in ((2,(20,26,18)),(3,(18,24,18)),(4,(14,22,16)),(5,(10,20,16))): R.curl(k,i,a_)
        for b,d in (("finger1-1.",n_*.62-f*.05+up*.62),("finger1-2.",n_*.95+f*.25+up*.22),("finger1-3.",n_*.85+f*.62+up*.08)): R.point(b+k,d)
        return Matrix.Translation(ce)@Matrix((n_,up.cross(n_),up)).transposed().to_4x4()
    def solve(shot,f):          # trả về (gốc người, ma trận cốc, ghế (dời y, xoay), mắt)
        t=(f-1)/24; root=Matrix.Identity(4); cupM=None; chair=(0,0); E=(0,0); br=.8*math.sin(2*math.pi*t/4); R.reset()
        if shot==0:
            up=ss(t,.25,1.55)*(1-ss(t,3.0,4.3)); c=.14; root=Matrix.Translation((0,c,0)); chair=(c,0); R.spine(9-19*up+br*.5); R.spine(3*math.sin(t*1.5)*up,Y); R.head(9-22*up,4*up*math.sin(t*1.1))
            for k in "LR":
                s=sg[k]; R.ax("clavicle."+k,Y,-s*17*up); w0=V((s*.20,-.38-c,.815)); mid=V((s*.42,-.36,1.13)); w1=V((s*.17,-.01+.02*math.sin(t*2),1.545)); W=w0*(1-up)**2+mid*2*up*(1-up)+w1*up*up; arms(k,W,(s*1,-.25+.5*up,-.7*(1-up)),mix((-s*.42,-.9,-.09),(-s*.45,.15,1),up),mix((0,-.05,-1),(-s*.25,-1,.35),up))
                for i in (2,3,4,5): R.curl(k,i,(30*up,38*up,20*up))
                if up>.02:
                    f_,n_=R._fr(k,R.p); la=(R.p("finger2-1."+k)-R.p("finger5-1."+k)).normalized()
                    for b,d in (("finger1-1.",f_*.75+n_*.45+la*.45),("finger1-2.",f_*.55+n_*.75-la*.2),("finger1-3.",f_*.3+n_*.6-la*.7)): v=R.D[b+k].to_3x3()@(R.B[b+k].tail_local-R.B[b+k].head_local); R.point(b+k,v.normalized().lerp(d.normalized(),up))
                R.foot(k,V((s*.14,-.42-c*.6+(.03 if k=="L" else -.04),ANK[k].z-SOLE)))
        elif shot==1:
            c=.40*ss(t,.15,1.05)+.17*ss(t,1.6,2.7); st_=ss(t,1.0,2.75); ry=.40*ss(t,.15,1.05)*(1-ss(t,1.1,2.6))+.10*ss(t,1.1,2.6); ln=36*ss(t,.55,1.45)*(1-ss(t,1.55,3.0)); root=Matrix.Translation((0,ry,(UP-.012)*st_)); chair=(c,0)
            R.rot("root",Quaternion(X,rad(ln*.75)),V((0,.012,HIP))); R.spine(8*(1-st_)+ln*.35+br*.5); R.head(8*(1-st_)-ln*.55,-16*ss(t,2.6,3.7)); E=(0,-6*ss(t,2.5,3.2)); inv=root.inverted()
            for k in "LR":
                s=sg[k]; sh=ss(t,.35,.75) if k=="R" else ss(t,.70,1.10); a_=V((s*.14,-.40+.50*sh,ANK[k].z-SOLE+.03*math.sin(math.pi*sh))); R.foot(k,inv@a_,0,s*5)
                th=ss(t,.2,.95); hg=ss(t,1.55,2.8); w0=inv@V((s*.20,-.38,.815)); w1=V((s*.15,-.25,HIP+.115)) if True else 0; w2=HANG[k]+V((s*.01,0,0)); w2=R.D["spine01"]@w2 if ln>.5 else w2; W=mix(mix(w0,w1,th),w2,hg); f0=mix((-s*.42,-.9,-.09),(-s*.25,-.9,-.35),th); n0=mix((0,-.05,-1),(0,-.2,-1),th); arms(k,W,(s*1,.7,-.3),mix(f0,FH[k][0],hg),mix(n0,FH[k][1],hg))
        elif shot==2:
            T=1.30; v=.80; st_=v*T; sf=.62; x0=-1.85; y0=.60; u=t/T; lift=UP-.022+.013*math.cos(4*math.pi*(u-.06)); sway=.016*math.sin(2*math.pi*(u+.06)); root=Matrix.Translation((x0+v*t,y0+sway,lift))@Matrix.Rotation(rad(90),4,"Z"); inv=root.inverted(); py=5*math.cos(2*math.pi*u)
            R.rot("root",Quaternion(Z,rad(py)),V((0,.012,HIP))); R.rot("root",Quaternion(X,rad(2.5)),V((0,.012,HIP))); R.spine(1.5); R.spine(-1.7*py,Z); R.head(5,.6*py); E=(5,0); chair=(.05,8)
            for k,ph in (("L",0.),("R",.5)):
                c_=u+ph; i_=math.floor(c_); q=c_-i_; t0=(i_-ph)*T; ba=x0+v*t0+st_*sf/2; s=sg[k]
                if q<sf: pit=-15*(1-ss(q,0,.10)) if q<.12 else 40*ss(q,.40,sf+.02); px=ba; lz=0
                else: w=(q-sf)/(1-sf); px=ba+st_*ss(w,-.05,1.02); pit=40*(1-ss(w,0,.6))-15*ss(w,.55,1); lz=.05*math.sin(math.pi*w)
                pv=V((0,-.135,-.095)) if pit>0 else V((0,.045,-.095)); q_=Quaternion(X,rad(pit)); off=pv+q_@(-pv); base=V((px,y0,0))+Matrix.Rotation(rad(90),3,"Z")@(V((s*.085,0,.095+lz))+off); R.foot(k,inv@base,pit)
            a_=15*math.cos(2*math.pi*u); R.ax("upperarm01.L",X,-a_+2); R.ax("lowerarm01.L",X,-10-.45*max(0,a_)); cupM=hold('R',V((-.10,-.30,.80+.004*math.cos(4*math.pi*u))),0)
        elif shot==3:
            sp_=ss(t,.7,1.65)*(1-ss(t,2.65,3.7)); tl=34*ss(t,1.35,1.95)*(1-ss(t,2.35,2.95)); yw=-24; root=Matrix.Translation((1.33,-.56,UP-.010))@Matrix.Rotation(rad(yw),4,"Z"); chair=(.52,24); sw=.006*math.sin(t*1.3); R.spine(2-2*sp_+br); R.head(2-7*ss(t,1.3,2)*(1-ss(t,2.4,3)),-6+5*math.sin(t*.7)); E=(2,-3)
            for k in "LR": R.foot(k,V((ANK[k].x*1.05+sg[k]*.01,ANK[k].y+(.03 if k=="L" else -.02),ANK[k].z+.010)),0,sg[k]*9)
            R.ax("upperarm01.R",X,-2+br); mo=R.D["head"]@mouth; Q=Quaternion(X,rad(-tl)); c1=mo-Q@V((0,.036,.046)); c0=V((.05,-.27,.86+.004*br)); cupM=hold('L',mix(c0,c1,sp_)+V((0,-.045*math.sin(math.pi*sp_),0)),tl)
        else: chair=(.42,38)
        for b in R.D: R.D[b]=root@R.D[b]
        return root,(root@cupM if cupM else None),chair,E
    ey=[o for o in bpy.data.objects if o.name in("Mat.L","Mat.R")]; e0=[(o,o.matrix_world.copy(),o.matrix_basis.copy()) for o in ey]; allk=[]
    for k in range(5):
        for f in range(1,LEN+1): root,cm,cr_,E=solve(k,f); allk.append((k,f,{b:m.copy() for b,m in R.D.items()},cm,cr_,E))
    used=[b.name for b in R.B if b.name in R.used or b.name=="root"]
    def kf(o,fr,*ps): [o.keyframe_insert(p,frame=fr) for p in ps]
    for k,f,D,cm,cr_,E in allk:
        F=200*k+f
        for b in used:
            par=R.B[b].parent; Rm=R.B[b].matrix_local; M_=Rm.inverted()@(D[par.name].inverted() if par else Matrix.Identity(4))@D[b]@Rm; pb[b].rotation_quaternion=M_.to_quaternion(); kf(pb[b],F,"rotation_quaternion")
            if not par: pb[b].location=M_.to_translation(); kf(pb[b],F,"location")
        ch.location=(0,.03+cr_[0],0); ch.rotation_quaternion=Quaternion(Z,rad(cr_[1])); kf(ch,F,"location","rotation_quaternion")
        if cm: cup.location=cm.to_translation(); cup.rotation_quaternion=cm.to_quaternion()
        else: cup.location=m0; cup.rotation_quaternion=Quaternion()
        kf(cup,F,"location","rotation_quaternion"); mp.inputs["Location"].default_value=(.05*F/24,-.42*F/24,k); mp.inputs["Location"].keyframe_insert("default_value",frame=F); rain.location.z=-12.8*(((F-1)%48)/48); rain.keyframe_insert("location",index=2,frame=F)
        for o,w0,b0 in e0:
            c=w0.translation; W=Matrix.Translation(c)@(Quaternion(Z,rad(E[1]))@Quaternion(X,rad(E[0]))).to_matrix().to_4x4()@Matrix.Translation(-c)@w0; m_=(w0@b0.inverted()).inverted()@W; o.rotation_mode="QUATERNION"; o.rotation_quaternion=m_.to_quaternion(); kf(o,F,"rotation_quaternion")
        bl=math.exp(-((f-(84 if k!=3 else 12))/2.2)**2); 
        for s in "LR": q=Quaternion(R.B["orbicularis03."+s].matrix_local.to_3x3().inverted()@X,rad(24*bl+(20*ss(f/24,.9,1.6)*(1-ss(f/24,3.1,3.8)) if k==0 else 0))); pb["orbicularis03."+s].rotation_quaternion=q; kf(pb["orbicularis03."+s],F,"rotation_quaternion")
        if f==1:
            for o in char: o.hide_render=(k==4); kf(o,F,"hide_render")
            steam.hide_render=(k in (2,3)); kf(steam,F,"hide_render")
            e_=(D["head"]@eye) if k<4 else V((0,-.2,1.15))
            for n_ in ("DenVien","DenPhu","DenToc"): o=bpy.data.objects[n_]; o["p0"]=o.get("p0",list(o.location-eye)); o.location=e_+V(o["p0"]); kf(o,F,"location")
    acts=[o.animation_data.action for o in char+[steam] if o.animation_data and o.animation_data.action]
    cam("Nghi1_VuonVai",(1.42,-1.0,1.36),(-.04,.02,1.20),25,4.,(0,-.1,1.2)); cam("Nghi1_Sau",(1.05,1.75,1.50),(-.02,-.1,1.12),34,4.,(0,.1,1.1)); cam("Nghi2_DungDay",(2.05,1.45,1.55),(-.05,-.05,.98),25,5.6,(0,.1,1.1)); cam("Nghi3_DiLayNuoc",(.05,2.48,1.38),(.05,0,1.17),25,4.,(0,.62,1.4)); cam("Nghi4_UongNuoc",(-.30,.10,1.56),(1.12,-.72,1.44),40,2.8,(1.25,-.6,1.6)); cam("Nghi5_GheTrong",(1.30,1.75,1.50),(.02,-.30,.86),27,4.,(.1,-.3,.9))
    sc.frame_start,sc.frame_end=1,200*4+LEN; sc.frame_set(1)
