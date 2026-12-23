"""Nhạc nền mùa đông để học, tự soạn và tự tổng hợp (không mẫu có bản quyền), nối vòng được. python nhac_nen.py ra.wav"""
import sys,numpy as np; from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt; from scipy.io import wavfile
SR=44100; BPM=70; BT=60/BPM; BARS=54; N=int(BARS*4*BT*SR); rg=np.random.default_rng(12); TL=int(6*SR); dry=np.zeros((N+TL,2)); wet=np.zeros((N+TL,2)); hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2): return sosfilt(butter(o,f,"low",fs=SR,output="sos"),x,axis=0)
def put(x,t,pan=0.,g=1.,rev=.35):
    i=int(max(0,t)*SR); x=x[:len(dry)-i]; st=np.column_stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)])*g; dry[i:i+len(x)]+=st; wet[i:i+len(x)]+=st*rev
C={}
def piano(m,v,d):          # piano nỉ: ít âm bồi cao, có tiếng búa mềm
    key=(m,round(v,1),round(d*4)); 
    if key in C: return C[key]
    f=hz(m); L=int(min(5.,d+2.2)*SR); t=np.arange(L)/SR; x=np.zeros(L); base=.55+.032*(m-40)*.6
    for n in range(1,11):
        fn=f*n*np.sqrt(1+.00035*n*n); 
        if fn>7500: break
        a=np.exp(-(n-1)*(1.05-.42*v))*(1 if n!=2 else .8)
        for det,p in ((-.35,0),(.35,1.3)): x+=.5*a*np.sin(2*np.pi*(fn+det*.4)*t+p*n)*(.7*np.exp(-t*base*(1+.35*n))+.3*np.exp(-t*base*.35*(1+.3*n)))
    x*=1-np.exp(-t/.006); x+=lp(rg.standard_normal(L),420)*np.exp(-t/.022)*.35*v; rel=np.clip(1-(t-d-.25)/1.6,0,1)**2; C[key]=x*rel*v*.30; return C[key]
def bell(m,v):
    f=hz(m); t=np.arange(int(2.6*SR))/SR; return v*.16*(np.sin(2*np.pi*f*t)*np.exp(-t*2.1)+.22*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*6)+.10*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*14))*(1-np.exp(-t/.002))
def pad(ms,d,v):
    L=int((d+1.6)*SR); t=np.arange(L)/SR; o=np.zeros((L,2)); env=np.clip(t/1.5,0,1)**1.5*np.clip((d+1.6-t)/1.7,0,1)**1.3
    for m in ms:
        for c in (0,1):
            for det in (-3.5,3.): 
                f=hz(m)*2**(det*(1+.3*c)/1200)
                for n in range(1,6): o[:,c]+=np.sin(2*np.pi*f*n*t+rg.uniform(0,6.28)+.15*np.sin(2*np.pi*.21*t+c))*(.55**n)
    return o*env[:,None]*v*.013
