# python xem_truoc.py <out.mp4> [khung,khung,... -> chỉ xuất ảnh thử <out>.png]  : bản xem trước bố cục video Pomodoro
import sys,subprocess,numpy as np,cv2,wave
from PIL import Image,ImageDraw
import dong_ho as D
FPS=24; SR=48000; M=0.5; G=D.__file__.rsplit("/",1)[0]
# clip, lấy từ giây, dài, chế độ, giờ còn đầu->cuối, phiên, tua nhanh
P=[("Canh10_nhin_tuyet",0,5.5,"mo",0,0,1,0),
("Canh5_hoc_chinh_dien",0,8,"hoc",1500,1492,1,0),
("Canh6_can_tay_viet",0,4,"hoc",1492,1130,1,1),("Canh7_can_mat",0,4,"hoc",1130,760,1,1),
("Canh8_tu_tren_xuong",0,4,"hoc",760,390,1,1),("Canh9_sau_lung",0,4,"hoc",390,5,1,1),
("Canh5_hoc_chinh_dien",3,5,"hoc",5,0,1,0),
("Canh2_len_day_cot",0,8,"nghi",300,292,1,0),
("Canh10_nhin_tuyet",0,6,"trang",292,200,1,1),
("Canh1_vuon_vai",0,8,"nghi",200,192,1,0),
("Canh10_nhin_tuyet",0,5,"trang",192,100,1,1),
("Canh4_di_dao",0,7.4,"nghi",100,92,1,0),
("Canh10_nhin_tuyet",0,4,"trang",92,5,1,1),("Canh10_nhin_tuyet",4,5,"trang",5,0,1,0),
("Canh7_can_mat",0,7,"hoc",1500,1493,2,0),
("Canh10_nhin_tuyet",0,6,"ket",0,0,3,0)]
AM={"Canh10_nhin_tuyet":"N_nhintuyet","Canh5_hoc_chinh_dien":"R1_Chinh","Canh6_can_tay_viet":"R5_CanTay","Canh7_can_mat":"R2_CanMat","Canh8_tu_tren_xuong":"R3_TuTren","Canh9_sau_lung":"R4_SauLung","Canh2_len_day_cot":"N_daycot","Canh1_vuon_vai":"N_vuonvai","Canh4_di_dao":"N_dibo"}
T=[0]
for p in P: T.append(T[-1]+p[2])
TONG=T[-1]; N=round(TONG*FPS)
mem={}
def anh(c,i):
    if c not in mem:
        v=cv2.VideoCapture(f"{G}/canh-duyet/{c}.mp4"); L=[]
        while 1:
            ok,f=v.read()
            if not ok: break
            L.append(f[...,::-1].copy())
        mem[c]=L
    return mem[c][i%len(mem[c])].astype(np.float32)
em=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def hien(t,a,b,m=.7): return em((t-a)/m)*em((b-t)/m)
def khung(k):
    t=k/FPS; j=max(i for i in range(len(P)) if T[i]<=t+1e-6); c,s,dai,che,g0,g1,ph,nh=P[j]; u=t-T[j]
    h=anh(c,round((s+u)*FPS))
    if j and u<M and P[j-1][0]+str(P[j-1][1]+P[j-1][2])!=c+str(s):   # chồng mờ: cảnh trước chạy thêm nửa giây
        q=P[j-1]; i=round((q[1]+q[2]+u)*FPS); a=em(u/M)
        if q[0]=="Canh4_di_dao": i=min(i,191)
        h=anh(q[0],i)*(1-a)+h*a
    im,d=D.lop(); toi=0; con=g0+(g1-g0)*u/dai; bat=j==0 or P[j-1][3]!=che; tat=j+1==len(P) or P[j+1][3]!=che
    a=(em((u-.3)/.8) if bat else 1)*(em((dai-u)/.5) if tat else 1)
    if che=="mo":
        a=hien(t,.7,5.3); toi=.35*a
        d.text((640*2,150*2),"Study with",font=D.F("Fredoka",44,500),fill=D.KEM+(int(255*a),),anchor="mm")
        d.text((640*2,245*2),"Cott",font=D.F("Fredoka",140,650),fill=D.CAM+(int(255*a),),anchor="mm")
        d.text((640*2,343*2),"3 × 25 min focus   ·   5 min breaks",font=D.F("Nunito",28,700),fill=D.KEM+(int(255*a),),anchor="mm")
    elif che=="ket":
        a=hien(u,.5,dai+1); toi=.35*a; D.the(d,"Well done today",'See you tomorrow  ·  Study with Cott',a,y=235)
    elif che=="trang": D.trang(d,con,300,a)
    else:
        D.goc(d,con,1500 if che=="hoc" else 300,che,ph,a,t*.5)
        if bat:
            q=hien(u,.3,3.2); toi=.4*q
            if che=="hoc": D.the(d,"Focus",f"session {ph} of 3  ·  25 minutes",q)
            else: D.the(d,"Break time","5 minutes  ·  stretch, drink some water",q,D.XANH)
    if nh: d.text((28*2,694*2),"tua nhanh (chỉ có trong bản xem trước)",font=D.F("Nunito",17,600),fill=(255,255,255,170),anchor="lm")
    o=D.phu(h,im,toi)
    o*=em(t/.8)*em((TONG-t)/1.2)
    return np.clip(o+.5,0,255).astype(np.uint8)
