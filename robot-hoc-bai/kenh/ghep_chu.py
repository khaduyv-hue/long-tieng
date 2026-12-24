import sys,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
b=Image.open(sys.argv[1]).convert("RGB").resize((2560,1440),Image.LANCZOS); w,h=b.size; X0,X1,Y0,Y1=507,2053,508,931
def F(n,s,wt): f=ImageFont.truetype(f"rb/font/{n}.ttf",s); f.set_variation_by_axes(wt); return f
a=np.asarray(b).astype(float)/255; y,x=np.mgrid[0:h,0:w]; m=np.clip((x-1050)/350,0,1); m=m*m*(3-2*m)*np.exp(-((y-720)/430.)**2)*.42; a*=(1-m)[...,None]; b=Image.fromarray((a*255).astype(np.uint8)); b.save(sys.argv[2].replace('.png','_khong_chu.png'))
g=Image.new("RGBA",b.size,(0,0,0,0)); d=ImageDraw.Draw(g); tx=int(sys.argv[3]); 
f1,f2,f3=F("Fredoka",74,[500,100]),F("Fredoka",218,[650,100]),F("Nunito",39,[700])
d.text((tx+8,560),"Study with",font=f1,fill=(246,226,196,255)); d.text((tx,612),"Cott",font=f2,fill=(255,190,110,255)); d.text((tx+8,868),"a tiny robot for quiet study nights",font=f3,fill=(226,210,188,255)) if d.textlength("a tiny robot for quiet study nights",font=f3)+tx<X1 else print("TRAN")
print("mep chu phai",max(d.textlength("Cott",font=f2),d.textlength("a tiny robot for quiet study nights",font=f3))+tx,"gioi han",X1, d.textbbox((tx+8,868),"a tiny quiet study",font=f3))
gl=g.filter(ImageFilter.GaussianBlur(26)); o=Image.alpha_composite(b.convert("RGBA"),Image.blend(Image.new("RGBA",b.size,(0,0,0,0)),gl,.45)); o=Image.alpha_composite(o,g).convert("RGB"); o.save(sys.argv[2])
v=o.copy(); dd=ImageDraw.Draw(v); dd.rectangle((X0,Y0,X1,Y1),outline=(0,255,0),width=4); dd.rectangle((0,Y0,2559,Y1),outline=(255,255,0),width=3); v.resize((1280,720)).save("rb/z.png")
