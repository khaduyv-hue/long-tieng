"""Âm thanh cả tập Tiệm sửa đồng hồ (7342 giây, 48 kHz, 16 bit, stereo). Chỉ dùng tiếng thu thật (tieng/, xem tieng/NGUON.txt) và nhạc cụ thu mẫu (bai_nhac.py).
python am_tiem.py ra.wav [t0,dài]     cả tập hoặc một đoạn (đúng mốc giờ trong KE_HOACH.md)
python am_tiem.py nghethu ra.wav      bản nghe thử 3 phút: mở đầu, vài bài nhạc, từng cảnh lắp, chuông 9 giờ
python am_tiem.py lich                in lịch phát nhạc
Biến môi trường: TD_NHAC = thư mục nhạc đã dựng sẵn (thiếu bài nào tự dựng bài đó), TD_SK = thư mục <loại>.json của B."""
import os,sys,re,ast,json,functools,numpy as np,soundfile as sf
from scipy.signal import iirnotch,lfilter
O=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,O); import bai_nhac as bn; SR=48000; S_="/tmp/claude-0/s/719997967524/scratchpad"
NHAC=os.environ.get("TD_NHAC",S_+"/td/c/nhac"); SK=os.environ.get("TD_SK",S_+"/rb/b"); S0,HOC,NGHI=62,1500,300; TM=S0+4*(HOC+NGHI); HET=TM+80; VIEC=["banhrang","matso","kim","quaylac"]; NG4=S0+3*1800+HOC
rgi=lambda *k: np.random.default_rng([2027,114,*k]); loc=bn.loc
@functools.lru_cache(None)
def doc(f):
    p=f"{O}/tieng/{f}"; p=next(q for q in (p,p+".ogg",p+".mp3") if os.path.isfile(q)); x,sr=sf.read(p,dtype="float32",always_2d=True); assert sr==SR or sr==44100,p
    if sr!=SR: from scipy.signal import resample_poly; x=resample_poly(x,160,147,axis=0).astype(np.float32)
    return x
def cat(f,a=0,b=None):                                                 # một mẩu tiếng động, đỉnh = 1
    x=doc(f).mean(1)[int(a*SR):None if b is None else int(b*SR)]; return x/abs(x).max()
# ---------------- bản trộn: cộng dần vào memmap, chỉ phần nằm trong đoạn cần
class Ban:
    def __init__(s,t0,dai,tep): s.t0=t0; s.n=int(round(dai*SR)); s.dai=dai; s.tep=tep; s.y=np.memmap(tep,np.float32,"w+",shape=(s.n,2))
    def co(s,t,L): return t+L>s.t0 and t<s.t0+s.dai
    def cong(s,z,t,k=1.):
        a=int(round((t-s.t0)*SR)); i=max(0,-a); a=max(0,a); e=min(s.n,a+len(z)-i)
        if e>a: s.y[a:e]+=(np.asarray(z[i:i+e-a])*k).astype(np.float32)
def tha(B,f,t,db,pan=0.,toc=1.,thap=None,cao=None,a=0,b=None,vao=.002,ra=.03,vg=.18):      # thả một tiếng động: db = đỉnh dBFS
    x=cat(f,a,b); x=np.interp(np.arange(0,len(x)-1,toc),np.arange(len(x)),x)
    if thap: x=loc(x,thap)
    if cao: x=loc(x,cao,"high")
    x=x/abs(x).max(); n=len(x); x=x*np.minimum(1,np.arange(n)/(vao*SR))*np.minimum(1,np.arange(n)[::-1]/(ra*SR)); y=np.column_stack([x*min(1,1-pan),x*min(1,1+pan)]).astype(np.float32); d=np.concatenate([y,np.zeros((int(.7*SR),2),np.float32)])
    if vg: d=d+bn.vang(d,.35)[:len(d)]*vg                                # dội nhẹ trong căn tiệm nhỏ
    B.cong(d,t,10**(db/20))
