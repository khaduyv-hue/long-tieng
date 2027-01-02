# chữ ảnh bìa video 3 (tiệm đồng hồ), cùng kiểu bia_chu.py: python bia_video_3.py [thư mục nền thử]
import os,sys,numpy as np; from PIL import Image,ImageDraw,ImageFilter,ImageFont
K=os.path.dirname(os.path.abspath(__file__))+"/"; T=sys.argv[1]+"/" if len(sys.argv)>1 else None; W,H=1920,1080; KEM,CAM=(255,243,222),(255,190,110)
def F(n,s,w): f=ImageFont.truetype(f"{K}../font/{n}.ttf",s); f.set_variation_by_axes([w,100] if n=="Fredoka" else [w]); return f
def bia(nen,ra,toi,dong):
    b=Image.open(nen).convert("RGB").resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,40,2)); a=np.asarray(b).astype(np.float32); yy,xx=np.mgrid[0:H,0:W]; cx,cy,rx,ry,k=toi
    a*=(1-k*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)**1.4))[...,None]; b=Image.fromarray(a.astype(np.uint8)).convert("RGBA"); g=Image.new("RGBA",b.size,(0,0,0,0)); d=ImageDraw.Draw(g)
    for X,Y,t,n,s,wt,mau in dong: f=F(n,s,wt); print(ra,t,d.textbbox((X,Y),t,font=f,anchor="lm")); d.text((X,Y),t,font=f,fill=mau+(255,),anchor="lm")
    al=g.getchannel("A"); bong=Image.new("RGBA",b.size,(14,9,6,0)); bong.putalpha(al.filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*1.1)))); b=Image.alpha_composite(Image.alpha_composite(b,bong),g).convert("RGB"); b.save(ra,quality=92); return b
A=bia(T+"b5.png" if T else K+"bia_video_3_nen.png",T+"t3.jpg" if T else K+"bia_video_3.jpg",(330,430,560,430,.45),[(84,140,"Study with me","Fredoka",92,600,KEM),(76,292,"Clock","Fredoka",176,700,CAM),(76,452,"Repair","Fredoka",176,700,CAM),(76,612,"Shop","Fredoka",176,700,CAM),(84,762,"2 hours  ·  25 / 5","Nunito",60,800,KEM)])
if T or os.path.exists(K+"bia_video_3b_nen.png"): B=bia(T+"b4.png" if T else K+"bia_video_3b_nen.png",T+"t3b.jpg" if T else K+"bia_video_3b.jpg",(400,420,600,400,.45),[(84,200,"Study with me","Fredoka",98,600,KEM),(76,362,"Clock","Fredoka",168,700,CAM),(76,518,"Repair Shop","Fredoka",130,700,CAM),(84,660,"2 hours  ·  25 / 5","Nunito",64,800,KEM)])
if T:
    o=Image.new("RGB",(1920,700),(20,20,20))
    for j,i in enumerate((A,B)): o.paste(i.resize((950,534),Image.LANCZOS),(j*960,0)); o.paste(i.resize((246,138),Image.LANCZOS),(j*300+40,550))
    o.save(T+"t3_tong.png")
