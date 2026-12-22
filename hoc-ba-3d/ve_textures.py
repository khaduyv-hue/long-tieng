"""Vẽ vở, màn hình, giấy ghim, thành phố ngoài cửa sổ."""
import os,random,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); T=D+"/textures/"
F=lambda n,s: ImageFont.truetype(f"{D}/fonts/{n}.woff",s)
hand=lambda s:F("caveat-latin-700-normal",s); vn=lambda s:F("patrick-hand-vietnamese-400-normal",s); la=lambda s:F("patrick-hand-latin-400-normal",s)
def write(d,xy,t,s,fill):
    x,y=xy
    for ch in t:
        f=la(s) if ord(ch)<256 else (vn(s)); d.text((x,y),ch,font=f,fill=fill); x+=f.getlength(ch)
def page(path,lines,seed,part=1.):
    random.seed(seed); W,H=1240,1754; im=Image.new("RGB",(W,H),(244,239,226)); d=ImageDraw.Draw(im)
    for y in range(150,H-60,52): d.line((60,y,W-60,y),fill=(196,206,214),width=2)
    d.line((150,0,150,H),fill=(222,150,145),width=3); y=100
    for t in lines:
        if t: d.text((178+random.randint(-4,6),y-3),t,font=hand(58),fill=(28,38,88) if not t.startswith("*") else (170,40,40))
        y+=52
    im.save(path)
A=["*Chapter 7 - Integrals","","f(x) = 3x^2 - 4x + 5","F(x) = x^3 - 2x^2 + 5x + C","","int u dv = uv - int v du","  u = ln x ,  dv = x dx","  = x^2/2 ln x - x^2/4 + C","","*note: check the bounds!","","lim (1 + 1/n)^n = e","sum 1/n^2 = pi^2 / 6","","sin^2 x + cos^2 x = 1","d/dx tan x = sec^2 x","","y' + 2y = e^x","y = e^x/3 + C e^(-2x)","","*Practice 1-12  done","","a.b = |a||b| cos t","det(AB) = det A . det B","","E = 1/2 m v^2 + m g h","","review again on Sunday"]
def screen():
    W,H=1600,900; im=Image.new("RGB",(W,H),(17,21,30)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,44),fill=(27,32,44))
    d.rectangle((0,44,300,H),fill=(22,27,38))
    for i in range(12): d.rounded_rectangle((28,84+i*52,28+random.randint(120,230),102+i*52),6,fill=(66,78,102) if i!=2 else (232,170,92))
    write(d,(360,90),"Lecture 07: Integration by Parts",54,(230,232,238))
    for i in range(13): d.rounded_rectangle((360,190+i*34,360+random.randint(330,620),202+i*34),5,fill=(82,92,112))
    d.rectangle((1080,120,1540,480),fill=(24,30,42)); pts=[(1080+i*4.6,330-120*math.sin(i/13)*math.exp(-i/70)) for i in range(100)]; d.line(pts,fill=(94,190,220),width=6); d.line([(x,y+44-20*math.sin(x/60)) for x,y in pts],fill=(236,160,90),width=5); d.line((1080,330,1540,330),fill=(70,80,100),width=2)
    d.rounded_rectangle((1080,530,1540,820),18,fill=(32,38,54)); write(d,(1130,560),"FOCUS",40,(236,176,110)); write(d,(1130,610),"24:18",150,(240,240,244)); im.save(T+"manhinh.png")
def city():
    random.seed(4); W,H=2400,1500; im=Image.new("RGB",(W,H),(20,27,48)); d=ImageDraw.Draw(im)
    for y in range(H): c=y/H; d.line((0,y,W,y),fill=(int(22+44*c),int(30+34*c),int(58+30*c)))
    for layer,(col,hmin,hmax,p) in enumerate((((26,33,54),500,1000,.30),((30,30,44),300,780,.34),((38,32,38),150,560,.38))):
        x=-50
        while x<W:
            w=random.randint(170,360); h=random.randint(hmin,hmax); d.rectangle((x,H-h,x+w,H),fill=tuple(int(k*random.uniform(.8,1.2)) for k in col)); s=26+layer*9
            for yy in range(H-h+24,H,int(s*1.9)):
                for xx in range(x+16,x+w-s,int(s*1.5)):
                    if random.random()<p*.8:
                        b=random.uniform(.35,1); c=random.choice([(255,190,105),(255,165,80),(255,214,150),(170,200,255)]); d.rectangle((xx,yy,xx+s*.7,yy+s),fill=tuple(int(k*b) for k in c))
            x+=w+random.randint(-10,14)
    im.filter(ImageFilter.GaussianBlur(3.5)).save(T+"thanhpho.png")
def board():
    random.seed(8); W,H=1500,1100; im=Image.new("RGB",(W,H),(128,88,54)); d=ImageDraw.Draw(im)
    for _ in range(26000): x,y=random.random()*W,random.random()*H; k=random.randint(-26,26); d.ellipse((x,y,x+4,y+3),fill=(128+k,88+k,54+k))
    notes=["Never give up","1% better","E = mc^2","Read 20 pages","PV = nRT","GOAL: 9.0","F = ma","Sleep early!","Day 128","Keep going","e^(i pi) = -1","To do: Physics"]
    for i,t in enumerate(notes):
        w,h=random.randint(210,300),random.randint(180,250); n=Image.new("RGBA",(w,h),random.choice([(244,232,180,255),(240,238,230,255),(236,196,170,255),(196,216,220,255)])); nd=ImageDraw.Draw(n)
        nd.text((18,20),t,font=hand(46),fill=(40,40,60))
        for k in range(3): nd.line((20,90+k*32,w-random.randint(30,90),90+k*32),fill=(120,120,130),width=4)
        nd.ellipse((w/2-9,4,w/2+9,22),fill=(190,50,40)); n=n.rotate(random.uniform(-9,9),expand=True); im.paste(n,(40+(i%4)*360+random.randint(-10,30),40+(i//4)*340+random.randint(-10,30)),n)
    im.save(T+"bangghim.png")
page(T+"vo1.png",A,1); page(T+"vo2.png",[a for a in A[10:20]]+["","x = (-b + sqrt(D)) / 2a"],2); screen(); city(); board()
