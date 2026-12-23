"""Hiệu ứng âm thanh tự tổng hợp cho từng cảnh 8 giây. python am_thanh.py <cảnh> ra.wav [su_kien.json]"""
import sys,json,numpy as np; from scipy.signal import butter,sosfilt; from scipy.io import wavfile
SR=44100; N=8*SR; K=sys.argv[1]; rg=np.random.default_rng(sum(map(ord,K))); o=np.zeros((N,2)); LOOP=K.startswith("R"); ev=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}
def band(n,a,b): F=np.fft.rfft(rg.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); F*=1/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4); x=np.fft.irfft(F,n); return x/np.sqrt((x**2).mean())
def put(x,t,g,pan=0.):
    i=int(t*SR); s=np.column_stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)])*g
    if LOOP: o[(i+np.arange(len(x)))%N]+=s
    else: s=s[:max(0,N-i)]; o[i:i+len(s)]+=s
T=lambda d:np.arange(int(d*SR))/SR
def modal(fs,ds,gs,d=.25): t=T(d); return sum(g*np.sin(2*np.pi*f*t)*np.exp(-t/q) for f,q,g in zip(fs,ds,gs))*(1-np.exp(-t/.0006))
def click(p=1.): return modal([2300*p,3900*p,6100*p],[.007,.004,.002],[1,.6,.3],.05)
def tap(p=1.): return modal([210*p,930*p,2150*p,3300*p],[.030,.020,.012,.006],[1.,.34,.20,.1],.16)
def servo(d,f0,f1): t=T(d); f=f0+(f1-f0)*t/d; ph=2*np.pi*np.cumsum(f)/SR; x=np.sin(ph)+.35*np.sin(2*ph)+.18*np.sin(3.01*ph)+.10*np.sin(7*ph); return x*np.sin(np.pi*t/d)**.7*(1+.25*np.sin(2*np.pi*31*t))
def creak(d,r0,r1,p=1.):      # kẽo kẹt kiểu bám - trượt
    t=T(d); r=r0+(r1-r0)*t/d; ph=np.cumsum(r*(1+.12*np.sin(2*np.pi*3.3*t)))/SR; im=np.r_[0,np.diff(np.floor(ph))]*(.7+.5*rg.random(len(t))); x=0
    for f,q,g in ((640*p,18,1.),(1180*p,22,.8),(1950*p,20,.45),(3100*p,16,.2)): x=x+g*sosfilt(butter(1,[f*(1-.5/q),f*(1+.5/q)],"band",fs=SR,output="sos"),im)
    x/=np.abs(x).max()+1e-9; return x*np.sin(np.pi*np.clip(t/d,0,1))**.6
def boing(f=230,d=.55): t=T(d); return np.sin(2*np.pi*np.cumsum(f*(1+.22*np.exp(-t*4)*np.sin(2*np.pi*13*t)))/SR)*np.exp(-t*7)*(1-np.exp(-t/.003))
def chime(m,v=1.): f=440*2**((m-69)/12); t=T(1.8); return v*(np.sin(2*np.pi*f*t)*np.exp(-t*3)+.25*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*8))*(1-np.exp(-t/.002))
t=np.arange(N)/SR; lf=.65+.35*np.sin(2*np.pi*t/8-1)+.12*np.sin(2*np.pi*3*t/8); wd=1.7 if K=="N_ngamtuyet" else 1.
for c in (0,1): o[:,c]+=band(N,140,520)*lf*.0062*wd+band(N,70,190)*.0022+band(N,900,1500)*lf**3*.0016*wd      # gió tuyết ngoài kính
for s in range(8): put(modal([1750 if s%2 else 2050,4200],[.006,.003],[1,.4],.04),s+.5,.010,-.6)            # đồng hồ tích tắc xa
near={"R5_CanTay":2.0,"R2_CanMat":1.2,"R3_TuTren":1.1}.get(K,.8)
if LOOP:
    words=[5,8,4,7,6]; gap=2.2; tot=sum(words)+4*gap; f=2; g=np.zeros(N); x=band(N,1900,5200)*.7+band(N,700,1500)*.4
    for i,w in enumerate(words):
        n=int(round(90*w/tot)); a,b=int(f/24*SR),int((f+n)/24*SR); q=t[a:b]; g[a:b]=(.35+.65*np.abs(np.cos(2*np.pi*3*q+.7*np.sin(4*q)))**1.4)*np.minimum(1,np.minimum(np.arange(b-a),np.arange(b-a)[::-1])/(.012*SR)); put(tap(1.7),f/24,.010*near,-.2); f+=n+max(2,int(round(90*gap/tot)))
    for c,p in ((0,1.05),(1,.8)): o[:,c]+=x*g*.021*near*p
    put(servo(.55,150,235),97/24,.010,.1); put(servo(.60,230,145),150/24,.010,.1); put(creak(.30,34,58,1.3),112/24,.018,.1); put(chime(86,.8),118/24,.022,.2); put(chime(93,.7),122/24,.020,.3)
    for b in (38,104,128,133,168): put(click(1.3),b/24,.007,.1)