ch={"D":(38,[57,61,64,66]),"Bm":(35,[57,62,64,66]),"G":(43,[59,62,66,69]),"A":(45,[59,62,64,69]),"F#m":(42,[57,61,64,69]),"Em":(40,[55,59,62,66]),"Gm":(43,[58,62,64,69]),"As":(45,[55,59,62,64])}
A=["D","Bm","G","A","D","F#m","G","Gm"]; B=["Em","As","F#m","Bm","Em","Gm","D","As"]
MA=[[(78,0,1.5),(81,1.5,.5),(76,2,2)],[(74,0,1),(76,1,.5),(78,1.5,2.5)],[(74,0,1.5),(71,1.5,.5),(69,2,2)],[(71,0,1),(73,1,1),(76,2,2)],[(78,0,1.5),(81,1.5,.5),(83,2,1),(81,3,1)],[(76,0,1.5),(73,1.5,.5),(69,2,2)],[(71,0,1),(74,1,1),(78,2,1),(76,3,1)],[(74,0,3.5)]]
MB=[[(79,0,2),(78,2,1),(76,3,1)],[(74,0,1.5),(76,1.5,.5),(74,2,2)],[(76,0,1),(73,1,1),(69,2,2)],[(74,0,1),(78,1,1),(81,2,2)],[(83,0,1.5),(81,1.5,.5),(79,2,1),(78,3,1)],[(76,0,2),(74,2,1),(70,3,1)],[(69,0,1),(74,1,1),(78,2,2)],[(76,0,4)]]
form=[("intro",A[:4],None)]+[("A",A,MA),("A2",A,MA),("B",B,MB),("A3",A,MA),("cau",["Em","F#m","G","Gm","D","As"],None),("A4",A,MA),("ket",["G","Gm","D","As"],None)]
bar=0
for name,cs,mel in form:
    for i,c in enumerate(cs):
        t0=bar*4*BT; r,vo=ch[c]; hv=lambda b:t0+b*BT+(BT*.06 if (b*2)%2==1 else 0)+rg.normal(0,.009); soft=.55 if name in("intro","cau","ket") else .70
        put(piano(r,soft*.62,3.4*BT),hv(0),-.15); 
        if name not in("intro",): put(piano(r+7 if c not in("Bm",) else r+12,soft*.42,1.8*BT),hv(2),-.15)
        pat=[(.5,0),(1,1),(1.5,2),(2.5,3),(3,2),(3.5,1)] if name!="cau" else [(1,1),(2,3),(3,2)]
        if (i+bar)%4==3: pat=[(.5,0),(1,2),(2,3),(3,1)]
        for b,k in pat: put(piano(vo[k],soft*rg.uniform(.42,.62),BT*1.3),hv(b),rg.uniform(-.3,.0))
        p=pad([r+12]+vo[:3],4*BT,.62 if name in("intro","ket") else .85); j=int(t0*SR); n_=min(len(p),len(dry)-j); dry[j:j+n_]+=p[:n_]*.8; wet[j:j+n_]+=p[:n_]*.5
        if mel:
            for m,b,d in mel[i]:
                if name=="A2": put(bell(m+12,.62),hv(b),.35,rev=.8); put(piano(m,.42,d*BT),hv(b)+.012,.1)
                elif name=="A4" and i>=4: put(piano(m,.85,d*BT),hv(b),.12,1.3); put(bell(m+12,.34),hv(b)+.02,.4,rev=.8)
                else: put(piano(m,.95 if name!="A3" else .85,d*BT),hv(b),.12,1.35,.5)
            if name in("A3","B") and i%2==1: put(bell(vo[2]+24,.30),hv(3),.5,rev=1.); put(bell(vo[3]+24,.24),hv(3.5),-.5,rev=1.)
        elif i%2==0 or name=="cau":
            for q,(b,k) in enumerate(((1.5,3),(2.5,2))): put(bell(vo[k]+24,.32),hv(b),.45*(-1)**q,rev=1.1)
        if name in("A","A2","B","A3","A4"):      # trống chổi thật nhẹ
            tt=np.arange(int(.35*SR))/SR; kk=np.sin(2*np.pi*(46*tt+22*(1-np.exp(-tt*30))/30*2))*np.exp(-tt*13)*(1-np.exp(-tt/.004)); 
            for b,g in ((0,.24),(2.5,.13)): put(kk,hv(b),0,g,.05)
            for b in np.arange(0,4,.5): L=int(.16*SR); e=np.arange(L)/SR; x=sosfilt(butter(2,[2600,6500],"band",fs=SR,output="sos"),rg.standard_normal(L))*np.exp(-e/.035)*(1-np.exp(-e/.010)); put(x,hv(b),.25,(.030 if b%2!=1 else .060)*rg.uniform(.7,1.1),.25)
        bar+=1
L=int(3.6*SR); e=np.arange(L)/SR; ir=np.column_stack([lp(rg.standard_normal(L),4200)*np.exp(-e*1.75)*(1-np.exp(-e/.012)) for _ in (0,1)]); ir/=np.sqrt((ir**2).sum(0)); w=np.column_stack([fftconvolve(wet[:,c],ir[:,c])[:N+TL] for c in (0,1)]); mix=dry+w*.55
o=mix[:N].copy(); o[:TL]+=mix[N:N+TL]                      # đuôi vang gập về đầu: nối vòng không hở
o=sosfiltfilt(butter(1,7800,"low",fs=SR,output="sos"),o,axis=0); o=sosfiltfilt(butter(2,48,"high",fs=SR,output="sos"),o,axis=0); o/=np.abs(o).max(); o=np.tanh(o*1.5)/np.tanh(1.5)*.80; wavfile.write(sys.argv[1],SR,(o*32767).astype(np.int16)); print("dai",round(N/SR,1),"giay | RMS dB",round(20*np.log10(np.sqrt((o**2).mean())),1),"| cho noi",np.abs(o[0]-o[-1]).max().round(4),"| buoc nhay lon nhat",np.abs(np.diff(o[:,0])).max().round(3))
