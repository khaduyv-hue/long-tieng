"""Biến nhân vật thành kiểu anime: python anime.py hoc-ba.blend hand.pkl ra.blend  (mặt, mắt, tóc mảng; màu phẳng). Viền nét vẽ ở anime_ghep.py"""
import sys,bpy,math,pickle,os,numpy as np; from mathutils import Matrix,Vector as V; from mathutils.bvhtree import BVHTree; from PIL import Image,ImageDraw,ImageFilter
SRC,PKL,OUT=sys.argv[1:4]; TMP=os.path.dirname(os.path.abspath(OUT)); bpy.ops.wm.open_mainfile(filepath=SRC); sc=bpy.context.scene; arm=bpy.data.objects["Xuong"]; arm.data.pose_position="REST"; bpy.context.view_layer.update()
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
R0=pickle.load(open(PKL,"rb"))["rest"]["head"]; D=np.array(arm.data.bones["head"].matrix_local)@np.linalg.inv(R0); Di=np.linalg.inv(D)
body=bpy.data.objects["CoThe"]; me=body.data; n=len(me.vertices); P=np.empty(n*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3); Q=np.empty(n*3); me.attributes["rest"].data.foreach_get("vector",Q); Q=Q.reshape(-1,3).copy(); Q0=Q.copy()
eL=(np.array(bpy.data.objects["Mat.L"].matrix_world.translation)); E=(Di@np.r_[eL,1])[:3]; ex,ey,ez=E; print("mat",E.round(4)); head_=Q[:,2]>ez-.17
# ---- khuôn mặt: làm phẳng chi tiết thật, thon cằm, mũi nhỏ
from scipy.interpolate import PchipInterpolator
# mỗi hàng: z trước, z bên, trước F, nửa rộng W, sau B, độ vuông n  (so với tâm mắt)
RW=np.array([(.1245,.1245,.070,.004,.082,2),(.119,.119,.043,.032,.110,2),(.100,.100,.012,.053,.142,2.1),(.080,.080,-.008,.064,.163,2.2),(.060,.060,-.019,.0695,.177,2.3),(.040,.040,-.0245,.0730,.185,2.35),(.020,.020,-.0265,.0740,.186,2.35),(.0,.0,-.0250,.0732,.180,2.35),(-.020,-.018,-.0270,.0722,.170,2.3),(-.040,-.032,-.0285,.0705,.160,2.2),(-.060,-.043,-.0285,.0685,.152,2.05),(-.080,-.052,-.0280,.0660,.147,1.85),(-.097,-.058,-.0275,.0635,.143,1.68),(-.108,-.062,-.0255,.0610,.140,1.60),(-.1135,-.064,-.0195,.0585,.138,1.56)])
rw=PchipInterpolator(np.linspace(0,1,len(RW)),RW)(np.linspace(0,1,110)); NC=160; YC=.055; HV=[]
for zf,zs,F,W_,B,nn in rw:
    for j_ in range(NC):
        ph=2*math.pi*j_/NC; c_,s_=math.cos(ph),math.sin(ph); yc=YC if F<.02 else (F+B)/2; yc=yc if F<.0 else YC+(yc-YC)*min(1,F/.03); e=2/(nn if c_>0 else 2.); x=W_*abs(s_)**e*np.sign(s_); y=yc-(yc-F)*abs(c_)**e if c_>0 else yc+(B-yc)*abs(c_)**e; k=min(1,abs(ph if ph<math.pi else 2*math.pi-ph)/(math.pi/2)); HV.append((x,y,zf+(zs-zf)*k**1.25*(1.6-.6*k)))
