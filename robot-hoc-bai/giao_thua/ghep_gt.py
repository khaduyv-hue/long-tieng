"""Ghép tập Giao thừa. Nền + vùng Cót (dung_canh.py) rồi vẽ tuyết, nến, kim đồng hồ, pháo hoa, chữ (lop_2d.py, dong_ho.py).
THU = thư mục các cảnh. python ghep_gt.py THU gop <cảnh> | anh ra.png giây,... | hinh ra.mp4 t0,dài
Mốc: 0 mở đầu, 56 tên kênh, 62 phiên 1 (22:00 trên tháp), mỗi phiên 1800 giây, 7262 = đúng nửa đêm, 7342 hết."""
import sys,os,glob,json,subprocess,functools,math,numpy as np,cv2; from PIL import Image,ImageDraw
O=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[O,os.path.dirname(O)]
import ghep_dai as g, dong_ho as D, lop_2d as l2, lich_phao
THU=sys.argv[1]; W,H,FPS=1920,1080,24; S0,HOC,NGHI=62,1500,300; TM=S0+4*(HOC+NGHI); HET=TM+80; PH=lich_phao.lich(70); em=g.em
GOC=[["G1","G3","G2","G5","G4","G1","G2","G3","G5","G4"],["G2","G4","G5","G1","G3","G2","G5","G1","G4","G3"],["G4","G2","G3","G1","G5","G4","G3","G2","G1","G5"],["G1","G5","G4","G2","G3","G5","G1","G4","G2","G1"]]
VIEC=["N_daycot","N_nguoituyet","N_vuonvai","N_phaobong"]; CO={"G2":1.45,"G3":1.3,"G5":1.4,"N_daycot":1.2,"N_nguoituyet":1.2,"N_vuonvai":1.2,"N_phaobong":1.2}
def ds():
    L=[(0,15,"T","intro",0),(15,23,"N_vaytay","intro",0),(23,31,"N_daycot","intro",0),(31,47,"G1","intro",0),(47,56,"G2","intro",0),(56,62,"T","mo",0)]
    for p in range(4):
        a=S0+p*1800; L+=[(a+k*152,min(a+HOC,a+(k+1)*152),c,"hoc",p) for k,c in enumerate(GOC[p])]; a+=HOC; L+=[(a,a+8,VIEC[p],"nghi",p),(a+8,a+NGHI,"T","trang",p)]
    return L+[(TM,TM+24,"T","phao",3),(TM+24,TM+32,"N_vaytay","phao",3),(TM+32,HET,"T","phao",3)]
DS=ds()
MUC={"G1":(855,826,912,843),"G2":(660,903,770,928),"G3":(752,702,825,742),"G4":(1010,932,1065,955),"G5":(0,0,0,0)}                                                              # khung trang giấy bên trái (điểm ảnh 1080p) của từng góc học
LOI=[(1.5,7.6,["It's the last night of the year,","and the village is covered in snow."]),(8.2,14.6,["Let's spend it together,","one page at a time."]),(15.6,22.6,["Hi, I'm Cott!","I put on my warmest hat for this."]),(23.6,30.6,["One moment, please.","Let me wind myself up first."]),
(31.6,38.8,["Tonight: 2 hours, 4 rounds.","25 minutes of focus,","then a 5-minute break."]),(39.4,46.4,["See the clock tower?","When it strikes midnight,","we're done for the year."]),(47.2,55.2,["Put your phone away","and start with one small thing.","Ready? Let's begin!"])]
# ---------------- gộp cảnh: nền float + các mảnh vùng Cót đã chỉnh màu
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.17*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)/.5,0,1)**1.3)[...,None]
def quang(a,k=2.):                                                 # quầng ấm quanh mắt, bóng đèn, lửa
    m=np.clip((a[...,2]-.86)/.14,0,1)*np.clip((a[...,2]-a[...,0]-.10)/.15,0,1); h=cv2.resize(a*m[...,None],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(h,(0,0),5*k/4)*.50+cv2.GaussianBlur(h,(0,0),18*k/4)*.55; b=cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)*np.array([.35,.68,1.],np.float32); return 1-(1-a)*(1-np.clip(b,0,1))
