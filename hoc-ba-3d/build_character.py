"""Dựng nhân vật ngồi học: python build_character.py <file.blend> [số sợi tóc]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings("ignore")
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
from human import *; from character import *; import head,mats,grip
OUT=sys.argv[1]; NH=int(sys.argv[2]) if len(sys.argv)>2 else 60000
V=Vector; R=math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; vl=bpy.context.view_layer
co,vt,F,G=load_obj(); z=np.zeros_like(co)
for s in "lr": target(z,f"ears/{s}-ear-scale-incr",1)
ear=set(np.where(np.abs(z).sum(1)>.004)[0])&set(range(13380))
co=morph(co,MACRO,FACE); co[:,2]+=.343; vg=vgroups(); W=weights()
ear={i for i in ear if abs(co[i,0])>.068}; ep=co[[i for i in ear if co[i,0]>.072]]
pts=co[vg["helper-l-eye"]]; er=(pts[:,0].max()-pts[:,0].min())/2; E=(pts.max(0)+pts.min(0))/2; E[1]=pts[:,1].max()-er
body=submesh("CoThe",co,vt,F,G["body"],W); arm=armature(co,vg)
head.skin_attrs(body,E,ear); body.data.materials.append(mats.skin())
sub=body.modifiers.new("Min","SUBSURF"); sub.levels=1; sub.render_levels=2
H=np.array  # tóc và mặt dựng khi đầu còn thẳng
hm=mats.hair("Toc"); bm=mats.hair("LongMay",.86,.4)
DUNG="DUNG" in os.environ      # DUNG=1: nhân vật đứng, dùng cho cảnh nghỉ
LID,GAZE=(R(-3),R(3)) if DUNG else (R(-1),R(12))
hair_objs=[head.main_hair(body,E,ep,hm,n=NH,thick=(60000/NH)**.5),head.brows(body,E,bm)]
co2=co.copy()
for s in "lr":
    c=np.array([E[0]*(1 if s=="l" else -1),E[1],E[2]]); rot=np.array(Matrix.Rotation(LID*.92,3,"X")); i=vg[f"helper-{s}-eyelashes-2"]; co2[i]=(co[i]-c)@rot.T+c
lash=head.lashes(co2,vg,E,hm); em=mats.eye()
eyes=[head.eyeball(n,(s*E[0],E[1],E[2]),er,em) for n,s in (("Mat.L",1),("Mat.R",-1))]
gl=head.glasses(E,ep,mats.simple("Gong",(.012,.011,.012),.25,.6),mats.lens())
for o in eyes: o.rotation_euler=(GAZE,0,R(2))
# ---- tư thế
pb=arm.pose.bones
def rot(b,q,at=None):
    p=pb[b]; at=at or p.head.copy(); p.matrix=Matrix.Translation(at)@q.to_matrix().to_4x4()@Matrix.Translation(-at)@p.matrix; vl.update()
def ax(b,a,deg): rot(b,Quaternion(V(a),R(deg)))
def aim(b,end,d): rot(b,(pb[end].head-pb[b].head).rotation_difference(V(d)))
for b,d in (("spine05",3),("spine04",4),("spine03",3),("spine02",3),("spine01",2)) if not DUNG else (("spine03",1),("spine01",2)): ax(b,(1,0,0),d)
for b,d in (("neck01",3),("neck02",2),("neck03",2),("head",2)) if not DUNG else (("neck01",1),("head",1)): ax(b,(1,0,0),d)
if not DUNG: ax("head",(0,0,1),-5); ax("neck02",(0,1,0),-3)
for s,sg in (("L",1),("R",-1)):
    aim("upperleg01."+s,"lowerleg01."+s,(sg*.13,-1,-.03) if not DUNG else (sg*.035,-.03,-1)); aim("lowerleg01."+s,"foot."+s,(sg*.02,.10 if s=="L" else -.12,-1) if not DUNG else (sg*.02,.05,-1))
    aim("foot."+s,"toe2-1."+s,(sg*.12,-1,-.38)); ax("orbicularis03."+s,(1,0,0),math.degrees(LID))
    ax("clavicle."+s,(0,1,0),sg*3)
def tip(b): return pb[b].tail.copy()
def ik(s,wrist,pole):
    S0=pb["upperarm01."+s].head.copy(); T=V(wrist); a=(pb["lowerarm01."+s].head-S0).length; b=(pb["wrist."+s].head-pb["lowerarm01."+s].head).length
    d=T-S0; L=min(d.length,(a+b)*.995); n=d.normalized(); x=(a*a-b*b+L*L)/(2*L); h=math.sqrt(max(0,a*a-x*x)); p=V(pole); p=(p-n*p.dot(n)).normalized(); el=S0+n*x+p*h
    aim("upperarm01."+s,"lowerarm01."+s,el-S0); aim("lowerarm01."+s,"wrist."+s,T-pb["lowerarm01."+s].head)
def hand(s,fwd,palm):
    """Xoay bàn tay: hướng ngón + hướng lòng bàn tay, chia bớt độ xoắn cho cẳng tay."""
    def frame():
        w=pb["wrist."+s].head; f=(pb["finger3-1."+s].head-w).normalized(); a=pb["finger2-1."+s].head-pb["finger5-1."+s].head
        n=f.cross(a).normalized()*(1 if s=="L" else -1); return f,n     # n hướng ra lòng bàn tay
    fore=(pb["wrist."+s].head-pb["lowerarm01."+s].head).normalized(); tn=V(palm); 
    f,n=frame(); pr=lambda v:(v-fore*v.dot(fore)).normalized(); a=pr(n); b=pr(tn); ang=math.atan2(fore.dot(a.cross(b)),a.dot(b))
    rot("lowerarm01."+s,Quaternion(fore,ang*.25)); rot("lowerarm02."+s,Quaternion(fore,ang*.45))
    f,n=frame(); f2=V(fwd).normalized(); n2=(tn-f2*tn.dot(f2)).normalized()
    A=Matrix((f,n,f.cross(n))).transposed(); B=Matrix((f2,n2,f2.cross(n2))).transposed(); rot("wrist."+s,(B@A.transposed()).to_quaternion()); return frame()[1]
def curl(s,k,angs,n,spread=0):
    d=(pb[f"finger{k}-2.{s}"].head-pb[f"finger{k}-1.{s}"].head).normalized(); a=d.cross(n).normalized()
    if spread: rot(f"finger{k}-1.{s}",Quaternion(n,R(spread)))
    for j,g in enumerate(angs): rot(f"finger{k}-{j+1}.{s}",Quaternion(a,R(g)))
_e=lambda k,v:float(os.environ.get(k,v)); WRZ=_e("WRZ",.825); ROLL=R(_e("ROLL",43)); C1,C2,C3=_e("C1",38),_e("C2",30),_e("C3",16)   # độ cao cổ tay viết: cạnh bàn tay chạm vở
DESK=.775   # nâng tay cho đầu bút chạm mặt vở (z≈0.757)
ik("R",(-.125,-.395,WRZ),(-1,.55,-.75)); n=hand("R",(.42,-.90,-.04),(math.sin(ROLL)*.95,math.sin(ROLL)*.28,-math.cos(ROLL)))
if "DUMP" in os.environ:
    import pickle; pickle.dump(dict(rest={b.name:np.array(b.matrix_local) for b in arm.data.bones},par={b.name:(b.parent.name if b.parent else None) for b in arm.data.bones},len={b.name:b.length for b in arm.data.bones},wrist=np.array(pb["wrist.R"].matrix),n=np.array(n),co=co[:13380],faces=[[c[0] for c in F[i]] for i in G["body"]],vt=[[c[1] for c in F[i]] for i in G["body"]],uv=vt,W={k:v for k,v in W.items() if k.endswith(".R") and ("finger" in k or "wrist" in k or "metacarpal" in k)}),open(os.environ["DUMP"],"wb")); os._exit(0)
import json; GR=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cam_but.json")))     # thế cầm bút ba ngón, giải sẵn
if not DUNG:
    ik("R",GR["wrist"],(-1,.55,-.75)); n=hand("R",GR["fwd"],GR["palm"])
    for b_,q_ in GR["rot"].items(): pb[b_].matrix_basis=Quaternion(q_).to_matrix().to_4x4()
    vl.update(); mw=pb["wrist.R"].matrix.copy(); tipP=mw@V(GR["tip"]); pd=(mw.to_3x3()@V(GR["dir"])).normalized(); print("ngoi but",tipP,"huong",pd)
def reach(chain,end,goal,it=30):
    for _ in range(it):
        for b in reversed(chain):
            h=pb[b].head.copy(); q=(tip(end)-h).rotation_difference(goal-h); a,g=q.to_axis_angle(); rot(b,Quaternion(a,max(-.12,min(.12,g))))
if not DUNG:
    ik("L",(.205,-.400,DESK+.046),(1,.5,-.7)); n2=hand("L",(-.42,-.90,-.09),(-.10,-.06,-1))
    for k,a,sp in ((2,(12,16,10),3),(3,(14,18,11),0),(4,(17,20,12),-3),(5,(20,20,12),-7)): curl("L",k,a,n2,-sp)
    ax("finger1-1.L",(0,0,1),-10)
else:
    for s,sg in (("L",1),("R",-1)):         # tay buông tự nhiên
        aim("upperarm01."+s,"lowerarm01."+s,(sg*.26,.03,-1)); aim("lowerarm01."+s,"wrist."+s,(sg*.12,-.26,-1)); n_=hand(s,(sg*.05,-.20,-1),(-sg*1,.25,0))
        for k,a in ((2,(14,20,12)),(3,(18,24,14)),(4,(22,28,16)),(5,(24,30,16))): curl(s,k,a,n_)
# bút: đi qua điểm chụm ngón cái - ngón trỏ, tựa lên khớp ngón trỏ
# ---- quần áo từ lưới mẫu
def cloth(name,cond,off):
    idx=[i for i in G["helper-tights"] if cond(co[[c[0] for c in F[i]]].mean(0))]; o=submesh(name,co,vt,F,idx,W)
    me=o.data; P=np.array([v.co for v in me.vertices]); bmm=bmesh.new(); bmm.from_mesh(me); bmesh.ops.recalc_face_normals(bmm,faces=bmm.faces); bmm.to_mesh(me); bmm.free()
    N_=np.array([v.normal for v in me.vertices]); 
    if (N_*(P-P.mean(0))).sum()<0: N_=-N_; me.flip_normals()
    me.vertices.foreach_set("co",(P+N_*(off(P)[:,None] if callable(off) else off)).ravel()); return o
J=lambda n:co[vg["joint-"+n]].mean(0)
def knit_uv(o):
    me=o.data; uv=me.uv_layers.new(name="len"); P=np.array([v.co for v in me.vertices]); sh,el,wr=J("l-shoulder"),J("l-elbow"),J("l-hand"); L1=np.linalg.norm(el-sh)
    for p in me.polygons:
        c=P[list(p.vertices)]; m=c.mean(0); s=1 if m[0]>0 else -1; ar=abs(m[0])>.185; q=c*[s,1,1]
        if ar:
            up=(q.mean(0)-el)@(wr-sh)<0; a,b=(sh,el) if up else (el,wr); d=(b-a)/np.linalg.norm(b-a); e1=np.cross(d,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(d,e1)
            v=(q-a)@d+(0 if up else L1); an=np.arctan2((q-a)@e2,(q-a)@e1); rad=.056
        else: v=c[:,2]; an=np.arctan2(c[:,0],-c[:,1]+.02); rad=.155
        an=np.where(an-an[0]>math.pi,an-2*math.pi,an); an=np.where(an-an[0]<-math.pi,an+2*math.pi,an)
        for li,a_,v_ in zip(p.loop_indices,an,v): uv.data[li].uv=(a_*rad,v_)
hz=J("l-upper-leg")[2]; nz=J("neck")[2]; WR=J("l-hand")
def wristd(c): d=WR-J("l-elbow"); return (np.array([abs(c[0]),c[1],c[2]])-WR)@(d/np.linalg.norm(d))
def neckcut(c): return c[2]<nz-.004+(.024 if c[1]>.0 else -.014*min(1,max(0,(-c[1])/.06)))
sw=cloth("AoLen",lambda c:c[2]>hz-.03 and neckcut(c) and (abs(c[0])<.3 or wristd(c)<-.006) and not(abs(c[0])<.27 and c[2]<hz-.03),lambda P:.010+.007*(np.abs(P[:,0])<.2)); knit_uv(sw)
tee=cloth("AoThun",lambda c:nz-.032<c[2]<nz+.010+(.024 if c[1]>0 else -.008) and abs(c[0])<.085,.0035); pants=cloth("Quan",lambda c:c[2]<hz+.17 and abs(c[0])<.32 and c[2]>-.40 and not(abs(c[0])>.25 and c[2]>.3),lambda P:.011-.007*head.ss(P[:,2],hz,hz+.05)); socks=cloth("Tat",lambda c:c[2]<-.30,.004)
for o in (body,sw,tee,pants,socks): m=o.modifiers.new("Xuong","ARMATURE"); m.object=arm; m.use_deform_preserve_volume=True
body.modifiers.move(1,0)
def freeze(o,lv=None):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); 
    for m in list(o.modifiers): o.modifiers.remove(m)
    o.data=me; vl.update()
def freeze_low(o):
    s=[m for m in o.modifiers if m.type=="SUBSURF"]
    for m in s: m.show_viewport=False
    vl.update(); freeze(o)
freeze_low(body)
if not DUNG: hz_=[(v.co.z,tuple(v.co)) for v in body.data.vertices if -.2<v.co.x<.03 and -.6<v.co.y<-.40 and .7<v.co.z<.9]; print("tay thap nhat",min(hz_)); print("KQ",[os.environ.get(k) for k in ("ROLL","WRZ","C1","C2")],"thap",round(min(hz_)[0],4),"dz",round(pd.z,2),"tip",[round(q,3) for q in tipP])
if "POSE" in os.environ: os._exit(0)
pass
freeze(tee); freeze(pants); freeze(socks)
s=sw.modifiers.new("s","SUBSURF"); s.levels=2; s.subdivision_type="CATMULL_CLARK"; freeze(sw)
print("sweater verts",len(sw.data.vertices))
def loops(o):
    b=bmesh.new(); b.from_mesh(o.data); ed=[e for e in b.edges if e.is_boundary]; seen=set(); out=[]; adj={}
    for e in ed:
        for v in e.verts: adj.setdefault(v.index,[]).append(e.other_vert(v).index)
    for st in adj:
        if st in seen: continue
        l=[st]; seen.add(st)
        while True:
            nx=[q for q in adj[l[-1]] if q not in seen]
            if not nx: break
            l.append(nx[0]); seen.add(nx[0])
        out.append(l)
    b.free(); return out
LP=[l for l in loops(sw) if len(l)>20]
# mô phỏng vải: thả áo rơi lên người cho ra nếp
pin=sw.vertex_groups.new(name="ghim")
for l in LP: pin.add(l,1.,"REPLACE")
body.modifiers.new("va","COLLISION"); body.collision.thickness_outer=.004; body.collision.cloth_friction=12
c=sw.modifiers.new("vai","CLOTH"); q=c.settings; q.quality=5; q.mass=.45; q.tension_stiffness=q.compression_stiffness=18; q.shear_stiffness=6; q.bending_stiffness=.35; q.shrink_min=-.055; q.vertex_group_mass="ghim"; q.pin_stiffness=.6; q.air_damping=2
c.collision_settings.distance_min=.004; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.003; c.collision_settings.collision_quality=3; c.point_cache.frame_end=26
for f in range(1,21): sc.frame_set(f)
freeze(sw); body.modifiers.remove(body.modifiers["va"]); sc.frame_set(1)
P=np.array([v.co for v in sw.data.vertices])
for s in "LR":      # bóp cổ tay áo cho ôm
    a=np.array(pb["wrist."+s].head); d=np.array(pb["lowerarm01."+s].head)-a; d/=np.linalg.norm(d); t=(P-a)@d; rd=np.linalg.norm(P-a-t[:,None]*d,axis=1); i=(t>-.03)&(t<.06)&(rd<.09)
    k=1-.20*(1-head.ss(t[i],.004,.055)); ax_=a+t[i][:,None]*d; P[i]=ax_+(P[i]-ax_)*k[:,None]
nb=np.zeros((len(P),1)); ei=np.empty(len(sw.data.edges)*2,int); sw.data.edges.foreach_get("vertices",ei); ei=ei.reshape(-1,2)
np.add.at(nb,ei[:,0],1); np.add.at(nb,ei[:,1],1); fx=np.ones((len(P),1)); fx[[i for l in LP for i in l]]=0
for k_ in range(14):    # làm dịu nếp nhăn vụn, giữ nếp gấp lớn
    q_=np.zeros_like(P); np.add.at(q_,ei[:,0],P[ei[:,1]]); np.add.at(q_,ei[:,1],P[ei[:,0]]); P+=fx*(.55 if k_%2==0 else -.40)*(q_/nb-P)
lc=max(LP,key=lambda l:P[l][:,2].mean()); mc=P[lc].mean(0); u_,s_,vh=np.linalg.svd(P[lc]-mc); nn=vh[2]*np.sign(vh[2][2]); t=(P-mc)@nn; ra=P-mc-t[:,None]*nn; i=(t>-.05)&(np.linalg.norm(ra,axis=1)<.13)
P[i]-=ra[i]*(.13*head.ss(t[i],-.05,.0))[:,None]      # ôm cổ áo
sw.data.vertices.foreach_set("co",P.ravel()); sw.data.update(); print("sim bounds",P.min(0),P.max(0))
# áo rơi thẳng kiểu nam: vải căng qua chỗ lõm (eo, rãnh lưng, khe mông), không bó theo người
def drape(P):
    gi={g.index:g.name for g in sw.vertex_groups}; arw=np.array([min(1,sum(g.weight for g in v.groups if any(k in gi[g.group] for k in ("upperarm","lowerarm","wrist","finger","shoulder01")))) for v in sw.data.vertices])
    tz=arw<.5; top=P[tz][:,2].max()-.13; bot=P[tz][:,2].min(); nb_=int((top-bot)/.015)+1; zz=np.linspace(bot,top,nb_); TH=72; th=np.linspace(-math.pi,math.pi,TH,endpoint=False); rr=[];cc=[]
    for z in zz:
        q=P[tz&(abs(P[:,2]-z)<.011)][:,:2]; cc.append((np.percentile(q,3,0)+np.percentile(q,97,0))/2)
    cf=[np.polyfit(zz,np.array(cc)[:,k],2) for k in (0,1)]; C=lambda z:np.stack([np.polyval(c,z) for c in cf],-1)
    for z in zz:
        q=P[tz&(abs(P[:,2]-z)<.011)][:,:2]-C(z); q_=q@np.array([np.cos(th),np.sin(th)]); sup=q_.max(0)            # hàm tựa của bao lồi
        rr.append((sup[None,:]/np.clip(np.cos(th[:,None]-th[None,:]),.05,None)+1e3*(np.cos(th[:,None]-th[None,:])<.06)).min(1))
    R_=np.array(rr)
    E=R_.copy()                                                     # bao lõm theo chiều cao: chỗ eo thắt được kéo thẳng
    for a in range(nb_):
        for b in range(a+2,nb_): u=np.linspace(0,1,b-a+1)[:,None]; E[a:b+1]=np.maximum(E[a:b+1],R_[a]*(1-u)+R_[b]*u)
    T=R_+(E-R_)*.8
    for _ in range(3): T=(np.roll(T,1,1)+2*T+np.roll(T,-1,1))/4; T[1:-1]=(T[:-2]+2*T[1:-1]+T[2:])/4
    rel=P[:,:2]-C(P[:,2]); r0=np.linalg.norm(rel,axis=1); an=(np.arctan2(rel[:,1],rel[:,0])+math.pi)/(2*math.pi)*TH; zi=np.clip((P[:,2]-bot)/(top-bot)*(nb_-1),0,nb_-1.001)
    a0=np.floor(an).astype(int)%TH; fa=an-np.floor(an); z0=zi.astype(int); fz=zi-z0; bl=lambda z:T[z,a0]*(1-fa)+T[z,(a0+1)%TH]*fa; tg=bl(z0)*(1-fz)+bl(z0+1)*fz
    fold=.0035*np.sin(P[:,2]*62+5*np.sin(an/TH*2*math.pi*2+1))*np.exp(-((P[:,2]-(bot+.13))/.07)**2)          # vài nếp mềm gần thắt lưng
    k=(1-head.ss(arw,.05,.5))*(1-head.ss(P[:,2],top-.05,top+.03)); up=np.clip(tg-r0,0,.09)*.88+fold; Q=P.copy(); Q[:,:2]+=rel/r0[:,None]*(up*k)[:,None]; print("ao noi them (mm) max",round((up*k).max()*1000,1)); return Q
P=drape(P)
if DUNG:                        # tay áo và bắp vai gọn lại (nhân vật đứng có cảnh giơ tay)
    for s in "LR":
        a=np.array(pb["upperarm01."+s].head); b_=np.array(pb["lowerarm01."+s].head); c_=np.array(pb["wrist."+s].head); d1=(b_-a)/np.linalg.norm(b_-a); d2=(c_-b_)/np.linalg.norm(c_-b_); L1,L2=np.linalg.norm(b_-a),np.linalg.norm(c_-b_)
        sd_=P[:,0]*(1 if s=="L" else -1)>0; t1=np.clip((P-a)@d1,0,L1); t2=np.clip((P-b_)@d2,0,L2); q1=a+t1[:,None]*d1; q2=b_+t2[:,None]*d2; e1=np.linalg.norm(P-q1,axis=1); e2=np.linalg.norm(P-q2,axis=1); up_=e1<e2; q_=np.where(up_[:,None],q1,q2); rd=np.minimum(e1,e2)
        gi={g.index:g.name for g in sw.vertex_groups}; w_=np.array([min(1,sum(g.weight for g in v.groups if any(k in gi[g.group] for k in ("upperarm","lowerarm")))) for v in sw.data.vertices]); w_=head.ss(w_,.25,.95)*sd_
        k_=.80+.14*head.ss(np.where(up_,0,t2/L2),.35,.95); P=q_+(P-q_)*(1-(1-k_)*w_)[:,None]
ms=(np.abs(P[:,0])<.10)&(P[:,1]>P[:,1].max()-.16)&(P[:,2]<P[:,2].min()+.24); mw_=(ms*(1-head.ss(np.abs(P[:,0]),.05,.10)))[:,None]
for k_ in range(90): q_=np.zeros_like(P); np.add.at(q_,ei[:,0],P[ei[:,1]]); np.add.at(q_,ei[:,1],P[ei[:,0]]); P+=mw_*.6*(q_/nb-P)      # xoá vệt hằn giữa lưng
for k_ in range(6): q_=np.zeros_like(P); np.add.at(q_,ei[:,0],P[ei[:,1]]); np.add.at(q_,ei[:,1],P[ei[:,0]]); P+=fx*(.5 if k_%2==0 else -.3)*(q_/nb-P)
sw.data.vertices.foreach_set("co",P.ravel()); sw.data.update()
# lưng quần nằm hẳn trong áo
from mathutils.bvhtree import BVHTree
tb=BVHTree.FromPolygons([V(p) for p in P],[tuple(p.vertices) for p in sw.data.polygons])
for v in pants.data.vertices:
    if v.co.z>.50:
        q_,n_,_,d_=tb.find_nearest(v.co)
        if d_<.06 and (v.co-q_).dot(n_)>-.007 and v.co.z>P[min(LP,key=lambda l:P[l][:,2].mean())][:,2].mean()-.004: v.co=q_-n_*.007
# bo cổ / cổ tay / lai áo
rib=mats.knit("BoLen",(.40,.33,.25,1),(.66,.58,.47,1),rib=True)
def band(o,l,r,h,push,sc_=1.):
    C=P[l]; C=C.mean(0)+(C-C.mean(0))*sc_
    for _ in range(45 if h<.015 else 90 if h>.02 else 10): C=(np.roll(C,1,0)+2*C+np.roll(C,-1,0))/4
    m=C.mean(0); u,s_,vh=np.linalg.svd(C-m); nn=vh[2]; nn=nn*np.sign(nn@push); n=len(C); K=12; vs=[];fs=[];seg=np.linalg.norm(C-np.roll(C,1,0),axis=1).cumsum(); uvv=[]
    for i in range(n):
        o_=C[i]-m; o_-=nn*(o_@nn); o_/=np.linalg.norm(o_)
        for j in range(K): a=2*math.pi*j/K; vs.append(C[i]+o_*(r*math.cos(a)-.001)+nn*(h*math.sin(a)+h*.55)); uvv.append((seg[i],j*.004))
    for i in range(n):
        for j in range(K): fs.append([i*K+j,((i+1)%n)*K+j,((i+1)%n)*K+(j+1)%K,i*K+(j+1)%K])
    me=bpy.data.meshes.new("Bo"); me.from_pydata([tuple(v) for v in vs],[],fs); uv=me.uv_layers.new(name="len")
    for p in me.polygons:
        for li,vi in zip(p.loop_indices,p.vertices): uv.data[li].uv=(uvv[vi][0] if not(p.index//K==n-1 and vi<K) else uvv[(n-1)*K][0]+.004,uvv[vi][1])
    me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.materials.append(rib); b=bpy.data.objects.new("Bo",me); sc.collection.objects.link(b); return b
bands=[]
for l in LP:
    m=P[l].mean(0); print("loop",len(l),m.round(3))
    if m[2]>1.0: bands.append((band(sw,l,.0060,.0125,np.array([0,-.2,1.])),"spine01"))
    elif abs(m[0])>.05 and (DUNG or m[1]<-.2): s="L" if m[0]>0 else "R"; bands.append((band(sw,l,.0045,.017,np.array(pb["wrist."+s].head-pb["lowerarm02."+s].head)),"lowerarm02."+s))
    else: bands.append((band(sw,l,.006,.022,np.array([0,0,-1.])),"root"))
sw.data.materials.clear(); sw.data.materials.append(mats.knit("Len",(.40,.33,.25,1),(.66,.58,.47,1)))
tee.data.materials.append(mats.fabric("Thun",(.75,.75,.74))); pants.data.materials.append(mats.fabric("QuanMat",(.045,.05,.065))); socks.data.materials.append(mats.fabric("TatMat",(.55,.53,.5)))
for o in (sw,tee,pants,socks): o.modifiers.new("Day","SOLIDIFY").thickness=.0015; m=o.modifiers.new("Min","SUBSURF"); m.levels=0 if o is sw else 1; m.render_levels=1
m=body.modifiers.new("Min","SUBSURF"); m.levels=1; m.render_levels=2
# da nằm dưới áo thì giấu đi cho khỏi lòi
orig=np.empty(len(body.data.vertices),int); body.data.attributes["orig"].data.foreach_get("value",orig); C0=co[orig]
vis=np.array([(c[2]>nz-.075 and abs(c[0])<.12) or (abs(c[0])>.3 and wristd(c)>-.035) for c in C0]); g_=body.vertex_groups.new(name="hien"); g_.add([int(i) for i in np.where(vis)[0]],1.,"REPLACE")
mk=body.modifiers.new("GiauDa","MASK"); mk.vertex_group="hien"; body.modifiers.move(1,0)
# bút
def cyl(name,a,b,r1,r2,mat):
    a,b=V(a),V(b); bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r1,radius2=r2,depth=(b-a).length,location=(a+b)/2,rotation=(b-a).to_track_quat("Z","Y").to_euler()); o=bpy.context.object; o.name=name; bpy.ops.object.shade_smooth_by_angle(); o.data.materials.append(mat); return o
pen=[]
if not DUNG:
    bk=mats.simple("ButDen",(.015,.016,.02),.22); gd=mats.simple("ButVang",(.85,.6,.25),.22,1.)
    pen=[cyl("But",tipP,tipP+pd*.010,.0004,.0026,gd),cyl("But",tipP+pd*.010,tipP+pd*.026,.0026,.0043,gd),cyl("But",tipP+pd*.026,tipP+pd*.138,.0044,.0044,bk),cyl("But",tipP+pd*.088,tipP+pd*.091,.0047,.0047,gd)]
# ---- gắn đồ trên đầu theo xương đầu, rồi lấy tư thế ngồi làm tư thế gốc
D=pb["head"].matrix@arm.data.bones["head"].matrix_local.inverted()
for o in hair_objs+eyes+gl+[l[0] for l in lash]: o.matrix_world=D@o.matrix_world
bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); vl.objects.active=arm; bpy.ops.object.mode_set(mode="POSE"); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode="OBJECT"); vl.update()
def att(o,b):
    w=o.matrix_world.copy(); o.parent=arm; o.parent_type="BONE"; o.parent_bone=b; vl.update(); o.matrix_world=w
for o in hair_objs+gl: att(o,"head")
for o,b in zip(eyes,("head","head")): att(o,b)
for o,b in lash: att(o,b)
for o in pen: att(o,"finger2-1.R")
for o,b in bands: att(o,b)
for o in (body,sw,tee,pants,socks):
    m=o.modifiers.new("Xuong","ARMATURE"); m.object=arm; o.modifiers.move(len(o.modifiers)-1,0); o.parent=arm
sc["dung"]=DUNG
if not DUNG: sc["pen_tip"]=list(tipP)
mo_=[k for k in vg if "mouth" in k]; print("mieng",mo_); mu_=co[vg["joint-mouth"]].mean(0) if "joint-mouth" in vg else E+np.array([-E[0],-.03,-.07]); sc["mouth"]=list(D@V(mu_))
sc["sole"]=float(min((v.co.z for v in socks.data.vertices)))
sc["hip"]=[float(x) for x in arm.data.bones["upperleg01.L"].head_local]
print("san",sc["sole"],"hong",list(sc["hip"]),"mieng",list(sc["mouth"]))
sc["eye"]=list((eyes[0].matrix_world.translation+eyes[1].matrix_world.translation)/2)
print("eye",list(sc["eye"]))
for i in bpy.data.images: 
    if i.filepath: i.pack()
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
