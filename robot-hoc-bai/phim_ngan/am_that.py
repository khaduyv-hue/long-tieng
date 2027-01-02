"""Âm thanh phim ngắn từ TIẾNG THU THẬT: nhạc cụ thu mẫu (MuseScore_General, chơi bằng fluidsynth) + tiếng tuyết/vải/gió/gỗ thu âm (CC0, thư mục tieng/).
python am_that.py ra.wav        chỉ có truyện "lanh" (24 giây). Không có âm tổng hợp nào."""
import sys,os,subprocess,tempfile,numpy as np,mido; from scipy.io import wavfile; from scipy.signal import butter,sosfilt
O=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(O)+"/giao_thua"); from am_giao_thua import lufs; SR=48000; SF="/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
KEN={"piano":(0,0,80,64),"cel":(1,8,84,82),"glo":(2,9,58,88),"harp":(3,46,92,44),"pizz":(4,45,104,50),"day":(5,48,62,64),"rung":(6,44,48,64),"cla":(7,71,92,58),"bas":(8,70,88,78),"cello":(10,42,72,76)}      # kênh, tiếng, to, trái/phải
rg=np.random.default_rng(5)
def doc(f,d=None):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout; return np.frombuffer(r,np.float32).copy()
loc=lambda x,f,k: sosfilt(butter(2,f,k,fs=SR,output="sos"),x,axis=0)
def nhac(dai,bai=None):
    E=[]
    def n(k,t,m,d,v): t=max(0,t+rg.normal(0,.007)); v=int(np.clip(v+rg.normal(0,4),12,120)); c=KEN[k][0]; E.append((t,1,mido.Message("note_on",channel=c,note=m,velocity=v))); E.append((t+d,0,mido.Message("note_off",channel=c,note=m,velocity=0)))
    def hop(k,t,ms,d,v,ra=0.): [n(k,t+i*ra,m,d,v) for i,m in enumerate(ms)]
    # 0-4: đêm lạnh, có ai run cầm cập; Cót nghe thấy
    hop("rung",0,(81,86),3.7,38)
    for t,m in ((.05,50),(.65,57),(1.25,50),(1.85,57),(2.45,50),(3.05,57)): n("pizz",t,m,.25,62)
    for t,m in ((1.05,69),(1.28,74),(1.5,77)): n("pizz",t,m,.2,74)
    hop("glo",1.75,(86,),.8,60); hop("pizz",1.75,(65,69,74),.3,88)
    for t,m,d in ((2.35,69,.32),(2.7,74,.32),(3.02,77,.72)): n("cla",t,m,d,56)
    n("cla",3.72,76,.42,52)
    # 4-8.6: quàng khăn, ấm
    q=.2875
    for i,(b,ch) in enumerate(((41,(53,60,65,69)),(46,(53,58,65,70)),(43,(55,58,65,70)),(48,(55,60,64,70)))):
        t0=4.+i*1.15; n("cello",t0,b,1.12,54); hop("day",t0,ch[1:],1.2,40)
        for j,k in enumerate((0,1,2,3)): n("harp",t0+j*q,ch[k],1.2,62 if j else 72)
    for t,m,d,v in ((4.0,72,.52,66),(4.57,77,.52,70),(5.15,82,.75,76),(5.98,81,.27,68),(6.28,79,.95,70),(7.72,76,.24,62),(8.02,79,.5,60)): n("cla",t,m,d,v)
    hop("glo",7.4,(84,),.5,56); hop("glo",7.9,(89,),.6,60); hop("pizz",7.4,(60,64),.2,72); hop("pizz",7.9,(65,69),.2,76)
    # 8.6-13: tới lượt Cót lạnh
    hop("rung",8.75,(74,77),2.1,34); hop("rung",10.85,(73,76),2.0,30); n("cello",8.75,38,2.05,46); n("cello",10.85,45,1.9,42)
    for t,m,d in ((9.35,74,.42),(9.8,72,.42),(10.25,70,.5),(10.9,69,.55),(11.5,65,.42),(11.95,64,.85)): n("cla",t,m-12,d,52)
    # 13-19: rón rén nhích lại
    for t,m in ((13.1,50),(13.4,57),(13.7,53),(13.95,57)): n("pizz",t,m,.2,56)
    n("bas",14.12,50,.16,72); n("bas",14.32,53,.16,74); hop("pizz",14.5,(50,57,62),.3,86)
    n("glo",15.08,81,.7,48)
    for t,m in ((15.62,69),(15.9,57),(16.12,58)): n("pizz",t,m,.2,54)
    for t,m,c in ((16.36,53,57),(16.72,57,60)): n("bas",t,m,.15,74); hop("pizz",t+.27,(m,c+5),.22,82)
    n("glo",17.28,86,.7,50); hop("pizz",17.45,(60,67,72),.3,84)
    for i,m in enumerate((55,60,62,64,67,70,72,76,79,82,84)): n("harp",18.02+i*.085,m,1.4,54+2*i)
    # 19-24: chung một cái khăn
    for t0,b,ch,d in ((19.0,41,(60,65,69),1.2),(20.2,46,(58,65,70),1.2),(21.4,48,(58,64,67),1.0),(22.45,41,(60,65,69,72),1.5)):
        n("cello",t0,b,d,64); n("cello",t0,b+12,d,50); hop("day",t0,ch,d+.05,62); hop("piano",t0,(b+12,)+ch,d,52,.012)
        if t0<22:
            for j in range(4): n("harp",t0+j*d/4,(b+12,)[0] if j==0 else ch[j-1]+(0 if j<3 else 0),1.,56)
    for t,m,d,v in ((19.0,72,.55,72),(19.6,77,.55,76),(20.2,82,.8,82),(21.05,81,.3,72),(21.4,79,.6,72),(22.02,76,.38,66),(22.45,77,1.45,72)): n("cla",t,m,d,v-8); n("piano",t,m,d+.3,v-6); n("cel",t,m+12,.9,v-16)
    for t,m in ((22.95,84),(23.2,89),(23.45,93)): n("cel",t,m,1.2,46)
    if bai: E.clear(); bai(n,hop)
    mf=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=1000000)); [tr.extend((mido.Message("program_change",channel=c,program=p),mido.Message("control_change",channel=c,control=7,value=v),mido.Message("control_change",channel=c,control=10,value=pa),mido.Message("control_change",channel=c,control=91,value=62))) for c,p,v,pa in KEN.values()]
    u=0
    for t,_,m in sorted(E,key=lambda e:(e[0],e[1])): x=int(round(t*1000)); tr.append(m.copy(time=x-u)); u=x
    tr.append(mido.MetaMessage("end_of_track",time=3000)); d=tempfile.mkdtemp(); mf.save(d+"/n.mid"); subprocess.run(["fluidsynth","-ni","-q","-g",".6","-r",str(SR),"-o","synth.reverb.room-size=.72","-o","synth.reverb.level=.75","-o","synth.reverb.damp=.35","-o","synth.chorus.active=0","-F",d+"/n.wav",SF,d+"/n.mid"],check=True); s,y=wavfile.read(d+"/n.wav"); y=y.astype(float)/32768; N=dai*SR; return np.pad(y[:N],((0,max(0,N-len(y))),(0,0)))
