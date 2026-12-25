# Lớp chữ + đồng hồ Pomodoro phủ lên hình (1280x720). Vòng = dây cót: học thì nhả dần, nghỉ thì lên cót lại.
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,Q=1280,720,2
KEM=(250,234,208); CAM=(255,190,110); XANH=(160,205,245)
FD=__file__.rsplit("/",1)[0]+"/font" if "/" in __file__ else "font"; _c={}
def F(n,s,w):
    k=(n,s,w)
    if k not in _c:
        f=ImageFont.truetype(f"{FD}/{n}.ttf",int(s*Q)); ax=f.get_variation_axes()
        f.set_variation_by_axes([w if b"eight" in a["name"] else a["default"] for a in ax]); _c[k]=f
    return _c[k]
def so(d,x,y,t,f,mau,a,neo="l"):           # chữ số rộng đều nhau để giờ không rung
    w=max(d.textlength(c,font=f) for c in "0123456789"); W2=[w*.55 if c==":" else w for c in t]
    if neo=="m": x-=sum(W2)/Q/2
    x*=Q
    for c,ww in zip(t,W2): d.text((x+ww/2,y*Q),c,font=f,fill=mau+(a,),anchor="mm"); x+=ww
def khoa(d,x,y,r,g,mau,a):                 # chìa lên dây cót
    x*=Q;y*=Q;r*=Q; u=np.array([math.cos(g),math.sin(g)]); c=np.array([x,y])
    for s in (-1,1):
        p=c+u*s*r*.56; k=r*.42
        d.ellipse([*(p-k),*(p+k)],outline=mau+(a,),width=max(2,int(r*.2)))
    k=r*.2; d.ellipse([x-k,y-k,x+k,y+k],fill=mau+(a,))
def vong(d,x,y,r,day,phan,mau,a):
    x*=Q;y*=Q;r*=Q;w=int(day*Q); b=[x-r,y-r,x+r,y+r]
    d.ellipse(b,outline=KEM+(int(a*.22),),width=w)
    if phan>.001:
        d.arc(b,-90,-90+360*phan,fill=mau+(a,),width=w)
        for g in (-90,-90+360*phan):
            g=math.radians(g); q=r-w/2; px,py=x+q*math.cos(g),y+q*math.sin(g); d.ellipse([px-w/2,py-w/2,px+w/2,py+w/2],fill=mau+(a,))
mmss=lambda s:"%02d:%02d"%divmod(max(0,math.ceil(s-1e-6)),60)
def lop(): im=Image.new("RGBA",(W*Q,H*Q),(0,0,0,0)); return im,ImageDraw.Draw(im)
def goc(d,con,tong,che,phien,a,nhip):      # đồng hồ nhỏ góc phải trên
    A=int(255*a); mau=CAM if che=="hoc" else XANH; p=con/tong if che=="hoc" else 1-con/tong
    d.rounded_rectangle([993*Q,26*Q,1252*Q,120*Q],47*Q,fill=(18,13,12,int(150*a)))
    vong(d,1041,73,32,5.5,p,mau,A); khoa(d,1041,73,17,nhip*(1 if che=="hoc" else -3),mau,A)
    so(d,1086,63,mmss(con),F("Fredoka",41,600),KEM,A)
    d.text((1089*Q,97*Q),"FOCUS" if che=="hoc" else "BREAK",font=F("Fredoka",16,600),fill=mau+(A,),anchor="lm")
    for i in range(3):
        x,y,r=1175+i*20,97,5.4; b=[(x-r)*Q,(y-r)*Q,(x+r)*Q,(y+r)*Q]
        if i<phien-1 or (i==phien-1 and che!="hoc"): d.ellipse(b,fill=CAM+(A,))
        elif i==phien-1: d.ellipse(b,outline=CAM+(A,),width=2*Q)
        else: d.ellipse(b,outline=KEM+(int(A*.4),),width=int(1.5*Q))
def trang(d,con,tong,a):                   # đồng hồ lớn quanh mặt trăng (cảnh nhìn tuyết)
    A=int(255*a); vong(d,861,96,60,5,1-con/tong,XANH,A)
    so(d,610,92,mmss(con),F("Fredoka",84,600),KEM,A,"m")
    d.text((610*Q,154*Q),"BREAK",font=F("Fredoka",19,600),fill=XANH+(A,),anchor="mm")
def the(d,to,nho,a,mau=CAM,y=575):         # thẻ chuyển đoạn giữa hình
    A=int(255*a)
    d.text((W/2*Q,y*Q),to,font=F("Fredoka",84,600),fill=mau+(A,),anchor="mm")
    d.text((W/2*Q,(y+66)*Q),nho,font=F("Nunito",28,700),fill=KEM+(A,),anchor="mm")
def phu(hinh,im,toi=0,bong=True):          # hinh: float RGB; toi: làm tối nền 0..1
    o=im.resize((W,H),Image.LANCZOS)
    h=hinh*(1-toi)
    a=o.getchannel("A")
    if a.getbbox() is None: return h
    if bong:
        b=np.asarray(a.filter(ImageFilter.GaussianBlur(7)),np.float32)[...,None]/255; h=h*(1-.5*b)
    q=np.asarray(o,np.float32); k=q[...,3:]/255; return h*(1-k)+q[...,:3]*k
