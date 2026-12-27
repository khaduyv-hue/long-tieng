"""Âm thanh truyện "am" (60 giây): nhạc cụ thu mẫu + tiếng thu thật trong tieng/, không tổng hợp."""
import numpy as np; from scipy.io import wavfile
import am_that as A; from am_that import doc,loc,lufs,SR,O
import truyen_am
OFF=truyen_am.OFF; DAI=truyen_am.DAI
def doi(u): return None if u<6.9 else u-OFF        # sự kiện viết theo mốc cũ, dời theo đoạn đầu đã rút
def bai(n0,hop0):
    def n(k,t,m,d,v):
        if doi(t) is not None: n0(k,doi(t),m,d,v)
    def hop(k,t,ms,d,v,ra=0.): [n(k,t+i*ra,m,d,v) for i,m in enumerate(ms)]
    # mở đầu mới: ai đó đang run, rồi Cót một mình
    hop0("rung",0,(81,86),3.6,40); n0("cello",0,38,3.5,44)
    for t,m in ((.05,50),(.55,57),(1.05,50)): n0("pizz",t,m,.22,66)
    for t,m,d in ((1.65,69,.6),(2.25,65,.6),(2.85,67,.8)): n0("cla",t,m,d,52)
    n0("harp",1.6,62,1.6,46); n0("harp",2.6,65,1.6,42)
    def giai(k,L,v): [n(k,t,m,d,v) for t,m,d in L]
    # 0-7 một mình: cello trầm, kèn chậm, vài nốt đàn hạc
    for t0,b in ((0,38),(3.5,46)): n("cello",t0,b,3.45,46); n("cello",t0,b+7,3.45,34)
    giai("cla",((.7,69,.9),(1.7,65,.9),(2.7,67,1.2),(4.2,69,.8),(5.1,65,.7),(5.9,62,1.2)),50)
    for t,m in ((.2,62),(1.45,69),(2.6,65),(3.6,58),(4.85,65),(6.1,62)): n("harp",t,m,1.6,44)
    # 7-12 nghe lạch cạch, nhìn xuống
    hop("rung",7.0,(81,86),2.2,34)
    for t,m in ((7.1,50),(7.7,57),(8.3,50),(8.9,57),(10.3,53),(10.9,57),(11.5,50)): n("pizz",t,m,.25,60)
    for t,m in ((9.0,69),(9.22,74),(9.44,77)): n("pizz",t,m,.2,76)
    hop("glo",9.45,(86,),.8,58); giai("cla",((10.0,69,.32),(10.35,74,.32),(10.68,77,.9)),54)
    # 12-18.4 đem đèn lại: hy vọng
    for i,(b,ch) in enumerate(((41,(53,60,65,69)),(46,(53,58,65,70)),(48,(55,60,64,67)),(41,(53,60,65,72)))):
        t0=12.2+i*1.55; n("cello",t0,b,1.5,48); [n("harp",t0+j*.385,ch[j],1.1,58) for j in range(4)]
    giai("cla",((14.4,72,.55),(15.0,77,.55),(15.6,81,.9),(16.7,79,.35),(17.1,81,1.2)),60); hop("day",16.4,(65,69,72),2.0,40)
    # 18.4-24.8 chảy nước: dây run, nốt tụt dần, rồi cuống quýt cất đèn
    hop("rung",18.5,(68,71),2.6,42); giai("cla",((18.8,76,.5),(19.4,75,.5),(20.0,74,.5),(20.6,73,.5),(21.2,72,.8)),56)
    for i,m in enumerate((60,59,58,57)): n("pizz",18.9+i*.6,m,.22,66)
    hop("pizz",21.15,(60,66,69),.25,92); n("glo",21.15,90,.5,60)
    for i in range(10): n("pizz",22.0+i*.26,(50,53,55,57,58,57,55,53,50,48)[i],.18,68+i)
    n("bas",24.7,41,.6,70)
    # 25-27 nghĩ ra: cái khăn
    giai("cla",((25.4,65,.5),(26.0,69,.5),(26.6,72,.6)),56); n("cello",25.2,48,1.8,46); hop("day",25.6,(60,64,70),1.4,38)
    # 27-33 quàng khăn, ấm
    q=.2875
    for i,(b,ch) in enumerate(((41,(53,60,65,69)),(46,(53,58,65,70)),(43,(55,58,65,70)),(48,(55,60,64,70)))):
        t0=27.+i*1.15; n("cello",t0,b,1.12,54); hop("day",t0,ch[1:],1.2,40)
        for j in range(4): n("harp",t0+j*q,ch[j],1.2,62 if j else 72)
    giai("cla",((27.0,72,.52),(27.57,77,.52),(28.15,82,.75),(28.98,81,.27),(29.28,79,.95),(30.72,76,.24),(31.02,79,.5),(31.6,77,1.3)),66)
    hop("glo",32.2,(84,),.6,54); hop("pizz",32.2,(65,69),.25,74)
    # 33-42 lạnh: nhạc chậm dần rồi tắt hẳn
    hop("rung",33.6,(74,77),3.4,34); hop("rung",37.0,(73,76),3.0,28); n("cello",33.6,38,3.4,46); n("cello",37.0,45,2.6,40); n("cello",39.6,43,2.4,34)
    giai("cla",((34.4,62,.55),(35.1,60,.6),(35.9,58,.8),(37.0,57,.9),(38.3,53,1.1),(39.9,52,1.9)),48)
    for i,(t,m) in enumerate(((35.0,86),(35.75,84),(36.65,81),(37.75,77),(39.2,74),(41.1,69))): n("cel",t,m,1.0,52-i*4)
    # 43-49 (sau một quãng lặng) rón rén nhảy tới
    n("cello",43.3,38,3.0,32)
    for t,m in ((44.0,50),(44.5,57),(45.1,53),(45.7,57)): n("pizz",t,m,.2,54)
    for t,m,c in ((46.2,50,57),(47.3,53,60),(48.4,57,64)): n("bas",t,m,.16,72); hop("pizz",t+.65,(m,c,m+12),.3,84)
    # 49.5-53 lên dây: mỗi nấc một tiếng chuông, cao dần
    for i,t in enumerate((49.5,50.4,51.3,52.2)): n("glo",t+.2,(74,77,81,86)[i],1.2,50+i*8); n("cel",t+.2,(62,65,69,74)[i],1.2,54+i*7); n("cello",t,(38,41,45,48)[i],.9,40+i*6)
    for i,m in enumerate((55,60,62,64,67,70,72,76,79,82,84)): n("harp",53.0+i*.085,m,1.4,54+2*i)
    # 54.6-60 chung một cái khăn
    for t0,b,ch,d in ((54.6,41,(60,65,69),1.4),(56.0,46,(58,65,70),1.3),(57.3,48,(58,64,67),1.1),(58.4,41,(60,65,69,72),1.6)):
        n("cello",t0,b,d,64); n("cello",t0,b+12,d,50); hop("day",t0,ch,d+.05,62); hop("piano",t0,(b+12,)+ch,d,52,.012)
        if t0<58: [n("harp",t0+j*d/4,b+12 if j==0 else ch[j-1],1.,56) for j in range(4)]
    for t,m,d,v in ((54.6,69,.6,66),(55.3,72,.55,70),(55.9,77,.55,74),(56.5,82,.75,80),(57.3,81,.3,72),(57.65,79,.6,72),(58.25,76,.2,66),(58.4,77,1.5,72)): n("cla",t,m,d,v-8); n("piano",t,m,d+.3,v-6); n("cel",t,m+12,.9,v-16)
    for t,m in ((58.9,84),(59.15,89),(59.4,93)): n("cel",t,m,1.2,46)