# ---------------- 1. nền phòng: ghép hạt dài từ bản thu, chồng nhau đều công suất nên không nghe mối nối
def nen(B):
    t=lambda i,H:i*H
    for k,(f,db,thap,H) in enumerate((("phong1",-51,3500,5.),("phong2",-54,1800,5.),("phong3",-52,2600,7.),("ngoai1",-53,900,7.),("ngoai2",-58,1300,4.))):
        x=doc(f)
        for q in {"phong1":(120,668,728,1032,1153,2124,2184),"phong2":(90.8,120,197,3382),"phong3":(120,229,1325),"ngoai1":(60,398)}.get(f,()): x=lfilter(*iirnotch(q,q/14 if q<500 else q/24,SR),x,axis=0)      # bỏ tiếng ù điện trong bản thu
        x=loc(loc(x,75,"high"),thap); x=x/np.sqrt((x**2).mean()); L=int(2*H*SR); w=np.sin(np.pi*(np.arange(L)+.5)/L)[:,None]; m=len(x)-L; q=x[int(.5*SR):]; m=len(q)-L-int(.5*SR)
        for i in range(int(B.t0/H)-2,int((B.t0+B.dai)/H)+1):
            if not B.co(i*H,2*H): continue
            r=rgi(1,k,i+10); a,b=r.integers(0,max(1,m),2); g=np.column_stack([q[a:a+L,0],q[b:b+L,-1]])*w; u=i*H+np.arange(0,L,480)/SR; P=(97.,61.,149.,83.,71.)[k]
            s=(3.5 if f[0]=="n" else 1.5)*(np.sin(2*np.pi*u/P+k)+.6*np.sin(2*np.pi*u/(P*.37)+2*k)); s=np.interp(np.arange(L),np.arange(0,L,480),10**((db+s)/20)); B.cong(g*s[:,None],i*H,1.33)
def tich_xa(B):                                                         # các đồng hồ treo tường: rất xa, mỗi cái một nhịp, lúc nghe thấy lúc chìm hẳn
    for k,(f,cho,ky,toc,thap,pan,db,P) in enumerate((("tich_a",(.27,1.25,2.25,3.25),1.013,.92,1700,-.55,-47,211.),("tich_b",(.025,1.03,2.025,3.03),.762,1.18,2300,.6,-50,167.),("tich_a",(1.25,.27,3.25,2.25),.608,1.38,2600,.25,-51,251.),("tich_b",(1.03,.025),1.347,.74,1300,-.2,-48,193.))):
        M=[]
        for c in cho:
            x=cat(f,max(0,c-.004),c+.17); x=np.interp(np.arange(0,len(x)-1,toc),np.arange(len(x)),x); x=loc(loc(x,thap),160,"high"); x=x/abs(x).max(); n=len(x); x*=np.minimum(1,np.arange(n)/150)*np.minimum(1,np.arange(n)[::-1]/900); y=np.zeros((n+int(.5*SR),2),np.float32); y[:n]=np.column_stack([x*min(1,1-pan),x*min(1,1+pan)]); M.append(y*.55+bn.vang(y,.45)[:len(y)]*.9)
        for i in range(max(0,int(B.t0/ky)-2),int((B.t0+B.dai)/ky)+1):
            t=i*ky+(ky*.035 if i%2 else 0); r=rgi(2,k,i); t+=r.normal(0,.0025)
            v=.5+.5*np.sin(2*np.pi*t/P+k*1.9)*np.sin(2*np.pi*t/(P*2.63)+k); v=np.clip((v-.25)/.6,0,1)
            if v>.02 and B.co(t,1): B.cong(M[(i*(3 if k==1 else 1))%len(M)],t,10**(db/20)*v*r.uniform(.8,1.1))
def tich_chinh(B,t0,t1):                                                # đồng hồ vừa sửa: quả lắc 2 giây một vòng, mỗi giây một tiếng lúc quả lắc qua giữa
    M=[]
    for f in("tich_c1","tich_c2"): x=cat(f,.018); x=loc(loc(x,3400),180,"high"); x/=abs(x).max(); n=len(x); x*=np.minimum(1,np.arange(n)[::-1]/1200); y=np.zeros((n+int(.6*SR),2),np.float32); y[:n]=np.column_stack([x,x*.93]); M.append(y+bn.vang(y,.35)[:len(y)]*.25)
    for i in range(int(t1-t0)):
        t=t0+i
        if B.co(t,1): B.cong(M[i%2],t-.008,10**((-23 if i>5 else -21.5)/20)*(1 if i%2 else .9)*rgi(3,i).uniform(.92,1.06))
