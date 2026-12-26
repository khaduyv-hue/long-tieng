"""Đoạn mở đầu: Cót nhắn vài câu bằng bong bóng chat. python intro.py THU ra.mp4 | THU anh ra.png giây,giây"""
import sys,subprocess,numpy as np,cv2; from PIL import Image,ImageDraw
import ghep_dai as g, dong_ho as D
W,H,FPS=g.W,g.H,24
CANH=[(0,15,"TUYET"),(15,23,"N_vaytay"),(23,31,"N_daycot"),(31,47,"H1"),(47,56,"H2")]; DAI=56
# (hiện, tắt, lời). Có 0.9 giây "..." trước khi ra chữ
LOI=[(1.5,7.6,["It's snowing outside,","and the whole village is quiet."]),(8.2,14.6,["A good time to sit down","and study together."]),
(15.6,22.6,["Hi, I'm Cott!","I'm tiny, but I study hard."]),(23.6,30.6,["One moment, please.","Let me wind myself up first."]),
(31.6,38.8,["Today: 2 hours, 4 rounds.","25 minutes of focus,","then a 5-minute break."]),(39.4,46.4,["Put your phone away, get","some water, open your book."]),(47.2,55.2,["You don't have to finish it all.","Just start with one small thing.","Ready? Let's begin!"])]
NAU=(74,52,42); GIAY=(255,248,234)
av=Image.open(f"{g.G}/kenh/avatar.png").convert("RGB"); w,h=av.size; av=av.crop((int(w*.15),int(h*.17),int(w*.85),int(h*.87))).resize((160,160),Image.LANCZOS)
mk=Image.new("L",(640,640),0); ImageDraw.Draw(mk).ellipse([0,0,639,639],fill=255); mk=mk.resize((160,160),Image.LANCZOS)
RX,RY,RW,RH=60,640,960,400
def bong(t):
    for a,b,L in LOI:
        if a<=t<b: break
    else: return None
    u=t-a; z=g.em(u/.35)*g.em((b-t)/.4); cho=u<.9; S=g.S; im=Image.new("RGBA",(RW*S,RH*S),(0,0,0,0)); d=ImageDraw.Draw(im); f=D.F("Nunito",27,700); lh=54*S; day=RH*S-30*S; x0=118*S
    if cho: bw,bh=130*S,76*S
    else:
        q=g.em((u-.9)/.25); tw=max(d.textlength(s,font=f) for s in L)+68*S; th=lh*len(L)+44*S; bw=130*S+(tw-130*S)*q; bh=76*S+(th-76*S)*q
    y0=day-bh+(1-z)*24*S; y1=y0+bh
    d.polygon([(x0+8*S,y1-52*S),(x0-20*S,y1-4*S),(x0+44*S,y1-14*S)],fill=GIAY+(255,)); d.rounded_rectangle([x0,y0,x0+bw,y1],34*S,fill=GIAY+(255,))
    if cho:
        for i in range(3): p=.5+.5*np.sin(2*np.pi*(u*1.6-i*.16)); r=8*S; cx,cy=x0+(35+30*i)*S,y0+bh/2-5*S*p; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=NAU+(int(110+110*p),))
    else:
        k=g.em((u-1.05)/.35)
        for i,s in enumerate(L): d.text((x0+34*S,y0+22*S+lh*(i+.5)),s,font=f,fill=NAU+(int(255*k),),anchor="lm")
    A=av.resize((84*S,84*S),Image.LANCZOS); im.paste(A,(6*S,int(y1-74*S)),mk.resize(A.size)); yy=int(y1-74*S); d.ellipse([6*S,yy,90*S,yy+84*S],outline=GIAY+(255,),width=4*S)
    if z<1: im.putalpha(im.getchannel("A").point(lambda v:int(v*z)))
    return im
def lay(k,u):
    a,b,c=CANH[k]; i=round(u*FPS)
    return g.lay("T0" if c=="TUYET" else c,min(i,191) if c.startswith("N_") else i)
def khung(n):
    t=n/FPS; k=next(i for i,c in enumerate(CANH) if t<c[1]); u=t-CANH[k][0]; f=np.array(lay(k,u)); M=.8
    if k and u<M: f=cv2.addWeighted(lay(k-1,CANH[k-1][1]-CANH[k-1][0]+u),1-g.em(u/M),f,g.em(u/M),0)
    if DAI-t<M: q=g.em((DAI-t)/M); f=cv2.addWeighted(np.array(g.lay("T1",round((t-DAI)*FPS)%192)),1-q,f,q,0)      # tan sang cảnh tên kênh
    b=bong(t)
    if b: g.dan(f,g.mau(b,RW,RH),RX,RY)
    if t<1.2: g.toi(f,1-g.em(t/1.2))
    return f
def _k(n): cv2.setNumThreads(1); return khung(n).tobytes()
if __name__=="__main__":
    if sys.argv[2]=="anh":
        L=[cv2.resize(cv2.cvtColor(khung(round(float(x)*FPS)),cv2.COLOR_YUV2BGR_I420),(960,540),interpolation=cv2.INTER_AREA) for x in sys.argv[4].split(",")]; L+=[L[0]*0]*(-len(L)%3); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)]))
    else:
        from multiprocessing import Pool
        f=subprocess.Popen(g.ma_hoa(sys.argv[2]),stdin=-1)
        with Pool(3) as po:
            for o in po.imap(_k,range(DAI*FPS),16): f.stdin.write(o)
        f.stdin.close(); print("xong mo dau",f.wait())
