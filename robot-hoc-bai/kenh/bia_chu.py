# đặt chữ lên nền ảnh bìa, cùng một kiểu cho cả kênh: python bia_chu.py
import os,numpy as np; from PIL import Image,ImageDraw,ImageFilter,ImageFont
K=os.path.dirname(os.path.abspath(__file__))+"/"; W,H=1920,1080; KEM,CAM=(255,243,222),(255,190,110)
def F(n,s,w): f=ImageFont.truetype(f"{K}../font/{n}.ttf",s); f.set_variation_by_axes([w,100] if n=="Fredoka" else [w]); return f
def bia(nen,ra,cat,toi,dong):
    x,y,w=cat; b=Image.open(K+nen).convert("RGB").crop((x,y,x+w,y+w*9//16)).resize((W,H),Image.LANCZOS)
    b=b.filter(ImageFilter.UnsharpMask(1.2,40,2)); a=np.asarray(b).astype(np.float32); yy,xx=np.mgrid[0:H,0:W]; cx,cy,rx,ry,k=toi
    a*=(1-k*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)**1.4))[...,None]; b=Image.fromarray(a.astype(np.uint8)).convert("RGBA"); g=Image.new("RGBA",b.size,(0,0,0,0)); d=ImageDraw.Draw(g)
    for X,Y,t,n,s,wt,mau,neo in dong: f=F(n,s,wt); q=d.textbbox((X,Y),t,font=f,anchor=neo); print(ra,t,q); d.text((X,Y),t,font=f,fill=mau+(255,),anchor=neo)
    al=g.getchannel("A"); bong=Image.new("RGBA",b.size,(6,9,26,0)); bong.putalpha(al.filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*1.1)))); b=Image.alpha_composite(Image.alpha_composite(b,bong),g).convert("RGB"); b.save(K+ra,quality=92); return b
A=bia("bia_video_1_nen.png","bia_video_1.jpg",(300,168,1620),(420,330,620,380,.55),[(80,150,"Study with me","Fredoka",104,600,KEM,"lm"),(70,330,"2 hours","Fredoka",228,700,CAM,"lm"),(80,505,"Snowy night  ·  25 / 5","Nunito",68,800,KEM,"lm")])
B=bia("bia_video_2_nen.png","bia_video_2.jpg",(240,30,1680),(1500,520,520,430,.55),[(1500,300,"Study with me","Fredoka",92,600,KEM,"mm"),(1494,462,"New Year\u2019s","Fredoka",150,700,CAM,"mm"),(1494,622,"Eve","Fredoka",150,700,CAM,"mm"),(1500,765,"2 hours  ·  25 / 5","Nunito",66,800,KEM,"mm")])
o=Image.new("RGB",(1920,700),(20,20,20)); [o.paste(i.resize((950,534),Image.LANCZOS),(j*960,0)) for j,i in enumerate((A,B))]; [o.paste(i.resize((246,138),Image.LANCZOS),(j*300+40,550)) for j,i in enumerate((A,B))]
import sys
if len(sys.argv)>1: o.save(sys.argv[1])
