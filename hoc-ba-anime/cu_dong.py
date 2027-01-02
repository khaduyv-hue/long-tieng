"""Cho ảnh anime cử động: python cu_dong.py goc.png thu_muc_ra [phần] [tổng phần] [chỉ khung a,b,c]"""
import sys,os,math,numpy as np,cv2
SRC,OUT=sys.argv[1:3]; PI,PN=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,1); ONLY=[int(i) for i in sys.argv[5].split(",")] if len(sys.argv)>5 else None
os.makedirs(OUT,exist_ok=True); cv2.setNumThreads(1); W,H=1920,1080; FPS,T=24,240; a=cv2.imread(SRC); k=W/a.shape[1]; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0)
P=lambda pts:np.round(np.array(pts,float)*k).astype(np.int32); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X,Y=xx/k,yy/k; ss=lambda x,p,q:(lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1)); NIB=np.array([569.5,646.])
# ---- tách tay + bút
poly=P([(523,487),(530,483),(537,488),(544,493),(550,530),(549,540),(560,543),(566,539),(574,531),(585,526),(595,523),(610,508),(618,503),(622,497),(629,494),(630,487),(633,482),(645,473),(651,467),(657,456),(666,445),(670,431),(672,420),(682,410),(690,397),(735,420),(745,480),(753,499),(740,511),(727,527),(709,545),(705,560),(699,573),(687,577),(675,592),(655,599),(640,604),(620,608),(604,606),(596,613),(583,616),(573,612),(571,618),(565,617),(571,647),(567,644),(556,628),(545,631),(535,634),(520,634),(507,630),(500,620),(498,608),(495,592),(498,578),(499,565),(512,555),(514,543),(521,540),(533,540)])
m0=np.zeros((H,W),np.uint8); cv2.fillPoly(m0,[poly],255); el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); gc=np.full((H,W),cv2.GC_BGD,np.uint8); gc[cv2.dilate(m0,el(5))>0]=cv2.GC_PR_BGD; gc[m0>0]=cv2.GC_PR_FGD; gc[cv2.erode(m0,el(4))>0]=cv2.GC_FGD; x0,y0,x1,y1=600,540,1140,980; g=gc[y0:y1,x0:x1].copy(); cv2.grabCut(a[y0:y1,x0:x1],g,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); m=m0.copy(); m[y0:y1,x0:x1]=np.where((g==1)|(g==3),255,0); m=cv2.morphologyEx(cv2.bitwise_or(m,cv2.erode(m0,el(2))),cv2.MORPH_OPEN,el(1)); al=cv2.GaussianBlur(m,(0,0),.9).astype(np.float32)/255
wa=1-ss((X-600)*.87-(Y-570)*.5,0.,135.)
hole=cv2.dilate(m,el(4)); hole[wa<.004]=0; hole[(wa<.30)&(Y<X*-.35+722)&(cv2.erode(m,el(11))>0)]=0; r=slice(int(385*k),int(680*k)); c=slice(int(460*k),int(760*k)); bg=a.copy()
desk=np.array([(440,539.5),(514,553),(600,568),(685,583),(760,596)]); page=np.array([(440,645),(470,633),(500,621.5),(535,613),(575,608),(620,605.5),(650,604),(680,607),(706,627)])      # mép bàn, mép vở bị tay che
yd=np.interp(X,desk[:,0],desk[:,1]); yp=np.interp(X,page[:,0],page[:,1]); reg=[(Y<yd)&(X<566),(Y<yd)&(X>=566),(Y>=yd)&(Y<yp),(Y>=yp)]
light=(a.astype(int).sum(2)>520)&(X>560)
for q in reg:
    bad=((~q)|(hole>0)|(light&(Y<yp)))[r,c].astype(np.uint8)*255; bad=cv2.dilate(bad,el(2)); im_=cv2.inpaint(cv2.resize(a[r,c],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(bad,None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA); im_=cv2.resize(im_,(bad.shape[1],bad.shape[0]),interpolation=cv2.INTER_CUBIC); w_=q[r,c]&(hole[r,c]>0); sub=bg[r,c]; sub[w_]=im_[w_]; bg[r,c]=sub
pz=reg[3]&(X>560)&(X<668)&(Y<yp+34-(X-560)*.10); hole[pz]=255; paper=reg[3]&(hole>0)&(X<705); cream=np.array([206,228,238.]); q=cv2.GaussianBlur((paper).astype(np.float32),(0,0),2)[...,None]*reg[3][...,None]*.85; bg=(bg*(1-q)+cream*q); ov=bg.copy().astype(np.uint8); pl=lambda p,co,th:cv2.polylines(ov,[np.round(np.array(p)*k*16).astype(np.int32)],False,co,th,cv2.LINE_AA,4)
for n_ in range(1,9): xs=np.linspace(478,700,40); ys_=np.interp(xs,page[:,0],page[:,1])+n_*5.6; pl(np.column_stack([xs,ys_]),(172,190,200),1)
pl(np.column_stack([np.linspace(566,566,2),[440,561]]),(38,46,62),3); xs=np.linspace(445,755,60); pl(np.column_stack([xs,np.interp(xs,desk[:,0],desk[:,1])]),(34,46,66),3); xs=np.linspace(445,705,80); yc_=np.interp(xs,page[:,0],page[:,1]); yc_[1:-1]=(yc_[:-2]+2*yc_[1:-1]+yc_[2:])/4; pl(np.column_stack([xs,yc_]),(48,58,74),2)
hs=cv2.GaussianBlur(hole,(0,0),1.)[...,None]/255.; bg=np.clip(a*(1-hs)+cv2.GaussianBlur(ov,(0,0),.7)*hs,0,255).astype(np.uint8)
grd=((Y>yd)).astype(np.float32); shm=cv2.GaussianBlur(cv2.warpAffine(al,np.float32([[1,0,10],[0,1,13]]),(W,H)),(0,0),7)*.26
wf=np.exp(-np.hypot(X-NIB[0],Y-NIB[1])/75)
# ---- nét chữ: nhân vật nhìn ngược với mình nên viết từ phải qua trái của khung hình
rng=np.random.default_rng(7); D=np.array([-1,-.27]); base=np.array([30.,8.]); TW=int(7.4*FPS); pos=np.zeros((T,2)); wig=np.zeros((T,2)); down=np.zeros(T,bool); L=58.; words=[9,7,11,6,10]; t0=0; frm=sum(words)+4*(len(words)-1); fpu=TW/(frm+0.); cur=0.
for wi,wl in enumerate(words):
    n=int(wl*fpu); 
    for i in range(n): f=t0+i; pos[f]=base+D*(cur+wl*i/n)*L/frm; down[f]=True
    cur+=wl; t0+=n; n=int(4*fpu) if wi<len(words)-1 else 0
    for i in range(n): f=t0+i; e=ss(i/n,0,1); pos[f]=base+D*(cur+4*e)*L/frm; wig[f]=(0,-2.6*math.sin(math.pi*i/n))
    cur+=4 if n else 0; t0+=n
endp=pos[t0-1].copy()
for f in range(t0,T): u=(f-t0)/(T-t0); e=ss(u,.25,.95); pos[f]=endp+(pos[0]-endp)*e; wig[f]=(0,-6*math.sin(math.pi*min(1,u))**.8)
SUB=6; fine=[]
for f in range(T):
    if not down[f]: continue
    for q in range(SUB):
        t=(f+q/SUB)/FPS; nx=pos[min(f+1,T-1)] if down[min(f+1,T-1)] else pos[f]; b=pos[f]+(nx-pos[f])*q/SUB; am=.75+.45*math.sin(2.1*t+1)*math.sin(.9*t); fine.append((f,q,b+np.array([1.0*math.cos(2*math.pi*1.75*t),1.8*am*math.sin(2*math.pi*1.75*t+.6*math.sin(5*t))])))
        if q==0: wig[f]=fine[-1][2]-pos[f]
def ink(img,f):
    fade=1-ss(f,T-38,T-8); y0,y1,x0,x1=int(615*k),int(675*k),int(510*k),int(650*k); lay=np.zeros(((y1-y0)*3,(x1-x0)*3),np.uint8); pr=None
    for ff,q,p in fine:
        if ff>f: break
        pt=np.round(((NIB+p)*k-(x0,y0))*48).astype(int)
        if pr is not None and ff-pr[0]<=1: cv2.line(lay,tuple(map(int,pr[1])),tuple(map(int,pt)),255,4,cv2.LINE_AA,4)
        pr=(ff,pt)
    q=cv2.resize(lay,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)[...,None]/255.*.85*fade; img[y0:y1,x0:x1]=(img[y0:y1,x0:x1]*(1-q)+np.array([72,62,66])*q).astype(np.uint8)
# ---- chớp mắt
def spl(p,n=30):
    p=np.array(p,float); t=np.linspace(0,1,len(p)); return np.column_stack([np.polyval(np.polyfit(t,p[:,i],min(3,len(p)-1)),np.linspace(0,1,n)) for i in (0,1)])
EY=[(spl([(809.5,229),(818,222),(831,220.5),(848,223)]),spl([(810.5,230.5),(820,234.6),(833,235.2),(847,227.5)]),spl([(808.5,229),(816,219.6),(832,218.4),(846.5,221.3)])),(spl([(749,233.5),(755,230.5),(765,230),(772,235)]),spl([(750,236),(757,240.6),(765,242),(772,239.5)]),spl([(748,232.5),(754,228.6),(765,228.0),(772.5,232.5)]))]
SK=[tuple(int(v) for v in np.median(a[int(y*k)-4:int(y*k)+5,int(x*k)-4:int(x*k)+5].reshape(-1,3),0)) for x,y in ((828,246),(762,250))]
def blink(img,c):
    if c<.03: return img
    o=img.copy(); r=slice(int(212*k),int(252*k)); cc=slice(int(742*k),int(856*k))
    for (op,cl,tp),sk in zip(EY,SK):
        lid=op+(cl-op)*c; Q=lambda z:np.round(z*k*16).astype(np.int32); cv2.fillPoly(o,[Q(np.vstack([tp,lid[::-1]]))],sk,cv2.LINE_AA,4); n=len(lid)
        for i in range(n-1): cv2.line(o,tuple(map(int,Q(lid[i]))),tuple(map(int,Q(lid[i+1]))),(40,36,46),int(round(1.6+1.5*math.sin(math.pi*min(1,(i+4)/(n+2))))),cv2.LINE_AA,4)
    return o
def bl(f):
    c=0
    for b in (52,171): 
        d=f-b; c=max(c,ss(d,-1,3)*(1-ss(d,4,9)))
    return float(c)
# ---- thở, đầu cử động nhẹ
def soft(pts,s): z=np.zeros((H,W),np.float32); cv2.fillPoly(z,[P(pts)],1.); return cv2.GaussianBlur(cv2.resize(z,(480,270),interpolation=cv2.INTER_AREA),(0,0),s) 
up=lambda z:cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC)
wt=up(soft([(735,330),(840,290),(960,290),(1070,340),(1110,470),(1060,560),(900,580),(790,560),(745,430)],7)); wh=up(soft([(715,110),(790,50),(900,55),(945,140),(930,215),(905,300),(830,325),(770,290),(730,240),(705,190)],5)); hair=wh*ss(-Y,-215,-90)
# ---- mưa trên kính
pan=np.zeros((H,W),np.uint8)
for q in ([(82,0),(264,0),(264,122),(82,104)],[(279,0),(430,0),(430,138),(279,122)],[(90,138),(274,152),(274,462),(90,480)],[(290,154),(438,166),(438,430),(290,452)],[(1146,0),(1262,0),(1262,160),(1146,166)],[(1276,0),(1344,0),(1344,157),(1276,160)],[(1135,190),(1262,186),(1262,392),(1132,386)],[(1278,186),(1344,184),(1344,396),(1278,393)]): cv2.fillPoly(pan,[P(q)],255)
oc=np.zeros((H,W),np.uint8)
for q in ([(146,300),(190,300),(215,262),(330,258),(372,290),(390,322),(300,355),(245,362),(240,455),(228,455),(228,368),(190,370),(172,330),(150,322)],[(130,330),(165,318),(160,370),(190,440),(200,500),(165,500),(130,400)],[(383,380),(400,352),(430,340),(455,345),(478,372),(470,460),(400,460)]): cv2.fillPoly(oc,[P(q)],255)
pan=cv2.erode(pan,el(4)); pan[cv2.dilate(oc,el(5))>0]=0; pm=cv2.GaussianBlur(pan,(0,0),1.5).astype(np.float32)/255; r2=np.random.default_rng(3); st=[(r2.uniform(0,W),r2.uniform(0,1),int(r2.integers(9,16)),r2.uniform(18,46),r2.uniform(.10,.26)) for _ in range(430)]; dr=[(r2.uniform(85,436) if i%5<3 else r2.uniform(1137,1342),r2.uniform(0,1),r2.uniform(1.3,2.4),r2.uniform(150,330),r2.uniform(0,6.28),r2.uniform(0,300)) for i in range(34)]
def rain(img,f):
    s=np.zeros((H,W),np.float32); lx=np.zeros((H,W),np.float32); u=f/T
    for x,ph,n,l,o in st: y=((ph+u*n)%1)*(H*.75+80)-60; cv2.line(s,(int(x-y*.05),int(y)),(int(x-(y+l)*.05),int(y+l)),o,1,cv2.LINE_AA)
    for x,ph,rr,ln,p2,ys in dr:
        q=(ph+u)%1; e=q+.045*math.sin(2*math.pi*3*q+p2)-.045*math.sin(p2); vis=min(1,q*8)*min(1,(1-q)*8); y=ys+e*ln; xx_=x+1.6*math.sin(y*.05+p2); tr=[(int((x+1.6*math.sin(yy_*.05+p2))*k),int(yy_*k)) for yy_ in np.linspace(max(ys,y-55),y,12)]
        for i in range(11): cv2.line(s,tr[i],tr[i+1],.20*vis*(i/11),2,cv2.LINE_AA)
        c_=(int(xx_*k),int(y*k)); cv2.ellipse(s,c_,(int(rr*k*.8),int(rr*k*1.25)),0,0,360,.34*vis,-1,cv2.LINE_AA); cv2.circle(s,(c_[0]-1,c_[1]-2),1,.95*vis,-1,cv2.LINE_AA)
    s=(s*pm)[...,None]; return img*(1-s)+np.array([235,215,196],np.float32)*s
# ---- khói cà phê
def steam(img,f):
    u=f/T; z=np.zeros((160,120),np.float32); 
    for i in range(26):
        q=(i/26+u*2)%1; y=150-q*140; x=60+(4+15*q)*math.sin(2*math.pi*(1.1*q-u*1)+i%2*1.4)*(1 if i%2 else -.8); cv2.circle(z,(int(x*8),int(y*8)),int((5+11*q)*8),float(math.sin(math.pi*q)**1.2*.5),-1,cv2.LINE_AA,3) if False else z.__iadd__(math.sin(math.pi*q)**1.3*.085*np.exp(-((GX-x)**2+(GY-y)**2)/(2*(4+8*q)**2)))
    z=cv2.resize(z,(240,320),interpolation=cv2.INTER_CUBIC); x0=int(378*k)-120; y0=int(545*k)-308; q=np.clip(z,0,.4)[...,None]; img[y0:y0+320,x0:x0+240]=img[y0:y0+320,x0:x0+240]*(1-q)+np.array([232,240,248],np.float32)*q
GY,GX=np.mgrid[0:160,0:120].astype(np.float32); lamp=np.exp(-(((X-300)/230)**2+((Y-370)/190)**2)); wall=np.exp(-(((X-960)/120)**2+((Y-90)/110)**2))
rm=lambda i,x,y,*z,**q:cv2.remap(i,np.asarray(x,np.float32),np.asarray(y,np.float32),*z,**q)
for f in (ONLY or range(PI,T,PN)):
    u=2*math.pi*f/T; im=bg.copy(); ink(im,f); d=pos[f]; wg=wig[f]; q=cv2.warpAffine(shm,np.float32([[1,0,d[0]*k],[0,1,d[1]*k]]),(W,H))*grd*(wa>.05); im=(im*(1-q[...,None]*np.array([.75,.95,1.]))).astype(np.uint8); dx=(wa*d[0]+wf*wa*wg[0])*k; dy=(wa*d[1]+wf*wa*wg[1])*k
    lay=rm(a,xx-dx,yy-dy,cv2.INTER_CUBIC); la=rm(al,xx-dx,yy-dy,cv2.INTER_LINEAR)[...,None]; im=(im*(1-la)+lay*la).astype(np.uint8); im=blink(im,bl(f))
    br=math.sin(2*u*1.0); hx=1.5*math.sin(u+.6)+.4*d[0]/30; hy=1.3*math.sin(u*1+2.0)+.7*br; rot=math.radians(.35)*math.sin(u+1.2)
    sx=wh*(hx-rot*(Y-300))+hair*.8*np.sin(2*u+Y*.06+X*.03); sy=wt*(-1.5*br)+wh*(hy+rot*(X-850)); im=rm(im,xx-sx*k,yy-sy*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    im=rain(im,f); steam(im,f); fl=.030*math.sin(3*u)+.022*math.sin(7*u+1)+.015*math.sin(11*u+2); im*=(1+fl*lamp+.02*math.sin(5*u)*wall)[...,None]; cv2.imwrite(f"{OUT}/{f:04d}.png",np.clip(im,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
if PI==0: cv2.imwrite(OUT+"_nen.png",bg); cv2.imwrite(OUT+"_mask.png",np.dstack([m,pan,m0]))
