"""Ghép tập 1: khung đã dựng + bong thoại + tiếng.
python tap1_ghep.py thu_muc_khung anh.mp3 ra.mp4 [co=co.mp3 cat=a-b,a-b,... (8 đoạn giọng cô)]
Lệnh đã dùng cho bản tap1/tap1.mp4: anh=tap1/anh.mp3 co=tap1/co.mp3 cat=0-0.80,2.84-3.66,5.60-6.33,8.26-9.97,11.94-12.66,14.60-16.61,18.62-19.55,21.48-23.0"""
import sys,os,json,subprocess,numpy as np; from PIL import Image,ImageDraw,ImageFont; from scipy.io import wavfile
G=os.path.dirname(os.path.abspath(__file__)); D_,anh,ra=sys.argv[1:4]; op=dict(a.split("=",1) for a in sys.argv[4:]); exec(open(G+"/tap1_thoai.py").read())
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",28); bang=json.load(open(D_+"/bang.json"))
def bong(im,L):
    d=ImageDraw.Draw(im); y=20
    for ai,cau in L:
        dong=cau.split("|"); w=max(d.textlength(t,font=F) for t in dong)+44; h=len(dong)*36+22; x=540-18-w if ai=="co" else 18
        nen,chu=("white","#151515") if ai=="co" else ("#151515","white"); tx=x+w*(.65 if ai=="co" else .35)
        d.polygon([(tx-13,y+h-2),(tx+13,y+h-2),(tx,y+h+18)],fill=nen); d.rounded_rectangle([x,y,x+w,y+h],22,fill=nen,outline="#151515",width=3)
        for k,t in enumerate(dong): d.text((x+w/2,y+29+36*k),t,font=F,fill=chu,anchor="mm")
        y+=h+22
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","540x960","-r","12","-i","-","-r","24","-c:v","libx264","-crf","19","-pix_fmt","yuv420p",ra+".hinh.mp4"],stdin=subprocess.PIPE)
goc={}
for f,k in enumerate(bang):
    t=f/12
    if k not in goc: goc[k]=Image.open(f"{D_}/{k:04d}.png").convert("RGB")
    im=goc[k].copy(); canh=max(i for i in range(8) if MOC[i]<=t)
    bong(im,[(ai,c) for i,ai,t0,_,c in sorted(THOAI,key=lambda x:x[2]) if i==canh and t>=t0]); p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0
SR=44100; N=int(MOC[-1]*SR); M=np.zeros(N)
def doc(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).astype(float)
def dat(x,t,k=1.):
    x=x.copy(); r=min(len(x),int(.02*SR)); x[:r]*=np.linspace(0,1,r); x[-r:]*=np.linspace(1,0,r); a=int(t*SR); x=x[:N-a]; M[a:a+len(x)]+=x*k
def giong(f,doan):
    x=doc(f); dinh=np.abs(x).max()
    for t,a,b in doan: dat(x[int(a*SR):int(b*SR)],t,.8/dinh)
giong(anh,CAT_ANH)
if "co" in op:
    giong(op["co"],[(t0,*map(float,c.split("-"))) for (i,ai,t0,_,_c),c in zip([x for x in THOAI if x[1]=="co"],op["cat"].split(","))])
T=G+"/../robot-hoc-bai/phim_ngan/tieng/"
def tieng(f,t,k,dai=None):
    x=doc(T+f); x=x[:int(dai*SR)] if dai else x; dat(x/np.abs(x).max(),t,k)
# máy cà thẻ, tiền, ly đặt xuống quầy
for t in (MOC[2]+.9,MOC[2]+1.2,MOC[2]+1.5): tieng("porcelain-1.mp3",t,.12,.4)
tieng("impactWood_light_000.mp3",MOC[4]+1.0,.25); tieng("click1.mp3",MOC[5]+1.3,.4); tieng("cloth1.mp3",MOC[5]+5.4,.2,.8)
tieng("impactWood_light_001.mp3",MOC[7]+1.0,.35); tieng("cloth2.mp3",MOC[7]+3.4,.15,.8)
rg=np.random.default_rng(1); M+=np.convolve(rg.standard_normal(N),np.ones(60)/60,"same")*.012   # nền phòng rất nhỏ
wavfile.write(ra+".wav",SR,(np.clip(M,-.98,.98)*32767).astype(np.int16))
subprocess.run(["ffmpeg","-v","error","-y","-i",ra+".hinh.mp4","-i",ra+".wav","-c:v","copy","-c:a","aac","-b:a","160k","-shortest",ra],check=True)
os.remove(ra+".hinh.mp4"); os.remove(ra+".wav"); print("XONG",ra)
