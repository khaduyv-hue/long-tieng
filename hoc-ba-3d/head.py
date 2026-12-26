"""Mắt, tóc, lông mày, lông mi, kính."""
import bpy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mats

def gauss(co,c,r): return np.exp(-(((co-np.array(c))/np.array(r))**2).sum(1))
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nrm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)

def skin_attrs(ob,E,ear):
    """Vẽ vùng ửng đỏ, bóng dầu, chân râu theo vị trí trên mặt. E = tâm mắt trái."""
    me=ob.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    orig=np.empty(len(co),int); me.attributes["orig"].data.foreach_get("value",orig)
    ex,ey,ez=E; a=co.copy(); a[:,0]=np.abs(a[:,0])
    red=.13*gauss(a,(ex+.010,ey-.005,ez-.034),(.022,.04,.017))+.20*gauss(a,(0,ey-.045,ez-.040),(.013,.022,.014))+.2*gauss(a,(0,ey-.02,ez-.088),(.018,.03,.010))
    red[np.isin(orig,list(ear))]+=.20
    hand=ss(a[:,0],.50,.54); red+=.20*hand
    red+=.15*gauss(a,(ex,ey-.01,ez),(.022,.03,.012))
    oil=gauss(a,(0,ey-.03,ez+.045),(.035,.05,.022))+gauss(a,(0,ey-.04,ez-.02),(.010,.05,.03))+.5*gauss(a,(ex+.02,ey,ez-.025),(.016,.04,.010))
    beard=.55*gauss(a,(0,ey-.02,ez-.056),(.022,.03,.006))+.5*gauss(a,(0,ey-.02,ez-.092),(.022,.05,.012))+.22*gauss(a,(.05,ey+.05,ez-.080),(.03,.06,.018))
    dark=.22*gauss(a,(ex-.002,ey-.01,ez-.0125),(.016,.03,.006))+.18*gauss(a,(ex,ey-.01,ez+.011),(.018,.03,.005))
    scalp=ss(hairline(E)(co),.0,.012)*(1-np.isin(orig,list(ear))*(np.abs(co[:,0])>.074))*(co[:,2]>ez-.10)
    for n,v in (("scalp",scalp),("red",red),("oil",np.clip(oil,0,1)),("beard",beard),("dark",dark)): me.attributes.new(n,"FLOAT","POINT").data.foreach_set("value",v.astype("f"))
    me.attributes.new("rest","FLOAT_VECTOR","POINT").data.foreach_set("vector",co.ravel().astype("f"))

def eyeball(name,c,r,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=96,ring_count=64,rotation=(math.pi/2,0,0)); o=bpy.context.object; o.name=name
    bpy.ops.object.transform_apply(rotation=True); bpy.ops.object.shade_smooth()
    me=o.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    ang=np.arccos(np.clip(-co[:,1],-1,1)); d=nrm(co[:,[0,2]]+1e-9)
    bul=1+.085*np.clip(1-(ang/.62)**2,0,1)**1.3
    me.attributes.new("ang","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.column_stack([ang,d]).ravel().astype("f"))
    me.vertices.foreach_set("co",(co*(bul*r)[:,None]).ravel()); me.update(); o.location=c; o.data.materials.append(mat); return o

def bvh(ob):
    dg=bpy.context.evaluated_depsgraph_get(); return BVHTree.FromObject(ob,dg)

def curves(name,P,rad,mat):
    """P: (sợi, điểm, 3), rad: (điểm,) hoặc (sợi, điểm)."""
    h=bpy.data.hair_curves.new(name); n,k=P.shape[:2]; h.add_curves([k]*n)
    h.attributes["position"].data.foreach_set("vector",P.astype("f").ravel())
    if "radius" not in h.attributes: h.attributes.new("radius","FLOAT","POINT")
    h.attributes["radius"].data.foreach_set("value",np.broadcast_to(rad,(n,k)).astype("f").ravel())
    o=bpy.data.objects.new(name,h); bpy.context.scene.collection.objects.link(o); h.materials.append(mat); return o

def sample(ob,mask,n,rng):
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles()
    co=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); e.to_mesh_clear()
    c=co[t].mean(1); t=t[c[:,2]>.8]; T=co[t]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(N,axis=1); N=N/A[:,None]
    P=[];Q=[];got=0
    while got<n:
        i=rng.choice(len(T),n*3,p=A/A.sum()); u=rng.random((n*3,2)); f=u.sum(1)>1; u[f]=1-u[f]
        p=T[i,0]+u[:,:1]*(T[i,1]-T[i,0])+u[:,1:]*(T[i,2]-T[i,0]); w=mask(p); k=rng.random(len(p))<w; P.append(p[k]);Q.append(N[i][k]); got+=k.sum()
    return np.concatenate(P)[:n],np.concatenate(Q)[:n]