def tieng(ra,dai=DAI):
    N=int(round(dai*SR)); rg=np.random.default_rng(11); M=A.nhac(int(np.ceil(dai)),bai)[:N]; M*=10**((-17-lufs(M))/20); F=np.zeros((N,2)); C={}; t=np.arange(N)/SR; S=lambda a,b:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
    def dat(f,u,k,pan=0.,toc=1.,thap=None,vao=.004,dau=0.,den=None,moi=False):
        if not moi:
            u=doi(u)
            if u is None: return
        if f not in C: x=doc(f"{O}/tieng/{f}"); C[f]=x/max(1e-6,abs(x).max())
        x=C[f][int(dau*SR):None if den is None else int(den*SR)]; x=np.interp(np.arange(0,len(x)-1,toc*(1+rg.normal(0,.02))),np.arange(len(x)),x); x=loc(x,thap,"low") if thap else x; e=np.minimum(1,np.arange(len(x))/(vao*SR))*np.minimum(1,np.arange(len(x))[::-1]/(.02*SR)); a=int(max(0,u)*SR); x=(x*e)[:N-a]; F[a:a+len(x)]+=np.column_stack([x*min(1,1-pan),x*min(1,1+pan)])*k
    g=doc(O+"/tieng/wind-4.mp3"); g=loc(loc(g/np.sqrt((g**2).mean()),110,"high"),2600,"low"); L=len(g); m=int(1.5*SR); w=np.zeros(N+L); i=0; f=np.linspace(0,1,m); e=np.ones(L); e[:m]=np.sin(f*np.pi/2); e[-m:]=np.cos(f*np.pi/2)
    while i<N: w[i:i+L]+=g*e; i+=L-m
    man=.020+.036*S(33-OFF,36-OFF)*(1-S(52-OFF,55-OFF))+.008*S(41.5-OFF,43-OFF)*(1-S(45-OFF,47-OFF)); w1,w2=w[:N],np.roll(w,int(5.3*SR))[:N]; F+=np.column_stack([w1+.35*w2,w2*.9+.35*w1])*man[:,None]
    pa={"nt":.35,"cot":-.25}
    def run(a,b,fs,k,pan,hz,**q):
        u=a
        while u<b: dat(fs[rg.integers(len(fs))],u,k*rg.uniform(.45,1)*min(1,(u-a)/.3+.3,(b-u)/.4+.2),pan,rg.uniform(.92,1.12),**q); u+=1/hz*rg.uniform(.75,1.3)
    go=[f"impactWood_light_00{i}.mp3" for i in range(5)]; su=[f"porcelain-{i}.mp3" for i in (1,2,3)]; tu=[f"footstep_snow_00{i}.mp3" for i in range(5)]; va=[f"cloth{i}.mp3" for i in (1,2,3,4)]
    # dây cót: mỗi khi chốt quay thêm một nấc thì "tách"
    k_=-truyen_am.lam(__import__("canh_nghi"))["c"]["key"]; nac=np.floor(k_/1.1)
    for fr in np.where(np.diff(nac)>0)[0]:
        u=fr/24; old=u+OFF; to=.10 if (u<3.6 or 35<old<43) else .04
        if not 49.4<old<52.8: dat(su[1],u,to,-.2,.8,thap=6000,den=.07,moi=True)
    for u in (49.5,50.4,51.3,52.2): [dat(go[j%5],u+j*.075,.26,0,1.15,thap=5000,den=.1) for j in range(3)]
    for u in np.arange(.02,3.5,.11): dat(go[rg.integers(5)],u,.040*rg.uniform(.5,1),.2,rg.uniform(.95,1.1),thap=3200,den=.12,moi=True)
    run(7.0,15.9,go,.042,pa["nt"],9,thap=3200,den=.12); run(23.6,30.2,go,.038,pa["nt"],9,thap=3200,den=.12); run(34.0,41.6,su,.045,pa["cot"],10,thap=5000,den=.09)
    for a,b in ((12.2,13.1),(13.4,14.4),(22.3,23.5),(24.0,24.7)): [dat(tu[rg.integers(5)],u,.16,pa["cot"],1.1) for u in np.arange(a,b,.21)]
    for u in (9.45,21.15): dat(tu[1],u+.3,.30,pa["cot"])
    dat(go[0],14.35,.22,0,.7); dat(go[2],23.75,.18,0,.7)
    for i,u in enumerate((25.85,26.4,26.95,27.5)): dat(va[i],u,.36,pa["cot"])
    dat("foley-fabric-slide.flac",27.9,.26,pa["cot"],.85); dat(va[1],28.8,.30,0); dat("foley-fabric-slide.flac",29.3,.30,.15,.8); dat(va[3],30.35,.42,.2); dat("foley-fabric-slide.flac",30.65,.34,.25,.9); dat(va[0],31.1,.22,.1)
    for u in (32.52,32.75): dat(tu[3],u,.30,pa["nt"],1.12)
    for u in (34.2,34.6): dat(va[2],u,.16,pa["cot"])
    for i,u in enumerate((46.85,47.95,49.05,54.35)): dat(tu[i%5],u,.40,.3,.95); dat(tu[(i+2)%5],u-.65,.18,.3,1.1)
    dat("foley-fabric-slide.flac",55.0,.34,.2,.75); dat(va[1],55.7,.30,0); dat(va[3],56.4,.30,-.1); dat(va[0],57.6,.18,.1)
    print("nhac",round(lufs(M),1),"tieng dong",round(lufs(F),1))
    y=M+F; y=y[:N]; y*=np.minimum(1,(dai-t)/.7)[:,None]*np.minimum(1,t/.05)[:,None]; y*=10**((-15-lufs(y))/20); y=np.where(abs(y)>.6,np.sign(y)*(.6+.28*np.tanh((abs(y)-.6)/.28)),y); print("lufs",round(float(lufs(y)),1),"dinh",round(float(abs(y).max()),2)); wavfile.write(ra,SR,(y*32767).astype(np.int16))
