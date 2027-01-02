"""Âm thanh cảnh giao thừa trên sân thượng, tự tổng hợp hết (không mẫu tải về). Mọi hàm trả float32 (n,2) ở 48 kHz, gọi lại ra y hệt.
Mức: gio_mai, chuong_thap, dem_nguoc, phao_hoa, phao_bong, nguoi_tuyet cộng THẲNG vào bản trộn; nhac_nam_moi, nhac_hoc to bằng nhac/0..7.wav nên nhân .55 như `tieng`.
python am_giao_thua.py tat_ca <thư mục> | <tên hàm> ra.wav [số]"""
import sys,os,time,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,oaconvolve,lfilter; from scipy.fft import rfft,irfft,next_fast_len
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lich_phao import lich
SR=48000; NHIP=2.6; BPM_NM=180/NHIP                               # chuông 2,6 giây một tiếng = đúng 3 phách của bản nhạc năm mới (69,2 bpm)
RG=np.random.default_rng; T=lambda d:np.arange(int(d*SR))/SR; hz=lambda m:440*2**((m-69)/12)
def loc(x,f,k="low",o=2): return sosfilt(butter(o,f,k,fs=SR,output="sos"),x,axis=0)
def dai_on(rg,n,a,b):                                             # ồn dải mềm a..b Hz, RMS = 1
    m=next_fast_len(n,real=True); F=rfft(rg.standard_normal(m)); f=np.fft.rfftfreq(m,1/SR); F*=1/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4); x=irfft(F,m)[:n]; return x/np.sqrt((x**2).mean())
def cham(rg,n,f):                                                 # đường ngẫu nhiên chậm quanh 0, lệch chuẩn 1
    k=int(n/SR*f)+4; return np.interp(np.arange(n)*f/SR,np.arange(k),np.convolve(rg.standard_normal(k+2),[.41,.82,.41],"valid"))
def vang(rg,d,tat,tren,tre=.012):                                 # đáp ứng vang stereo: dài d giây, tắt e^-tat*t, tối dần
    e=T(d); ir=np.column_stack([loc(rg.standard_normal(len(e)),tren) for _ in (0,1)])*(np.exp(-e*tat)*(1-np.exp(-e/tre))*np.clip((d-e)/.3,0,1))[:,None]; return ir/np.sqrt((ir**2).sum(0))
class Ban:                                                        # bàn trộn: đường khô + đường gửi vang
    def __init__(s,d): s.n=int(d*SR); s.d=np.zeros((s.n,2)); s.w=np.zeros((s.n,2))
    def put(s,x,t,g=1.,pan=0.,rev=.35):
        i=int(round(max(0,t)*SR)); x=x[:max(0,s.n-i)]
        if x.ndim==1: x=np.column_stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)])
        s.d[i:i+len(x)]+=x*g; s.w[i:i+len(x)]+=x*g*rev
    def xong(s,ir,k=1.): return s.d+np.column_stack([oaconvolve(s.w[:,c],ir[:,c])[:s.n] for c in (0,1)])*k
def bien(y,a=.01,b=.5):                                           # vuốt hai đầu cho khỏi lụp bụp
    a,b=int(a*SR),int(b*SR); y=np.array(y); y[:a]*=np.linspace(0,1,a)[:,None]; y[-b:]*=(np.cos(np.linspace(0,np.pi,b))[:,None]+1)/2; return y.astype(np.float32)
def lufs(y):                                                      # độ to kiểu BS.1770, có cổng
    k=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],y,axis=0); k=lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],k,axis=0); c=np.r_[0,np.cumsum((k**2).sum(1))]; b=(c[19200::4800]-c[:-19200:4800])/19200; l=-.691+10*np.log10(b+1e-12); r=-.691+10*np.log10(b[l>-70].mean())-10; return -.691+10*np.log10(b[l>r].mean())