def tieng(ra,dai=24,rieng=False):
    N=dai*SR; M=nhac(dai); M*=10**((-17-lufs(M))/20); F=np.zeros((N,2)); C={}
    def dat(f,t,k,pan=0.,toc=1.,thap=None,vao=.004,dau=0.,den=None):
        if f not in C: x=doc(f"{O}/tieng/{f}"); C[f]=x/max(1e-6,abs(x).max())
        x=C[f][int(dau*SR):None if den is None else int(den*SR)]; x=np.interp(np.arange(0,len(x)-1,toc*(1+rg.normal(0,.02))),np.arange(len(x)),x); x=loc(x,thap,"low") if thap else x; e=np.minimum(1,np.arange(len(x))/(vao*SR))*np.minimum(1,np.arange(len(x))[::-1]/(.02*SR)); a=int(max(0,t)*SR); x=(x*e)[:N-a]; F[a:a+len(x)]+=np.column_stack([x*min(1,1-pan),x*min(1,1+pan)])*k
    # gió thật, nối chồng mép, mạnh lên lúc Cót lạnh
    g=doc(O+"/tieng/wind-4.mp3"); g=loc(loc(g/np.sqrt((g**2).mean()),110,"high"),2600,"low"); L=len(g); m=int(1.5*SR); g2=g.copy(); w=np.zeros(N+L); i=0; f=np.linspace(0,1,m)
    e=np.ones(L); e[:m]=np.sin(f*np.pi/2); e[-m:]=np.cos(f*np.pi/2)
    while i<N: w[i:i+L]+=g*e; i+=L-m
    t=np.arange(N)/SR; S=lambda a,b:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); man=.018+.034*S(8.5,9.6)*(1-S(13.,14.))+.012*S(13.,14.)*(1-S(17.8,19.)); w1,w2=w[:N],np.roll(w,int(5.3*SR))[:N]; F+=np.column_stack([w1+.35*w2,w2*.9+.35*w1])*man[:,None]
    pa={"nt":.35,"cot":-.25}
    def run(a,b,fs,k,pan,hz,**q):
        u=a
        while u<b: dat(fs[rg.integers(len(fs))],u,k*rg.uniform(.45,1)*min(1,(u-a)/.3+.3,(b-u)/.4+.2),pan,rg.uniform(.92,1.12),**q); u+=1/hz*rg.uniform(.75,1.3)
    go=[f"impactWood_light_00{i}.mp3" for i in range(5)]; su=[f"porcelain-{i}.mp3" for i in (1,2,3)]; tu=[f"footstep_snow_00{i}.mp3" for i in range(5)]; va=[f"cloth{i}.mp3" for i in (1,2,3,4)]
    run(.0,6.5,go,.045,pa["nt"],9,thap=3200,den=.12); run(9.8,12.9,su,.050,pa["cot"],10,thap=5000,den=.09); run(13.1,18.4,su,.030,pa["cot"],10,thap=4500,den=.09)
    dat(tu[0],1.72,.22,pa["cot"]); dat(tu[1],2.05,.30,pa["cot"]); dat(tu[2],1.15,.12,pa["cot"])
    dat(va[0],3.15,.34,pa["cot"]); dat(va[2],3.6,.36,pa["cot"]); dat("clothBelt.mp3",4.15,.18,0,.8); dat(va[1],4.9,.32,.1); dat("foley-fabric-slide.flac",5.35,.30,.15,.8); dat(va[3],5.85,.42,.2); dat("foley-fabric-slide.flac",6.15,.34,.25,.9); dat(va[0],6.6,.22,.1)
    for u,i in ((7.72,3),(8.22,4)): dat(tu[i],u,.34,pa["nt"],1.12)
    for u in (9.75,10.05): dat(va[2],u,.16,pa["cot"])
    for u,i,k in ((14.48,1,.42),(16.62,2,.34),(16.99,3,.36)): dat(tu[i],u-.02,k,pa["nt"],.95); dat(tu[(i+2)%5],u-.34,k*.45,pa["nt"],1.1)
    dat(tu[0],17.68,.24,pa["cot"]); dat(va[1],19.05,.26,0); dat(va[3],20.5,.24,.1); dat("foley-fabric-slide.flac",21.0,.16,.1,.75)
    print("nhac",round(lufs(M),1),"tieng dong",round(lufs(F),1))
    y=M+F; y*=np.minimum(1,(dai-t)/.7)[:,None]*np.minimum(1,t/.05)[:,None]; y*=10**((-15-lufs(y))/20); y=np.where(abs(y)>.6,np.sign(y)*(.6+.28*np.tanh((abs(y)-.6)/.28)),y); print("lufs",round(float(lufs(y)),1),"dinh",round(float(abs(y).max()),2)); wavfile.write(ra,SR,(y*32767).astype(np.int16)); return M,F
if __name__=="__main__": tieng(sys.argv[1])
