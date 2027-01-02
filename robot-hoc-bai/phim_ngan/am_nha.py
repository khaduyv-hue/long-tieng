"""Âm thanh hai short trong nhà (Hạt mầm, Cái bóng): nhạc cụ thu mẫu + tiếng thu thật, không tổng hợp.
python am_nha.py <mam|bong> ra.wav"""
import sys,os,numpy as np; from scipy.io import wavfile
import am_that as A; from am_that import doc,loc,lufs,SR,O
TIEM=os.path.dirname(O)+"/tiem_dong_ho/tieng"

def nhac_mam(n,hop):
    for t,b in ((0,38),(4.4,46)): n("cello",t,b,4.2,40)
    mot=((1.0,62),(1.6,65),(2.2,69),(2.8,67))                       # câu "tưới cây"
    for t,m in mot: n("harp",t,m,1.4,56)
    for t,m,d in ((3.5,69,.7),(4.3,65,1.4)): n("cla",t,m,d,48)
    for t,m in ((6.2,57),(6.9,56),(7.6,55)): n("pizz",t,m,.25,58)          # ngó... chẳng có gì
    for i,t0 in enumerate((8.7,11.1)):                                       # ngày này qua ngày khác: cùng một câu, yếu dần
        n("cello",t0,43-i*2,2.2,38)
        for k,m in enumerate((62,65,69,67)): n("harp",t0+k*.45,m-i,1.0,54-i*8)
    for t,m,d in ((14.2,62,1.1),(15.3,60,1.1),(16.4,58,1.2),(17.7,57,1.6)): n("cla",t,m,d,46)
    for t,b in ((14.0,38),(16.0,34),(18.0,33)): n("cello",t,b,2.0,42)
    for i,m in enumerate((72,76,79,84)): n("cel",16.3+i*.5,m,1.0,30+i*4)          # dưới đất: rễ đang mọc
    for i,t in enumerate((20.3,20.7,21.1,21.5)): n("pizz",t,(50,48,46,45)[i],.22,54)
    n("cello",21.6,45,1.2,30)
    # mầm nhú
    n("glo",22.75,81,1.4,46)
    for i,m in enumerate((53,57,60,65,69,72,77,81)): n("harp",23.0+i*.13,m,1.8,48+4*i)
    hop("day",23.0,(53,60,65,69),2.8,40); n("cel",24.2,84,1.2,52); n("cel",24.6,89,1.4,50)
    for t0,b,ch,d in ((25.6,41,(60,65,69),1.4),(27.0,46,(58,65,70),1.3),(28.3,48,(58,64,67),1.2),(29.5,41,(60,65,69,72),1.8)):
        n("cello",t0,b,d,56); hop("day",t0,ch,d+.05,48); [n("harp",t0+j*d/4,ch[j%len(ch)],1.2,54) for j in range(4)]
    for t,m,d in ((25.7,69,.8),(26.5,72,.5),(27.0,77,1.0),(28.3,76,.6),(28.9,79,.6),(29.5,77,1.6)): n("cla",t,m,d,56)
    for t,m in ((30.0,84),(30.3,89)): n("cel",t,m,1.0,44)
def nhac_bong(n,hop):
    for t,m in ((.2,62),(.8,65),(1.4,69),(2.0,67),(2.6,65)): n("piano",t,m,1.0,46)     # đang yên lành, cắt ngang khi tắt đèn
    n("cello",4.2,38,4.0,30)
    for t,m in ((6.8,62),(7.4,69),(8.0,65)): n("harp",t,m,1.4,40)
    n("bas",8.95,38,.6,92); hop("pizz",8.95,(50,51,57),.3,96); hop("rung",9.0,(74,75),3.8,46); n("cello",9.1,37,3.9,58)
    for t,m,d in ((10.4,57,.8),(11.3,56,.8),(12.2,55,1.0)): n("cla",t,m,d,46)
    for i,(t,m) in enumerate(((13.5,45),(14.0,46),(14.5,45),(15.4,48),(16.5,45),(17.0,46),(17.5,48))): n("pizz",t,m,.2,50+i*4)
    hop("rung",17.6,(68,69),1.4,36); n("cello",16.4,40,2.6,40)
    # hoá ra là cái cốc
    hop("pizz",19.35,(60,64),.2,76); hop("pizz",19.7,(65,69),.25,80); n("glo",20.1,84,.9,56)
    for t,m,d in ((20.4,72,.3),(20.75,76,.3),(21.1,79,.9)): n("cla",t,m,d,56)
    for t0,b,ch,d in ((22.9,41,(60,65,69),1.5),(24.4,46,(58,65,70),1.4),(25.7,48,(58,64,67),1.3),(27.0,41,(60,65,69,72),2.0)):
        n("cello",t0,b,d,54); hop("day",t0,ch,d+.05,44)
        for j in range(4): n("pizz",t0+j*d/4,ch[j%len(ch)],.2,60)
    for t,m,d in ((25.0,72,.4),(25.4,77,.4),(25.8,81,.8),(26.6,79,.4),(27.0,77,1.6)): n("cla",t,m,d,60)
    for t,m in ((27.8,84),(28.1,89)): n("cel",t,m,1.0,48)

