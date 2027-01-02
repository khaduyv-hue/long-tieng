"""Âm thanh phim "Cà phê": nhạc cụ thu mẫu + tiếng thu thật.  python am_phim.py ra.wav"""
import sys,os,numpy as np; G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G+"/../robot-hoc-bai/phim_ngan"); from scipy.io import wavfile
import am_that as A; from am_that import doc,loc,lufs,SR,O; DAI=16
def bai(n,hop):
    for i,(b,c) in enumerate(((48,64),(43,64),(48,64),(43,65),(48,64))): n("pizz",.1+i*.5,b,.2,62); n("pizz",.35+i*.5,c,.15,48)
    for t,m in ((.1,76),(.6,79),(.85,77),(1.1,76),(1.6,72),(2.1,74)): n("cla",t,m,.28,56)
    hop("pizz",3.05,(54,55,61),.3,100)                                             # đổ!
    hop("rung",3.3,(74,75),1.2,44)
    for t,m in ((4.75,48),(5.0,49),(5.65,48),(5.9,47)): n("pizz",t,m,.2,58)         # ngó trái, ngó phải
    for i in range(13): n("cel",7.5+i*.115,72+[0,2,4,7,9,12,14,16,19,21,24,26,28][i],.3,56)
    hop("harp",6.9,(60,64,67,72),.6,54,.06); hop("day",9.1,(60,64,67,72),1.2,60); n("cello",9.1,36,1.2,64); hop("glo",9.15,(84,88),.8,60)
    for t,m in ((9.5,72),(10.0,74)): n("cla",t,m,.3,62)
    for i,t in enumerate((12.0,12.45)): n("bas",t,(41,36)[i],.35,62)
    for i in range(6): n("pizz",13.35+i*.27,(48,55)[i%2],.15,54)
    for t,m,d in ((14.95,67,.25),(15.2,64,.25),(15.45,60,.5)): n("cla",t,m-12,d,62)
N=DAI*SR; M=A.nhac(DAI,bai); M=M[:N]*10**((-20-lufs(M))/20); F=np.zeros((N,2)); rg=np.random.default_rng(2); C={}
def dat(f,u,k,pan=.1,toc=1.,thap=None,den=None):
    if f not in C: x=doc(f"{O}/tieng/{f}"); C[f]=x/abs(x).max()
    x=C[f][:None if den is None else int(den*SR)]; x=np.interp(np.arange(0,len(x)-1,toc),np.arange(len(x)),x); x=loc(x,thap,"low") if thap else x; a=int(u*SR); x=x[:N-a].copy(); r=min(len(x),int(.02*SR)); x[-r:]*=np.linspace(1,0,r); F[a:a+len(x)]+=np.column_stack([x*(1-pan),x*(1+pan)])*k
W=[f"impactWood_light_00{i}.mp3" for i in range(5)]
dat("porcelain-1.mp3",2.78,.3); dat("porcelain-2.mp3",3.05,.5,.1,.9); dat(W[0],3.05,.4,.1,1.1)
for i in range(13): dat(W[i%5],3.38+i*.05,.16+.06*rg.random(),.2,1.9+.5*rg.random(),den=.16); dat("click1.mp3",7.45+i*.115+.34,.28,.15,1.2+.05*i,den=.1)
for t in (4.62,5.5): dat("cloth1.mp3",t,.12)
dat("porcelain-3.mp3",7.33,.35); 
for t in (9.72,10.2): dat("click1.mp3",t,.35,-.1,.8)
dat("click1.mp3",10.48,.9,-.1,.6); dat(W[1],11.0,.95,.2,.7); dat(W[2],11.35,.6,.2,.75); dat(W[3],11.6,.25,.2,.8)
for i in range(6): dat("click1.mp3",13.5+i*.26,.25,-.2,.9+.1*(i%2))
y=M+F*.9; t=np.arange(N)/SR; y*=np.minimum(1,(DAI-t)/.4)[:,None]; y*=10**((-15-lufs(y))/20); y=np.where(abs(y)>.6,np.sign(y)*(.6+.28*np.tanh((abs(y)-.6)/.28)),y); print("lufs",round(float(lufs(y)),1),"dinh",round(float(abs(y).max()),2)); wavfile.write(sys.argv[1],SR,(y*32767).astype(np.int16))