doc=lambda p:(lambda a:a.astype(np.float32)/(65535 if a.dtype==np.uint16 else 255))(cv2.imread(p,cv2.IMREAD_UNCHANGED)[...,:3])
def gop(c):
    T=f"{THU}/{c}"; J=json.load(open(T+"/tt.json")); x0,y0,x1,y1=J["vung"]; P=48; X0,Y0,X1,Y1=max(0,x0-P),max(0,y0-P),min(W,x1+P),min(H,y1+P); w,h=x1-x0,y1-y0; R=(slice(Y0,Y1),slice(X0,X1))
    fe=np.ones((h,w),np.float32); n=16; r=(np.arange(n)+.5)/n
    for i in range(n):
        if y0: fe[i]*=r[i]
        if y1<H: fe[-1-i]*=r[i]
        if x0: fe[:,i]*=r[i]
        if x1<W: fe[:,-1-i]*=r[i]
    fe=fe[...,None]; VC=VG[R]
    def lam(nen,thu_,ra,sua=None):
        N=doc(nen); np.save(f"{T}/{ra}_nen.npy",(quang(N)*VG).astype(np.float16)); F=sorted(glob.glob(f"{T}/{thu_}/*.png")); o=np.lib.format.open_memmap(f"{T}/{ra}_v.npy","w+",np.uint8,(len(F),Y1-Y0,X1-X0,3)); goc=N[R]; m=[]
        A=[]
        for f in F:
            v=cv2.resize(doc(f),(w,h),interpolation=cv2.INTER_LANCZOS4); v=np.clip(v+.35*(v-cv2.GaussianBlur(v,(0,0),1.3)),0,1); A.append((v*255+.5).astype(np.uint8))
        if sua: sua(A)
        for i,v in enumerate(A):
            a=goc.copy(); q=a[y0-Y0:y1-Y0,x0-X0:x1-X0]; q[:]=q*(1-fe)+v.astype(np.float32)/255*fe; o[i]=(np.clip(quang(a)*VC,0,1)*255+.5).astype(np.uint8)
        o.flush(); return len(F)
    def muc(A):                                                     # nét chữ mới viết mờ dần trước khi lặp vòng: chỉ lấp các nét mảnh sẫm mới có trên trang giấy
        K=np.ones((9,9),np.uint8); xam=lambda q:cv2.cvtColor(q,cv2.COLOR_BGR2GRAY); den=lambda q:cv2.morphologyEx(q,cv2.MORPH_BLACKHAT,K)
        cu=den(xam(A[0])).astype(np.int16); L=np.stack([xam(q) for q in A[104:138:4]]); G=np.median(L,0).astype(np.uint8); moi=den(G).astype(np.int16); giay=cv2.erode((cv2.morphologyEx(G,cv2.MORPH_CLOSE,K)>150).astype(np.uint8),np.ones((7,7)))
        m=((moi-cu>5)&(giay>0)&(L.std(0)<4)).astype(np.uint8); nn,lb,st,ct=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((3,3)))); x0_,y0_,x1_,y1_=MUC[c]; gi=np.zeros_like(m)
        for k in range(1,nn):
            if x0_<ct[k][0]+x0<x1_ and y0_<ct[k][1]+y0<y1_: gi[lb==k]=1
        k2=cv2.GaussianBlur(cv2.dilate(gi,np.ones((3,3))).astype(np.float32),(0,0),.8)[...,None]; print(c,"muc px",int(gi.sum())); cv2.imwrite(f"{T}/muc.png",np.hstack([A[0],A[136],cv2.merge([gi*255]*3)]))
        for i in range(138,192):
            b=np.stack([den(A[i][...,q]) for q in range(3)],-1).astype(np.float32); A[i]=np.clip(A[i]+np.minimum(b,120)*k2*em((i-138)/40)+.5,0,255).astype(np.uint8)
    lam(T+"/nen.png","v","a",muc if c.startswith("G") and "khongmuc" not in sys.argv else None)
    if os.path.exists(T+"/nen_sang.png"): lam(T+"/nen_sang.png","s","s")
    J["V"]=[X0,Y0,X1,Y1]; json.dump(J,open(T+"/tt2.json","w")); print("gop",c,J["V"])