HV=np.array(HV); last=HV[-NC:].copy(); mid=np.array([0,.062,-.075])
for u,dz in ((.86,.0015),(.62,.006),(.30,.010),(.02,.012)): q=mid+(last-mid)*u; q[:,2]=last[:,2]*u+mid[2]*(1-u)+dz*0; HV=np.vstack([HV,q])
fr=1-ss(HV[:,1],-.01,.03); x,z=HV[:,0],HV[:,2]
nz=np.where(z<-.041,.0055,.017); HV[:,1]-=fr*(.0125*np.exp(-((z+.041)/nz)**2-(x/.0058)**2)+.0035*np.exp(-((z+.018)/.014)**2-(x/.006)**2)); HV[:,1]-=fr*(.0016*np.exp(-((z+.069)/.009)**2-(x/.014)**2)+.002*np.exp(-((z+.101)/.010)**2-(x/.013)**2)); HV[:,1]+=.0025*fr*np.exp(-((z+.006)/.013)**2-((np.abs(x)-.033)/.018)**2)
HV+=np.array([0,ey,ez]); nr=len(HV)//NC; HF=[(i*NC+j_,(i+1)*NC+j_,(i+1)*NC+(j_+1)%NC,i*NC+(j_+1)%NC) for i in range(nr-1) for j_ in range(NC)]
kill=[o for o in bpy.data.objects if o.name.split(".")[0] in("Toc","LongMay","LongMi","Mat","TrongKinh")]; [bpy.data.objects.remove(o) for o in kill]
bv=BVHTree.FromPolygons([V(q) for q in HV],HF)
# ---- vật liệu phẳng
KEY=(-.75,-1.35,1.75)
def srgb(h): c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
idx=[0]
def cel(name,lit,sh,th=.12,hi=None,hth=.9,deep=None,dth=-.45):
    m=bpy.data.materials.new("A_"+name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; g=N("ShaderNodeNewGeometry"); dp=N("ShaderNodeVectorMath"); dp.operation="DOT_PRODUCT"; t.links.new(g.outputs["Normal"],dp.inputs[0]); lv=N("ShaderNodeVectorMath"); lv.operation="SUBTRACT"; lv.inputs[0].default_value=KEY; t.links.new(g.outputs["Position"],lv.inputs[1]); ln=N("ShaderNodeVectorMath"); ln.operation="NORMALIZE"; t.links.new(lv.outputs[0],ln.inputs[0]); t.links.new(ln.outputs[0],dp.inputs[1]); r=N("ShaderNodeValToRGB"); r.color_ramp.interpolation="CONSTANT"; mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; t.links.new(dp.outputs["Value"],mr.inputs[0]); t.links.new(mr.outputs[0],r.inputs[0])
    st=[(-1,deep or sh),(dth,sh),(th,lit)]+([(hth,hi)] if hi else []); e_=r.color_ramp.elements; e_[0].position=0; e_[0].color=srgb(st[0][1]); e_[1].position=(st[1][0]+1)/2; e_[1].color=srgb(st[1][1])
    for p_,c_ in st[2:]: q=e_.new((p_+1)/2); q.color=srgb(c_)
    em=N("ShaderNodeEmission"); o=N("ShaderNodeOutputMaterial"); t.links.new(r.outputs[0],em.inputs[0]); t.links.new(em.outputs[0],o.inputs[0]); idx[0]+=1; m.pass_index=idx[0]; return m
def flat(name,c):
    m=bpy.data.materials.new("A_"+name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); em=t.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=srgb(c); o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(em.outputs[0],o.inputs[0]); idx[0]+=1; m.pass_index=idx[0]; return m
def decal(name,img):
    m=bpy.data.materials.new("A_"+name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; i=N("ShaderNodeTexImage"); i.image=bpy.data.images.load(img); i.extension="CLIP"; i.image.pack(); em=N("ShaderNodeEmission"); tr=N("ShaderNodeBsdfTransparent"); mx=N("ShaderNodeMixShader"); o=N("ShaderNodeOutputMaterial"); L=t.links.new; L(i.outputs[0],em.inputs[0]); L(i.outputs[1],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m.pass_index=0; return m
skin=cel("Da","FFE3D0","EDB09F",.02,deep="D98F86",dth=-.62); fskin=cel("Mat","FFE3D0","F0B8A6",-.12); neck=flat("Co","E9A999"); wool=cel("Len","F6EEDF","C6B4B8",.10,deep="A592A6",dth=-.50); rib=cel("BoLen","EFE4D2","B9A6AD",.10); pants=cel("Quan","4A5168","2F3449",.1); hairm=cel("Toc","2E2B3C","1B1926",.22,hi="4C4A6B",hth=.965); ink=flat("Kinh","1A1822"); gold=flat("Vang","D9A24E"); penm=cel("But","34343F","17171E",.3); white=cel("Trang","FFFFFF","C9CBDD",.1)
M={"Da":skin,"Len":wool,"BoLen":rib,"QuanMat":pants,"Gong":ink,"ButVang":gold,"ButDen":penm,"Thun":white,"TatMat":white}
C=bpy.data.collections["Phong"]; ch=[]
for o in bpy.data.objects:
    if o.name in C.objects or o.type not in("MESH","CURVE"): continue
    ch.append(o)
    for s_ in o.material_slots:
        if s_.material and s_.material.name in M: s_.material=M[s_.material.name]
def add(name,vs,fs,mat,uv=None,smooth=True):       # lưới trong hệ đầu thẳng -> gắn vào xương đầu
    m_=bpy.data.meshes.new(name); m_.from_pydata([tuple((D@np.r_[v,1])[:3]) for v in vs],[],fs); m_.materials.append(mat); m_.polygons.foreach_set("use_smooth",[smooth]*len(fs))
    if uv is not None:
        u=m_.uv_layers.new(name="UVMap")
        for l in m_.loops: u.data[l.index].uv=uv[l.vertex_index]
    o=bpy.data.objects.new(name,m_); sc.collection.objects.link(o); w=o.matrix_world.copy(); o.parent=arm; o.parent_type="BONE"; o.parent_bone="head"; bpy.context.view_layer.update(); o.matrix_world=w; ch.append(o); return o
add("AMat0",HV,HF,fskin)
ea=set(pickle.load(open(PKL,"rb"))["ear"]) if "ear" in pickle.load(open(PKL,"rb")) else None
og=np.empty(n,int); me.attributes["orig"].data.foreach_get("value",og); rl=Q0-E; isear=(np.abs(rl[:,0])>.0715)&(np.abs(rl[:,2]+.02)<.045)&(rl[:,1]>.03)&(rl[:,1]<.10)
cut=(rl[:,2]>-.21)&((rl[:,2]>-.080)|((rl[:,1]<.036)&(rl[:,2]>-.150)&(np.abs(rl[:,0])<.09)))&~isear&(np.abs(rl[:,0])<.12); body.data.materials.append(neck); nk=len(body.data.materials)-1
for p_ in me.polygons:
    q=rl[list(p_.vertices)].mean(0)
    if -.27<q[2]<-.07 and abs(q[0])<.075: p_.material_index=nk
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(cut)[0]],context="VERTS"); bm.to_mesh(me); bm.free(); me.update()
# ---- mắt, mày, miệng: vẽ 2D rồi ốp lên mặt
SSA=4; PX=9000    # điểm ảnh mỗi mét
def canvas(w,h): return Image.new("RGBA",(int(w*PX),int(h*PX)),(0,0,0,0))
def bez(p,k=40):
    p=np.array(p,float); t=np.linspace(0,1,k)[:,None]; o=0; n_=len(p)-1
    for i,q in enumerate(p): o=o+math.comb(n_,i)*t**i*(1-t)**(n_-i)*q
    return o
def spl(p,k=16):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,k,endpoint=False)[:,None]; o.append(.5*(2*q[i]+(q[i+1]-q[i-1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*t**3))
    return np.vstack(o+[p[-1:]])
EW,EH=.050,.040; ES=1.16
def eye_img(path,open_=.80,look=(0.,-.0012)):
    """mắt trái của nhân vật, x tăng = phía đuôi mắt (mm quanh tâm)"""
    im=canvas(EW,EH); T=lambda pts:[((x*.001+EW/2)*PX,(EH/2-y*.001)*PX) for x,y in pts]; up=spl([(-15.5,-3.2),(-12,2.8*open_),(-5,7.6*open_),(3,8.6*open_),(10,6.0*open_),(15.5,.6)]); lo=spl([(15.5,.6),(12.5,-5.0),(5,-8.0),(-4,-8.0),(-11,-6.2),(-15.5,-3.2)])
    msk=Image.new("L",im.size,0); ImageDraw.Draw(msk).polygon(T(np.vstack([up,lo])),fill=255); lay=Image.new("RGBA",im.size,(250,250,252,255)); dr=ImageDraw.Draw(lay); cx,cy=look[0]*1000,look[1]*1000-.2
    el=lambda x,y,rx,ry,c:dr.polygon(T([(x+rx*math.cos(t),y+ry*math.sin(t)) for t in np.linspace(0,2*math.pi,80)]),fill=c)
    el(cx,cy,7.9,9.0,(38,26,34,255)); 
    for k in range(26): u=k/25; el(cx,cy-.2-1.0*u,7.0*(1-.42*u),8.1*(1-.42*u),tuple(int(a_+(b_-a_)*u) for a_,b_ in zip((74,46,44),(176,112,72)))+(255,))
    el(cx,cy+.2,3.3,4.2,(26,18,26,255)); sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).polygon(T(np.vstack([up+[0,1],(up-[0,3.6])[::-1]])),fill=(58,40,66,120)); lay=Image.alpha_composite(lay.convert("RGBA"),sh); dr=ImageDraw.Draw(lay); el(cx-2.7,cy+3.0,2.1,2.4,(255,255,255,255)); el(cx+2.6,cy-3.8,1.1,1.3,(255,240,220,235)); im.paste(lay,(0,0),msk); dr=ImageDraw.Draw(im)
    w=np.interp(np.linspace(0,1,len(up)),[0,.15,.55,.85,1],[.5,1.5,2.3,2.6,1.2]); lash=np.vstack([up+np.c_[0*w,w],(up-np.c_[0*w,.35+0*w])[::-1]]); c=(30,22,30,255); dr.polygon(T(lash),fill=c); dr.polygon(T(spl([(12.0,4.8*open_+1.8),(16.2,3.0),(19.2,3.6),(16.6,.6),(15.0,-1.2),(13.2,2.2)])),fill=c); dr.line(T(lo[2:46]),fill=(96,56,58,255),width=int(.55e-3*PX)); lid=spl([(-10.5,7.4*open_+2.0),(-4,11.0*open_+1.6),(4,12.0*open_+1.6),(11,9.2*open_+2.0)]); dr.line(T(lid),fill=(150,92,84,255),width=int(.5e-3*PX)); im.save(path)
def brow_img(path):
    im=canvas(.060,.026); T=lambda pts:[((x*.001+.030)*PX,(.013-y*.001)*PX) for x,y in pts]; t=spl([(-19,-3.0),(-8,.8),(5,3.4),(14,2.4),(22,-2.2)]); b=spl([(22,-2.2),(13,.2),(4,.8),(-8,-2.0),(-18.5,-5.6)]); ImageDraw.Draw(im).polygon(T(np.vstack([t,b])),fill=(38,32,44,255)); im.save(path)
def mouth_img(path):
    im=canvas(.050,.024); T=lambda pts:[((x*.001+.025)*PX,(.012-y*.001)*PX) for x,y in pts]; dr=ImageDraw.Draw(im); l=spl([(-11,1.3),(-6,-.3),(0,.2),(6,-.3),(11,1.6)]); w=np.interp(np.linspace(0,1,len(l)),[0,.1,.5,.9,1],[.15,.5,.32,.5,.15]); dr.polygon(T(np.vstack([l+np.c_[0*w,w],(l-np.c_[0*w,w])[::-1]])),fill=(128,62,62,255)); dr.line(T(spl([(-3.4,-5.0),(0,-5.5),(3.4,-5.0)])),fill=(214,140,126,255),width=int(.7e-3*PX)); im.save(path)
def patch(name,img,cx,cz,w,h,mir=1,off=.0006,nx=36,ny=26,rot=0.):
    vs=[];uv=[];fs=[]
    for j_ in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j_/ny; dx,dz=(u-.5)*w,(v-.5)*h; x=cx+mir*(dx*math.cos(rot)-dz*math.sin(rot)); z_=cz+dx*math.sin(rot)+dz*math.cos(rot); hit=bv.ray_cast(V((x,ey-.15,z_)),V((0,1,0))); y=hit[0].y if hit[0] else ey; vs.append((x,y-off,z_)); uv.append((u,v))
    for j_ in range(ny):
        for i in range(nx): q=j_*(nx+1)+i; fs.append((q,q+1,q+nx+2,q+nx+1))
    return add(name,vs,fs,decal(name,img),uv)
eye_img(TMP+"/mat.png"); brow_img(TMP+"/may.png"); mouth_img(TMP+"/mieng.png"); EX,EZ=.0335,ez-.0125
for s_ in (1,-1): patch("AMat",TMP+"/mat.png",s_*EX,EZ,EW*ES,EH*ES,s_); patch("AMay",TMP+"/may.png",s_*(EX+.001),EZ+.0270,.054,.0234,s_,.0010,rot=-.03)
patch("AMieng",TMP+"/mieng.png",0,ez-.0715,.050,.024)
# ---- tóc mảng
hc=np.array([0,ey+.088,ez+.030]); 
def surf(dv):
    dv=dv/np.linalg.norm(dv); h=bv.ray_cast(V(hc+dv*.30),V(-dv)); return np.array(h[0]) if h[0] else hc+dv*.09
def lock(p0,p1,tip,w,off0,off1,th=.35,bend=0.,k=16):
    """p0,p1: hướng gốc/ngọn trên đầu; tip: phần rủ thêm ngoài mặt da."""
    d0,d1=(np.array(x,float)/np.linalg.norm(x) for x in (p0,p1)); an=math.acos(np.clip(d0@d1,-1,1)); path=[]
    for i in range(k+1):
        t=i/k; dv=(math.sin((1-t)*an)*d0+math.sin(t*an)*d1)/math.sin(an); q=surf(dv); path.append(q+dv/np.linalg.norm(dv)*(off0+(off1-off0)*t+.010*math.sin(math.pi*t)))
    path=np.array(path); tt=np.linspace(0,1,k+1)[:,None]; path+=np.array(tip)*tt**2.2
    for _ in range(3): path[1:-1]=(path[:-2]+2*path[1:-1]+path[2:])/4
    tg=np.gradient(path,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); ot=path-hc; ot-=tg*(ot*tg).sum(1,keepdims=True); ot/=np.linalg.norm(ot,axis=1,keepdims=True); sd=np.cross(tg,ot); path+=sd*(bend*np.sin(math.pi*tt))
    ww=w*np.interp(tt[:,0],[0,.25,.6,.85,1],[.55,1,.92,.50,.0])[:,None]; vs=[];fs=[]; prof=[(-1,0),(-.55,.75),(0,1),(.55,.75),(1,0),(0,-.45)]
    for i in range(k+1):
        for a_,b_ in prof: vs.append(path[i]+sd[i]*a_*ww[i]/2+ot[i]*b_*th*ww[i]/2)
    m_=len(prof)
    for i in range(k):
        for a_ in range(m_): b_=(a_+1)%m_; fs.append((i*m_+a_,i*m_+b_,(i+1)*m_+b_,(i+1)*m_+a_))
    return vs,fs
VS=[];FS=[]; rng=np.random.default_rng(4)
def put(*a,**k): v,f=lock(*a,**k); o=len(VS); VS.extend(v); FS.extend([tuple(o+i for i in q) for q in f])
crown=np.array([.10,.18,1.]); part=np.array([.32,-.62,.82])
# chỏm nền
cap=[];cf=[];nu,nv=48,20
for i in range(nv+1):
    for j_ in range(nu):
        ph=2*math.pi*j_/nu; fr=.5-.5*math.cos(ph); lim=np.interp(fr,[0,.35,.55,.8,1],[1.18,1.42,1.72,2.05,2.15]); th=lim*i/nv; dv=np.array([math.sin(th)*math.sin(ph),-math.sin(th)*math.cos(ph),math.cos(th)]); cap.append(surf(dv)+dv*(.009 if i<nv else .0))
for i in range(nv):
    for j_ in range(nu): cf.append((i*nu+j_,i*nu+(j_+1)%nu,(i+1)*nu+(j_+1)%nu,(i+1)*nu+j_))
add("AToc",cap,cf,hairm)
sp=lambda az,el:np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)])      # az 0 = trước mặt, + = trái nhân vật
R=math.radians
for ly in range(2):                         # sau gáy và hai bên
    for az in np.arange(78,283,15 if ly else 17):
        a_=az+rng.uniform(-4,4)+ly*7; side=min(abs(a_-90),abs(a_-270)); el=-8-22*ss(np.array(side),10.,45.)-(0 if ly else 8); put(crown+rng.normal(0,.05,3),sp(R(a_),R(float(el)+rng.uniform(-4,4))),(rng.uniform(-.004,.004),.004,-.012),rng.uniform(.040,.050),.012+.006*ly,.006+.005*ly,bend=rng.uniform(-.006,.006))
