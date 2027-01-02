"""Chữ trên màn hình cho short "Hạt mầm" (người xem Mỹ): dán lên khung đã dựng.
python chu_mam.py thu_muc_khung thu_muc_ra"""
import sys,os,glob; from PIL import Image,ImageDraw,ImageFont,ImageFilter
K=os.path.dirname(os.path.abspath(__file__))+"/../font/"
def F(n,s,w):
    f=ImageFont.truetype(f"{K}{n}.ttf",s); f.set_variation_by_axes([w,100] if n=="Fredoka" else [w]); return f
CAU=[(.4,3.8,"Cott planted a tiny seed."),(6.2,8.4,"Nothing yet."),(8.7,10.9,"Still nothing."),(11.2,13.3,"Still... nothing."),(13.7,15.9,"Maybe it will never grow."),
     (16.1,18.4,"But under the soil..."),(18.8,22.4,"Time to give up?"),(23.3,25.5,"It was growing all along."),(26.0,28.2,"Don't give up."),(28.4,31.0,"Some things grow\nwhere you can't see.")]
NGAY=[(0,8.5,"DAY 1"),(8.5,11.1,"DAY 7"),(11.1,16.0,"DAY 21"),(18.4,22.6,"DAY 30"),(22.6,25.6,"DAY 31")]
KEM=(255,244,222); CAM=(255,192,108)
def lop(W,H,chu,y,font,mau,nen=False):
    o=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(o); b=d.multiline_textbbox((W/2,y),chu,font=font,anchor="ma",align="center",spacing=W*.012)
    if nen:
        p=W*.022; d.rounded_rectangle((b[0]-p*1.6,b[1]-p*.7,b[2]+p*1.6,b[3]+p*.7),radius=W*.04,fill=(34,24,18,190))
    else:
        bg=Image.new("RGBA",(W,H)); ImageDraw.Draw(bg).multiline_text((W/2,y),chu,font=font,anchor="ma",align="center",spacing=W*.012,fill=(0,0,0,255),stroke_width=int(W*.012),stroke_fill=(0,0,0,255))
        bg=bg.filter(ImageFilter.GaussianBlur(W*.012)); o.alpha_composite(bg); o.alpha_composite(bg); d=ImageDraw.Draw(o)
    d.multiline_text((W/2,y),chu,font=font,anchor="ma",align="center",spacing=W*.012,fill=mau); return o
def mo(a,o): o.putalpha(o.getchannel("A").point(lambda v:int(v*a))); return o
def dan(anh,t):
    W,H=anh.size; im=anh.convert("RGBA")
    for a,b,c in NGAY:
        if a<=t<b: im.alpha_composite(lop(W,H,c,H*.085,F("Fredoka",int(W*.052),600),CAM,True))
    for a,b,c in CAU:
        if a<=t<b:
            lon=a>=23; f=F("Fredoka",int(W*(.082 if lon else .070)),600); k=min(1,(t-a)/.3+.05,(b-t)/.2+.05 if b<31 else 1)
            im.alpha_composite(mo(max(0,k),lop(W,H,c,H*.135+(1-min(1,(t-a)/.3))*H*.008,f,KEM)))
    return im.convert("RGB")
if __name__=="__main__":
    v,r=sys.argv[1],sys.argv[2]; os.makedirs(r,exist_ok=True)
    for p in sorted(glob.glob(v+"/[0-9]*.png")):
        if p.endswith(".tam.png"): continue
        f=int(os.path.basename(p)[:4]); dan(Image.open(p),f/24).save(f"{r}/{f//2:04d}.png")