# ---------------- 2. lịch nhạc
PHIEN=[["1a","3a","10a","7a","4a","9a","5a"],["8a","6b","1b","4b","7b","5b","3b"],["9b","2a","10b","8b","4a","1a","7a"],["3a","5a","2b","9a","6a","4b","10a"]]; GIAI=["2n","6n","8n"]
def bai(ma):
    p=f"{NHAC}/{ma}.npy"
    if not os.path.exists(p): os.makedirs(NHAC,exist_ok=True); y=bn.lam(ma)[0]; np.save(p[:-4]+f".{os.getpid()}.npy",y); os.replace(p[:-4]+f".{os.getpid()}.npy",p)
    return np.load(p,mmap_mode="r")
@functools.lru_cache(None)
def dai_bai(ma): return bn.viet(ma)[2]
def giong(ma): b=ma[:-1] if ma[0].isdigit() else "cot"; return bn.THANG[bn.BAI[int(b) if b!="cot" else b]["giong"]]
def lich():
    """[(giây bắt đầu, mã bài)]. Nhạc nghỉ hẳn quanh các tiếng chuông; trong phiên, vài chỗ nối chồng, vài chỗ chừa một quãng chỉ có tiếng phòng."""
    L=[(.6,"mo")]
    for p in range(4):
        a=S0+p*1800+6.; W=HOC-6-8; M=PHIEN[p]; D=[dai_bai(m) for m in M]; g=[]; du=W-sum(D)
        xa=[(min((giong(x)-giong(y))*7%12,(giong(y)-giong(x))*7%12),i) for i,(x,y) in enumerate(zip(M,M[1:]))]; xa.sort(); gap=[0]*6
        for lien in range(5,-1,-1):                                      # càng nhiều chỗ nối liền càng tốt, miễn quãng lặng còn trong 10..25 giây (+5 giây đuôi bài trước)
            c=(du-lien*1.5)/(6-lien) 
            if c<=23.5: break
        noi={i for _,i in xa[:lien]}; r=rgi(4,p); w=np.array([0 if i in noi else 1+r.uniform(-.18,.18) for i in range(6)]); w*=(du-lien*1.5)/w.sum(); w=np.minimum(w,30); t=a
        for i,m in enumerate(M): L.append((round(t,3),m)); t+=D[i]+(0 if i==6 else 1.5 if i in noi else w[i])
        if p<3: b=S0+p*1800+HOC; L.append((b+max(10.5,(NGHI-7-dai_bai(GIAI[p]))*.6),GIAI[p]))
    return L+[(NG4+17.,"1t"),(TM+27.,"ket")]
def nhac(B,db=0.):
    for t,m in lich():
        if not B.co(t,dai_bai(m)+6.2): continue
        z=bai(m); a=max(0,int((B.t0-t)*SR)-SR); b=min(len(z),int((B.t0+B.dai-t)*SR)+SR); z=np.array(z[a:b])
        k=np.arange(a,b)/SR; z*=((1+np.cos(np.pi*np.clip((k-dai_bai(m)+2.5)/8.5,0,1)))/2)[:,None].astype(np.float32)      # hợp âm cuối nhỏ dần rồi tan
        if m=="ket": z*=np.clip(.35+k/3,0,1)[:,None].astype(np.float32)      # vào nhẹ dưới tiếng chuông cuối
        if m=="ket": z*=np.clip((52.6-k)/5,0,1)[:,None].astype(np.float32)**1.5
        if m=="mo": z*=(10**(np.interp(k+t,(0,14.5,16,22.5,23.8,28,30.5),(-1.5,-1.5,-3,-3,-5.5,-5.5,-1.5))/20))[:,None].astype(np.float32)      # nhường chỗ cho tiếng vẫy tay, tiếng lên cót
        if m=="mo": z*=np.clip((61.2-k)/3,0,1)[:,None].astype(np.float32)
        B.cong(z,t+a/SR,10**(db/20))
# ---------------- 3. chuông (thu mẫu)
@functools.lru_cache(None)
def chuong(ma,m,db):                                                   # một tiếng chuông, đỉnh = db, có vang
    x=bn.not_.__wrapped__(ma,m,13); x=np.pad(x,((0,int(1.5*SR)),(0,0))); x=x/abs(x).max(); x=x+bn.vang(x,.7)[:len(x)]*.38; return x*10**(db/20)
def moc_dau(B,t):                                                      # vào phiên: hai tiếng chuông tay đi lên
    for d,ma,m,db in ((0,"chime",74,-23),(0,"bell",62,-30),(.95,"chime",81,-22.5)): B.co(t,12) and B.cong(chuong(ma,m,db),t+d,1.5)
