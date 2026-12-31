"""Ghép tập Tiệm sửa đồng hồ. Khung thô của dung_tiem.py -> gộp sẵn thành lớp YUV -> dán nhanh từng khung, vẽ kim giờ, bụi nắng, tuyết ngoài cửa sổ, chữ.
THU = thư mục các cảnh. python ghep_tiem.py THU ...
  gop <cảnh,..|het>      gộp khung thô (chạy lại sau mỗi lần dựng lại cảnh; tuỳ chọn khongmuc)
  kiem [cảnh,..]         kiểm đủ tệp, ảnh hỏng, nháy hình, mối nối vòng lặp
  anh ra.png giây,...    ảnh ghép tại các giây
  hinh ra.mp4 t0,dài     một đoạn hình
  xemthu ra.mp4 [tieng.wav]      bản xem thử rút gọn khoảng 3 phút
  xuat THUMUC [thợ]      xuất cả phim theo đoạn 5 phút, chạy lại thì làm tiếp
  noi THUMUC ra.mp4 [tieng.wav]  nối các đoạn + tiếng
Mốc: 0 mở đầu, 56 tên, 62 phiên 1 (7:00 PM), mỗi phiên 1800 giây, 7262 = 9:00 PM đồng hồ đổ chuông, 7342 hết."""
import sys,os,glob,json,subprocess,functools,math,time,numpy as np,cv2; from PIL import Image,ImageDraw
O=os.path.dirname(os.path.abspath(__file__)); G0=os.path.dirname(O); sys.path[:0]=[O,G0,G0+"/giao_thua"]
if len(sys.argv)<2: sys.argv.append(".")
import ghep_dai as g, dong_ho as D, lop_2d as l2
THU=sys.argv[1]; W,H,FPS=1920,1080,24; S0,HOC,NGHI=62,1500,300; TM=S0+4*(HOC+NGHI); HET=TM+80; em=g.em
# ---------------- kịch bản
GOC=[["G1","G3","G2","G5","G4","G1","G2","G3","G5","G4"],["G2","G4","G5","G1","G3","G2","G5","G1","G4","G3"],["G4","G2","G3","G1","G5","G4","G3","G2","G1","G5"],["G1","G5","G4","G2","G3","G5","G1","G4","G2","G1"]]
VIEC=["N_banhrang","N_matso","N_kim","N_quaylac"]
LOI=[(1.5,7.6,["This old clock stopped","a long, long time ago."]),(8.2,14.6,["Study beside me tonight","while I fix it, part by part."]),(15.6,22.6,["Hi, I'm Cott! Welcome","to my little repair shop."]),(23.6,30.6,["One moment, please.","Let me wind myself up first."]),
(31.6,38.8,["Here's the plan: 4 rounds.","25 minutes of focus,","then a 5-minute break."]),(39.4,46.4,["I'll add one part every break.","Two hours from now,","it should be ticking again."]),(47.2,55.2,["Put your phone away","and pick one small thing.","Ready? Let's begin!"])]
NGHI_NHO=["5 minutes  ·  let's put the gears in","5 minutes  ·  time for the dial","5 minutes  ·  now for the hands","5 minutes  ·  the last part"]
XONG=[("The gears are in","one part done, three to go"),("The dial is on","it looks like a clock again"),("The hands are on","just one part left"),("It's ticking again","five minutes until it strikes nine")]
def ds():                                                              # (đầu, cuối, cảnh, kiểu, phiên, trạng thái đồng hồ)
    L=[(0,15,"T","intro",0,0),(15,23,"N_vaytay","intro",0,0),(23,31,"N_daycot","intro",0,0),(31,47,"G1","intro",0,0),(47,56,"G2","intro",0,0),(56,62,"T","mo",0,0)]
    for p in range(4):
        a=S0+p*1800; L+=[(a+k*152,min(a+HOC,a+(k+1)*152),c,"hoc",p,p) for k,c in enumerate(GOC[p])]; a+=HOC; L+=[(a,a+8,VIEC[p],"nghi",p,p),(a+8,a+NGHI,"T","trang",p,p+1)]
    return L+[(TM,TM+8,"N_vui","ket",3,4),(TM+8,HET,"T","ket",3,4)]
