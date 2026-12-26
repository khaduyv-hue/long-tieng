"""Ghép video dài: 4 phiên (25' học + 5' nghỉ). Nguồn là khung thô 1080p trong THU/*.yuv.
python ghep_dai.py THU hinh <phiên 0..3> ra.mp4 [t0,dài] | anh ra.png phiên:giây,... | tieng ra.wav [khong_nhac]"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
import dong_ho as D
THU=sys.argv[1]; FPS=24; W,H=1920,1080; G=os.path.dirname(os.path.abspath(D.__file__)); HOC,NGHI,MO,KET,SEG=1500,300,6,10,152
D.Q=3; S=2                                                        # chữ vẽ gấp đôi rồi thu lại; toạ độ thiết kế theo 1280x720
GOC=[["H1","H3","H2","H5","H4","H1","H2","H3","H5","H4"],["H2","H1","H5","H4","H3","H1","H5","H2","H4","H3"],["H3","H5","H1","H4","H2","H3","H1","H5","H2","H4"],["H1","H4","H2","H5","H3","H2","H1","H4","H3","H5"]]
VIEC=[("N_daycot",8),("N_vuonvai",8),("N_dibo",7.4),("N_vaytay",8)]
mm={}
def clip(c):
    if c not in mm: mm[c]=np.memmap(f"{THU}/{c}.yuv",np.uint8,"r",shape=(192,1620,W))
    return mm[c]
XOA={}                                                            # vết mực mờ dần trước khi vòng lặp quay lại
for c,(x,y,w,h) in {"H5":(790,560,230,100),"H3":(736,768,112,64)}.items():
    if os.path.exists(f"{THU}/{c}.yuv"):
        a=clip(c); d=a[191,y:y+h,x:x+w].astype(np.float32)-a[0,y:y+h,x:x+w]; m=cv2.GaussianBlur((cv2.dilate((d<-10).astype(np.uint8),np.ones((5,5)))).astype(np.float32),(0,0),1.2); m2=cv2.resize(cv2.dilate(m,np.ones((5,5))),(w//2,h//2),interpolation=cv2.INTER_AREA)
        mp=lambda f,x=x,y=y,w=w,h=h:[f[H:H+H//4].reshape(H//2,W//2)[y//2:(y+h)//2,x//2:(x+w)//2],f[H+H//4:].reshape(H//2,W//2)[y//2:(y+h)//2,x//2:(x+w)//2]]
        XOA[c]=(x,y,w,h,np.minimum(d,0)*m,[(q.astype(np.float32)-z)*m2 for q,z in zip(mp(a[191]),mp(a[0]))],mp)
em=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
hien=lambda t,a,b,m=.7:em((t-a)/m)*em((b-t)/m)
def lay(c,i):
    i=int(i)%192; a=clip(c)[i]
    if c in XOA and i>=138:
        x,y,w,h,d,uv,mp=XOA[c]; a=np.array(a); k=em((i-138)/53); a[y:y+h,x:x+w]=np.clip(a[y:y+h,x:x+w]-d*k+.5,0,255)
        for z,q in zip(mp(a),uv): z[...]=np.clip(z-q*k+.5,0,255)
    return a
def canh(p,t):                                                     # danh sách cảnh của phiên p: (đầu, cuối, clip, kiểu)
    return next((k,x) for k,x in enumerate(DS[p]) if t<x[1]-1e-6 or k==len(DS[p])-1)
def ds(p):
    L=[]; t=0
    if p==0: L.append((0,MO,"T1","mo")); t=MO
    a=t
    for k,c in enumerate(GOC[p]): L.append((a+k*SEG,min(a+HOC,a+(k+1)*SEG),c,"hoc"))
    t=a+HOC; v,d=VIEC[p]; L.append((t,t+d,v,"nghi")); L.append((t+d,t+NGHI,"TUYET","trang")); t+=NGHI
    if p==3: L.append((t,t+KET,"TUYET","ket"))
    return L
DS=[ds(p) for p in range(4)]; DAI=[L[-1][1] for L in DS]; DAU=[sum(DAI[:i]) for i in range(5)]
def hinh(x,t):                                                     # t giây tính từ đầu cảnh (có thể vượt cuối để chồng mờ)
    c=x[2]; i=round(t*FPS)
    if c=="TUYET": return lay("T1" if (i//192)%6==1 else "T0",i)    # chỉ thỉnh thoảng mới giơ tay
    return lay(c,min(i,191) if c.startswith("N_") else i)
class Dich:                                                        # bút vẽ dời gốc, chỉ vẽ vùng nhỏ
    def __init__(s,x,y,w,h): s.x,s.y,s.w,s.h=x,y,w,h; s.im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); s.d=ImageDraw.Draw(s.im); s.textlength=s.d.textlength
    def b(s,b): return [q-(s.x if i%2==0 else s.y)*S for i,q in enumerate(b)]
    def ellipse(s,b,**k): s.d.ellipse(s.b(b),**k)
    def rounded_rectangle(s,b,r,**k): s.d.rounded_rectangle(s.b(b),r,**k)
    def arc(s,b,p,q,**k): s.d.arc(s.b(b),p,q,**k)
    def text(s,xy,t,**k): s.d.text(tuple(s.b(xy)),t,**k)
def mau(im,w,h):                                                   # RGBA -> lớp YUV + độ đậm + bóng mờ
    o=im.resize((w,h),Image.BOX); bg=np.asarray(o.getchannel("A").filter(ImageFilter.GaussianBlur(10)),np.float32)/255*.5; q=np.asarray(o,np.float32); r,g,b=q[...,0],q[...,1],q[...,2]; a=q[...,3]/255
    Y=16+.1826*r+.6142*g+.0620*b; U=128-.1006*r-.3386*g+.4392*b; V=128+.4392*r-.3989*g-.0403*b; n=lambda z:cv2.resize(z,(w//2,h//2),interpolation=cv2.INTER_AREA); a2=n(a); k=np.maximum(a2,1e-4)
    return Y,n(U*a)/k,n(V*a)/k,a,a2,1-bg,n(1-bg)
def dan(f,L,x,y):
    Y,U,V,a,a2,s,s2=L; h,w=Y.shape
    def m(z,q,al,sh,goc): z[...]=np.clip((goc+(z.astype(np.float32)-goc)*sh)*(1-al)+q*al+.5,0,255)
    m(f[y:y+h,x:x+w],Y,a,s,16); u=f[H:H+H//4].reshape(H//2,W//2); v=f[H+H//4:].reshape(H//2,W//2); ys,xs=slice(y//2,(y+h)//2),slice(x//2,(x+w)//2); m(u[ys,xs],U,a2,s2,128); m(v[ys,xs],V,a2,s2,128)
def toi(f,k):
    if k<.003: return
    t=np.arange(256); f[:H]=cv2.LUT(f[:H],np.clip(16+(t-16)*(1-k)+.5,0,255).astype(np.uint8)); f[H:]=cv2.LUT(f[H:],np.clip(128+(t-128)*(1-k)+.5,0,255).astype(np.uint8))
ma_hoa=lambda ra: ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","yuv420p","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","20","-preset","veryfast","-g","120","-maxrate","8M","-bufsize","16M","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-video_track_timescale","24000",ra]
nho={}
def khung(p,n):
    t=n/FPS; k,x=canh(p,t); u=t-x[0]; dai=x[1]-x[0]; che=x[3]; f=hinh(x,u).copy(); q=None; M=.8
    if k: q=DS[p][k-1]
    elif p: q=DS[p-1][-1]
    if q and u<M and not(q[2]==x[2]): cv2.addWeighted(hinh(q,q[1]-q[0]+u),1-em(u/M),f,em(u/M),0,f)
    if che=="ket" : f=hinh(DS[p][k-1],DS[p][k-1][1]-DS[p][k-1][0]+u).copy()
    if che in("hoc","nghi","trang"):
        s0=next(y[0] for y in DS[p] if y[3]==("hoc" if che=="hoc" else "nghi")); e=t-s0; tong=HOC if che=="hoc" else NGHI; con=tong-e
        a=em((e-.3)/.8)*em(con/.5) if che!="trang" else em((u-.6)/.8)*em(con/.5)
        if che=="nghi": a*=em((dai-u)/.5)
    if che in("hoc","nghi") and u>=0:
        if e<3.4:
            z=hien(e,.3,3.2); toi(f,.4*z)
            if z>.003:
                r=Dich(420,760,1080,240); D.the(r,"Focus" if che=="hoc" else "Break time",f"session {p+1} of 4  ·  25 minutes" if che=="hoc" else "5 minutes  ·  stretch, drink some water",z,D.CAM if che=="hoc" else D.XANH); dan(f,mau(r.im,1080,240),420,760)
        if a>.003: r=Dich(1460,20,440,180); D.goc(r,con,tong,che,p+1,a,t*.5); dan(f,mau(r.im,440,180),1460,20)
    elif che=="trang":
        if a>.003:
            kh=(p,n//6 if .99<a else n)
            if nho.get("k")!=kh: r=Dich(700,20,720,240); D.trang(r,con,NGHI,a); nho.update(k=kh,L=mau(r.im,720,240))
            dan(f,nho["L"],700,20)
    elif che=="mo":
        z=hien(t,.7,MO-.3); toi(f,.35*z)
        if z>.003:
            r=Dich(420,160,1080,420); A=int(255*z); g=lambda xy,s,ft,c:r.text((xy[0]*D.Q,xy[1]*D.Q),s,font=ft,fill=c+(A,),anchor="mm")
            g((640,150),"Study with",D.F("Fredoka",44,500),D.KEM); g((640,245),"Cott",D.F("Fredoka",140,650),D.CAM); g((640,343),"4 × 25 min focus   ·   5 min breaks",D.F("Nunito",28,700),D.KEM); dan(f,mau(r.im,1080,420),420,160)
    elif che=="ket":
        z=em((u-.5)/.8); toi(f,.35*z)
        if z>.003: r=Dich(420,240,1080,280); D.the(r,"Well done today","See you tomorrow  ·  Study with Cott",z,y=235); dan(f,mau(r.im,1080,280),420,240)
    if p==3 and DAI[3]-t<2.5: toi(f,1-em((DAI[3]-t-.1)/2.4))
    return f
def _k(a): cv2.setNumThreads(1); return khung(*a).tobytes()
# ---------------- tiếng
SR=48000
def tieng(ra,nhac=True,cat=None):                                  # có đoạn mở đầu của intro.py nằm trước phiên 1
    import intro; LE=intro.DAI; DAU=[LE+x for x in globals()['DAU']]
    from scipy.io import wavfile
    N=int(min(DAU[4],cat or 1e9)*SR); y=np.memmap(THU+"/_t.f32",np.float32,"w+",shape=(N,2)); rg=np.random.default_rng(2026)
    def band(n,a,b): F=np.fft.rfft(rg.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); F*=1/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4); z=np.fft.irfft(F,n); return z/np.sqrt((z**2).mean())
    B,X=120*SR,4*SR; r=np.sqrt(np.linspace(0,1,X))                    # gió + lò sưởi liền mạch, không lặp
    for s in range(0,N,B):
        n=B+X; t=(s+np.arange(n))/SR; lf=.65+.22*np.sin(2*np.pi*t/8.7-1)+.16*np.sin(2*np.pi*t/23.3)+.10*np.sin(2*np.pi*t/3.1); z=np.column_stack([band(n,140,520)*lf*.0062+band(n,70,190)*.0022+band(n,90,260)*.0040*(1+.25*np.sin(2*np.pi*t/4.3+c)) for c in (0,1)])*5.2
        if s: z[:X]*=r[:,None]
        z[-X:]*=r[::-1][:,None]; e=min(N,s+n); y[s:e]+=z[:e-s].astype(np.float32)
    def chuong(ns):
        o=np.zeros((SR*4,2)); t=np.arange(SR*4)/SR
        for i,f in enumerate(ns):
            v=sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-t*b) for q,a,b in((1,1,1.8),(2.,.25,3),(4.1,.12,8)))*np.minimum(1,t/.004)*np.exp(-t*.3); s=int(i*.24*SR); g=.5+.12*(-1)**i; o[s:,0]+=v[:len(t)-s]*g; o[s:,1]+=v[:len(t)-s]*(1-g)
        return o*np.clip((4-t)/.5,0,1)[:,None]*.13
    def cong(z,t):
        a=int(t*SR)
        if a>=N: return
        e=min(N,a+len(z)); y[a:e]+=z[:e-a].astype(np.float32)
    def hieu_ung(c,t,L):
        if t>=N/SR: return
        w=wavfile.read(f"{G}/am-thanh/{c}.wav")[1][:int(L*SR)]/32768; h=int(.4*SR); g=np.ones(len(w)); g[:h]=np.linspace(0,1,h); g[-h:]=np.linspace(1,0,h); a=int(t*SR); b=min(N,a+len(w)); y[a:b]*=np.sqrt(1-.75*g[:b-a])[:,None].astype(np.float32); cong(w*g[:,None],t)
    for a,b,c in intro.CANH:
        if c.startswith("N_"): hieu_ung(c,a,b-a)
    for i,(a,b,L) in enumerate(intro.LOI):                            # tiếng 'bụp' nhẹ khi bong bóng hiện, hai nốt nhỏ khi ra chữ
        q=np.arange(int(.5*SR))/SR; pop=np.sin(2*np.pi*np.cumsum(420+380*np.minimum(1,q/.05))/SR)*np.exp(-q*38)*np.minimum(1,q/.002)*.05; cong(np.column_stack([pop*1.1,pop*.8]),a)
        for k,m in enumerate(((79,83),(76,81),(83,86),(74,79),(79,83),(76,81),(83,88))[i]): v=np.sin(2*np.pi*440*2**((m-69)/12)*q)*np.exp(-q*11)*np.minimum(1,q/.004)*.028; cong(np.column_stack([v*1.1,v*.8]),a+.9+.11*k)
    for p in range(4):
        for x in DS[p]:
            t=DAU[p]+x[0]
            if x[3]=="hoc" and x[2]==GOC[p][0] and x is next(q for q in DS[p] if q[3]=="hoc"): cong(chuong([783.99,659.25,783.99]),t)
            if x[3]=="nghi":
                cong(chuong([523.25,659.25,783.99,1046.5]),t); hieu_ung(x[2],t,x[1]-x[0])
            if x[3]=="ket": cong(chuong([523.25,659.25,783.99,1318.5]),t)
    if nhac:
        bai={i:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{THU}/../nhac/{i}.wav","-f","f32le","-ar",str(SR),"-"],stdout=-1,check=True).stdout,np.float32).reshape(-1,2) for i in range(8)}
        th=[0,3,1,6,4,2,7,5]; t=1.; k=0
        while t<N/SR:
            if k%8==0 and k: th=th[3:]+th[:3]
            z=bai[th[k%8]].copy(); h=4*SR; z[:h]*=np.linspace(0,1,h)[:,None]**.5; z[-h:]*=np.linspace(1,0,h)[:,None]**.5; cong(z*.55,t); t+=len(z)/SR-4; k+=1
        print("so luot bai nhac",k)
    y[:SR]*=np.linspace(0,1,SR,dtype=np.float32)[:,None]; h=int(3*SR); y[-h:]*=np.linspace(1,0,h,dtype=np.float32)[:,None]; d=max(float(np.abs(y[i:i+SR*60]).max()) for i in range(0,N,SR*60)); print("dinh",round(d,3),"dai",N/SR)
    w=wavfile.write; o=np.memmap(THU+"/_t.i16",np.int16,"w+",shape=(N,2)); g=min(1,.9/d)
    for i in range(0,N,SR*60): o[i:i+SR*60]=(y[i:i+SR*60]*g*32767).astype(np.int16)
    w(ra,SR,o)
if __name__=="__main__":
    v=sys.argv[2]
    if v=="tieng": tieng(sys.argv[3],"khong_nhac" not in sys.argv,next((float(q[4:]) for q in sys.argv if q.startswith("cat=")),None))
    if v=="anh":
        L=[cv2.cvtColor(khung(int(a.split(":")[0]),round(float(a.split(":")[1])*FPS)),cv2.COLOR_YUV2BGR_I420) for a in sys.argv[4].split(",")]; L+=[L[0]*0]*(-len(L)%3); L=[cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA) for i in L]; cv2.imwrite(sys.argv[3],np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)]))
    if v=="hinh":
        from multiprocessing import Pool
        p=int(sys.argv[3]); a,b=0,round(DAI[p]*FPS)
        if len(sys.argv)>5: a,b=[round(float(q)*FPS) for q in sys.argv[5].split(",")]; b+=a
        f=subprocess.Popen(ma_hoa(sys.argv[4]),stdin=-1)
        with Pool(3) as po:
            for o in po.imap(_k,((p,n) for n in range(a,b)),16): f.stdin.write(o)
        f.stdin.close(); print("xong phien",p,b-a,f.wait())
