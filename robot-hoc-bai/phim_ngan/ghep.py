"""Ghép truyện: khung hình + tuyết rơi + tối/sáng dần + âm thanh. python ghep.py <lanh|tan|am> thu_muc_khung ra.mp4 [buoc=2] [rong=720]"""
import sys,os,glob,subprocess,numpy as np,cv2; O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[O+"/giao_thua",O]
import lop_2d as l2,am_giao_thua as am; from scipy.io import wavfile; SR=am.SR; pi=np.pi; ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def tieng(ten,ra):
    if ten=="lanh": import am_that; am_that.tieng(ra); return            # bản tiếng thu thật
    if ten=="am": import am_am; am_am.tieng(ra); return
    dai={"lanh":24,"tan":27}[ten]; N=dai*SR; y=am.gio_mai(0,N)[:N]*1.0; rg=np.random.default_rng(3); T=lambda d:np.arange(int(d*SR))/SR
    def dat(z,t,k=1.,pan=0.): a=int(t*SR); e=min(N,a+len(z)); z=z[:e-a]*k; y[a:e]+=np.column_stack([z*(1-.6*max(0,pan)),z*(1+.6*min(0,pan))]) if z.ndim==1 else z
    # cot tiếng nhỏ: lách cách run, kin kít nhích, bật nhảy, chuông gỗ, servo, tuyết lún
    def lach(d,f=11): z=np.zeros(int(d*SR)); [z.__setitem__(slice(i,i+900),z[i:i+900]+np.sin(2*pi*rg.uniform(1500,2100)*T(900/SR))[:len(z[i:i+900])]*np.exp(-T(900/SR)*260)[:len(z[i:i+900])]*rg.uniform(.4,1)) for i in (np.arange(0,d-.03,1/f)*SR+rg.uniform(0,.02,len(np.arange(0,d-.03,1/f)))*SR).astype(int)]; return z*np.clip(np.minimum(T(d)/.15,(d-T(d))/.25),0,1)
    boing=lambda f=300,d=.5:(lambda t:np.sin(2*pi*np.cumsum(f*(1+.25*np.exp(-t*5)*np.sin(2*pi*12*t)))/SR)*np.exp(-t*8)*(1-np.exp(-t/.003)))(T(d))
    kit=lambda a=500,b=900,d=.22:(lambda t:(np.sin(2*pi*np.cumsum(a+(b-a)*t/d)/SR)+.3*np.sin(4*pi*np.cumsum(a+(b-a)*t/d)/SR))*np.sin(pi*t/d)**.8)(T(d))
    lun=lambda:(lambda t:am.loc(rg.standard_normal(len(t)),[220,1300],"band",1)*np.exp(-t/.05)*1.3+np.sin(2*pi*(120-90*np.minimum(1,t/.1)*.3)*t)*np.exp(-t/.05)*.8)(T(.4))
    servo=lambda d,a,b:(lambda t:(lambda p:(np.sin(p)+.35*np.sin(2*p)+.15*np.sin(3*p))*np.sin(pi*t/d)**.7)(2*pi*np.cumsum(a+(b-a)*t/d)/SR))(T(d))
    def not_(L,t0,k,d=1.8):
        for u,m in L: dat(am.piano(m,.8,d),t0+u,k)
    if ten=="lanh":
        dat(lach(6.6),0,.075,.4); dat(boing(420,.4),1.75,.09,-.3); dat(servo(.45,170,240),1.05,.035,-.3); dat(servo(.5,200,150),3.1,.035,-.3); dat(servo(1.1,160,120),4.8,.03); dat(lun(),6.0,.14,.3)
        for u in (7.72,8.22): dat(lun(),u,.10,.3); 
        dat(boing(520,.35),7.4,.07,.3); dat(boing(560,.35),7.9,.07,.3)
        t=T(5.); dat(am.loc(rg.standard_normal(len(t)),[260,900],"band",1)*np.sin(pi*t/5)**2*(1+.4*np.sin(2*pi*.8*t)),8.7,.05); dat(lach(9.0,13),9.7,.085,-.3)
        for u in (14.12,16.36,16.72): dat(kit(),u,.05,.3); dat(lun(),u+.34,.13,.3)
        dat(servo(.3,180,260),14.9,.04,-.3); dat(servo(.3,180,260),17.1,.04,-.3); dat(boing(380,.4),17.45,.08,-.3)
        not_([(0,57),(.0,64),(1.0,60),(2.0,62),(3.0,57)],4.2,.18); not_([(0,57),(1.2,56),(2.4,57)],9.6,.13); not_([(0,65),(.3,69),(.6,72),(1.2,76),(1.8,74),(2.4,72),(3.0,77),(3.0,65),(3.0,69),(3.6,81)],19.1,.24,2.6)
    else:
        for u in (1.0,1.45,1.95,2.45): dat(lun(),u,.15,.3)
        dat(servo(.6,150,220),.35,.035,-.2); dat(boing(400,.4),3.0,.08,-.2); dat(boing(520,.4),3.05,.05,.3); dat(servo(.9,220,150),3.75,.035,-.2); dat(kit(900,700,.10),4.72,.05); t=T(.25); dat(np.sin(2*pi*1250*t)*np.exp(-t*22),4.72,.05); dat(servo(1.0,200,90),6.5,.03,-.2)
        for u in np.sort(rg.uniform(8.8,12.6,26)): t=T(.09); dat(np.sin(2*pi*np.cumsum(rg.uniform(700,1200)*(1+1.4*t/.09))/SR)*np.exp(-t*40)*(1-np.exp(-t/.002)),u,.04*rg.uniform(.4,1),.3)
        dat(lun(),12.2,.10,.3); dat(servo(.35,110,240),13.55,.04,-.2); dat(boing(460,.45),14.0,.10,-.2); dat(servo(.25,200,260),14.5,.03); dat(servo(.25,260,200),15.2,.03); dat(servo(1.0,190,95),16.0,.04)
        dat(servo(.35,110,240),19.4,.04); dat(servo(.5,170,230),20.3,.035); dat(boing(330,.6),21.45,.10,-.2); t=T(1.4); dat(np.sin(2*pi*(62-14*t/1.4)*t)*np.sin(pi*t/1.4),23.2,.13,.3)
        for u in (24.55,25.05,25.55): dat(lun(),u,.14)
        dat(boing(480,.4),26.0,.08,-.2); dat(boing(560,.4),26.4,.08,-.2)
        not_([(0,65),(.5,69),(1.,72),(1.5,69),(2.0,74),(2.6,72)],.3,.17); not_([(0,62),(.8,65),(1.6,69),(2.6,67)],3.9,.17); not_([(0,69),(1.2,67),(2.4,65),(3.6,62)],8.6,.14,2.4); not_([(0,57),(1.1,56),(2.2,53)],14.9,.19,2.8); not_([(0,48),(0,55)],19.6,.14,2.); not_([(0,60),(.25,64),(.5,67),(1.0,72),(1.6,76),(2.6,77),(3.1,74),(3.6,79),(4.4,84),(4.4,72),(4.4,64)],21.6,.24,2.6)
        y*=(1-.75*ss(np.arange(N)/SR,17.2,17.8)*(1-ss(np.arange(N)/SR,18.,18.8)))[:,None]
    y*=np.clip((dai-np.arange(N)/SR)/.6,0,1)[:,None]; y*=10**((-15-am.lufs(y))/20); y=np.where(abs(y)>.6,np.sign(y)*(.6+.28*np.tanh((abs(y)-.6)/.28)),y); print(ten,"lufs",round(float(am.lufs(y)),1),"dinh",round(float(abs(y).max()),2)); wavfile.write(ra,SR,(y*32767).astype(np.int16))
