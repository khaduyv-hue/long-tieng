"""Đo chồng hình (xuyên nhau) và trượt chân trong các cảnh của tiệm đồng hồ, từng khung, trên lưới đã biến dạng.
Chạy TRƯỚC khi dựng:  python kiem_tiem.py canh.blend loai tt [buoc=2] [nguong=0.5] [khung=1,60] [json=ra.json]"""
import bpy,sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import tiem
from mathutils.bvhtree import BVHTree; from mathutils import Vector as V
a=sys.argv; loai=a[2]; op=dict(x.split("=") for x in a[4:] if "=" in x); bpy.ops.wm.open_mainfile(filepath=a[1]); sc=tiem.dung(int(a[3]),loai,"tho"); D=bpy.data.objects
goc=D["Goc"]; W=np.array(goc.location)
def nhom(o):
    n=o.name.split(".")[0]; p=o.parent; pn=p.name.split(".")[0] if p else ""
    if o.type not in("MESH","CURVE") or o.hide_render: return None
    if pn in("Tay","TayPhai","Ngon"):
        if n=="BC": return "bút"
        if pn=="Tay": return "tay P" if p.name=="Tay" else "tay T"
        return "tay P" if pn=="TayPhai" else "tay T"
    if pn=="Chan": return "chân P" if p.name=="Chan" else "chân T"
    if pn.startswith("CAM_"): return "món "+pn[4:]
    if n.startswith("Ong_chan"):                  # đoạn cuối ống cắm vào cổ chân nào thì là ống của chân đó
        bpy.context.scene.frame_set(1); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=sum((e.matrix_world@v.co for v in e.data.vertices[-20:]),V())/20
        c=min((x for x in D if x.type=="EMPTY" and x.name.split(".")[0]=="Chan"),key=lambda x:(x.matrix_world.translation-q).length); return "ống chân "+("P" if c.name=="Chan" else "T")
    if n=="Ong_tay" or n.startswith("Ong_tay"): return "ống tay "+o.name
    if n=="Ong": return "ống "+o.name
    if n in("Dau","Vien","Kinh","MatDen","Cuoi"): return "mặt"
    if n=="Tai": return "tai"
    if n=="KinhTron": return "gọng kính"
    if n in("TP_MuTho","TP_ChopTho","TP_LuoiTrai","TP_DayMu"): return "mũ"
    if n.startswith("TP_Lup"): return "kính lúp"
    if n in("TP_KhanCo","TP_KhanNut"): return "khăn"
    if n=="TP_KhanDuoi": return "đuôi khăn"
    if n in("Than",): return "thân"
    if n=="DongHo" and pn!="Goc": return "đồng hồ ngực"
    if n in("TP_TapDe","TP_Tui","TP_TuaVit","TP_Nhip"): return "tạp dề"
    if n in("Ban","CoTay","K","Khop"): return "tay T"
    if n=="Chan" or n in("De","MatCa"): return "chân"
    if n=="BC": return "bút"
    if n in("BanSach","VoNho"): return "sách"
    if n=="Cuon": return "cuộn chỉ"
    if n=="DHC_0_Vo": return "vỏ đồng hồ"
    if n=="DHC_0_Gia": return "giá đỡ"
    if n in("DHC_0_May","DHC_0_RangNho") or (n.startswith("DHC_") ): return "ruột "+n
    if n.startswith("ROI_"): return "rời "+n
    if n in("TD_Ban","TD_GoChan"): return "mặt bàn"
    return None
N={}
bpy.context.view_layer.update()
for o in D:
    if o.name in bpy.context.view_layer.objects:
        k=nhom(o)
        if k: N.setdefault(k,[]).append(o)
def luoi(L,dg):
    vs=[];fs=[];n=0
    for o in L:
        if o.hide_render: continue
        e=o.evaluated_get(dg); me=e.to_mesh()
        if me is None or not len(me.vertices): continue
        c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",c); M=np.array(e.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
        vs.append(c); fs.append(t+n); n+=len(c); e.to_mesh_clear()
    if not vs: return None
    v=np.vstack(vs); f=np.vstack(fs); return v,f,v.min(0),v.max(0),[None]
def cay(a):
    if a[4][0] is None: a[4][0]=BVHTree.FromPolygons(a[0].tolist(),a[1].tolist())
    return a[4][0]
def trong(q,tb):                # điểm nằm trong khối: đếm giao tia theo 3 hướng, lấy đa số
    n=0
    for d in ((.5773,.5774,.5773),(-.707,.01,.707),(.01,-.8,-.6)):
        d=V(d).normalized(); p=V(q); c=0
        for _ in range(64):
            h=tb.ray_cast(p,d)[0]
            if h is None: break
            c+=1; p=h+d*1e-6
        n+=c&1
    return n>=2
def sau(a,b):                   # mm: đỉnh của a lọt sâu nhất vào trong b (chỉ khi hai mặt thật sự cắt nhau)
    if (a[2]>b[3]).any() or (b[2]>a[3]).any(): return 0.,None
    tb=cay(b); cap=cay(a).overlap(tb)
    if not cap: return 0.,None
    ids=np.unique(a[1][[i for i,_ in cap]]); ung=[]
    # thêm các đỉnh lân cận nằm trong hộp của b
    v=a[0]; ins=np.where(((v>b[2])&(v<b[3])).all(1))[0]
    if len(ins)>700: ins=ins[np.linspace(0,len(ins)-1,700).astype(int)]
    for i in np.union1d(ids,ins):
        p,nr,_,k=tb.find_nearest(v[i].tolist())
        if p is not None and k>.0004: ung.append((k,i))
    for k,i in sorted(ung,reverse=True)[:250]:
        if trong(v[i].tolist(),tb): return k*1000,v[i]-W
    return 0.,None