def moc_cuoi(B,t):                                                     # hết phiên: ba tiếng đi xuống, nghỉ
    for d,ma,m,db in ((0,"chime",81,-26),(.65,"chime",78,-26.5),(1.3,"chime",74,-25.5),(1.3,"bell",62,-33)): B.co(t,12) and B.cong(chuong(ma,m,db),t+d,1.5)
def chin_gio(B,t):                                                     # chuông đồng hồ để bàn: hai câu cuối của Westminster (phạm vi công cộng) rồi điểm 9 tiếng
    if not B.co(t,40): return
    for d,m in ((0,66),(.85,62),(1.70,64),(2.55,57),(4.36,57),(5.21,64),(6.06,66),(6.91,62)): B.cong(chuong("bell",m,-15),t+d); B.cong(chuong("vibes",m+12,-29),t+d+.004)
    for i in range(9):
        k=10**((-.25*abs(i-4)+(1. if i==8 else 0))/20); B.cong(chuong("belm",62,-13),t+9+2*i,k); B.cong(chuong("bell",57,-19.5),t+9+2*i+.012,k); B.cong(chuong("bell",50,-18.5),t+9+2*i+.006,k)
# ---------------- 4. tiếng động theo sự kiện của B (giây trong cảnh); số dưới là bản dự phòng khi không có json
SUKIEN=dict(banhrang={"buoc":[2.1,2.45,2.8,3.15,6.18,6.52,6.85],"cam":[1.08],"lay":[1.28],"dat":[4.02],"day":[4.98],"quay":[5.1,7.],"gat":[7.1,7.5]},matso={"buoc":[2.2,2.55,2.9,3.25,6.72,6.98,7.25],"cam":[1.12],"lay":[1.32],"dat":[4.],"day":[4.66],"chinh":[4.8,5.2],"lau":[5.36,6.,6.44]},
 kim={"buoc":[1.85,2.15,2.45,2.75,3.05,5.88,6.22,6.55],"cam":[1.05],"lay":[1.2],"dat":[4.22],"chinh":[4.45,4.82],"nhon":[6.88,7.24]},quaylac={"buoc":[1.75,2.05,2.35,2.65,2.95,6.85,7.25],"cam":[1.08],"lay":[1.25],"dat":[3.6],"cam_chia":[3.95],"van":[4.3,4.95,5.6],"chay":[6.]},
 vui={"chuong":[.36],"buoc":[1.45,1.75,2.05],"nhay":[2.67,3.15,3.63,4.11],"vo":[4.62,4.94,5.26],"vay":[5.95,6.95]},vaytay={"vay":[1.,6.]},daycot={"cot":[1.35,2.21,3.07,3.93,4.79],"nhay":[6.93,7.43]})
@functools.lru_cache(None)
def su_kien(c):
    p=f"{SK}/{c}.json"; e=dict(SUKIEN[c]); 
    if os.path.exists(p): e.update({k:v for k,v in json.load(open(p)).items() if isinstance(v,list) and all(isinstance(x,(int,float)) for x in v)})
    return e