class Canh:
    def __init__(s,c):
        T=f"{THU}/{c}"; s.c=c; s.J=json.load(open(T+"/tt2.json")); s.nen=np.load(T+"/a_nen.npy").astype(np.float32); s.v=np.load(T+"/a_v.npy",mmap_mode="r"); x,y,X,Y=s.J["V"]; s.R=(slice(y,Y),slice(x,X)); m=cv2.imread(T+"/mat.png").astype(np.float32)/255; s.troi,s.dh=m[...,2].copy(),m[...,1].copy(); s.sg=None
        if os.path.exists(T+"/s_v.npy"): s.sg=np.load(T+"/s_nen.npy").astype(np.float32)-s.nen; s.sv=np.load(T+"/s_v.npy",mmap_mode="r")
        s.m=[(cv2.imread(q)[...,2].astype(np.float32)/255) for q in sorted(glob.glob(T+"/m/*.png"))]; d=np.array(s.J["dau"]).mean(0); x0,y0,x1,y1=s.J["vung"]; s.tranh=[(float(d[0]),float((y0+y1)/2),(x1-x0)*.44,(y1-y0)*.48)]
        nx,ny=s.J["nen"]; s.den=None
        if -60<nx<W+60 and -60<ny<H+60: k=300; a,b,p,q=int(max(0,nx-k)),int(max(0,ny-k)),int(min(W,nx+k)),int(min(H,ny+k)); s.den=((slice(b,q),slice(a,p)),np.exp(-((xx[b:q,a:p]-nx)**2+(yy[b:q,a:p]-ny)**2)/(2*105.**2))[...,None])
        s.co=CO.get(c,1.); C=s.J["C"]; s.co_dh=s.dh.max()>.3 and -100<C[0]<W+100
    def ve(s,u,t,phao=None):                                          # u: giây trong cảnh, t: giây tuyệt đối
        i=round(u*FPS); i=min(max(i,0),191) if s.c.startswith("N_") else i%192; i=min(i,len(s.v)-1); f=s.nen.copy(); f[s.R]=s.v[i].astype(np.float32)/255
        if phao is not None and s.sg is not None:
            k=l2.anh_sang(phao,PH).astype(np.float32)*.85
            if k.max()>.004:
                f2=s.sg*k; j=i/6; a=int(j)%32; b=(a+1)%32 if not s.c.startswith("N_") else min(a+1,31); q=j-int(j); sv=(s.sv[a].astype(np.float32)*(1-q)+s.sv[b].astype(np.float32)*q)/255; a0=min(32*6-6,a*6); b0=b*6; nn=(s.v[a0].astype(np.float32)*(1-q)+s.v[b0].astype(np.float32)*q)/255; f2[s.R]=np.maximum(sv-nn,0)*k; f+=f2; np.clip(f,0,1,out=f)
        if s.den:
            r,G=s.den; q=.5*math.sin(t*3.9+1)+.3*math.sin(t*7.1+.4*math.sin(t*.7))+.2*math.sin(t*12.7+2); f[r]*=1+.075*q*G
        if s.co_dh: l2.kim_dong_ho(f,22+(t-S0)/3600,s.J["C"],s.J["X"],s.J["Z"],s.dh,1.1 if s.c in("T","N_vaytay") else 1.4,tai_cho=True)
        if phao is not None:
            m=s.troi
            if s.m:
                m=m.copy(); x0,y0,x1,y1=s.J["vung"]; m[y0:y1,x0:x1]=cv2.resize(s.m[min(i//2,len(s.m)-1)],(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR)
            f=l2.phao_hoa(f,phao,PH,m,phan_chieu=False,tai_cho=True)
        l2.tuyet(f,t,hat=1+sum(map(ord,s.c)),manh=.9,tranh=s.tranh,co=s.co,tai_cho=True)
        if "que" in s.J: q=s.J["que"][i]; z=em((u-.15)/.6)*em((8.4-u)/.9); z>.01 and l2.phao_bong(f,t,q[0],q[1],co=1.15,manh=z,tai_cho=True)
        return f
canh=functools.lru_cache(None)(Canh)
NH=(np.random.default_rng(1).random((H,W)).astype(np.float32)-.5)
def yuv(f):                                                         # BT.709, có rải nhiễu nhỏ cho trời khỏi bị vằn
    np.clip(f,0,1,out=f); q=cv2.transform(f,np.array([[.0620,.6142,.1826],[.4392,-.3386,-.1006],[-.0403,-.3989,.4392]],np.float32)*255); o=np.empty((H*3//2,W),np.uint8); o[:H]=np.clip(q[...,0]+16.5+NH,16,235); d=cv2.resize(q[...,1:],(W//2,H//2),interpolation=cv2.INTER_AREA); o[H:H+H//4]=np.clip(d[...,0]+128.5,16,240).astype(np.uint8).reshape(H//4,W); o[H+H//4:]=np.clip(d[...,1]+128.5,16,240).astype(np.uint8).reshape(H//4,W); return o
def tam(t):                                                          # hình tại t, có chồng mờ giữa hai cảnh
    k=next((i for i,x in enumerate(DS) if t<x[1]-1e-6),len(DS)-1); x=DS[k]; u=t-x[0]; M=.8; ph=t-TM if t>TM-1.4 else None
    # cảnh T liền nhau thì chạy tiếp theo giờ tuyệt đối nên không giật
    U=lambda x,u:(x[0]+u if x[2]=="T" else u); f=canh(x[2]).ve(U(x,u),t,ph)
    if k and u<M and DS[k-1][2]!=x[2]: y=DS[k-1]; f=cv2.addWeighted(canh(y[2]).ve(U(y,t-y[0]),t,ph),1-em(u/M),f,em(u/M),0)
    return f,x,u
KEM,CAM,XANH=D.KEM,D.CAM,D.XANH; av=None
def bong(t):
    global av
    import intro
    intro.LOI=LOI; p=os.path.dirname(O)+"/kenh/avatar_gt.png"
    if av is None and os.path.exists(p): intro.av=Image.open(p).convert("RGB").resize((160,160),Image.LANCZOS); av=1
    return intro.bong(t)
def chu(r,x,y,s,ft,c,A,neo="mm"): r.text((x*D.Q,y*D.Q),s,font=ft,fill=c+(A,),anchor=neo)
def khung(n):
    t=n/FPS; f,x,u=tam(t); f=yuv(f); a,b,c,che,p=x; g2=lambda r,x,y:g.dan(f,g.mau(r.im,r.w,r.h),x,y)
    if che=="intro":
        z=bong(t)
        if z: g.dan(f,g.mau(z,960,400),740 if c=="T" else 60,640)
        if t<1.2: g.toi(f,1-em(t/1.2))
    elif che=="mo":
        z=g.hien(u,.5,5.7); g.toi(f,.38*z)
        if z>.05: r=g.Dich(510,220,1080,560); A=int(255*z); chu(r,700,190,"Study with",D.F("Fredoka",44,500),KEM,A); chu(r,700,282,"Cott",D.F("Fredoka",140,650),CAM,A); chu(r,700,376,"New Year's Eve on the roof",D.F("Fredoka",36,500),KEM,A); chu(r,700,424,"4 × 25 min focus   ·   5 min breaks",D.F("Nunito",26,700),KEM,A); g2(r,510,220)
    elif che in("hoc","nghi"):
        s0=S0+p*1800+(0 if che=="hoc" else HOC); e=t-s0; tong=HOC if che=="hoc" else NGHI; con=tong-e; k=em((e-.3)/.8)*em(con/.5)*(em((b-t)/.5) if che=="nghi" else 1)
        if e<3.4:
            z=g.hien(e,.3,3.2); g.toi(f,(.4 if che=="hoc" else .12)*z); oy=760 if che=="hoc" else 40
            if z>.05: r=g.Dich(420,oy,1080,240); D.the(r,"Focus" if che=="hoc" else "Break time",f"session {p+1} of 4  ·  25 minutes" if che=="hoc" else ("5 minutes  ·  stretch a little" if p<3 else "5 minutes left until midnight"),z,CAM if che=="hoc" else XANH,575 if che=="hoc" else 100); g2(r,420 if che=="hoc" else 600,oy)
        if k>.05: r=g.Dich(1460,20,440,180); D.goc(r,con,tong,che,p+1,k,t*.5); g2(r,14,20)
    elif che=="trang":
        con=S0+(p+1)*1800-t; k=em((u-.6)/.8)*em(con/.5)*(em((con-10.2)/.8) if p==3 else 1)
        if k>.05:
            mx,my=MOON; r=g.Dich(340,60,700,280); A=int(255*k); D.vong(r,mx,my,59,5,1-con/NGHI,XANH,A); D.so(r,mx+172,my-22,D.mmss(con),D.F("Fredoka",74,600),KEM,A,"m"); chu(r,mx+172,my+34,"BREAK" if p<3 else "UNTIL MIDNIGHT",D.F("Fredoka",18,600),XANH,A); g2(r,340,60)
        if p==3 and con<=10.02:                                             # đếm ngược
            so=max(1,math.ceil(con-1e-6)); v=1-(con-(so-1)); z=em(v/.14)*em((1-v)/.22); s=1+.22*(1-em(v/.30)); r=g.Dich(560,250,800,560); chu(r,640,350,str(so),D.F("Fredoka",round(200*s),650),CAM,int(255*z)); g.toi(f,.12*em((10-con)/1.5)); g2(r,560,250)
    elif che=="phao":
        e=t-TM
        if e<7.5: z=g.hien(e,.25,7.3,.8); r=g.Dich(300,300,1320,480); A=int(255*z); chu(r,640,285,"Happy New Year",D.F("Fredoka",92,650),CAM,A); chu(r,640,400,"2027",D.F("Fredoka",124,650),KEM,A); g2(r,300,300)
        z=g.hien(e,24.8,31.4,.7)
        if z>.05: r=g.Dich(300,880,1320,190); A=int(255*z); chu(r,640,664,"You finished 4 rounds. I'm proud of you!",D.F("Fredoka",40,600),KEM,A); g2(r,300,880)
        z=em((e-68)/1.)
        if z>.05: g.toi(f,.32*z); r=g.Dich(300,340,1320,360); A=int(255*z); chu(r,640,305,"Thank you for studying with me",D.F("Fredoka",62,650),CAM,A); chu(r,640,385,"See you next year  ·  Study with Cott",D.F("Nunito",30,700),KEM,A); g2(r,300,340)
        if HET-t<2.6: g.toi(f,1-em((HET-t-.1)/2.5))
    return f
MOON=(315,129)
def _k(n): cv2.setNumThreads(1); return khung(n).tobytes()
if __name__=="__main__":
    v=sys.argv[2]
    if v=="gop": [gop(c) for c in sys.argv[3].split(",")]
    if v=="anh":
        L=[cv2.cvtColor(khung(round(float(x)*FPS)),cv2.COLOR_YUV2BGR_I420) for x in sys.argv[4].split(",")]
        if len(L)>1: L+=[L[0]*0]*(-len(L)%3); L=[cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA) for i in L]; L=[np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)])]
        cv2.imwrite(sys.argv[3],L[0])
    if v=="hinh":
        from multiprocessing import Pool
        a,b=[round(float(q)*FPS) for q in sys.argv[4].split(",")]; f=subprocess.Popen(g.ma_hoa(sys.argv[3]),stdin=-1)
        with Pool(int(os.environ.get("THO","3"))) as po:
            for o in po.imap(_k,range(a,a+b),8): f.stdin.write(o)
        f.stdin.close(); print("xong",sys.argv[3],b,f.wait())
