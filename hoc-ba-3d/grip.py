"""Tìm vị trí cây bút tựa lên ngón trỏ, ngón cái và kẽ tay mà không xuyên da."""
import bpy,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
def hand_bvh(body,lo,hi):
    dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); me=e.to_mesh(); M=e.matrix_world; vs=[M@v.co for v in me.vertices]
    ok=[all(lo[k]<v[k]<hi[k] for k in range(3)) for v in vs]; fs=[tuple(p.vertices) for p in me.polygons if all(ok[i] for i in p.vertices)]; e.to_mesh_clear(); return BVHTree.FromPolygons(vs,fs)
def sd(t,p):
    q,n,_,d=t.find_nearest(p); return d if (p-q).dot(n)>0 else -d
def fit(t,it,th,mcp,web,mid,r=.0044,n=5000,seed=1):
    """it, th: đầu ngón trỏ/cái; mcp: khớp gốc ngón trỏ; web: kẽ tay. Trả về (điểm chụm, hướng bút, khe hở nhỏ nhất)."""
    rng=np.random.default_rng(seed); A0=np.array((it+th)/2); B0=np.array(web); best=(1e9,); sA,sB=.010,.016
    def cost(A,B):
        a,b=V(A),V(B); d=(b-a).normalized(); L=(b-a).length; c=[sd(t,a+d*s) for s in np.linspace(-.012,L+.045,24)]; pen=sum(max(0,r-.0006-x)**2 for x in c)
        near=lambda p:abs((p-a-d*(p-a).dot(d)).length)      # khoảng cách tới trục bút
        return pen*3e6+((near(it)-.0095)**2+(near(th)-.0095)**2)*2.2e4+max(0,sd(t,b)-r)**2*4e4+max(0,.74-d.z)**2*12+max(0,d.y+.02-.25)**2*3,min(c),d
    for i in range(n):
        if i<n*.4: A=A0+rng.normal(0,sA,3); B=B0+rng.normal(0,sB,3)
        else: k=.35*(1-i/n)+.03; A=best[1]+rng.normal(0,sA*k,3); B=best[2]+rng.normal(0,sB*k,3)
        c=cost(A,B)
        if c[0]<best[0]: best=(c[0],A,B,c[1],c[2])
    return V(best[1]),best[4],best[3],best[0]