for b in ev.get("chop",[]): put(click(1.3),b,.008)
if K=="N_vuonvai":
    put(servo(1.2,140,310),.95,.014); put(creak(1.3,22,60,.9),1.1,.050); 
    for q in (2.35,3.55): put(creak(.75,38,26,1.15),q,.036,.3 if q<3 else -.3)
    put(servo(.38,330,130),5.0,.020); put(band(int(.7*SR),500,2400)*np.exp(-T(.7)*5)*(1-np.exp(-T(.7)/.05)),5.15,.012); put(boing(210),5.38,.045); put(tap(.8),5.40,.05)
    for i in range(6): put(click(.9+.1*(i%2)),5.95+i*.155,.030*(1-i*.1),(-1)**i*.35)
    put(chime(81,.5),7.4,.016)
if K=="N_daycot":
    put(servo(.6,150,220),.5,.012)
    for j,c in enumerate(ev["cot"]):
        for i in range(8): put(click(.62+.03*i+.03*j),c+.03+.40*(i/8)**.85,.042,.1); put(modal([310,760],[.012,.008],[1,.5],.06),c+.03+.40*(i/8)**.85,.030,.1)
        put(creak(.42,30+4*j,62+7*j,.8+.05*j),c,.034,.1); put(servo(.30,300,240),c+.46,.004)
    put(chime(83,.8),6.05,.024); put(chime(90,.8),6.18,.022)
    for h in ev["nhay"]: put(boing(300,.4),h-.36,.040); put(tap(.8),h,.075); put(tap(1.1),h+.018,.045)
if K=="N_ngamtuyet":
    put(servo(.9,150,215),1.1,.009); put(servo(.6,170,260),3.25,.012); put(creak(.4,30,52,1.2),3.5,.020); put(servo(.6,250,160),6.3,.010)
    for q,m in ((2.0,95),(2.35,98),(4.3,93),(4.55,97),(4.9,100),(7.0,95)): put(chime(m,.6),q,.0085,rg.uniform(-.7,.7))
if K=="N_dibo":
    for i,b in enumerate(ev["buoc"]): p=-.75+1.5*b/8; put(tap(1.0 if i%2 else 1.13),b,.085,p); put(click(.8),b+.012,.010,p); put(creak(.16,44,60,1.35 if i%2 else 1.5),b-.27,.013,p) if b>.3 else None
    put(servo(.5,150,230),3.0,.010); put(servo(.5,230,150),5.0,.010); put(chime(88,.5),3.7,.014)
L=int(.5*SR); e=np.arange(L)/SR; ir=np.column_stack([rg.standard_normal(L)*np.exp(-e*13) for _ in (0,1)]); ir/=np.sqrt((ir**2).sum(0)); w=np.fft.irfft(np.fft.rfft(o,axis=0)*np.fft.rfft(ir,N,axis=0),N,axis=0); o=o+w*.16      # tiếng dội phòng nhỏ
o*=5.; 
if not LOOP: n=int(.15*SR); o[:n]*=np.linspace(0,1,n)[:,None]; o[-n:]*=np.linspace(1,0,n)[:,None]
o=np.tanh(o); wavfile.write(sys.argv[2],SR,(o*30000).astype(np.int16)); print(K,"dinh",round(float(np.abs(o).max()),2),"RMS dB",round(20*np.log10(np.sqrt((o**2).mean())),1))
