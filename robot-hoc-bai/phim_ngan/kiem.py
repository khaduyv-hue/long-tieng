"""Đo xuyên hình, trượt chân và dính hình trên màn hình trong short trong nhà, từng khung, trước khi dựng.
python nha.py <mam|bong> x do=1 [buoc=2] [nguong=0.8] [khe=20]"""
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector as V; from bpy_extras.object_utils import world_to_camera_view as chieu; D=bpy.data
def bao(p):                              # bao lồi 2D
    p=sorted(set(map(tuple,np.round(p,2))))
    def nua(q):
        h=[]
        for x in q:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(x[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(x[0]-h[-2][0])<=0: h.pop()
            h.append(x)
        return h[:-1]
    return np.array(nua(p)+nua(p[::-1]))
def khe2d(a,b):                          # khe giữa hai bao lồi trên màn hình (px), đè nhau thì âm
    A,B=bao(a),bao(b); sau=[]
    for P_ in (A,B):
        for i in range(len(P_)):
            e=P_[(i+1)%len(P_)]-P_[i]; n=np.array((e[1],-e[0])); n/=np.linalg.norm(n)+1e-9; x,y=A@n,B@n; sau.append(min(x.max(),y.max())-max(x.min(),y.min()))
    if min(sau)>0: return -float(min(sau))
    def d(p,Q): 
        a_=Q; e=np.roll(Q,-1,0)-Q; t=np.clip(((p-a_)*e).sum(1)/((e*e).sum(1)+1e-9),0,1); return np.linalg.norm(a_+e*t[:,None]-p,axis=1).min()
    return float(min(min(d(p,B) for p in A),min(d(p,A) for p in B)))
def chay(g):
    P,op=g["P"],g["op"]; s=g["s"]; cam=g["cam"]; TAY,CHAN,ONG,B,H=g["TAY"],g["CHAN"],g["ONG"],g["B"],g["H"]; W=g["W"]; buoc=int(op.get("buoc","2"))
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1080,1920,100
    con=lambda n:[o for o in D.objects[n].children_recursive if o.type in("MESH","CURVE")] if n in D.objects else []
    cay=lambda o:[x for x in (o,*o.children_recursive) if x.type in("MESH","CURVE")]
    ten=lambda L,*p:[o for o in L if any(o.name.split(".")[0]==x for x in p)]
    than=cay(B); rau=set(cay(D.objects["AngTen"]))
    N={"đầu":[o for o in cay(H) if o not in rau],"khăn":ten(than,"Khan","Nut"),"thân":ten(than,"Than","Dai","DongHo","Lung"),"vai":ten(than,"Vai"),
       "tay P":cay(TAY[1]),"tay T":cay(TAY[-1]),"ống tay P":[ONG["tay",1]],"ống tay T":[ONG["tay",-1]],"chân P":cay(CHAN[1]),"chân T":cay(CHAN[-1]),"ống chân P":[ONG["chan",1]],"ống chân T":[ONG["chan",-1]],
       "chậu":ten(con("Chau"),"C_than")+ten(con("Cat"),"X_chau"),"mầm":[o for o in con("Mam")],"thùng":con("Thung"),"bình":con("Binh"),"cốc":con("Coc"),"nến":con("Nen")}
    CAP=[("khăn","đầu"),("khăn","ống tay P"),("khăn","ống tay T"),("khăn","tay P"),("khăn","tay T"),("tay P","đầu"),("tay T","đầu"),("ống tay P","đầu"),("ống tay T","đầu"),("tay P","thân"),("tay T","thân"),("ống tay P","thân"),("ống tay T","thân"),
         ("chân P","chân T"),("ống chân P","ống chân T"),("ống chân P","chân T"),("ống chân T","chân P"),("chân P","thân"),("chân T","thân"),("ống chân P","tay P"),("ống chân T","tay T"),("chân P","tay P"),("chân T","tay T"),
         ("chậu","thùng"),("chậu","thân"),("chậu","đầu"),("chậu","khăn"),("chậu","tay P"),("chậu","tay T"),("chậu","ống tay P"),("chậu","ống tay T"),("chậu","chân P"),("chậu","chân T"),("chậu","ống chân P"),("chậu","ống chân T"),("chậu","bình"),
         ("mầm","đầu"),("mầm","khăn"),("mầm","thân"),("mầm","tay P"),("mầm","tay T"),("mầm","thùng"),
         ("bình","thân"),("bình","đầu"),("bình","khăn"),("bình","chân P"),("bình","chân T"),("bình","ống chân P"),("bình","ống chân T"),
         ("thân","thùng"),("đầu","thùng"),("tay P","thùng"),("tay T","thùng"),("ống tay P","thùng"),("ống tay T","thùng"),("chân P","thùng"),("chân T","thùng"),("thân","cốc"),("đầu","cốc"),("tay P","cốc"),("tay T","cốc"),("chân P","cốc"),("chân T","cốc"),("thân","nến"),("tay P","nến")]
    def luoi(L,dg):
        vs=[]; fs=[]
        for o in L:
            if o.hide_render: continue
            e=o.evaluated_get(dg); me=e.to_mesh()
            if me is None or not len(me.vertices): continue
            n=len(vs); M=e.matrix_world; vs+=[M@v.co for v in me.vertices]; fs+=[[n+i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
        return (vs,fs) if fs else None
    def sau(a,ta,b,tb,cap):              # độ lút (mm) của đỉnh a vào trong b: chỉ xét khi hai mặt thật sự cắt nhau
        d=0.
        for i in {i for f,_ in cap for i in a[1][f]}:
            v=a[0][i]; p,n,_,k=tb.find_nearest(v)
            if p is not None and (v-p).dot(n)<0: d=max(d,k)
        return d*1000
    def man(vs):                         # toạ độ màn hình (px, 1080x1920) và có nằm trong khung không
        q=np.array([chieu(s,cam,v) for v in vs]); trong=bool(((q[:,0]>0)&(q[:,0]<1)&(q[:,1]>0)&(q[:,1]<1)&(q[:,2]>0)).any()); return q[:,:2]*[1080,1920],trong
    kq={}; truoc={}; nho={}
    def ghi(k,f,d): kq.setdefault(k,[]).append((f,d))
    for f in range(0,P["T"],buoc):
        s.frame_set(1); g["cot"](P["c"],f); P["canh"](f); g["may"](P["may"],f/24); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        L={k:luoi(v,dg) for k,v in N.items()}; T_={k:BVHTree.FromPolygons(*v) for k,v in L.items() if v}
        for a,b in CAP:
            if L[a] and L[b]:
                cap=T_[a].overlap(T_[b])
                if not cap: continue
                d=max(sau(L[a],T_[a],L[b],T_[b],cap),sau(L[b],T_[b],L[a],T_[a],[(y,x) for x,y in cap]))
                if d>float(op.get("nguong","0.8")): ghi(f"{a} x {b}",f,d)
        for a in ("thân","tay P","tay T","chân P","chân T","ống chân P","ống chân T","chậu","bình"):      # lút xuống mặt bàn
            if L[a]:
                d=(W.z-min(v.z for v in L[a][0]))*1000
                if d>1.2: ghi(f"{a} lút xuống bàn",f,d)
        if L["thùng"]:                   # dính thùng TRÊN MÀN HÌNH (góc máy), không chỉ trong 3D
            t_,ok=man(L["thùng"][0])
            if ok:
                for a in ("chậu","tay P","tay T","chân P","chân T","bình"):
                    if L[a]:
                        q,ok2=man(L[a][0])
                        if ok2:
                            k=khe2d(q,t_)
                            if k<float(op.get("khe","20")): ghi(f"màn hình: {a} đè/sát thùng (khe px, âm là đè)",f,-k)
        # khăn che mặt: tia từ máy quay tới mắt, miệng, gọng kính bị khăn chặn
        mat=[o for o in cay(H) if o.name.split(".")[0] in("Cuoi","MatDen","KinhTron") and not o.hide_render]
        if mat and L["khăn"]:
            vm=luoi(mat,dg)[0][::5]; p=cam.matrix_world.translation; che=0
            for v in vm:
                d=v-p; h=T_["khăn"].ray_cast(p,d.normalized(),d.length-.001)[0]
                che+=h is not None
            if che/len(vm)>.005: ghi("màn hình: khăn che mặt (% điểm mặt)",f,100*che/len(vm))
        for i in (1,-1):
            n="P" if i>0 else "T"; p=CHAN[i].matrix_world.translation.copy()
            if i in truoc:               # trượt chân: bàn chân chạm bàn mà vẫn dời ngang
                q=truoc[i]; dx=((p.x-q.x)**2+(p.y-q.y)**2)**.5*1000
                if dx>1.25*buoc and max(p.z,q.z)-W.z<.0015 and P["c"]["ngoi"][f]<.001 and P["c"]["ngoi"][max(0,f-buoc)]<.001: ghi(f"trượt chân {n}",f,dx)
            truoc[i]=p
            if P["c"]["ngoi"][f]<.001:   # chân bị kéo dài quá: bàn chân ở xa hông
                h=B.matrix_world@V((i*.0135,0,0)); x=((p.x-h.x)**2+(p.y-h.y)**2)**.5*1000; nho[n]=max(nho.get(n,0),x)
                if x>22: ghi(f"chân {n} bị kéo xa hông (mm ngang)",f,x)
    for k,v in sorted(kq.items()):
        doan=[]
        for f,d in v:
            if doan and f-doan[-1][1]<=8: doan[-1][1]=f; doan[-1][2]=max(doan[-1][2],d)
            else: doan.append([f,f,d])
        print("LOI",k,"|",", ".join(f"{a/24:.1f}-{b/24:.1f}s {d:.1f}" for a,b,d in doan))
    print("chân xa hông nhất khi đứng/đi (mm):",{k:round(v,1) for k,v in nho.items()})
    print("KIEM XONG",len(kq),"loại lỗi,",len(range(0,P["T"],buoc)),"khung")
