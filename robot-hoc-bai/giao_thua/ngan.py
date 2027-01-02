"""Shorts dọc 1080x1920 từ tập Giao thừa. Cảnh dọc: dung_canh.py ... doc=... vào THU/DT (mép mái), DN (người tuyết), DP (pháo bông).
python ngan.py THU gop DT,DN,DP | anh ra.png <bài> giây,... | hinh ra.mp4 <bài>      bài: dem, tuyet, phao, bam"""
import sys,os,json,random,subprocess,functools,numpy as np,cv2; from multiprocessing import Pool
import ghep_gt as G; g,D,l2,em=G.g,G.D,G.l2,G.em; S=g.S
W,H=1080,1920; G.W=g.W=W; G.H=g.H=H; G.yy,G.xx=np.mgrid[0:H,0:W].astype(np.float32); G.VG=(1-.15*np.clip(((G.xx/W-.5)**2+(G.yy/H-.5)**2)/.5,0,1)**1.3)[...,None]; G.NH=np.random.default_rng(1).random((H,W)).astype(np.float32)-.5
G.CO.update(DT=.72,DN=.8,DP=.8); KEM,CAM,XANH=G.KEM,G.CAM,G.XANH
# mỗi bài: dài, các cảnh (từ, đến, cảnh), các câu chữ (từ, đến, [(chữ, cỡ, màu)], y giữa)
TEN=[("Study with Cott",84,CAM),("your tiny study buddy",46,KEM)]
BAI={
"dem":(22,[(0,22,"DT")],[(.0,9.7,[("Last seconds of 2026",74,KEM)],270),(10.15,16.4,[("Happy New Year",112,CAM),("2027",150,KEM)],400),(17.,21.5,[("What did you",78,KEM),("finish this year?",78,KEM)],390)],10.),
"tuyet":(13,[(0,8,"DN"),(8,13,"DT")],[(.0,2.4,[("5-minute break?",92,CAM)],505),(2.6,5.2,[("Pat your snowman.",92,KEM)],505),(5.4,7.9,[("Then one more page.",88,KEM)],505),(8.8,12.6,TEN,400)],None),
"phao":(13,[(0,8,"DP"),(8,13,"DT")],[(.0,2.4,[("Last break",92,CAM),("of the year",92,CAM)],400),(2.6,5.2,[("Make a wish",92,KEM),("for 2027",92,KEM)],400),(5.4,7.9,[("Then finish one",88,KEM),("small thing.",88,KEM)],400),(8.8,12.6,TEN,400)],None),
"bam":(19,[(0,19,"DT")],[(.0,3.,[("Want to hit midnight",78,KEM),("with Cott?",112,CAM)],380),(3.2,8.4,[("On December 31",66,KEM),("press play at",66,KEM),("9:58:58 PM",146,CAM)],390),(8.6,11.6,[("2 hours of study later...",70,KEM)],380),(12.1,15.4,[("Happy New Year",112,CAM),("2027",150,KEM)],400),(15.7,18.6,[("Save this for",84,KEM),("December 31",100,CAM)],390)],12.),
}
def gio(b,t):                                                      # giờ trên tháp
    if b=="dem": return 24+(t-10)/3600
    if b=="bam": return 21.98+(t/3600 if t<8.6 else 0)+(24-21.98)*em((t-8.6)/3.4) if t<12 else 24+(t-12)/3600
    return 22.93+t/3600 if b=="tuyet" else 23.93+t/3600
def lich(dai):                                                     # pháo hoa cho khung dọc, tính từ nửa đêm
    r=random.Random(27); M,K=G.lich_phao.MAU,G.lich_phao.KIEU; L=[]
    def ban(tn,x,y,co,m,k): L.append((round(tn-r.uniform(.9,1.3),3),round(tn,3),x,y,co,m,k))
    for i,(x,y) in enumerate(((.5,.17),(.22,.25),(.78,.12),(.30,.09),(.68,.27))): ban(.12+.26*i,x,y,.18-.01*i,M[i],K[i%4])
    t=2.
    while t<dai+1: ban(t,r.uniform(.12,.88),r.uniform(.05,.30),r.uniform(.10,.17),r.choice(M),r.choice(K)); t+=r.uniform(.28,.62)
    return sorted(L,key=lambda q:q[1])