tay=("tay P","tay T"); dau=("mặt","tai","gọng kính","mũ","kính lúp"); than=("thân","tạp dề","đồng hồ ngực")
ten=list(N); ongtay=[k for k in ten if k.startswith("ống tay") or (k.startswith("ống ") and not k.startswith("ống chân") and loai=="hoc")]; mon=[k for k in ten if k.startswith("món ")]
do=["vỏ đồng hồ","giá đỡ","mặt bàn"]+[k for k in ten if k.startswith("ruột ") or k.startswith("rời ")]
CAP=[]
for x in ("khăn","đuôi khăn"): CAP+=[(x,y) for y in dau]+[(x,y) for y in tay]+[(x,y) for y in ongtay]
for x in (*tay,*ongtay,"bút"): CAP+=[(x,y) for y in (*dau,*than,"khăn","đuôi khăn")]
CAP+=[("tay P","tay T"),("chân P","chân T")]
for x in ("chân P","chân T","chân"): CAP+=[(x,y) for y in ("tạp dề","thân","mặt bàn","vỏ đồng hồ","giá đỡ")]
for m in mon: CAP+=[(m,y) for y in (*dau,*than,"khăn","đuôi khăn","vỏ đồng hồ","giá đỡ","mặt bàn",*tay,*ongtay,*[k for k in ten if k.startswith("rời ") or k.startswith("ruột ")])]
for x in (*tay,*ongtay,*dau,"thân","tạp dề"): CAP+=[(x,y) for y in do]
for x in (*tay,*ongtay,"bút","đuôi khăn","khăn","tạp dề"): CAP+=[(x,"sách")]
oc=[k for k in ten if k.startswith("ống chân")]
for x in oc: CAP+=[(x,y) for y in ("tạp dề","mặt bàn","vỏ đồng hồ","giá đỡ","chân T" if x.endswith("P") else "chân P","tay P","tay T")]+[(x,y) for y in oc if y>x]
CAP+=[("bút","tay P"),("bút","tay T"),("bút","cuộn chỉ")]
CAP=[(x,y) for x,y in dict.fromkeys(CAP) if x in N and y in N and x!=y]
print("NHOM",{k:len(v) for k,v in N.items()},"CAP",len(CAP),flush=True)
def dongluc(k): return k.startswith("rời ") or k.startswith("ruột ") or k in("vỏ đồng hồ","giá đỡ","mặt bàn","sách","cuộn chỉ")
tinh={}; kq={}; truot={}; truoc={}
fr=[int(x) for x in op["khung"].split(",")] if "khung" in op else range(1,193,int(op.get("buoc","2")))
chan=[o for o in D if o.type=="EMPTY" and o.name.split(".")[0]=="Chan"]
for f in fr:
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); L={}
    for k,v in N.items():
        if dongluc(k) and not k.startswith("ruột "):
            if k not in tinh: tinh[k]=luoi(v,dg)
            L[k]=tinh[k]
        else: L[k]=luoi(v,dg)
    for x,y in CAP:
        if L[x] and L[y]:
            d1,p1=sau(L[x],L[y]); d2,p2=sau(L[y],L[x]); d,p=(d1,p1) if d1>=d2 else (d2,p2)
            # ống tay cắm vào vai là đúng thiết kế
            if d and x.startswith("ống ") and y in than:
                s=D["Than"].matrix_world if "Than" in D and D["Than"].type=="EMPTY" else None
                if s and min(np.linalg.norm(p+W-np.array(s@V((q*.0325,0,.0705+.0165-.042)))) for q in (1,-1))<.014: d=0
            if d>float(op.get("nguong","0.5")): kq.setdefault(f"{x} x {y}",[]).append((f,round(d,2),[round(float(q),4) for q in p]))
    for o in chan:              # trượt chân: đế chạm bàn mà vẫn dời ngang hoặc xoay
        M=o.matrix_world; P=np.array([list(M@V((q*.011,r,0))) for q in(-1,1) for r in(-.012,.02)]); z=P[:,2].min()-W[2]
        if o.name in truoc:
            Q,z0=truoc[o.name]; dx=np.linalg.norm((P-Q)[:,:2],axis=1).min()*1000
            if dx>1.0 and max(z,z0)<.0012: truot.setdefault(o.name,[]).append((f,round(float(dx),2)))
        truoc[o.name]=(P,z)
        if z<-.0008: kq.setdefault("đế "+o.name+" lún bàn",[]).append((f,round(float(-z*1000),2),None))
def doan(v,gap):
    r=[]
    for f,d,*_ in v:
        if r and f-r[-1][1]<=gap: r[-1][1]=f; r[-1][2]=max(r[-1][2],d)
        else: r.append([f,f,d])
    return ", ".join(f"{(a-1)/24:.1f}-{(b-1)/24:.1f}s {d:.1f}mm" for a,b,d in r)
g=int(op.get("buoc","2"))*4
for k,v in sorted(kq.items(),key=lambda x:-max(d for _,d,*_ in x[1])): print("LOI",k,"|",doan(v,g),"| chỗ sâu nhất",max(v,key=lambda q:q[1])[2])
for k,v in truot.items(): print("TRUOT",k,"|",doan(v,g))
if "json" in op: json.dump({"loi":kq,"truot":truot},open(op["json"],"w"))
print("KIEM XONG",len(kq),"cap loi",flush=True)