def tieng(tr,ra):
    dai={"mam":31,"bong":29}[tr]; N=dai*SR; M=A.nhac(dai,{"mam":nhac_mam,"bong":nhac_bong}[tr]); M*=10**((-19-lufs(M))/20); F=np.zeros((N,2)); C={}; rg=np.random.default_rng(3); t=np.arange(N)/SR
    def dat(f,u,k,pan=0.,toc=1.,thap=None,vao=.004,ra_=.03,dau=0.,den=None,thu=O+"/tieng"):
        f=f"{thu}/{f}"
        if f not in C: x=doc(f); C[f]=x/max(1e-6,abs(x).max())
        x=C[f][int(dau*SR):None if den is None else int(den*SR)]; x=np.interp(np.arange(0,len(x)-1,toc*(1+rg.normal(0,.015))),np.arange(len(x)),x); x=loc(x,thap,"low") if thap else x
        e=np.minimum(1,np.arange(len(x))/(vao*SR))*np.minimum(1,np.arange(len(x))[::-1]/(ra_*SR)); a=int(u*SR); x=(x*e)[:N-a]; F[a:a+len(x)]+=np.column_stack([x*min(1,1-pan),x*min(1,1+pan)])*k
    def nen(f,k,thu,cao=None,thap=None):        # nền kéo dài, nối chồng mép
        g=doc(f"{thu}/{f}"); g=g/np.sqrt((g**2).mean())
        if cao: g=loc(g,cao,"high")
        if thap: g=loc(g,thap,"low")
        m=int(1.5*SR); L=len(g); w=np.zeros(N+L); i=0; e=np.ones(L); q=np.linspace(0,1,m); e[:m]=np.sin(q*np.pi/2); e[-m:]=np.cos(q*np.pi/2)
        while i<N: w[i:i+L]+=g*e; i+=L-m
        F[:,:]+=np.column_stack([w[:N],np.roll(w[:N],int(.7*SR))])*k
    nen("phong1.ogg",.006,TIEM,cao=90); nen("wind-4.mp3",.010,O+"/tieng",cao=110,thap=900)      # phòng yên, gió ngoài cửa kính
    va=[f"cloth{i}.mp3" for i in (1,2,3,4)]
    def buoc(a,b,k=.16):
        u=a; i=0
        while u<b: dat(f"impactWood_light_00{rg.integers(5)}.mp3",u,k*rg.uniform(.6,1),-.1,rg.uniform(1.25,1.45),thap=2600,den=.10); u+=1/4.4; i+=1
    if tr=="mam":
        dat("pour-2.mp3",1.75,.16,-.15,1.15,den=2.9,vao=.12,ra_=.5); dat("pour-1.mp3",9.25,.13,-.15,1.15,den=.9,vao=.08,ra_=.25); dat("pour-1.mp3",11.65,.10,-.15,1.2,den=1.0,vao=.08,ra_=.3)
        dat("drip-2.mp3",4.25,.14,-.1,den=1.1); dat("drip-1.mp3",12.75,.10,-.1,den=.9)
        dat(va[0],.5,.16); dat(va[1],6.25,.20); dat(va[2],13.85,.32,.0,.9); dat(va[3],18.0,.26)
        dat("impactWood_light_002.mp3",14.85,.10,-.3,1.3,thap=2500); dat("porcelain-2.mp3",19.6,.08,0,.6,thap=2500,den=.35); buoc(20.25,21.8); dat(va[1],22.7,.14); dat("impactWood_light_001.mp3",23.65,.26,0,1.2,thap=3000)
        buoc(25.6,27.1,.13); dat("porcelain-1.mp3",27.33,.12,0,.55,thap=2500,den=.4); dat("impactWood_light_002.mp3",27.35,.20,0,.8,thap=1800); dat(va[2],28.75,.28,0,.9)
    else:
        dat("click1.mp3",3.0,.55,-.3); dat(va[0],3.15,.14); buoc(4.3,4.8,.10); dat(va[1],5.1,.18); dat("matchstick-1.mp3",5.35,.34,-.2,den=1.3,ra_=.4); dat(va[3],6.5,.16)
        dat("impactWood_light_000.mp3",9.35,.42,0,1.1,thap=3500); dat(va[2],9.0,.34,0,1.2); dat(va[0],10.4,.22); buoc(13.5,14.9,.09); buoc(16.5,17.7,.08); dat(va[1],18.5,.16)
        dat("porcelain-3.mp3",19.4,.10,-.25,.9,den=.5); dat("porcelain-2.mp3",20.75,.07,-.2,1.1,den=.35); dat("porcelain-3.mp3",21.1,.07,-.25,1.0,den=.4); buoc(23.0,24.5,.13); dat(va[3],25.05,.30); dat(va[0],26.0,.14); dat(va[2],27.0,.14); dat("porcelain-2.mp3",22.17,.07,-.2,1.0,den=.4)
    print("nhac",round(float(lufs(M)),1),"tieng dong",round(float(lufs(F)),1))
    y=M+F*1.8; y*=np.minimum(1,(dai-t)/.7)[:,None]*np.minimum(1,t/.05)[:,None]; y*=10**((-15-lufs(y))/20); y=np.where(abs(y)>.6,np.sign(y)*(.6+.24*np.tanh((abs(y)-.6)/.24)),y); print("lufs",round(float(lufs(y)),1),"dinh",round(float(abs(y).max()),2)); wavfile.write(ra,SR,(y*32767).astype(np.int16))
if __name__=="__main__": tieng(sys.argv[1],sys.argv[2])