def hairline(E):
    ex,ey,ez=E
    ys=np.array([-.20,-.150,-.135,-.124,-.115,-.108,-.094,-.087,-.055,-.046,-.034,-.015,.02,.09]); zs=np.array([.076,.073,.064,.048,.020,-.012,-.018,.018,.019,.004,-.035,-.062,-.078,-.085])
    return lambda p:(p[:,2]-ez)-np.interp(p[:,1],ys,zs)

def main_hair(body,E,ear_pts,mat,n=60000,seed=3,thick=1.):
    rng=np.random.default_rng(seed); tree=bvh(body); hl=hairline(E); ez=E[2]
    lo,hi=ear_pts.min(0),ear_pts.max(0); hw=.0775
    def mask(p):
        m=ss(hl(p),0,.009); ear=(p[:,1]>lo[1]-.002)&(p[:,1]<hi[1]+.002)&(p[:,2]<hi[2]-.004)&(np.abs(p[:,0])>hw); m[ear]=0; return m
    root,nor=sample(body,mask,n,rng); zr=root[:,2]-ez
    nc=1500; ci=rng.choice(n,nc,replace=False); cl=np.empty(n,int)
    for a in range(0,n,4000): cl[a:a+4000]=((root[a:a+4000,None]-root[ci][None])**2).sum(2).argmin(1)
    top=ss(zr,.050,.088); nape=1-ss(zr,-.06,.02); back=ss(root[:,1],-.02,.03)
    front=1-ss(root[:,1],-.14,-.07)
    cr=rng.random((nc,6))[cl]; r=rng.random((n,4))
    L=.017+top*(.062+.034*front)+back*.010*(1-nape)-.009*nape; L*=(.80+.28*cr[:,0])*(.82+.22*r[:,0]); L*=.55+.45*ss(hl(root),0,.02); L*=1-.38*top*front*ss(np.abs(root[:,0]),.035,.062)
    crown=np.array([.012,.012,ez+.125]); part=.030
    d=root-crown; d[:,2]*=.6; flow=nrm(d)
    side=np.where(root[:,0]>part,1.,-1.)*(.25+1.0*ss(np.abs(root[:,0]-part),0,.03))*(1-.55*ss(np.abs(root[:,0]),.035,.06)); 
    flow[:,0]+=top*(.25+.75*front)*side*1.15; flow[:,1]-=(1-top)*(-.35)*(root[:,1]>-.09)      # hai bên chải nhẹ ra sau
    flow+=(cr[:,1:4]-.5)*(.30+.42*top[:,None]); flow+=(r[:,1:4]-.5)*.22; flow=nrm(flow)
    flow=nrm(flow-(flow*nor).sum(1,keepdims=True)*nor)
    lift=.10+top*(.62+1.0*front)*(.75+.5*cr[:,4]); K=14; P=np.empty((n,K,3)); P[:,0]=root-nor*.0008; dr=nrm(flow+nor*lift[:,None]); st=L/(K-1)
    off=.0008+top*.010*cr[:,5]+.003*r[:,0]*top
    curl=nrm(np.cross(flow,nor))*((cr[:,2]-.5)*.16*top)[:,None]
    for k in range(1,K):
        t=k/(K-1); g=np.array([0,0,-1.])*((.07+(.02+.40*t**1.4)*top))[:,None]
        dr=nrm(dr+g+curl+flow*(.05+.10*top*front)[:,None]); p=P[:,k-1]+dr*st[:,None]
        for i in range(n):
            q,nn,_,_=tree.find_nearest(p[i])
            v=Vector(p[i])-q; h=v.dot(nn); m=off[i]*min(1,t*2.5)
            if h<m: p[i]=q+nn*m
        dr=nrm(p-P[:,k-1]); P[:,k]=p
    G=P[ci][cl]; t=np.linspace(0,1,K)[None,:,None]; tgt=G+(P[:,:1]-G[:,:1])*(1-.72*t); w=(t**.8)*(.35+.45*top)[:,None,None]; P=P*(1-w)+tgt*w
    P[:,1:]+=rng.normal(0,.0003,(n,K-1,3))*t[:,1:]
    fly=rng.random(n)<.02; P[fly]+=(nor[fly,None]*(.007*rng.random(fly.sum()))[:,None,None])*t**1.5
    rad=thick*.000056*np.interp(np.linspace(0,1,K),[0,.6,1],[1,.9,.25])
    return curves("Toc",P,rad,mat)