def doc(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","s16le","-ac","2","-ar",str(SR),"-"],stdout=-1,check=True).stdout
    return np.frombuffer(r,np.int16).reshape(-1,2).astype(np.float64)/32768
def chuong(not_):                           # hộp nhạc lên dây cót
    y=np.zeros((SR*4,2)); t=np.arange(SR*4)/SR
    for i,f in enumerate(not_):
        v=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*b) for r,a,b in((1,1,1.8),(2.0,.25,3),(4.1,.12,8)))*np.minimum(1,t/.004)*np.exp(-t*.3)
        s=int(i*.24*SR); g=.5+.12*(-1)**i; y[s:,0]+=v[:len(t)-s]*g; y[s:,1]+=v[:len(t)-s]*(1-g)
    return y*np.clip((4-t)/.5,0,1)[:,None]*.13
def tieng():
    n=int(TONG*SR); y=np.zeros((n+5*SR,2)); m=int(M*SR)
    for j,p in enumerate(P):
        w=doc(f"{G}/am-thanh/{AM[p[0]]}.wav"); s=int(p[1]*SR); L=int(p[2]*SR)+m; k=(np.arange(L)+s)
        z=w[k%len(w)] if p[3]!="nghi" else np.vstack([w[s:],np.zeros((L,2))])[:L].copy()
        r=np.sqrt(np.linspace(0,1,m))[:,None]; z=z.copy(); z[:m]*=r; z[-m:]*=r[::-1]; a=int(T[j]*SR); y[a:a+L]+=z[:len(y)-a]
        if j and P[j-1][3]!=p[3] and (p[3] in("hoc","ket") or P[j-1][3]=="hoc"):
            q=chuong([523.25,659.25,783.99,1046.5] if p[3]=="nghi" else [783.99,659.25,783.99] if p[3]=="hoc" else [523.25,659.25,783.99,1318.5]); y[a:a+len(q)]+=q
    y=y[:n]; mu=doc(f"{G}/am-thanh/Nhac_nen_mua_dong_3phut.mp3")[:n]; y=y+mu*.55
    t=np.arange(n)/SR; y*=(np.clip(t/1,0,1)*np.clip((TONG-t)/2.5,0,1))[:,None]
    print("dinh",abs(y).max(),"rms dB",20*np.log10(np.sqrt((y**2).mean())))
    return y/max(1,abs(y).max()/.9)
if len(sys.argv)>2:
    L=[khung(int(float(x)*FPS)) for x in sys.argv[2].split(",")]; L+= [L[0]*0]*(-len(L)%3)
    Image.fromarray(np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)])).resize((1920,360*len(L)//3)).save(sys.argv[1]+".png"); sys.exit()
w=wave.open(sys.argv[1]+".wav","wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((tieng()*32767).astype(np.int16).tobytes());w.close()
from multiprocessing import Pool
for c in {p[0] for p in P}: anh(c,0)
cv2.setNumThreads(1)
f=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r",str(FPS),"-i","-","-i",sys.argv[1]+".wav","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",sys.argv[1]],stdin=-1)
with Pool(4) as po:
    for o in po.imap(khung,range(N),8): f.stdin.write(o.tobytes())
f.stdin.close(); print("xong",N,TONG,f.wait())
