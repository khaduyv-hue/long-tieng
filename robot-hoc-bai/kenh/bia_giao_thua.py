# ảnh bìa video 2: python bia_giao_thua.py THU ra.png [giây pháo]
import sys,os,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFilter
ra=sys.argv[2]; TG=float(sys.argv[3]) if len(sys.argv)>3 else 5.
sys.argv=["g",sys.argv[1],"x"]; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/giao_thua"); import ghep_gt as G
D=G.D; c=G.canh("G2"); f=c.nen.copy(); f[c.R]=c.v[0].astype(np.float32)/255; f=G.l2.phao_hoa(f,TG,G.PH,c.troi,phan_chieu=False,tai_cho=True); G.l2.tuyet(f,31.,hat=5,manh=.9,tranh=c.tranh,co=1.45,tai_cho=True)
yy,xx=np.mgrid[0:1080,0:1920]; m=np.clip((xx-1130)/260,0,1); m=m*m*(3-2*m)*np.exp(-((yy-600)/330.)**2)*.42; f*=(1-m)[...,None]
b=Image.fromarray((np.clip(f[...,::-1],0,1)*255+.5).astype(np.uint8)).convert("RGBA"); g=Image.new("RGBA",b.size,(0,0,0,0)); d=ImageDraw.Draw(g); X=1540
def F(n,s,w):
    f=D.F(n,s,w); return f.font_variant(size=s) if f.size!=s else f
def T(y,t,n,s,w,k):
    q=F(n,s,w)
    try: q.set_variation_by_axes([w,100] if n=="Fredoka" else [w])
    except Exception as e: print(e)
    print(t,d.textlength(t,font=q)); d.text((X,y),t,font=q,fill=k+(255,),anchor="mm")
T(395,"Study with me","Fredoka",78,550,G.KEM); T(530,"New Year's","Fredoka",138,650,G.CAM); T(672,"Eve","Fredoka",138,650,G.CAM); T(800,"2 hours  ·  25 / 5","Nunito",60,800,G.KEM)
s=Image.new("RGBA",b.size,(8,10,30,0)); s.putalpha(g.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.8)))
o=Image.alpha_composite(Image.alpha_composite(b,s),g).convert("RGB"); o.save(ra); o.save(ra[:-4]+".jpg",quality=93)