def brows(body,E,mat,seed=5):
    rng=np.random.default_rng(seed); tree=bvh(body); ex,ey,ez=E; out=[]
    X=np.array([ex-.019,ex-.008,ex+.006,ex+.016,ex+.026]); Z=ez+np.array([.0212,.0226,.0240,.0232,.0182]); W=np.array([.0036,.0043,.0040,.0030,.0010])
    for s in (1,-1):
        for _ in range(620):
            u=rng.random()**.9; x=np.interp(u,np.linspace(0,1,5),X); w=np.interp(x,X,W); v=np.clip(rng.normal(0,.5),-1,1); z=np.interp(x,X,Z)+v*w
            a=np.interp(u,[0,.15,.5,1],[1.25,.70,.18,-.42])-v*.38+rng.normal(0,.14); L=.0072*(.7+.5*rng.random())*np.interp(u,[0,.3,1],[.8,1.1,.75]); q=[]
            for k in range(6):
                t=k/5; aa=a-.45*t; px=x+L*t*math.cos(aa); pz=z+L*t*math.sin(aa)
                h=tree.ray_cast(Vector((s*px,-.3,pz)),Vector((0,1,0))); q.append(h[0]+h[1]*(.0003+.0009*math.sin(math.pi*min(t+.1,1))-(.0006 if k==0 else 0)))
            out.append(q)
    return curves("LongMay",np.array(out),.000050*np.array([1,1,.9,.75,.5,.2]),mat)

def lashes(co,vg,E,mat,seed=6):
    """Lông mi mọc từ mép lưới mi có sẵn của MakeHuman."""
    rng=np.random.default_rng(seed); res=[]
    for s in "lr":
        c=np.array([E[0]*(1 if s=="l" else -1),E[1],E[2]])
        for part,num,up,L0 in (("2",105,1,.0074),("1",60,-1,.0040)):
            out=[]; p=co[vg[f"helper-{s}-eyelashes-{part}"]]; x0,x1=p[:,0].min(),p[:,0].max(); bins=np.linspace(x0,x1,13); ed=[]
            for a,b in zip(bins[:-1],bins[1:]):
                q=p[(p[:,0]>=a)&(p[:,0]<=b)]
                if len(q): ed.append(q[np.linalg.norm(q-c,axis=1).argmin()])
            ed=np.array(ed); u=np.linspace(0,1,len(ed))
            for _ in range(num):
                t=rng.random(); r0=np.array([np.interp(t,u,ed[:,i]) for i in range(3)]); f=(r0[0]-c[0])/.016
                L=L0*(.75+.4*rng.random())*(1-.25*abs(f)); d=nrm(np.array([f*.55+rng.normal(0,.08),-1,-.15*up+rng.normal(0,.06)])); q=[r0-d*.0006]
                for k in range(6): d=nrm(d+np.array([0,0,.17*up])); q.append(q[-1]+d*L/6)
                out.append(q)
            res.append((curves("LongMi",np.array(out),.000048*np.array([1,1,.95,.85,.7,.45,.15]),mat),f"orbicularis03.{s.upper()}" if up>0 else "head"))
    return res

def glasses(E,ear_pts,frame,lens):
    ex,ey,ez=E; w,h=.0238,.0192; cy=ey-.0335; cz=ez-.0035; cxs=ex+.0015; obs=[]
    def shape(cx,k=1.):
        o=[]
        for a in np.linspace(0,2*math.pi,64,endpoint=False):
            c,s=math.cos(a),math.sin(a); e=2/2.5; o.append((cx+k*w*abs(c)**e*np.sign(c),0,cz+k*h*abs(s)**e*np.sign(s)))
        return np.array(o)
    def wrap(q): q=q.copy(); q[:,1]=cy+7.*(np.abs(q[:,0])-.0)**2*.55; return q
    def tube(pts,r,cyc=False):
        c=bpy.data.curves.new("k","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=5; sp=c.splines.new("POLY"); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyc
        for i,p in enumerate(pts): sp.points[i].co=(*p,1)
        sp.use_smooth=True; o=bpy.data.objects.new("Kinh",c); bpy.context.scene.collection.objects.link(o); c.materials.append(frame); obs.append(o)
    for s in (1,-1):
        q=wrap(shape(s*cxs)); tube(q,.00105,True)
        me=bpy.data.meshes.new("Trong"); me.from_pydata([tuple(p) for p in q],[],[list(range(len(q)))]); o=bpy.data.objects.new("TrongKinh",me); bpy.context.scene.collection.objects.link(o); me.materials.append(lens); obs.append(o)
        top=ear_pts[:,2].max(); ye=ear_pts[:,1].min()
        x0=cxs+w; y0=wrap(np.array([[x0,0,0]]))[0,1]; hx=.0800
        P=[(x0-.0005,y0,cz+.009),(x0+.004,y0+.002,cz+.0095),(hx-.003,y0+.018,cz+.010),(hx+.001,y0+.05,cz+.0105),(hx+.0015,ye+.012,cz+.011),(hx+.001,ye+.028,cz+.004),(hx,ye+.038,cz-.012)]
        P=np.array(P); u=np.linspace(0,1,len(P)); uu=np.linspace(0,1,40); C=np.column_stack([np.interp(uu,u,P[:,i]) for i in range(3)])
        for _ in range(3): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
        C[:,0]*=s; tube(C,.00095)
    xb=cxs-w; b=[(x,cy-.0012*(1-(x/xb)**2),cz+.0055+.0030*(1-(x/xb)**2)) for x in np.linspace(-xb,xb,14)]; b=np.array(b); b[:,1]+=.55*7*b[:,0]**2; tube(b,.00095)
    return obs