# ---------------- nhạc cụ (chuỗi thời gian -> 1 kênh)
def cung(f,d,ps,tan=.002): t=T(d); return sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-t*k) for q,a,k in ps if f*q<9000)*(1-np.exp(-t/tan))*np.clip((d-t)/.15,0,1)
hop=lambda m,v:v*.17*cung(hz(m),2.6,((1,1,2.),(2.01,.10,3.5),(3.98,.15,8),(6.3,.05,16)),.0025)                 # hộp nhạc
glock=lambda m,v:v*.13*cung(hz(m),3.,((1,1,1.9),(2.76,.16,7),(5.4,.05,16)),.0025)                              # chuông phiến
marim=lambda m,v:v*.30*cung(hz(m),1.1,((1,1,6.),(3.93,.14,20),(9.2,.025,45)),.004)                               # marimba dùi nỉ
C={}
def piano(m,v,d):                                                 # piano nỉ, như nhac_nen.py nhưng tắt hẳn về 0 (không cụt đuôi)
    k=(m,round(v,1),round(d*4)); 
    if k in C: return C[k]
    m,v,d=m,max(.1,k[1]),max(.25,k[2]/4); f=hz(m); D=min(d,4.5)+1.6; t=T(D); x=0*t; b=.55+.019*(m-40)
    for n in range(1,11):
        fn=f*n*np.sqrt(1+.00035*n*n)
        if fn>7000: break
        a=np.exp(-(n-1)*(1.05-.42*v))*(1 if n!=2 else .8); e=.7*np.exp(-t*b*(1+.35*n))+.3*np.exp(-t*b*.35*(1+.3*n))
        for s,p in ((-.14,0),(.14,1.3)): x+=.5*a*np.sin(2*np.pi*(fn+s)*t+p*n)*e
    x*=1-np.exp(-t/.006); x+=loc(RG(m).standard_normal(len(t)),420)*np.exp(-t/.022)*.25*v; C[k]=x*np.clip((D-t)/1.5,0,1)**2*v*.30; return C[k]
def ep(m,v,d):                                                    # piano điện FM rất êm, rung biên chậm
    D=d+.8; t=T(D); f=hz(m); return v*.22*np.sin(2*np.pi*f*t+(.75*v*np.exp(-t*2.6)+.12)*np.sin(2*np.pi*f*t)+.10*np.exp(-t*9)*np.sin(2*np.pi*4*f*t))*np.exp(-t*.9)*(1-np.exp(-t/.007))*np.clip((D-t)/.8,0,1)**1.5*(1+.10*np.sin(2*np.pi*3.7*t))
def sao(m,v,d):                                                   # sáo mềm: sin + chút hơi, rung đến muộn
    D=d+.35; t=T(D); f=hz(m)*(1+.0035*np.clip((t-.5)/.8,0,1)*np.sin(2*np.pi*4.6*t)); p=2*np.pi*np.cumsum(f)/SR; h=loc(RG(m).standard_normal(len(t)),[hz(m)*.9,hz(m)*1.6],"band",1)*.05
    return v*.17*(np.sin(p)+.16*np.sin(2*p)+.05*np.sin(3*p)+h)*np.clip(t/.13,0,1)**1.3*np.clip((D-t)/.4,0,1)**1.5
def day(ms,d,v,rg,sang=.52,len_=1.3):                             # đàn dây nền
    D=d+1.6; t=T(D); o=np.zeros((len(t),2)); e=np.clip(t/len_,0,1)**1.5*np.clip((D-t)/1.7,0,1)**1.3
    for m in ms:
        for c in (0,1):
            for s in (-3.5,3.):
                p=2*np.pi*hz(m)*2**(s*(1+.3*c)/1200)*t+.15*np.sin(2*np.pi*.21*t+c)
                for n in range(1,6): o[:,c]+=np.sin(n*p+rg.uniform(0,6.28))*sang**n
    return o*e[:,None]*v*.013