for az,el,w,tz,b in ((62,2,.030,-.030,.004),(-62,2,.030,-.030,-.004),(72,-6,.028,-.026,.003),(-72,-6,.028,-.026,-.003)): put(part*[1 if az>0 else -.4,1,1],sp(R(az),R(el)),(0,-.004,tz),w,.016,.009,bend=b)
for az,el,w,tz,tx,b in ((-50,15,.036,-.036,-.004,-.010),(-36,14,.040,-.040,-.005,-.012),(-20,15,.040,-.041,-.005,-.012),(-5,17,.038,-.037,-.004,-.009),(9,20,.032,-.030,-.001,-.005),(21,20,.030,-.028,.005,.005),(34,17,.036,-.036,.006,.010),(48,14,.036,-.038,.005,.010),(-28,22,.028,-.022,-.004,-.014),(27,25,.028,-.018,.004,.010),(-12,24,.026,-.020,-.003,-.011),(-43,20,.030,-.024,-.004,-.012)): put(part+rng.normal(0,.03,3),sp(R(az),R(el)),(tx,-.007,tz),w,.020,.013,bend=b)
for az in range(-150,181,30): put(crown+rng.normal(0,.03,3),sp(R(az),R(48+rng.uniform(-5,5))),(0,0,.0),.046,.019,.017,bend=rng.uniform(-.008,.008))
add("AToc",VS,FS,hairm)
# kính dời theo mắt anime, to hơn chút
g=[o for o in bpy.data.objects if o.name.startswith("Kinh") and o.type=="CURVE" and o.name not in C.objects]; c0=np.array([0,ey-.03,ez-.0035]); Sm=Matrix.Translation(V((0,-.004,-.004)))@Matrix.Translation(V(c0))@Matrix.Diagonal((1.10,1.0,1.10,1))@Matrix.Translation(-V(c0)); DM=Matrix(D.tolist()); W=DM@Sm@DM.inverted()
for o in g: o.data.bevel_depth*=.75; o.matrix_world=W@o.matrix_world
for o in C.objects: o.is_holdout=True
for o in bpy.data.objects:
    if o.type=="LIGHT" or o.name in("Mua","Kinh","ThanhPho","Hoi") and o.name in C.objects: o.hide_render=True
if "Muc" in bpy.data.objects: bpy.data.objects["Muc"].is_holdout=True
sc.world.node_tree.nodes["Background"].inputs[1].default_value=0; r=sc.render; r.film_transparent=True; sc.view_settings.view_transform="Standard"; sc.view_settings.exposure=0; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.cycles.pixel_filter_type="BOX"; sc.cycles.filter_width=.01; sc.cycles.max_bounces=0; sc.cycles.transparent_max_bounces=32; vl=sc.view_layers[0]; vl.use_pass_z=vl.use_pass_normal=vl.use_pass_material_index=True; r.image_settings.media_type="MULTI_LAYER_IMAGE"; r.image_settings.file_format="OPEN_EXR_MULTILAYER"
for c in bpy.data.cameras: c.dof.use_dof=False
arm.data.pose_position="POSE"; bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True); print("XONG anime")