DS=ds(); CANH=sorted({x[2] for x in DS})
LAP=lambda c:not c.startswith("N_")                                  # cảnh N_ chạy một lần rồi đứng ở khung cuối; N_vui: tiếng chuông đầu ở giây .36
TT={c:sorted({x[5] for x in DS if x[2]==c}) for c in CANH}
MUC={}                                                                 # góc học: khung trang giấy (x0,y0,x1,y1) có nét chữ mới; không khai thì cả vùng Cót
MO_KIM={}                                                              # độ mờ kim đồng hồ treo tường theo cảnh (mặc định 1.2)
BONG={}                                                                # chỗ đặt bong bóng chat theo cảnh (mặc định 36,656)
GOC_X={"G4":1446}                                                      # mép trái đồng hồ nhỏ theo cảnh (mặc định 14: góc trái); G4 có đồng hồ chính ở góc trái nên dời sang phải
DEM=(150,166)                                                          # tâm đồng hồ đếm lớn ở cảnh T (toạ độ 1280x720)
# ---------------- gộp cảnh
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.17*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)/.5,0,1)**1.3)[...,None]
NH=(np.random.default_rng(1).random((H,W)).astype(np.float32)-.5)     # rải nhiễu đứng yên cho nền khỏi vằn
M_YUV=np.array([[.0620,.6142,.1826],[.4392,-.3386,-.1006],[-.0403,-.3989,.4392]],np.float32)*255
QUANG=.8
def quang(a):                                                          # quầng ấm quanh mắt, bóng đèn (tính ở 1/4 cỡ)
    b=cv2.resize(a,(a.shape[1]//4,a.shape[0]//4),interpolation=cv2.INTER_AREA); m=np.clip((b[...,2]-.86)/.14,0,1)*np.clip((b[...,2]-b[...,0]-.10)/.15,0,1); h=b*m[...,None]
    return np.clip((cv2.GaussianBlur(h,(0,0),2.5)*.50+cv2.GaussianBlur(h,(0,0),9)*.55)*np.array([.35,.68,1.],np.float32)*QUANG,0,1)
def mau_xong(a,b4,r,o=(0,0)):                                                  # vùng r của khung thô a -> Y,U,V đã chỉnh màu
    x0,y0,x1,y1=r; u,v=x0-o[0],y0-o[1]; q=a[v:v+y1-y0,u:u+x1-x0]; b=cv2.warpAffine(b4,np.float32([[.25,0,u/4-.375],[0,.25,v/4-.375]]),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)      # o: gốc của mảnh a
    q=np.clip((1-(1-q)*(1-b))*VG[y0:y1,x0:x1],0,1); q=cv2.transform(q,M_YUV); d=cv2.resize(q[...,1:],((x1-x0)//2,(y1-y0)//2),interpolation=cv2.INTER_AREA)
    return np.clip(q[...,0]+16.5+NH[y0:y1,x0:x1],16,235).astype(np.uint8),np.clip(d[...,0]+128.5,16,240).astype(np.uint8),np.clip(d[...,1]+128.5,16,240).astype(np.uint8)
def doc(p):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if a is None: raise SystemExit("hong anh "+p)
    return a[...,:3].astype(np.float32)/(65535 if a.dtype==np.uint16 else 255)
def nen_cua(T,p):                                                      # nền đúng trạng thái p
    q=f"{T}/nen_{p}.png"; return q if os.path.exists(q) else (f"{T}/nen.png" if os.path.exists(T+"/nen.png") else None)
def khung_v(T,p):                                                      # khung vùng Cót: v_<tt>/ riêng cho trạng thái nếu có, không thì v/ chung
    for q in (f"{T}/v_{p}",f"{T}/v"):
        F=sorted(glob.glob(q+"/*.png"))
        if F: return F,q.endswith(f"v_{p}")
    return [],False
def mep(h,w,x0,y0,x1,y1,n=16):                                         # mép mềm để vùng dán hoà vào nền
    fe=np.ones((h,w),np.float32); r=(np.arange(n)+.5)/n
    for i in range(min(n,h//3,w//3)):
        if y0: fe[i]*=r[i]
        if y1<H: fe[-1-i]*=r[i]
        if x0: fe[:,i]*=r[i]
        if x1<W: fe[:,-1-i]*=r[i]
    return fe[...,None]
chan=lambda r,P:(max(0,r[0]-P)//2*2,max(0,r[1]-P)//2*2,min(W,r[2]+P+1)//2*2,min(H,r[3]+P+1)//2*2)
giao=lambda a,b:(max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3]))
co=lambda r:r[2]>r[0] and r[3]>r[1]
def net(v,w,h):                                                        # phóng về cỡ thật + làm nét như tập trước
    if v.shape[1]!=w or v.shape[0]!=h: v=cv2.resize(v,(w,h),interpolation=cv2.INTER_LANCZOS4); v=np.clip(v+.35*(v-cv2.GaussianBlur(v,(0,0),1.3)),0,1)
    return v
def lop_lac(T,J,p):                                                    # các vùng lắc nhỏ + quả lắc đồng hồ chính: [(rect, tệp)]
    L=J.get("lac") or []; ra=[]
    if isinstance(L,dict): L=[(k,L[k]) for k in sorted(L)]
    else: L=[(k,r["rect"] if isinstance(r,dict) else r) for k,r in enumerate(L)]
    for k,r in L:
        F=next((F for q in (f"{T}/lac{k}",f"{T}/{k}") if (F:=sorted(glob.glob(q+"/*.png")))),[])
        if F: ra.append((tuple(r),F))
    if p==4 and J.get("dhc"):
        F=sorted(glob.glob(T+"/dhc/*.png"))
        if F: ra.append((tuple(J["dhc"]),F))
    return ra
def muc(A,c,x0,y0,T):                                                  # nét chữ mới viết mờ dần trước khi lặp vòng
    K=np.ones((9,9),np.uint8); xam=lambda q:cv2.cvtColor(q,cv2.COLOR_BGR2GRAY); den=lambda q:cv2.morphologyEx(q,cv2.MORPH_BLACKHAT,K)
    cu=den(xam(A[0])).astype(np.int16); L=np.stack([xam(q) for q in A[104:138:4]]); G=np.median(L,0).astype(np.uint8); moi=den(G).astype(np.int16); giay=cv2.erode((cv2.morphologyEx(G,cv2.MORPH_CLOSE,K)>150).astype(np.uint8),np.ones((7,7)))
    m=((moi-cu>5)&(giay>0)&(L.std(0)<4)).astype(np.uint8); nn,lb,st,ct=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((3,3)))); a,b,p,q=MUC.get(c,(0,0,W,H)); gi=np.zeros_like(m)
    for k in range(1,nn):
        if a<ct[k][0]+x0<p and b<ct[k][1]+y0<q: gi[lb==k]=1
    k2=cv2.GaussianBlur(cv2.dilate(gi,np.ones((3,3))).astype(np.float32),(0,0),.8)[...,None]; ys,xs=np.nonzero(gi); print(c,"muc px",int(gi.sum()),"khung",(xs.min()+x0,ys.min()+y0,xs.max()+x0,ys.max()+y0) if len(xs) else None); cv2.imwrite(f"{T}/muc.png",np.hstack([A[0],A[136],cv2.merge([gi*255]*3)]))
    for i in range(138,192):
        b_=np.stack([den(A[i][...,q]) for q in range(3)],-1).astype(np.float32); A[i]=np.clip(A[i]+np.minimum(b_,120)*k2*em((i-138)/40)+.5,0,255).astype(np.uint8)
mo=lambda q:cv2.GaussianBlur(q,(0,0),1.6)
def bu_tt(v,gm,gs,lech,moi,hv):                                         # thay phần đồng hồ khác trạng thái bằng nền đúng, trừ chỗ Cót đang che
    k=np.clip((cv2.dilate(np.abs(mo(v)-gm).max(2),np.ones((3,3)))-.07)/.08,0,1); nn,lb,sl,_=cv2.connectedComponentsWithStats((k>.02).astype(np.uint8)); ng=np.bincount(lb[~hv],minlength=nn)
    for z in range(1,nn):                                              # đốm bóng loáng lẻ loi trên mặt đồng hồ không phải là Cót
        if ng[z]<max(60,.15*sl[z][4]): k[lb==z]=0
    k=lech*(1-k*k*(3-2*k))[...,None]; bs=np.clip((cv2.GaussianBlur(v,(0,0),9).mean(2)+.03)/gs,.8,1.2)[...,None]; return v*(1-k)+np.clip(moi*bs,0,1)*k
def gop(c):
    T=f"{THU}/{c}"; J=json.load(open(T+"/tt.json")); R=tuple(J["vung"]); x0,y0,x1,y1=R; w,h=x1-x0,y1-y0; fe=mep(h,w,*R); ra={"mieng":{}}; st=TT[c]; os.makedirs(T+"/g",exist_ok=True)
    [os.remove(q) for q in glob.glob(T+"/g/*")+glob.glob(T+"/tt2.json")]; N={}
    for p in range(5):
        q=nen_cua(T,p)
        if q and (p in st or os.path.exists(f"{T}/nen_{p}.png")): N[p]=a if (a:=doc(q)).shape[1]==W else cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)      # bản dựng thử nhỏ thì phóng lên
    A={}
    def nap(F):
        k=os.path.dirname(F[0])
        if k not in A:
            A.clear(); L=[(net(doc(f),w,h)*255+.5).astype(np.uint8) for f in F]
            if c.startswith("G") and "khongmuc" not in sys.argv: muc(L,c,x0,y0,T)
            A[k]=L
        return A[k]
    chung=None
    for p in st:
        n0=N[p]; F,rieng=khung_v(T,p); V=nap(F); LL=lop_lac(T,J,p); lac=[(r,[net(doc(f),r[2]-r[0],r[3]-r[1]) for f in fs],mep(r[3]-r[1],r[2]-r[0],*r,8)) for r,fs in LL]
        # v dựng ở trạng thái nào? so vùng Cót với các nền; khác trạng thái thì cộng phần chênh ở chỗ Cót không che
        lech=None
        if not rieng and len(N)>1:
            med=np.median(np.stack(V[::16]),0).astype(np.float32)/255; cat=lambda q:q[y0:y1,x0:x1]
            khac=max((np.abs(cat(N[a])-cat(n0)).max(2) for a in N),key=lambda q:q.max()); K=khac>.03
            if K.sum()>30:
                sai={a:float(np.abs(med-cat(N[a])).max(2)[K].mean()) for a in N}; goc=J.get("tt_v",min(sai,key=sai.get))
                if goc!=p:
                    q_=cv2.GaussianBlur(np.abs(cat(n0)-cat(N[goc])).max(2),(0,0),1.); hv=q_>.035; nn,lb=cv2.connectedComponents(hv.astype(np.uint8)); hv=np.isin(lb,np.unique(lb[(q_>.13)&hv]))&hv; gn=V[0].astype(np.float32)/255; lech=cv2.GaussianBlur(cv2.dilate(hv.astype(np.uint8),np.ones((5,5))).astype(np.float32),(0,0),1.5)[...,None]; moi=cat(n0); gm,gs=mo(gn),cv2.GaussianBlur(gn,(0,0),9).mean(2)+.03
                    bi=np.mean([(np.abs(mo(v.astype(np.float32)/255)-gm).max(2)>.12)[hv].mean() for v in V[::8]]) if hv.any() else 0      # khung 1 của v cùng dáng với nền nên làm mốc: chỗ khác khung 1 = Cót đang che
                    print(f"  {c} tt{p}: vùng Cót dựng ở tt{goc}, chồng lên phần đồng hồ đổi {int(hv.sum())} px, Cót che {bi*100:.0f}% -> tự bù")
        b0=quang(n0); Y,U,V_=mau_xong(n0,b0,(0,0,W,H)); np.save(f"{T}/g/nen{p}.npy",np.concatenate([Y.ravel(),U.ravel(),V_.ravel()]))
        rv=chan(R,48); O_=[]                                               # danh sách miếng: (rect, số khung)
        if chung is None or rieng: O_.append(("v" if chung is None else f"v{p}",rv,len(V))); chung=chung if chung is not None else p
        else:                                                              # chỉ gộp riêng phần khác với trạng thái đầu, còn lại dùng chung
            ra["mieng"].setdefault(p,[]).append(["v",list(rv),len(V)]); hr=np.abs(cv2.GaussianBlur(n0-N[chung],(0,0),1.5))[rv[1]:rv[3],rv[0]:rv[2]].max(2)>.012; ys,xs=np.nonzero(hr); rs=chan((rv[0]+xs.min(),rv[1]+ys.min(),rv[0]+xs.max(),rv[1]+ys.max()),6) if len(xs) else (0,0,0,0)
            if p==4 and J.get("dhc") and co(q:=giao(rv,chan(J["dhc"],8))): rs=(min(rs[0],q[0]),min(rs[1],q[1]),max(rs[2],q[2]),max(rs[3],q[3])) if co(rs) else q
            rs=tuple(int(q) for q in giao(rs,rv))
            if co(rs): O_.append((f"s{p}",rs,len(V)))
        for k,(r,fs,_) in enumerate(lac): O_.append((f"l{p}_{k}",chan(r,8),len(V) if co(giao(chan(r,8),rv)) else len(fs)))
        O_=[q for q in O_ if co(q[1])]; mm=[(r,n,np.lib.format.open_memmap(f"{T}/g/{t}.npy","w+",np.uint8,(n,(r[3]-r[1])*(r[2]-r[0])*3//2))) for t,r,n in O_]
        if not O_: continue
        rr=[q[1] for q in O_]+[R]+[l[0] for l in lac]; X0,Y0,X1,Y1=[f(q[k] for q in rr) for k,f in enumerate((min,min,max,max))]; X0,Y0,X1,Y1=max(0,X0-80)//4*4,max(0,Y0-80)//4*4,min(W,(X1+83)//4*4),min(H,(Y1+83)//4*4); cs=(slice(Y0,Y1),slice(X0,X1)); bu=b0[Y0//4:Y1//4,X0//4:X1//4]-quang(n0[cs])      # chỉ tính trong khung bao các miếng
        for i in range(max(n for _,_,n in O_)):
            a=n0[cs].copy()
            for r,fs,f2 in lac: q=a[r[1]-Y0:r[3]-Y0,r[0]-X0:r[2]-X0]; q[:]=q*(1-f2)+fs[i%len(fs)]*f2
            v=V[min(i,len(V)-1)].astype(np.float32)/255
            if lech is not None: v=bu_tt(v,gm,gs,lech,moi,hv)
            q=a[y0-Y0:y1-Y0,x0-X0:x1-X0]; q[:]=q*(1-fe)+v*fe; b=np.maximum(quang(a)+bu,0)
            for r,n,o in mm:
                if i<n: o[i]=np.concatenate([z.ravel() for z in mau_xong(a,b,r,(X0,Y0))])
        for t,r,n in O_: ra["mieng"].setdefault(p,[]).append([t,list(r),n])
        print("gop",c,"tt",p,[(t,r,n) for t,r,n in O_],flush=True)
    J.update(ra); json.dump(J,open(T+"/tt2.json","w"),default=int)
# ---------------- vẽ một cảnh
mat_phang=lambda f:(f[:H],f[H:H+H//4].reshape(H//2,W//2),f[H+H//4:].reshape(H//2,W//2))
def dot(r):                                                            # đốm tròn mềm
    n=int(math.ceil(r*2.2)); a=np.arange(-n,n+1,dtype=np.float32); d=np.hypot(a[:,None],a[None])/r; return np.clip(1-d,0,1)**1.5 if r<2.2 else (np.clip((1.12-d)/.45,0,1)**1.4).astype(np.float32)
def dong(A,sp,x,y,k):                                                  # cộng đốm vào mảng A ở vị trí lẻ
    n=sp.shape[0]//2; ix,iy=math.floor(x),math.floor(y); u,v=x-ix,y-iy; h,w=A.shape; a,b=ix-n,iy-n
    if a<0 or b<0 or a+sp.shape[1]+1>w or b+sp.shape[0]+1>h: return
    q=A[b:b+sp.shape[0]+1,a:a+sp.shape[1]+1]; q[:-1,:-1]+=sp*(k*(1-u)*(1-v)); q[:-1,1:]+=sp*(k*u*(1-v)); q[1:,:-1]+=sp*(k*(1-u)*v); q[1:,1:]+=sp*(k*u*v)
def them(P,L,r,mau):                                                   # cộng ánh sáng (độ 0..1) vào vùng r theo màu BGR
    x0,y0,x1,y1=r; m=M_YUV@np.array(mau,np.float32); a=P[0][y0:y1,x0:x1]; cv2.add(a,cv2.convertScaleAbs(L,alpha=float(m[0])),dst=(z:=a.copy())); a[:]=z
    d=cv2.resize(L,((x1-x0)//2,(y1-y0)//2),interpolation=cv2.INTER_AREA)
    for k in(1,2):
        a=P[k][y0//2:y1//2,x0//2:x1//2]; q=cv2.convertScaleAbs(d,alpha=abs(float(m[k]))); a[:]=cv2.add(a,q) if m[k]>0 else cv2.subtract(a,q)
class Canh:
    def __init__(s,c):
        T=f"{THU}/{c}"; s.c=c; s.T=T; s.J=J=json.load(open(T+"/tt2.json")); s.nen={int(p):np.load(f"{T}/g/nen{p}.npy").reshape(H*3//2,W) for p in J["mieng"]}; mo={}
        s.m={int(p):[(r,n,mo.setdefault(t,np.load(f"{T}/g/{t}.npy",mmap_mode="r"))) for t,r,n in L] for p,L in J["mieng"].items()}
        m=cv2.imread(T+"/mat.png") if os.path.exists(T+"/mat.png") else np.zeros((H,W,3),np.uint8); m=cv2.resize(m,(W,H)) if m.shape[:2]!=(H,W) else m; s.dh=m[...,1].astype(np.float32)/255; s.kinh=None; s.nho={}
        C,Z=J.get("C",[-999,0]),J.get("Z",[0,-1]); s.co_dh=s.dh.max()>.3 and -300<C[0]<W+300; s.kr=chan([int(q) for q in (C[0]-math.hypot(*Z)*1.2,C[1]-math.hypot(*Z)*1.2,C[0]+math.hypot(*Z)*1.2,C[1]+math.hypot(*Z)*1.2)],8) if s.co_dh else None
        s.co_dh=s.co_dh and co(s.kr)
        k=m[...,2]>40; hat=1+sum(map(ord,c)); rg=np.random.default_rng(hat)
        if k.sum()>1500:                                               # tuyết rơi ngoài cửa kính: thưa, mờ, chậm
            ys,xs=np.nonzero(k); r=s.kr2=chan((int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())),0); w,h=r[2]-r[0],r[3]-r[1]; s.kinh=cv2.GaussianBlur(m[r[1]:r[3],r[0]:r[2],2].astype(np.float32)/255,(0,0),1.); l=math.sqrt(w*h); n=int(np.clip(26*w/h**1.0,14,60)); s.sao=[]
            for _ in range(n): z=rg.random(); rr=float(np.clip(l*(.006+.013*z*z),2.2,9)); s.sao.append((rg.random()*(w+40),rg.random(),h*(.045+.04*z),dot(rr),rr,.62-.36*z,rg.random()*6.28,l*.02*(.5+rg.random())))
        dx,dy=J.get("nen",[W*.5,H*.4]); dx,dy=float(np.clip(dx,250,W-250)),float(np.clip(dy,150,H-300)); d=np.array(J.get("dau") or [[W/2,H/2]]).mean(0); s.bui=[]
        for _ in range(26):                                            # bụi lơ lửng quanh quầng đèn
            x=float(np.clip(rg.normal(dx,430),30,W-30)); y=float(np.clip(rg.normal(dy+60,260),30,H-60)); z=rg.random(); rr=2.2+4.6*z**3; xa=math.hypot((x-dx)/700,(y-dy)/430); gan=1-math.exp(-((x-d[0])**2+(y-d[1])**2)/(2*150.**2))
            s.bui.append((x,y,dot(rr),(.30-.17*z)*math.exp(-xa*xa*.8)*(.15+.85*gan),rg.random(4)*6.28,11+rg.random()*9,24+rg.random()*46))
    def kim(s,P,t):                                                    # kim đồng hồ treo tường đúng giờ thật
        k=int(t*4)
        if s.nho.get("k")!=k:
            x0,y0,x1,y1=s.kr; w,h=x1-x0,y1-y0; J=s.J; C=(J["C"][0]-x0,J["C"][1]-y0); q=[l2.kim_dong_ho(np.full((h,w,3),v,np.float32),19+(min(max(t,0),TM+59)-S0)/3600,C,J["X"],J["Z"],s.dh[y0:y1,x0:x1],MO_KIM.get(s.c,1.2),tai_cho=True) for v in (0,1)]
            m=(q[1]-q[0])[...,1]; c=cv2.transform(q[0],M_YUV); n=lambda z:cv2.resize(z,(w//2,h//2),interpolation=cv2.INTER_AREA); s.nho=dict(k=k,L=[(m,c[...,0]+16*(1-m)),(n(m),n(c[...,1])+128*(1-n(m))),(n(m),n(c[...,2])+128*(1-n(m)))])
        x0,y0,x1,y1=s.kr
        for i,(z,(m,c)) in enumerate(zip(P,s.nho["L"])): f=1 if i==0 else 2; q=z[y0//f:y1//f,x0//f:x1//f]; q[:]=np.where(m<.999,q*m+c+.5,q).astype(np.uint8)
    def ve(s,u,t,p):                                                   # u: giây trong cảnh, t: giây tuyệt đối, p: trạng thái
        i=round(u*FPS); i=max(0,i); p=p if p in s.nen else min(s.nen,key=lambda q:abs(q-p)); f=s.nen[p].copy(); P=mat_phang(f)
        for r,n,o in s.m[p]:
            a=o[i%n if LAP(s.c) or n<192 else min(i,n-1)]; x0,y0,x1,y1=r; w,h=x1-x0,y1-y0; k=w*h; P[0][y0:y1,x0:x1]=a[:k].reshape(h,w); P[1][y0//2:y1//2,x0//2:x1//2]=a[k:k+k//4].reshape(h//2,w//2); P[2][y0//2:y1//2,x0//2:x1//2]=a[k+k//4:].reshape(h//2,w//2)
        if s.co_dh: s.kim(P,t)
        if s.kinh is not None:
            r=s.kr2; h,w=s.kinh.shape; A=np.zeros((h+60,w+60),np.float32)
            for x,y,v,sp,rr,k,g0,la in s.sao: dong(A,sp,(x+la*math.sin(t*.35+g0)+t*la*.12)%(w+40)+10,(y*(h+44)+v*t)%(h+44)+8,k)
            L=np.minimum(A[30:30+h,30:30+w],.6)*s.kinh; them(P,L,r,(.92,.84,.76))
        for x,y,sp,k,q,T,la in s.bui:
            z=k*math.sin(math.pi*t/T+q[0])**2
            if z<.012: continue
            X,Y=x+la*math.sin(t*.11+q[1])+la*.4*math.sin(t*.23+q[2]),y+la*.7*math.sin(t*.09+q[3])+la*.3*math.cos(t*.19+q[1]); n=sp.shape[0]//2+2; a,b=int(X-n)//2*2,int(Y-n)//2*2; e=(2*n+4)//2*2
            if a<0 or b<0 or a+e>W or b+e>H: continue
            A=np.zeros((e,e),np.float32); dong(A,sp,X-a,Y-b,z); them(P,A,(a,b,a+e,b+e),(.62,.84,1.))
        return f
canh=functools.lru_cache(None)(Canh)
U=lambda x,t:t-x[0]                                                   # mọi cảnh đều bắt đầu ở khung 1; độ dài T là bội của 48 khung nên quả lắc không lệch nhịp
def tam(t):
    k=next((i for i,x in enumerate(DS) if t<x[1]-1e-6),len(DS)-1); x=DS[k]; u=t-x[0]; M=.8; f=canh(x[2]).ve(U(x,t),t,x[5])
    if k and u<M and (DS[k-1][2]!=x[2] or DS[k-1][5]!=x[5]): y=DS[k-1]; f=cv2.addWeighted(canh(y[2]).ve(U(y,t),t,y[5]),1-em(u/M),f,em(u/M),0)
    return f,x,u
# ---------------- chữ + đồng hồ đếm
KEM,CAM,XANH=D.KEM,D.CAM,(170,222,204); av=None; Q=D.Q
def chu(r,x,y,s,ft,c,A,neo="mm"): r.text((x*Q,y*Q),s,font=ft,fill=c+(A,),anchor=neo)
def da(r,P,mau,A): r.d.polygon([((x*Q-r.x*g.S),(y*Q-r.y*g.S)) for x,y in P],fill=mau+(A,)) 
def doan_(r,a,b,day,mau,A):                                             # nét thẳng đầu tròn (toạ độ 1280)
    p,q=[((x*Q-r.x*g.S),(y*Q-r.y*g.S)) for x,y in(a,b)]; w=day*Q; r.d.line([p,q],fill=mau+(A,),width=max(1,round(w)))
    for x,y in(p,q) if w>=9 else (): r.d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=mau+(A,))
def tron(r,x,y,R,mau,A,day=0): r.ellipse([(x-R)*Q,(y-R)*Q,(x+R)*Q,(y+R)*Q],**({"outline":mau+(A,),"width":max(1,round(day*Q))} if day else {"fill":mau+(A,)}))
def bieu(r,k,x,y,R,mau,A):                                              # 4 bộ phận: bánh răng, mặt số, kim, quả lắc
    if k==0:
        P=[]
        for i in range(8):
            for d,q in((-.30,.74),(-.17,1.),(.17,1.),(.30,.74)): a=(i+d)*math.pi/4; P.append((x+R*q*math.sin(a),y-R*q*math.cos(a)))
        da(r,P,mau,A); tron(r,x,y,R*.34,(24,18,16),A)
    elif k==1:
        tron(r,x,y,R*.98,mau,A,R*.2)
        for i in range(12 if R>12 else 4): a=i*2*math.pi/(12 if R>12 else 4); tron(r,x+R*.56*math.sin(a),y-R*.56*math.cos(a),R*(.09 if R>12 else .13),mau,A)
    elif k==2: doan_(r,(x-R*.2,y+R*.25),(x+R*.52,y+R*.62),R*.3,mau,A); doan_(r,(x-R*.2,y+R*.25),(x-R*.2,y-R*.95),R*.22,mau,A); tron(r,x-R*.2,y+R*.25,R*.3,mau,A)
    else: doan_(r,(x-R*.3,y-R*.92),(x+R*.3,y-R*.92),R*.18,mau,A); doan_(r,(x,y-R*.9),(x,y+R*.4),R*.16,mau,A); tron(r,x,y+R*.55,R*.44,mau,A)
def bo_phan(r,x,y,R,cach,xong,dang,A):                                  # hàng 4 biểu tượng: đã lắp / đang chờ / chưa
    for i in range(4): bieu(r,i,x+i*cach,y,R,CAM if i<xong else KEM,A if i<xong else int(A*(.92 if i==dang else .42)))
def vach(r,x,y,R0,R1,n,mau,A,day,phan=1.,mo=.3):                        # vạch phút quanh vòng, sáng theo phần đã qua
    for i in range(n):
        a=i*2*math.pi/n; s=i/n<phan-1e-6; to=i%(n//12)==0; r0=R0-(R1-R0)*(.55 if to and n>12 else 0); doan_(r,(x+r0*math.sin(a),y-r0*math.cos(a)),(x+R1*math.sin(a),y-R1*math.cos(a)),day*(1.35 if to and n>12 else 1),mau if s else KEM,A if s else int(A*mo))
def goc(r,con,tong,che,p,a):                                            # đồng hồ nhỏ ở góc
    A=int(255*a); mau=CAM if che=="hoc" else XANH; f=con/tong if che=="hoc" else 1-con/tong; r.rounded_rectangle([993*Q,24*Q,1264*Q,124*Q],49*Q,fill=(18,13,12,int(158*a))); x,y=1043,74
    D.vong(r,x,y,35,4.6,f,mau,A); vach(r,x,y,23.5,26,12,KEM,int(A*.55),1.5); g0=2*math.pi*f; doan_(r,(x,y),(x+19*math.sin(g0),y-19*math.cos(g0)),2.8,KEM,A); tron(r,x,y,3.6,mau,A)
    D.so(r,1092,59,D.mmss(con),D.F("Fredoka",44,600),KEM,A); chu(r,1094,97,"FOCUS" if che=="hoc" else "BREAK",D.F("Fredoka",16,600),mau,A,"lm"); bo_phan(r,1166,97,10,26,p,p,A)
def dem(r,con,p,a,nhan):                                                # đồng hồ đếm lớn lúc nghỉ: 60 vạch, mỗi vạch 5 giây
    A=int(255*a); x,y=DEM; tron(r,x,y,122,(18,13,12),int(132*a)); f=1-con/NGHI; D.vong(r,x,y,117,3.2,0,XANH,A); vach(r,x,y,103,109,60,XANH,A,2.6,math.floor(f*60+1e-6)/60+1e-3 if f>0 else 0,.30)
    D.so(r,x,y-6,D.mmss(con),D.F("Fredoka",62,600),KEM,A,"m"); chu(r,x,y+37,nhan,D.F("Fredoka",17,600),XANH,A); bo_phan(r,x-42,y+67,10.5,28,p+1,-1,A); tron(r,x,y-66,2.4,CAM,int(A*.9))
def bong(t):
    global av
    import intro
    if av is None:
        intro.LOI=LOI; av=1; p=next((q for q in sorted(glob.glob(G0+"/kenh/avatar_*.png")) if os.path.basename(q) not in("avatar_cu.png","avatar_gt.png")),None)      # ảnh đại diện mới của tập này nếu có
        if p: intro.av=Image.open(p).convert("RGB").resize((160,160),Image.LANCZOS)
    return intro.bong(t)
nho={}
def dan(f,ten,k,ve,x,y,w,h):                                            # dán lớp chữ, nhớ lại nếu chưa đổi
    if k is None or nho.get(ten,(0,))[0]!=k: r=g.Dich(x,y,w,h); ve(r); L=g.mau(r.im,w,h); nho[ten]=(k,L)
    return lambda X,Y:g.dan(f,nho[ten][1],X,Y)
gan1=lambda k,*q:(None if k<.995 else q)
NEN_CHU=(lambda q:(q*q*(3-2*q))[:,None])(np.clip(np.arange(H-780,dtype=np.float32)/190,0,1))
def cau(f,t,to,nho_,z,x,y,co_=60,mau=CAM):                              # hai dòng chữ: tâm x, mép trên y (1080p)
    if z>.03:
        if y>700: a=f[780:H].astype(np.float32); f[780:H]=16+(a-16)*(1-.55*z*NEN_CHU)+.5
        if y>700:
            for q in mat_phang(f)[1:]: a=q[390:].astype(np.float32); q[390:]=128+(a-128)*(1-.38*z*NEN_CHU[::2])+.5      # nền tối dần ở mép dưới cho chữ dễ đọc trên mặt gỗ
        A=int(255*z); dan(f,"cau",gan1(z,to,nho_),lambda r:(chu(r,413,48,to,D.F("Fredoka",co_,650),mau,A),chu(r,413,48+co_*.80+4,nho_,D.F("Nunito",27,700),KEM,A)),0,0,1240,200)(max(0,min(W-1240,(x-620)//2*2)),min(y,H-200)//2*2)
def khung(n):
    t=n/FPS; f,x,u=tam(t); a,b,c,che,p,tt=x
    if che=="intro":
        z=bong(t)
        if z: g.dan(f,g.mau(z,960,400),*BONG.get(c,(36,656)))
        if t<1.2: g.toi(f,1-em(t/1.2))
    elif che=="mo":
        z=g.hien(u,.5,5.7); g.toi(f,.42*z)
        if z>.05: A=int(255*z); dan(f,"mo",gan1(z,1),lambda r:(chu(r,700,190,"Study with",D.F("Fredoka",44,500),KEM,A),chu(r,700,282,"Cott",D.F("Fredoka",140,650),CAM,A),chu(r,700,376,"The Little Clock Repair Shop",D.F("Fredoka",38,500),KEM,A),chu(r,700,424,"4 × 25 min focus   ·   5 min breaks",D.F("Nunito",27,700),KEM,A)),510,220,1080,560)(60,170)
    elif che in("hoc","nghi"):
        s0=S0+p*1800+(0 if che=="hoc" else HOC); e=t-s0; tong=HOC if che=="hoc" else NGHI; con=tong-e; k=em((e-.3)/.8)*em(con/.5)*(em((b-t)/.5) if che=="nghi" else 1); gx=GOC_X.get(c,14); j=DS.index(x)
        if che=="hoc":                                                  # hai góc quay đặt đồng hồ khác chỗ: mờ đi rồi hiện ở chỗ mới
            if DS[j+1][3]=="hoc" and GOC_X.get(DS[j+1][2],14)!=gx: k*=em((b-t)/.5)
            if DS[j-1][3]=="hoc" and GOC_X.get(DS[j-1][2],14)!=gx: k*=em((u-.5)/.6)
        if e<4.2:
            z=g.hien(e,.3,3.3 if che=="hoc" else 4.1); g.toi(f,(.42 if che=="hoc" else .10)*z)
            if che=="hoc": cau(f,t,"Focus",f"session {p+1} of 4  ·  25 minutes",z,960,846,84)
            else: cau(f,t,"Break time",NGHI_NHO[p],z,960,884,66,XANH)
        if k>.05: dan(f,"goc",gan1(k,che,p,D.mmss(con)),lambda r:goc(r,con,tong,che,p,k),1460,20,460,184)(gx,16)
    elif che=="trang":
        con=S0+(p+1)*1800-t; k=em((u-.6)/.8)*em(con/.5)
        if k>.05: X,Y=int(DEM[0]*1.5-200)//2*2,int(DEM[1]*1.5-200)//2*2; dan(f,"dem",gan1(k,p,D.mmss(con)),lambda r:dem(r,con,p,k,"BREAK" if p<3 else "UNTIL NINE"),X,Y,400,400)(X,Y)
        cau(f,t,*XONG[p],g.hien(u,1.2,7.6,.8),760,888,54)
    elif che=="ket":
        e=t-TM; cau(f,t,"It's nine o'clock","and the old clock is running again",g.hien(e,.4,9.,.9),960,872,74)
        cau(f,t,"You finished all 4 rounds","I'm proud of you!",g.hien(e,24.8,32.6,.8),760,880,66)
        z=em((e-67.5)/1.2); g.toi(f,.28*z); cau(f,t,"Thank you for studying with me","See you next time  ·  Study with Cott",z,760,880,56)
        if HET-t<2.6: g.toi(f,1-em((HET-t-.1)/2.5))
    return f
# ---------------- xuất
def viet(ra,ds_,luong=0):                                               # ghi các khung ds_ thẳng vào ffmpeg
    cv2.setNumThreads(1); m=g.ma_hoa(ra)
    if luong: m[-1:-1]=["-threads",str(luong)]
    f=subprocess.Popen(m,stdin=-1); t0=time.time(); n=0
    for n,k in enumerate(ds_,1): f.stdin.write(khung(k) if not callable(k) else k())
    f.stdin.close(); r=f.wait(); print("xong",ra,n,"khung",round(n/(time.time()-t0),1),"khung/s",flush=True); return r
def _doan(q):
    ra,a,n=q
    if os.path.exists(ra+".xong"): return ra
    if viet(ra,range(a,a+n),2)==0: open(ra+".xong","w").close(); nho.clear()
    return ra
SEG=300
def cac_doan(T): N=HET*FPS; return [(f"{T}/d{i:03d}.mp4",a,min(SEG*FPS,N-a)) for i,a in enumerate(range(0,N,SEG*FPS))]
def doan_thu():                                                         # các đoạn đưa vào bản xem thử: (đầu, dài)
    L=[(0,66),(S0+151,3),(S0+303,3),(S0+455,3),(S0+607,3)]
    for p in range(4):
        a=S0+p*1800
        if p: L.append((a,4))
        L.append((a+HOC-1.5,17.5))
    return L+[(TM-2,12.5),(TM+24,9),(TM+67,13)]
def tieng_thu(wav,ra):                                                  # cắt tiếng đúng các đoạn, nối mềm 60 ms
    from scipy.io import wavfile
    sr,y=wavfile.read(wav,mmap=True); o=[]; h=int(.06*sr)
    for a,d in doan_thu():
        z=np.array(y[round(a*sr):round((a+d)*sr)],np.float32); n=round(d*sr); z=np.pad(z,[(0,n-len(z))]+[(0,0)]*(z.ndim-1)); q=np.ones(n,np.float32); q[:h]=np.linspace(0,1,h); q[-h:]=np.linspace(1,0,h); o.append(z*(q[:,None] if z.ndim>1 else q))
    wavfile.write(ra,sr,np.concatenate(o).astype(y.dtype))
def anh(ra,ts,rong=960):
    L=[cv2.cvtColor(khung(round(float(x)*FPS)),cv2.COLOR_YUV2BGR_I420) for x in ts]
    if len(L)>1: L+=[L[0]*0]*(-len(L)%3); L=[cv2.resize(i,(rong,rong*9//16),interpolation=cv2.INTER_AREA) for i in L]; L=[np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)])]
    cv2.imwrite(ra,L[0])
# ---------------- kiểm
def kiem(cs):
    loi=0
    def bao(c,s):
        nonlocal loi; loi+=1; print(f"  LOI {c}: {s}")
    for c in cs:
        T=f"{THU}/{c}"
        if not os.path.exists(T+"/tt.json"): bao(c,"chua co tt.json"); continue
        J=json.load(open(T+"/tt.json")); r=J["vung"]; w,h=r[2]-r[0],r[3]-r[1]; print(f"{c}: vung {r}, lac {len(J.get('lac') or [])}, dhc {J.get('dhc')}")
        thieu=[k for k in("C","X","Z","dau") if k not in J]; thieu and bao(c,"tt.json thieu "+",".join(thieu))
        if any(q%2 for q in r) or r[0]<0 or r[1]<0 or r[2]>W or r[3]>H: bao(c,"vung le hoac ra ngoai khung")
        for p in TT[c]:
            q=f"{T}/nen_{p}.png"
            if not os.path.exists(q): (print if len(TT[c])==1 and os.path.exists(T+"/nen.png") else lambda s:bao(c,s))(f"thieu nen_{p}.png"); continue
            a=cv2.imread(q,-1)
            if a is None or a.shape[:2]!=(H,W): bao(c,q+" hong/sai co")
        if not os.path.exists(T+"/mat.png"): bao(c,"thieu mat.png")
        elif cv2.imread(T+"/mat.png") is None: bao(c,"mat.png hong")
        def day(ten,r,n,F):
            if len(F)!=n and not(n is None and len(F) and 192%len(F)==0): bao(c,f"{ten}: {len(F)} khung, can {n or 'uoc cua 192'}")
            A=[]; hong=[]
            for q in F:
                a=cv2.imread(q,-1)
                if a is None: hong.append(os.path.basename(q)); continue
                a=a[...,:3]; A.append((a/257 if a.dtype==np.uint16 else a).astype(np.uint8))
            if hong: bao(c,f"{ten} hong: {hong[:6]}")
            if not A: return
            if len({a.shape for a in A})>1: bao(c,ten+" co khung khac co"); return
            ti=A[0].shape[1]/(r[2]-r[0]); 
            if abs(A[0].shape[0]/(r[3]-r[1])-ti)>.03: bao(c,f"{ten} sai ti le {A[0].shape} so voi {r}")
            B=[cv2.GaussianBlur(a,(0,0),1.5).astype(np.int16) for a in A]; d=np.array([np.abs(B[i]-B[(i+1)%len(B)]).mean() for i in range(len(B))]); dinh=float(np.median(d))+1e-3; tr=np.array([(B[i+1]-B[i]).mean() for i in range(len(B)-1)] or [0])
            print(f"   {ten}: {len(A)} khung {A[0].shape[1]}x{A[0].shape[0]} ({ti*100:.0f}%), chenh/khung {d[:-1].mean():.2f} dinh {d[:-1].max():.2f} (khung {int(d[:-1].argmax())+1}), moi noi {d[-1]:.2f}, sang toi {np.abs(tr).max():.2f}")
            if LAP(c) and d[-1]>max(1.,2.2*d[:-1].max()): bao(c,f"{ten} moi noi vong lap giat {d[-1]:.2f}")
            if np.abs(tr).max()>(1.2 if ten[0]=='v' else 6): bao(c,f"{ten} chop sang o khung {int(np.abs(tr).argmax())+1}")
            S=np.stack(B[::4]); yen=(np.ptp(S,0).max(2)<=2).mean(); vien=np.concatenate([S[:,:4].reshape(len(S),-1),S[:,-4:].reshape(len(S),-1)],1)      # viền vùng phải đứng yên
            if np.ptp(vien,0).max()>40: print(f"   {ten}: luu y co vat dong cham mep vung ({np.ptp(vien,0).max()})")
        F,_=khung_v(T,TT[c][0]); day("v",r,192,F)
        for p in TT[c]:
            if os.path.isdir(f"{T}/v_{p}") and p!=TT[c][0]: day(f"v_{p}",r,192,khung_v(T,p)[0])
        n_l=len(J.get("lac") or []); L=lop_lac(T,J,4)
        if len(L)<n_l+bool(J.get("dhc")): bao(c,f"tt.json khai {n_l} lac + dhc, chi thay {len(L)} thu muc")
        for k,(rr,F) in enumerate(L): day(os.path.basename(os.path.dirname(F[0])),rr,None,F)
        if c=="T" and not J.get("dhc"): bao(c,"T chua co dhc (qua lac dong ho chinh tt=4)")
        if os.path.exists(T+"/tt2.json"):                               # nháy ngoài Cót trên khung đã ghép: bỏ vùng có vật cử động
            C=canh(c); bo=np.zeros((H,W),bool)
            for L2 in C.m.values():
                for rr,*_ in L2: bo[rr[1]:rr[3],rr[0]:rr[2]]=1
            if C.kinh is not None: bo[C.kr2[1]:C.kr2[3],C.kr2[0]:C.kr2[2]]=1
            if C.co_dh: bo[C.kr[1]:C.kr[3],C.kr[0]:C.kr[2]]=1
            be=lambda a:cv2.resize(a.astype(np.float32),(W//8,H//8),interpolation=cv2.INTER_AREA); b8=be(bo)>0; Y=[be(C.ve(k/FPS,1000+k/FPS,TT[c][-1])[:H]) for k in range(0,49)]; d=[np.abs(Y[k+1]-Y[k])[~b8] for k in range(48)]      # đo theo ô 8x8 (bụi nắng trôi chậm vẫn dưới ngưỡng); print(f"   da ghep: ngoai vung cu dong chenh tb {np.mean([q.mean() for q in d]):.4f}, o lon nhat {max(q.max() for q in d):.1f} muc/255")
            if max(q.max() for q in d)>6: bao(c,"nhay hinh ngoai vung cu dong")
    print("KIEM","DAT" if not loi else f"{loi} loi"); return loi
if __name__=="__main__":
    v=sys.argv[2] if len(sys.argv)>2 else ""; q=sys.argv[3:]
    if v=="gop":
        L=CANH if q[0]=="het" else q[0].split(",")
        if len(L)>1:
            from multiprocessing import Pool
            with Pool(int(os.environ.get("THO","2"))) as po: po.map(gop,L,1)
        else: gop(L[0])
    elif v=="kiem": sys.exit(1 if kiem(q[0].split(",") if q else CANH) else 0)
    elif v=="anh": anh(q[0],q[1].split(","))
    elif v=="hinh": a,b=[round(float(z)*FPS) for z in q[1].split(",")]; viet(q[0],range(a,a+b))
    elif v=="xemthu":
        N=[k for a,d in doan_thu() for k in range(round(a*FPS),round(a*FPS)+round(d*FPS))]; tam_=q[0][:-4]+"_hinh.mp4"; tho=int(os.environ.get("THO","2")); n=len(N); L=[N[i*n//tho:(i+1)*n//tho] for i in range(tho)]; ten=[f"{q[0][:-4]}_p{i}.mp4" for i in range(tho)]
        from multiprocessing import Process
        P=[Process(target=viet,args=(a,b,2)) for a,b in zip(ten,L)]; [z.start() for z in P]; [z.join() for z in P]; open(q[0]+".txt","w").writelines(f"file '{os.path.abspath(z)}'\n" for z in ten); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",q[0]+".txt","-c","copy",tam_],check=True); print("dai",n/FPS)
        if len(q)>1: tieng_thu(q[1],q[0]+".wav"); subprocess.run(["ffmpeg","-v","error","-y","-i",tam_,"-i",q[0]+".wav","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",q[0]],check=True); os.remove(q[0]+".wav"); os.remove(tam_)
        else: os.replace(tam_,q[0])
        [os.remove(z) for z in ten+[q[0]+".txt"]]
    elif v=="xuat":
        from multiprocessing import Pool
        os.makedirs(q[0],exist_ok=True); L=cac_doan(q[0]); tho=int(q[1]) if len(q)>1 else 3; [canh(c) for c in CANH]                          # nạp trước để các thợ dùng chung bộ nhớ
        with Pool(tho) as po: [print(r,flush=True) for r in po.imap_unordered(_doan,L)]
        print("CON THIEU",[r for r,*_ in L if not os.path.exists(r+".xong")])
    elif v=="noi":
        L=cac_doan(q[0]); assert all(os.path.exists(r+".xong") for r,*_ in L),"chua xuat du doan"; open(q[0]+"/ds.txt","w").writelines(f"file '{os.path.abspath(r)}'\n" for r,*_ in L)
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",q[0]+"/ds.txt"]+(["-i",q[2],"-map","0:v","-map","1:a","-c:a","aac","-b:a","256k","-ar","48000"] if len(q)>2 else [])+["-c:v","copy","-movflags","+faststart",q[1]],check=True); print("xong",q[1])