# ---------------- 1. gió sân thượng
def gio_mai(s,n):
    """n mẫu bắt đầu từ mẫu tuyệt đối s. Ồn gieo theo s (hai đoạn kề nhau độc lập -> chồng mờ công suất đều, không phồng), nhịp gió theo giờ tuyệt đối."""
    rg=RG([2027,1,int(s)]); t=(s+np.arange(n))/SR; S=lambda P,p=0.:np.sin(2*np.pi*t/P+p); y=np.zeros((n,2)); g=.70+.17*S(11.3,-1)+.14*S(27.7,2)+.10*S(71.,.5)+.05*S(4.7); cao=np.clip(.5+.5*S(27.7,2)*S(43.),0,1)
    ph=dai_on(rg,n,260,700)                                       # phố xa: tiếng rì rầm ấm, nhấp nhô như người nói rất xa
    for c in (0,1):
        y[:,c]=dai_on(rg,n,110,380)*g*.0275+dai_on(rg,n,60,170)*.0135+dai_on(rg,n,380,760)*g*g*cao*.0085      # gió trầm + thân + chút xào xạc của tuyết
        y[:,c]+=(ph*.6+dai_on(rg,n,240,620)*.8)*np.clip(1+.38*cham(rg,n,3.2),.1,3)*(.9+.2*S(53.,c))*.0052+dai_on(rg,n,75,130)*.004*(1+.3*S(19.,c))
    for k in range(int(s//(120*SR))-1,int((s+n)//(120*SR))+1):   # chuông gió rất xa: mỗi ô 120 giây tối đa 2 chùm, luôn nằm ngoài 4 giây chồng mờ
        r=RG([2027,2,k+1])
        for a,b in ((9,50),(62,104)):
            if k<0 or r.random()<.3: continue
            t0=k*120+r.uniform(a,b); pan=r.uniform(-.7,.7); B=Ban(8)
            for q in range(r.integers(3,6)): B.put(cung(hz(r.choice([86,88,91,93,95])),2.8,((1,1,1.6),(2.76,.12,5))),.05+q*r.uniform(.28,.5),r.uniform(.5,1),pan,1.2)
            z=bien(B.xong(vang(r,2.2,2.2,3000)))*.0062; i=int(t0*SR)-s; a0,b0=max(0,i),min(n,i+len(z))
            if b0>a0: y[a0:b0]+=z[a0-i:b0-i]
    return (y*1.31).astype(np.float32)
# ---------------- 2. chuông tháp
def chuong_thap(n_tieng=12,nhip=NHIP,duoi=11.):
    """Tiếng thứ i gõ ở i*nhip giây. Nốt Fa; quãng ba TRƯỞNG (loại chuông ba trưởng) cho hợp với bản nhạc năm mới giọng Fa."""
    rg=RG(41); f=hz(53); B=Ban((n_tieng-1)*nhip+duoi); t=T(9.); x=0*t
    for q,a,k in ((.5,.62,.34),(1,1.,.48),(1.255,.30,.75),(1.498,.30,.95),(2.003,.62,.90),(2.52,.16,1.6),(3.01,.20,2.0),(4.17,.12,3.2),(5.43,.05,5.),(6.79,.025,7.)):
        for s,b in ((1,.7),(1+.35/(f*q),.3)): x+=a*b*np.sin(2*np.pi*f*q*s*t+rg.uniform(0,6.28))*np.exp(-t*k)       # hai mốt sát nhau -> ngân nga
    x*=(1-np.exp(-t/.007))*np.clip((9-t)/2,0,1); x+=loc(rg.standard_normal(len(t)),700)*np.exp(-t/.03)*(1-np.exp(-t/.006))*.18; x=loc(x,1500,o=1)
    for i in range(n_tieng): B.put(x,i*nhip,.94 if i%2 else 1.,.12,.7)
    ir=vang(rg,3.5,1.25,1500,.05); ir=.7*ir.mean(1)[:,None]+.4*ir; y=B.xong(ir,.9)      # hai kênh vang gần giống nhau: nghe loa đơn không bị triệt tiếng
    y*=np.sqrt((y**2).mean()/(y**2).mean(0))*[.93,1.07]; return bien(y*.068,.001,2.)
# ---------------- 3. đếm ngược
def dem_nguoc():
    """10 giây: tiếng ở 0,1,...,9 s (số 10..1); đúng 10,000 s là nửa đêm (tắt hết)."""
    B=Ban(10); w=cung(620,.12,((1,1,48),(1.52,.45,70),(2.6,.12,110)),.0025)
    for i,m in enumerate((57,60,62,65,67,69,72,74,77,79)):
        v=.72+.28*i/9; B.put(marim(m,v),i,.62,.12*(-1)**i,.5); B.put(marim(m-12,v),i,.30,0,.3); B.put(w,i,.055*v,-.15,.6)
        if i>6: B.put(glock(m+12,.4),i,.32,.3,.9)
    y=B.xong(vang(RG(5),1.6,3.2,2600),.8)*.78; return bien(y,.001,.30)
# ---------------- 4. pháo hoa xa
def phao_hoa(dai=70):
    """Theo lich(dai), t=0 là nửa đêm; dài dai+6 giây. Tiếng nổ trễ .25 giây sau khi thấy sáng."""
    rg=RG(77); B=Ban(dai+6); tr=np.zeros((B.n,2)); t=T(1.8)
    for j,(tb,tn,x,y_,co,mau,kieu) in enumerate(lich(dai)):
        pan=float(np.clip((x-.5)*1.7,-.75,.75)); k=(co/.17)**1.2; tg=tn+.25; ket=tn>dai-9.2; nh=.60 if j<5 else (.68 if ket else 1.)   # loạt mở màn và chùm kết nhẹ tay
        a=max(0,tb+.25); d=tg-a
        if d>.4:                                                    # tiếng vút lên rất mảnh
            q=T(d); f0=rg.uniform(380,460); f=f0+rg.uniform(330,480)*(q/d)**.7+7*np.sin(2*np.pi*5.5*q); h=np.sin(2*np.pi*np.cumsum(f)/SR)+loc(rg.standard_normal(len(q)),[500,1200],"band")*.9; B.put(h*np.sin(np.pi*np.clip(q/d,0,1))**1.8,a,.0052*(.45 if ket or j<5 else 1),pan*.8,1.1)
        c=.9+.25*rg.random()-(co-.12)*1.5; ph=2*np.pi*(58*c*t+38*c*(1-np.exp(-t*16))/16); th=np.sin(ph)*np.exp(-t*5.)+.35*np.sin(2.02*ph)*np.exp(-t*8)
        no=loc(rg.standard_normal(len(t)),[90,420],"band",1)*(np.exp(-t*7)+.18*np.exp(-t*2.2))*2.2; bum=(th*.75+no)*(1-np.exp(-t/.020))**2*np.clip((1.8-t)/.4,0,1); B.put(bum,tg,.105*k*nh,pan,.95)
        if kieu=="lieu" or (kieu=="cuc" and j%2):                 # đuôi lách tách: hạt thưa dần
            m=int(60+260*co); u=tg+.25+rg.gamma(2.2,.33,m); i=(u*SR).astype(int); i=i[i<B.n]; z=rg.uniform(.2,1,len(i))*np.exp(-(i/SR-tg)/1.1)*k*(.6 if ket else 1); np.add.at(tr[:,0],i,z*np.cos((pan+1)*np.pi/4+rg.uniform(-.2,.2,len(i)))); np.add.at(tr[:,1],i,z*np.sin((pan+1)*np.pi/4+rg.uniform(-.2,.2,len(i))))
    tr=loc(loc(tr,[900,2600],"band",1),3200)*.060; B.d+=tr; B.w+=tr*1.2
    y=B.xong(vang(rg,3.2,1.7,1100,.03),.85); y=loc(y,42,"high"); e=np.sqrt(loc((y**2).sum(1)*.5,2.2,o=1).clip(0)); y=y/(1+(e/.055)**2)[:,None]**.25     # nén chậm: chùm kết không dồn to
    return bien(np.tanh(y*1.4/.28)*.28,.001,2.)
# ---------------- 5. pháo bông cầm tay
def phao_bong(dai=20):
    rg=RG(88); n=int(dai*SR); y=np.zeros((n,2)); g=np.clip(1+.22*cham(rg,n,9),.3,2)*(1+.12*cham(rg,n,1.3)); m=dai_on(rg,n,1500,3400)
    for c in (0,1):
        p=np.where(rg.random(n)<16/SR,rg.uniform(.3,1,n),0); p=loc(loc(p,[1300,3800],"band",1),4200); y[:,c]=((m*.7+dai_on(rg,n,1800,4200)*.5)*g*.0062+p*.075)
    y=y+oaconvolve(y,vang(rg,.5,11,3000),axes=0)[:n]*.25; return bien(y,min(.8,dai/4),min(1.5,dai/3))
# ---------------- 6. vỗ người tuyết (8 giây, kiểu am_thanh.py, không kèm tiếng gió)
def nguoi_tuyet():
    rg=RG(66); B=Ban(8)
    def servo(d,a,b): t=T(d); p=2*np.pi*np.cumsum(a+(b-a)*t/d)/SR; return (np.sin(p)+.35*np.sin(2*p)+.18*np.sin(3.01*p)+.06*np.sin(7*p))*np.sin(np.pi*t/d)**.7*(1+.25*np.sin(2*np.pi*31*t))
    def boing(f,d): t=T(d); return np.sin(2*np.pi*np.cumsum(f*(1+.22*np.exp(-t*4)*np.sin(2*np.pi*13*t)))/SR)*np.exp(-t*7)*(1-np.exp(-t/.003))*np.clip((d-t)/.1,0,1)
    B.put(servo(.6,150,220),.8,.045,.1,.2)
    for i,u in enumerate((1.7,2.5,3.3,4.1)):                      # phập: tuyết xốp nén lại, thân trầm, vài hạt lạo xạo
        t=T(.45); p=loc(rg.standard_normal(len(t)),[220,1300],"band",1)*np.exp(-t/.055)*1.5+np.sin(2*np.pi*(120-25*np.minimum(1,t/.1))*t)*np.exp(-t/.05)*.8
        h=loc(np.where(rg.random(len(t))<260/SR,rg.uniform(.3,1,len(t)),0),[700,2200],"band",1)*np.exp(-t/.09)*2.2; B.put(loc(p+h,3000)*np.clip((.45-t)/.1,0,1)*(1-np.exp(-t/.007)),u-.012,.155*(1,.88,.95,1.05)[i],.12*(-1)**i,.3); B.put(servo(.26,210,170),u-.34,.018,.1,.2)
    B.put(servo(.38,220,400),5.45,.05,0,.25); B.put(boing(300,.7),5.6,.15,0,.35); B.put(boing(400,.5),5.95,.07,.1,.35)
    for u,m in ((5.75,81),(5.93,86),(6.11,89)): B.put(glock(m,1),u,.20,.25,.7)
    B.put(servo(.5,250,160),6.6,.035,-.1,.2); return bien(B.xong(vang(rg,.6,9,2600),.5),.02,.4)
# ---------------- nhạc: hoàn thiện chung
def chuan(o,muc=-13.3):                                           # cắt sát biên, đưa về đúng độ to của 8 bài cũ, chặn đỉnh .80 bằng tanh
    o=sosfiltfilt(butter(1,7800,"low",fs=SR,output="sos"),o,axis=0); o=sosfiltfilt(butter(2,48,"high",fs=SR,output="sos"),o,axis=0); g=10**((muc-lufs(o))/20)
    for _ in range(4): y=np.tanh(o*g/.8)*.8; g*=10**((muc-lufs(y))/20)
    return np.tanh(o*g/.8)*.8
IN=[]                                                             # nốt giai điệu đã xếp: (tên, giây, nốt) để kiểm
# ---------------- 7. Auld Lang Syne (dân ca, phạm vi công cộng), hoà âm và phối mới
F_,G_,A_,C_,D_,E_=65,67,69,72,74,76; C0,D0=60,62
CA=[(3,[(C0,1)])]                                                 # lấy đà ở phách 4 của nhịp mở; mỗi dòng: (phách bắt đầu, [(nốt, số phách)])
CAU1=[(F_,1.5),(F_,.5),(F_,1),(A_,1),(G_,1.5),(F_,.5),(G_,1),(A_,1),(F_,1.5),(F_,.5),(A_,1),(C_,1),(D_,3),(D_,1)]
CAU2=[(C_,1.5),(A_,.5),(A_,1),(F_,1),(G_,1.5),(F_,.5),(G_,1),(A_,1),(F_,1.5),(D0,.5),(D0,1),(C0,1),(F_,3),(D_,1)]
CAU3=[(C_,1.5),(A_,.5),(A_,1),(F_,1),(G_,1.5),(F_,.5),(G_,1),(D_,1),(C_,1.5),(A_,.5),(A_,1),(C_,1),(D_,3),(D_,1)]
HA={"F":(41,[57,60,65,67]),"F0":(41,[57,60,65,69]),"F/A":(45,[57,60,65,67]),"F7":(41,[57,60,63,69]),"C7":(36,[58,60,64,67]),"C9":(36,[58,62,64,67]),"C4":(36,[58,60,65,67]),"Gm":(43,[58,62,65,69]),"Bb":(46,[58,62,65,69]),"Bb0":(46,[58,62,65,67]),"Bbm":(46,[58,61,65,67]),"Dm":(38,[57,60,65,69])}
HOA=[["F"],["F"],["Gm","C9"],["F","F7"],["Bb"],["F/A","Dm"],["Gm","C9"],["Bb0","C7"],["F"],["F/A","Dm"],["Gm","C9"],["F","F7"],["Bb"],["F/A","Dm"],["Gm","C9"],["Bb0","C7"],["F0"],["Bb0","Bbm"],["F/A"],["Gm","C4"],["F0"]]
def nhac_nam_moi():
    """Phách 0 = nửa đêm. 1 nhịp mở + lời 8 nhịp + điệp khúc 8 nhịp + kết 4 nhịp; 4 nhịp kết chậm dần."""
    BT=60/BPM_NM; rg=RG(2027); B=Ban(79); J=lambda:rg.normal(0,.005)
    def gi(b): return b*BT+(0 if b<68 else .030*(b-68)**2*BT)      # sau phách 68 chậm dần
    p=0
    for i,hs in enumerate(HOA):
        dk=9<=i<17; ket=i>=17; L=4/len(hs)
        for j,h in enumerate(hs):
            r,vo=HA[h]; b=i*4+j*L; d=gi(b+L)-gi(b); r2=r-12 if r>43 else r
            B.put(day([r+12]+vo,d,1.15 if dk else .8,rg,.54),max(0,gi(b)-.12*(i>0)),1.25,0,.55); B.put(piano(r2,.55 if dk else .45,d),gi(b)+J(),1,-.15,.3)
            for q in range(int(L*2)):
                if (i==20 and q>5) or (not dk and not ket and q%2 and i%2==0): continue
                k=[0,1,2,3,2,1,2,3][q] if L==4 else [0,2,3,1][q]; B.put(piano(vo[k],.36 if dk else .30,1.2),gi(b+q*.5)+J(),1 if q else .7,-.25,.35)
        if dk and i%2==0: [B.put(glock(m,.4),gi(i*4+2+.5*k)+J(),.7,.5*(-1)**k,1.) for k,m in enumerate([q+24 for q in HA[hs[-1]][1][1:]])]
    for k,m in enumerate((77,81,84,89,93)): B.put(glock(m,.55),k*.5*BT,.75,-.4+.2*k,1.)            # mở đầu lấp lánh ngay 0:00
    b=3; nt=[(C0,1)]+CAU1+CAU2+CAU3+CAU2[:-1]
    for k,(m,d) in enumerate(nt):
        IN.append(("nam_moi",gi(b),m)); u=gi(b)+J(); dk=b>=35; ds=gi(b+d)-gi(b)
        if not dk: B.put(hop(m+12,.95),u,1.15,.2,.75); B.put(piano(m,.55,ds),u,1.,.05,.4)
        else: B.put(piano(m,.8,ds),u,1.35,.05,.45); B.put(piano(m+12,.5,ds),u,.8,.15,.45); B.put(glock(m+12,.5),u,.8,.3,.8); B.put(sao(m,.4,ds),u-.03,.75,-.2,.6)
        b+=d
    for b,m in ((68,74),(69,72),(70,70),(71,67),(72,69),(74,72),(76,69),(77,67),(78,67),(80,65)): IN.append(("ket",gi(b),m)); B.put(piano(m,.55,1.6),gi(b)+J(),1.1,.05,.5); B.put(hop(m+12,.7),gi(b)+J(),.95,.25,.9)   # lời kết ấm
    for k,m in enumerate((77,81,84,89,93,96)): B.put(glock(m,.42),gi(81+k*.33),.65*(1-.08*k),-.5+.2*k,1.1)
    y=chuan(B.xong(vang(rg,3.4,1.8,3800),.5),-14.); return bien(y,.004,3.)
# ---------------- 8. bốn bài học đêm đông (viết ở giọng Đô rồi dời giọng: Sol, La giáng, Fa thăng, Si; bài cũ là Rê Đô Fa Si giáng Mi giáng La Mi Đô thăng)
HC={"C":(36,[55,59,62,64]),"Am":(45,[55,60,64,71]),"F":(41,[57,60,64,67]),"Dm":(38,[53,57,60,64]),"Em":(40,[55,59,62,67]),"G":(43,[53,57,59,62]),"Gs":(43,[57,60,62,65]),"Fm":(41,[56,60,62,67]),"Ly":(36,[54,57,62,66])}
N3=lambda s:[[tuple(float(z) for z in q.split(",")) for q in k.split()] for k in s.split("|")]      # "nốt,phách,dài ..." mỗi ô nhịp cách bằng |
BAI=[dict(bpm=84,ph=3,doi=-5,A="C Am F Gs Em Am Dm G",B="F G Em Am F Fm C Gs",cau="Am Em F C Dm Em F Gs",form="mở A A2 B A cầu A2 B A B A2 kết",
  mA="67,0,1 72,1,1 76,2,1|74,0,2 72,2,1|69,0,1 72,1,1 79,2,1|77,0,2 74,2,1|71,0,1 74,1,1 79,2,1|76,0,2 72,2,1|74,0,1 72,1,1 69,2,1|71,0,3",mB="81,0,2 79,2,1|79,0,1 74,1,2|79,0,2 74,2,1|76,0,1 72,1,2|72,0,1 76,1,1 81,2,1|80,0,2 77,2,1|79,0,3|74,0,3"),
 dict(bpm=60,ph=4,doi=-4,A="C Ly Am F C Ly Em F",B="Dm G Em Am F Em Dm Gs",cau="F Fm C Ly",form="mở A B A2 cầu B A kết",
  mA="76,0,3 79,3,1|78,0,2 74,2,2|76,0,1.5 72,1.5,2.5|69,0,2 72,2,2|76,0,2 83,2,2|81,0,3 78,3,1|79,0,2 74,2,2|72,0,4",mB="81,0,2 77,2,2|79,0,3 74,3,1|79,0,2 71,2,2|72,0,1 76,1,3|81,0,2 79,2,1 76,3,1|74,0,2 71,2,2|72,0,1.5 74,1.5,2.5|74,0,4"),
 dict(bpm=76,ph=4,doi=-6,A="F Em Dm C F Fm C Gs",B="Am Em F C Am Em Dm Gs",cau="F Em Dm G",form="mở A A2 B A cầu B A2 kết",
  mA="72,.5,1 74,1.5,.5 76,2,2|79,.5,1.5 74,2,2|74,.5,1 72,1.5,.5 69,2,2|67,.5,1.5 72,2,2|72,.5,1 74,1.5,.5 76,2,1 81,3,1|79,.5,1.5 77,2,2|76,.5,1.5 72,2,2|74,0,4",mB="81,0,1.5 79,1.5,.5 76,2,2|79,0,1.5 76,1.5,.5 74,2,2|76,0,1 72,1,1 69,2,2|72,0,1 74,1,1 76,2,2|81,0,1.5 83,1.5,.5 84,2,2|83,0,1 79,1,1 74,2,2|77,0,1.5 76,1.5,.5 72,2,2|74,0,4"),
 dict(bpm=56,ph=4,doi=-1,A="C Em F C Am Em F Gs",B="F G C Am Dm Em Fm Gs",cau="Am F C G",form="mở A B A2 cầu A kết",
  mA="79,0,2 76,2,1 74,3,1|71,0,3 74,3,1|72,0,2 69,2,1 72,3,1|76,0,4|76,0,2 81,2,1 79,3,1|79,0,2 74,2,2|72,0,1 74,1,1 76,2,2|74,0,4",mB="84,0,2 81,2,2|83,0,1.5 79,1.5,2.5|79,0,1 76,1,1 72,2,2|76,0,3 72,3,1|77,0,2 76,2,1 74,3,1|74,0,2 79,2,2|80,0,2 77,2,2|74,0,4")]
def nhac_hoc(i):
    """i=0: van-xơ hộp nhạc, 1: piano thưa trên nền mơ, 2: piano điện lo-fi, 3: sáo + dây chậm như thánh ca. Đuôi vang gập về đầu nên nối vòng được."""
    S=BAI[i]; BT=60/S["bpm"]; P=S["ph"]; O=S["doi"]; rg=RG(300+i); ds=[]; A,Bc,cau=S["A"].split(),S["B"].split(),S["cau"].split(); mA,mB=N3(S["mA"]),N3(S["mB"])
    for k in S["form"].split(): ds+=[(k,c,j,m) for j,(c,m) in enumerate({"mở":[(c,None) for c in A[:4]],"cầu":[(c,None) for c in cau],"kết":[(c,None) for c in (["F","Fm","C","C"])],"A":list(zip(A,mA)),"A2":list(zip(A,mA)),"B":list(zip(Bc,mB))}[k])]
    n=int(len(ds)*P*BT*SR); B=Ban(n/SR+8); q=B.put; w=lambda x,g:g*rg.uniform(.88,1.06); DAY=C.setdefault(("day",i),{})
    for bar,(k,c,j,mel) in enumerate(ds):
        r,vo=HC[c]; vo=[v+any((m-v)%12==1 for m,_,_ in mel or []) for v in vo]; r+=O;      # nốt nền nằm dưới giai điệu nửa cung thì nhường lên trùng
        vo=[v+O+(12 if O<-3 and v+O<51 else 0) for v in vo]; r=r+12 if r<33 else r; r5=r+7; em=k in("mở","cầu","kết"); s=.8 if em else 1.
        h=lambda b:bar*P*BT+(b+(.10 if i==2 and (b*2)%2==1 else 0))*BT+.012+abs(rg.normal(0,.006)); kd=(c,em,*vo)
        if kd not in DAY: DAY[kd]=day([r+12]+vo,P*BT,[.75,1.25,.7,1.35][i],rg,[.50,.46,.46,.54][i],[.8,1.6,.9,1.6][i])
        q(DAY[kd],bar*P*BT,s,0,.6)
        if i==0:                                                    # bùm - chát - chát thật khẽ
            q(piano(r,.5,P*BT*.9),h(0),s,-.15,.3)
            for b in (1,2): [q(piano(v,.3,BT*.9),h(b)+.012*z,s*.9,-.25+.1*z,.35) for z,v in enumerate(sorted(vo)[b-1:b+2])]
        if i==1:
            q(piano(r,.5,P*BT),h(0),s*.9,-.1,.4); [q(piano(vo[z],.3,BT*2),h(b),w(0,1),-.35+.2*z,.6) for b,z in ((1,0),(1.5,1),(2.5,2),(3.5,3))[:4 if j%2==0 else 3]]
        if i==2:
            q(ep(r,.75,BT*2.2),h(0),1.1*s,0,.12); q(ep(r5 if r5<50 else r,.55,BT*1.),h(2.5),.9*s,0,.12)
            for b,d in ((0,1.4),(2.5,1.2)) if j%2==0 else ((.5,1.5),(3,.9)): [q(ep(v,.42,d*BT),h(b)+.014*z,s*.85,-.3+.2*z,.35) for z,v in enumerate(vo)]
            if not em: t=T(.4); kk=np.sin(2*np.pi*(46*t+1.4*(1-np.exp(-t*30))))*np.exp(-t*12)*(1-np.exp(-t/.006))*np.clip((.4-t)/.1,0,1); q(kk,h(0),.20,0,.05); q(kk,h(2.5),.11,0,.05)     # trống trầm khẽ, KHÔNG chổi (tránh giống tiếng sột soạt)
        if i==3:
            q(piano(r,.45,P*BT),h(0),s,-.1,.4); q(piano(r5,.3,BT*2),h(2),s*.8,-.1,.4); [q(hop(v+12,.42),h(b),.62*s,.5*(-1)**z,1.) for z,(b,v) in enumerate(((1,vo[2]),(2,vo[3]),(3,vo[1])))]
        for m,b,d in mel or []:
            m=int(m)+O; IN.append((f"hoc{i}",h(b),m)); u=h(b); v2=k=="A2"; D=d*BT
            if i==0: q(hop(m+(0 if v2 else 12),.9),u,1.05,.2,.7); q(piano(m if not v2 else m+12,.6,D),u,.95 if not v2 else .55,.05,.4)
            if i==1: q(piano(m,.75,D),u,1.3,.1,.7); (q(glock(m+12,.6),u+.02,.75,.35,1.2) if v2 or k=="B" else None)
            if i==2: q(ep(m,.8,D),u,1.1,.12,.45) if not v2 else (q(marim(m,.8),u,1.05,.2,.7),q(ep(m,.5,D),u,.6,.1,.4))
            if i==3: q(sao(m,.85,D),u-.03,1.1,-.1,.8) if not v2 else (q(piano(m,.75,D),u,1.25,.1,.6),q(hop(m+12,.55),u,.8,.3,1.))
        if (em and j%2==0) or (not em and j%4==3 and rg.random()<.8):   # sao rơi: chùm nốt cao lên dần hoặc xuống dần, rất khẽ
            z=sorted(v+24 for v in vo)[::rg.choice([-1,1])]; b0=1 if P==3 else 1.5; [q(glock(v,.42),h(b0+.5*e),.60-.07*e,.6-.35*e,1.2) for e,v in enumerate(z[:4])]
    y=B.xong(vang(rg,3.6,[1.9,1.4,2.1,1.4][i],3600),[.5,.62,.42,.62][i]); o=y[:n].copy(); o[:len(y)-n]+=y[n:]; return chuan(o).astype(np.float32)
DS_={"gio_mai":lambda:gio_mai(0,124*SR),"chuong_12":lambda:chuong_thap(12),"chuong_1":lambda:chuong_thap(1),"dem_nguoc":dem_nguoc,"phao_hoa":lambda:phao_hoa(70),"phao_bong":lambda:phao_bong(20),"nguoi_tuyet":nguoi_tuyet,"nhac_nam_moi":nhac_nam_moi,**{f"nhac_hoc_{i}":(lambda i=i:nhac_hoc(i)) for i in range(4)}}
if __name__=="__main__":
    from scipy.io import wavfile
    def ghi(f,x,a=()): t=time.time(); y=x(*a); assert np.isfinite(y).all() and np.abs(y).max()<1; wavfile.write(f,SR,(y*32767).round().astype(np.int16)); print(os.path.basename(f),"dai",round(len(y)/SR,2),"dinh",round(float(np.abs(y).max()),3),"RMS",round(10*np.log10(float((y**2).mean())),1),"LUFS",round(float(lufs(y)),1),"tinh trong",round(time.time()-t,1),"s",flush=True)
    if len(sys.argv)<3: sys.exit(__doc__)
    if sys.argv[1]=="tat_ca": os.makedirs(sys.argv[2],exist_ok=True); [ghi(f"{sys.argv[2]}/{k}.wav",x) for k,x in DS_.items()]
    elif sys.argv[1] in DS_: ghi(sys.argv[2],DS_[sys.argv[1]])
    else: ghi(sys.argv[2],globals()[sys.argv[1]],[int(q) for q in sys.argv[3:]])