PH=lich(12); G.PH=[(a,b,x,y,co*1.75,m,k) for a,b,x,y,co,m,k in PH]
_kim=l2.kim_dong_ho; GIO=[22.]; l2.kim_dong_ho=lambda f,h,*a,**k:_kim(f,GIO[0],*a,**k)
@functools.lru_cache(64)
def lop(cau):                                                      # khối chữ căn giữa
    h=int(sum(c*1.22 for _,c,_ in cau))+80; r=g.Dich(0,0,W,h//2*2); y=40.
    for t,c,m in cau: r.text((W/2*S,(y+c*.61)*S),t,font=D.F("Fredoka",c/1.5,650 if m==CAM else 560),fill=m+(255,),anchor="mm"); y+=c*1.22
    return g.mau(r.im,r.w,r.h)
def dat(f,cau,ym,z):
    if z<.02: return
    Y,U,V,a,a2,s,s2=lop(tuple(cau)); y=int(ym-Y.shape[0]/2+16*(1-z))//2*2; g.dan(f,(Y,U,V,a*z,a2*z,1-(1-s)*z,1-(1-s2)*z),0,y)
def khung(b,n):
    dai,canh,chu,TM=BAI[b]; t=n/24; GIO[0]=gio(b,t); ph=t-TM if TM is not None and t>TM-1.4 else None; k=next(i for i,x in enumerate(canh) if t<x[1]); x=canh[k]; ve=lambda x,u:G.canh(x[2]).ve(u if x[2]=="DT" else min(u,7.95),t+40,ph)
    f=ve(x,t-x[0])
    if k and t-x[0]<.7: e=em((t-x[0])/.7); p=canh[k-1]; f=cv2.addWeighted(ve(p,t-p[0]),1-e,f,e,0)
    f=G.yuv(f)
    for a,c,cau,y in chu: dat(f,cau,y,(1 if a==0 else em((t-a)/.35))*em((c-t)/.3))      # câu đầu hiện sẵn từ khung 0
    if b=="dem" and t<10: con=10-t; so=int(np.ceil(con-1e-6)); v=1-(con-(so-1)); s=1+.2*(1-em(v/.3)); dat(f,[(str(so),int(330*s)//2*2,CAM)],490,(1 if n<6 else em(v/.1+.3))*em((1-v)/.2))
    if t>dai-.45 and b in("dem","bam"): g.toi(f,.9*em((t-dai+.45)/.45))
    return f
def va(T):                                                         # DT ngước cao quá mép vòm trời: lấp phần trên bằng màu trời ngay dưới mép
    for n in("nen.png","nen_sang.png","mat.png"):
        q=f"{T}/{n}"
        if not os.path.exists(q) or os.path.exists(q+".goc"): continue
        a=cv2.imread(q,cv2.IMREAD_UNCHANGED)[...,:3]; o=a.copy(); os.rename(q,q+".goc")
        for x in range(W):
            y=int(152+x*.168); o[:y,x]=(0,0,255) if n=="mat.png" else np.median(a[330:345,max(0,x-20):x+20].reshape(-1,3),0)
        cv2.imwrite(q,o)
def _k(a): cv2.setNumThreads(1); return khung(*a).tobytes()
def tieng(b,ra):
    import am_giao_thua as am; from scipy.io import wavfile; am.lich=lambda d:PH; dai,_,_,TM=BAI[b]; SR=48000; N=int(dai*SR); y=am.gio_mai(0,N)[:N].copy()
    def cong(z,t,k=1.): a=int(round(t*SR)); e=min(N,a+len(z)); y[a:e]+=z[:e-a]*k if e>a else 0
    if b!="dem":
        z=am.nhac_hoc({"tuyet":0,"phao":1,"bam":2}[b])[8*SR:][:N if b!="bam" else int(12*SR)].copy(); tt=np.arange(len(z))/SR; z*=(np.clip(tt/.25,0,1)*np.clip((len(z)/SR-tt)/1.2,0,1))[:,None]; cong(z,0,.75)
    if b=="tuyet": cong(am.nguoi_tuyet(),0)
    if b=="phao": cong(am.phao_bong(9),0,1.5)
    if b=="dem": cong(am.dem_nguoc(),0)
    if TM: cong(am.chuong_thap(12),TM); cong(am.phao_hoa(12),TM,1.4); cong(am.nhac_nam_moi(),TM,.55)
    h=int(.5*SR); y[-h:]*=np.linspace(1,0,h)[:,None]; y*=10**((-15-am.lufs(y))/20); y=np.where(abs(y)>.6,np.sign(y)*(.6+.28*np.tanh((abs(y)-.6)/.28)),y); print(b,"lufs",round(float(am.lufs(y)),1),"dinh",round(float(abs(y).max()),2)); wavfile.write(ra,SR,(y*32767).astype(np.int16))
if __name__=="__main__":
    v=sys.argv[2]
    if v=="gop": va(sys.argv[1]+"/DT"); [G.gop(c) for c in sys.argv[3].split(",")]
    if v=="anh": L=[cv2.resize(cv2.cvtColor(khung(sys.argv[4],round(float(q)*24)),cv2.COLOR_YUV2BGR_I420),(432,768),interpolation=cv2.INTER_AREA) for q in sys.argv[5].split(",")]; cv2.imwrite(sys.argv[3],np.hstack(L))
    if v=="hinh":
        ra,b=sys.argv[3:5]; tieng(b,ra+".wav"); L=g.ma_hoa(ra+".v.mp4"); L[L.index("-crf")+1]="17"; f=subprocess.Popen(L,stdin=-1)
        with Pool(int(os.environ.get("THO","3"))) as po: [f.stdin.write(o) for o in po.imap(_k,[(b,i) for i in range(BAI[b][0]*24)],4)]
        f.stdin.close(); f.wait(); subprocess.run(["ffmpeg","-v","error","-y","-i",ra+".v.mp4","-i",ra+".wav","-c:v","copy","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",ra],check=True); os.remove(ra+".v.mp4"); os.remove(ra+".wav"); print("xong",ra)