if __name__=="__main__":
    ten,thu,ra=sys.argv[1:4]; b=int(next((x[5:] for x in sys.argv if x.startswith("buoc=")),2)); F=sorted(glob.glob(thu+"/*.png")); h,w=cv2.imread(F[0]).shape[:2]; rong=int(next((x[5:] for x in sys.argv if x.startswith("rong=")),720)); k=rong/w if w<rong else 1; W,H=round(w*k)//2*2,round(h*k)//2*2; tieng(ten,ra+".wav")
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(24/b),"-i","-","-i",ra+".wav","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",ra],stdin=-1)
    for f in F:
        n=int(f[-8:-4]); t=n/24; a=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; g=1.
        if ten=="lanh": g=1+1.3*float(ss(t,8.8,9.6)*(1-ss(t,18.6,19.)))
        elif ten=="am": g=1+1.3*float(ss(t,30.2,32.2)*(1-ss(t,49.2,51.7)))
        else: g=1+1.6*float(ss(t,14.8,16.8))*(t<18); g=.7 if t>=18 else g
        l2.tuyet(a,t*(1.0),hat=5,manh=min(1.5,.8*g),co=.8,tai_cho=True)
        if g>1.05: l2.tuyet(a,t*1.7+30,hat=9,manh=min(1.,(g-1)*.8),co=1.0,tai_cho=True)
        if ten=="tan": a*=1-float(ss(t,17.1,17.8)*(1-ss(t,18.0,18.7)))
        p.stdin.write((np.clip(a,0,1)*255+.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.remove(ra+".wav"); print("xong",ra,len(F))