def dong(B,c,t,nho=0.):
    """tiếng động một cảnh 8 giây bắt đầu ở giây t; nho = dB cộng thêm"""
    if not B.co(t,9): return
    e=su_kien(c); r=rgi(5,zlib_(c)); d=nho; P=-.06; n=lambda k:e.get(k,[])
    for i,u in enumerate(n("buoc")): tha(B,f"go{i%4}",t+u-.004,-33+d+r.uniform(-1.5,1.5),P,1.55+.06*(i%2),2600,150); tha(B,f"buoc{i%3+1}",t+u,-39+d,P,1.35,3500,200)
    for i,u in enumerate(n("nhay")): tha(B,f"go{i%4}",t+u-.004,-27+d,P,1.25,2200,110); tha(B,f"vai{i%4+1}",t+u-.05,-37+d,P,1.2,3500,200)
    for i,u in enumerate(n("gat")): tha(B,f"vai{i%2+3}",t+u-.05,-41+d,P,1.1,3000,200)
    for u in n("nhon"): tha(B,"buoc1",t+u,-40+d,P,1.5,3000,200)
    if c in("vaytay","vui"):
        for i,u in enumerate(np.arange(n("vay")[0]+.1,n("vay")[1],.62 if c=="vaytay" else .5)): tha(B,f"vai{i%4+1}",t+u,-41+d,P,1.15+.05*(i%2),2800,250)
    for i,u in enumerate(n("vo")): tha(B,"tinh2" if i%2 else "tinh1",t+u-.004,-33+d,P,1.1+.05*i,5200,500); tha(B,f"bam{i%4+1}",t+u-.004,-36+d,P,.9,3500,300,a=.14 if i%4 else .17,b=.32)
    if c=="daycot":
        for i,u in enumerate(n("cot")): tha(B,"banh_coc1" if i%2==0 else "banh_coc2",t+u,-25+d+r.uniform(-1,1),P,1+.03*i,5200,300,a=.27 if i%2==0 else .22,b=.75 if i%2==0 else .70)
    if c=="banhrang":                                                     # bánh răng đồng: chạm, nhấc, lên trục, ấn vào, khẩy cho quay chậm dần
        tha(B,"kim_loai1",t+n("cam")[0]-.075,-27+d,P-.1,.92,6500,300); tha(B,"kim_loai4",t+n("lay")[0]-.004,-31+d,P-.1,.9,5500,300)
        tha(B,"kim_loai2",t+n("dat")[0]-.25,-24+d,P,.85,6000,250); tha(B,"chot2",t+n("day")[0]-.05,-24+d,P,.85,4500,120); tha(B,"go1",t+n("day")[0],-28+d,P,1.2,2000,100)
        a,b=n("quay")[:2]; tha(B,"banh_coc3",t+a,-29+d,P,.70/(b-a),5000,300,b=.70,ra=.02)
    if c=="matso":                                                        # mặt số: cầm lên, ốp, ấn khít, chỉnh, lau bằng khăn
        tha(B,"kim_loai4",t+n("cam")[0]-.004,-30+d,P-.1,.8,4500,250); tha(B,"vai2",t+n("lay")[0]-.05,-36+d,P,1,4000,200); tha(B,"go_dat",t+n("dat")[0]-.02,-25+d,P,1.35,3500,150); tha(B,"chot1",t+n("day")[0]-.1,-24+d,P,.9,5000,200)
        for i,u in enumerate(n("chinh")): tha(B,f"bam{i+2}",t+u-.15,-31+d,P,.95,4500,300)
        a,b=n("lau")[0],n("lau")[-1]
        for i,u in enumerate(np.arange(a,b-.1,.36)): tha(B,"vai_lau2" if i%2 else "vai_lau1",t+u,-27+d-1.5*(i%2),P+.06*(-1)**i,1.0+.07*i,5200,350,a=(.33,.30)[i%2],b=(.33,.30)[i%2]+.52,vao=.10,ra=.20)
    if c=="kim":                                                          # kim: món nhỏ xíu, gắn vào trục "tách"
        tha(B,"tinh1",t+n("cam")[0]-.004,-32+d,P-.1,1.15,6500,500); tha(B,"kim_loai1",t+n("lay")[0]-.08,-35+d,P-.1,1.2,6500,500); tha(B,"bam1",t+n("dat")[0]-.172,-23+d,P,.95,5500,250); tha(B,"tinh2",t+n("dat")[0]+.01,-33+d,P,1.,6000,500)
        for i,u in enumerate(n("chinh")): tha(B,f"bam{i+3}",t+u-.15,-29+d,P,1.05,5000,300)
    if c=="quaylac":                                                      # móc quả lắc, cắm chìa, vặn ba vòng, đồng hồ chạy
        tha(B,"kim_loai1",t+n("cam")[0]-.075,-29+d,P-.1,.8,5500,250); tha(B,"tinh1",t+n("lay")[0],-34+d,P-.1,.8,5000,300); tha(B,"kim_loai3",t+n("dat")[0]-.23,-25+d,P,.85,6000,250); tha(B,"chia",t+n("cam_chia")[0]-.18,-27+d,P,.95,6000,300,b=.4)
        for i,u in enumerate(n("van")): tha(B,("banh_coc1","banh_coc2","banh_coc1")[i%3],t+u,-23+d,P,(1.05,.98,.96)[i%3],5500,250,a=(.27,.22,.27)[i%3],b=(.72,.68,.72)[i%3])
zlib_=lambda s:__import__("zlib").crc32(s.encode())
# ---------------- 5. bong bóng chat
@functools.lru_cache(None)
def ghep():                                                            # lịch cảnh DS và bong bóng LOI lấy thẳng từ bản ghép hình của D
    a=sys.argv; sys.argv=[a[0],"."]
    try: import ghep_tiem as g
    finally: sys.argv=a
    assert (g.S0,g.HOC,g.NGHI,g.TM,g.HET)==(S0,HOC,NGHI,TM,HET); return g
def canh(ten): return [x[0] for x in ghep().DS if x[2]=="N_"+ten]     # các giây cảnh N_<ten> bắt đầu
def bong(B):
    for i,(a,b,L) in enumerate(ghep().LOI):
        if not B.co(a,4): continue
        tha(B,f"go{i%4}",a-.004,-25,.1,1.9,2600,250); 
        for j,m in enumerate(((74,81),(69,78),(74,78),(69,74),(74,81),(69,78),(74,81))[i%7]): B.cong(chuong("vibes",m,-21.5),a+.02+.10*j)
# ---------------- ghép cả tập
def tron(B):
    nen(B); tich_xa(B); nhac(B); bong(B)
    for p in range(4): moc_dau(B,S0+p*1800); moc_cuoi(B,S0+p*1800+HOC)
    for c in SUKIEN:
        for t in canh(c): dong(B,c,t,8. if c in VIEC else 6. if c=="vui" else 10.)
    tich_chinh(B,canh("quaylac")[0]+su_kien("quaylac")["chay"][0],HET); chin_gio(B,canh("vui")[0]+su_kien("vui")["chuong"][0])
def ghi(B,ra):                                                          # vuốt đầu cuối, đổi 16 bit có rung hạt nhỏ, ghi từng phút
    y=B.y; N=B.n
    if B.t0==0: h=int(.8*SR); y[:h]*=np.linspace(0,1,h,dtype=np.float32)[:,None]
    if B.t0+B.dai>=HET-.01: h=int(3*SR); y[-h:]*=((np.cos(np.linspace(0,np.pi,h))+1)/2).astype(np.float32)[:,None]
    d=0.
    with sf.SoundFile(ra,"w",SR,2,"PCM_16") as f:
        for i in range(0,N,60*SR): z=np.array(y[i:i+60*SR]); d=max(d,float(abs(z).max())); r=np.random.default_rng(i); z=z+(r.random(z.shape)-r.random(z.shape)).astype(np.float32)/65536; f.write(np.clip(z,-.84,.84))
    print("dinh",round(20*np.log10(d),1),"dBFS  dai",round(N/SR,2))
def lam(ra,t0=0.,dai=HET,f=tron): B=Ban(t0,dai,ra+".f32"); f(B); ghi(B,ra); del B.y; os.remove(ra+".f32")
DOAN=[("mo dau",0,62,48),("vao phien 1",55,0,16),("bai 3a",None,"3a",16),("bai 6b",None,"6b",14),("bai 4a",None,"4a",14),("bai 10a",None,"10a",12),("banh rang",S0+HOC-1,0,10.5),("mat so",S0+1800+HOC-1,0,10.5),("kim",S0+3600+HOC-1,0,10.5),("qua lac",NG4-1,0,13),("chuong 9 gio",TM-1,0,44)]
def nghethu(ra):
    T=[]; Z=[]; t=0
    for ten,a,b,d in DOAN:
        if a is None: a=next(x for x,m in lich() if m==b and x>100)+{"3a":62,"6b":70,"4a":58,"10a":30}[b]
        if ten=="mo dau": a=14.; d=26
        B=Ban(a,d,ra+".f32"); tron(B); z=np.array(B.y); h=int(.35*SR); z[:h]*=np.linspace(0,1,h)[:,None]; z[-h:]*=np.linspace(1,0,h)[:,None]; Z.append(z); T.append((round(t,1),ten,round(a,1))); t+=d; del B.y; os.remove(ra+".f32")
    sf.write(ra,np.clip(np.concatenate(Z),-.84,.84),SR,subtype="PCM_16"); [print(f"{int(x//60)}:{x%60:04.1f}  {n}  (giây {a} trong tập)") for x,n,a in T]
if __name__=="__main__":
    A=sys.argv
    if A[1]=="lich":
        for t,m in lich(): b=bn.BAI[int(m[:-1]) if m[0].isdigit() else "cot"]; print(f"{t:8.1f} {t+dai_bai(m):8.1f} {m:4} {b['giong']:3} {b['ten']}")
    elif A[1]=="nghethu": nghethu(A[2])
    else: lam(A[1],*([float(x) for x in A[2].split(",")] if len(A)>2 else []))
