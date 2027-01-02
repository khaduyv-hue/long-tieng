"""Nhạc cho tập Tiệm sửa đồng hồ: 10 bài tự soạn (mỗi bài 2 bản phối) + nhạc mở đầu + nhạc kết.
Chỉ dùng nhạc cụ thu mẫu: piano đứng, đàn hạc, vibraphone, chuông tay, chuông phiến (VCSL, CC0, trong tieng/nhac_cu) và đàn dây, cello, kèn clarinet, sáo, guitar, celesta, hộp nhạc (MuseScore_General, chơi bằng fluidsynth).
python bai_nhac.py kiem            kiểm hoà âm, nhịp
python bai_nhac.py <mã bài> ra.wav  mã: 1a 1b ... 10a 10b, mo, ket, 1t (bản 60 nhịp/phút khớp tiếng tích tắc)"""
import os,sys,re,itertools,subprocess,tempfile,functools,zlib,numpy as np,mido,soundfile as sf
from scipy.signal import butter,sosfilt; from scipy.io import wavfile
O=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(O)+"/giao_thua"); from am_giao_thua import lufs; SR=48000; SF="/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
loc=lambda x,f,k="low",o=2: sosfilt(butter(o,f,k,fs=SR,output="sos"),x,axis=0)
# ---------------- nốt và hợp âm
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def cao(s): m=re.match(r'([A-G])([#b]?)(\d)$',s); return PC[m[1]]+{'#':1,'b':-1,'':0}[m[2]]+12*(int(m[3])+1)
KIEU={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'maj7':(0,4,7,11),'7sus':(0,5,7,10),'sus':(0,5,7),'sus2':(0,2,7),'add9':(0,2,4,7),'m9':(0,2,3,7,10),'madd9':(0,2,3,7),'6':(0,4,7,9),'m6':(0,3,7,9),'dim7':(0,3,6,9),'maj9':(0,2,4,7,11)}
def hopam(s):
    a,_,b=s.partition('/'); m=re.match(r'([A-G][#b]?)(.*)$',a); g=PC[m[1][0]]+{'#':1,'b':-1}.get(m[1][1:],0); K=KIEU[m[2]]; p=[(g+k)%12 for k in K]
    bs=g if not b else PC[b[0]]+{'#':1,'b':-1}.get(b[1:],0); return dict(ten=s,goc=g%12,pcs=p,ba=(g+K[1])%12 if K[1] in(3,4) else (g+K[2])%12 if len(K)>3 and K[2] in(3,4) else None,bay=(g+K[-1])%12 if K[-1] in(9,10,11) else None,bas=bs%12)
def doc_cung(s,N):                                                    # "D | Em7 A7 |" -> (phách đầu, dài, hợp âm)
    L=[]
    for i,o in enumerate(q for q in s.split('|') if q.strip()):
        h=o.split(); d=N/len(h); L+=[(i*N+j*d,d,hopam(x)) for j,x in enumerate(h)]
    return L
def doc_gia(s,N):                                                     # "F#5,1.5 E5,.5 | ~E5,2 -,2" -> (phách, nốt, dài); "~" là nối với nốt trước
    L=[];
    for i,o in enumerate(q for q in s.split('|') if q.strip()):
        t=i*N
        for x in o.split():
            n,d=x.split(','); d=float(d)
            if n[0]=='~': b,m,dd=L[-1]; assert m==cao(n[1:]) and abs(b+dd-t)<1e-6,x; L[-1]=(b,m,dd+d)
            elif n!='-': L.append((t,cao(n),d))
            t+=d
        assert abs(t-(i+1)*N)<1e-6,(o,t)
    return L
def xep(cung,gia,lo,hi,so=4):                                          # chọn thế bấm: đi ít nhất, đủ nốt màu, không chạm nửa cung với giai điệu
    R=[]; cu=None
    for t,d,c in cung:
        me=[(m,min(t+d,b+q)-max(t,b)) for b,m,q in gia if b<t+d-1e-6 and b+q>t+1e-6]; P=[p for p in range(lo,hi+1) if p%12 in c['pcs']]; best=None; can={c['ba'],c['bay']}-{None}
        for V in itertools.chain(itertools.combinations(P,so),itertools.combinations(P,so-1)):
            s={p%12 for p in V}
            if can-s: continue
            g=[b-a for a,b in zip(V,V[1:])]
            if max(g)>9: continue
            k=(5 if len(V)<so else 0)+sum(60. for x in g if x==1)+sum(60 for i in range(len(V)) for j in range(i) if V[i]-V[j]==13)+sum(1.5 for x in g if x==2)+sum(5 for a,b in zip(V,V[1:]) if a<54 and b-a<3)+4*(len(V)-len(s))+(0 if (c['goc'] in s or c['bas']==c['goc']) else 2)
            if cu: k+=.55*sum(min(abs(p-q) for q in cu) for p in V)+.55*sum(min(abs(p-q) for q in V) for p in cu)
            else: k+=.3*abs(np.mean(V)-(lo+hi)/2)
            k+=.12*abs(np.mean(V)-(lo+hi)/2)
            for m,w in me: k+=sum(9*w for p in V if abs(m-p)==1 or m-p==13)+sum(3*w for p in V if p>=m-1)
            if best is None or k<best[0]: best=(k,V)
        cu=best[1]; R.append((t,d,c,cu))
    return R
def tram(p,lo=36,hi=50): q=[x for x in range(lo,hi+1) if x%12==p]; return q[0] if q else p+36
# ---------------- 10 bài: hợp âm + giai điệu viết tay. N = số phách mỗi ô (6/8: đơn vị móc đơn)
BAI={
1:dict(ten="Tuyết đầu mùa",N=4,bpm=66,giong="D",
 A=("D | Bm7 | Gmaj7 | A7sus A7 | D/F# | G | Em7 A7 | D","F#5,1.5 E5,.5 D5,1 A4,1 | B4,1.5 C#5,.5 D5,2 | D5,1 B4,1 F#5,2 | E5,3 -,1 | F#5,1.5 E5,.5 D5,1 A5,1 | G5,1.5 F#5,.5 D5,2 | E5,1 G5,1 E5,1 C#5,1 | D5,3 -,1"),
 B=("Bm7 | F#m7 | Gmaj7 | D/F# | Em7 | G/A | Dmaj7 | A7sus","F#5,2 D5,1 F#5,1 | A5,2 C#5,1 E5,1 | D5,3 B4,1 | A4,2 D5,1 F#5,1 | G5,2 E5,1 G5,1 | B5,1.5 A5,.5 E5,2 | F#5,3 E5,1 | E5,3 -,1"),
 C=("G | A/G | F#m7 | Bm7 | Em7 | A7sus A7",None),K=("G | A/G | F#m7 Bm7 | Em7 A7sus | D | D",None)),
2:dict(ten="Bánh răng nhỏ",N=3,bpm=96,giong="G",
 A=("G | G/B | C | C | Am7 | D7 | G | D/F# | Em | Em/D | C | G/B | Am7 | D7 | G | G","D5,2 B4,1 | D5,1 E5,1 D5,1 | E5,2 G5,1 | E5,3 | C5,2 E5,1 | D5,1 C5,1 A4,1 | B4,3 | A4,2 -,1 | B4,1 E5,1 G5,1 | F#5,1 E5,2 | G5,2 E5,1 | D5,3 | C5,1 D5,1 E5,1 | D5,1 E5,1 F#5,1 | G5,3 | ~G5,1 -,2"),
 B=("Em | Bm | C | G | Am7 | Em/G | C | D | Em | Bm | C | G/B | Am7 | D7 | G | D7","G5,2 F#5,1 | D5,3 | E5,2 D5,1 | B4,3 | C5,1 E5,1 A5,1 | G5,3 | E5,1 D5,1 C5,1 | D5,2 -,1 | G5,2 A5,1 | B5,1 A5,1 F#5,1 | G5,3 | D5,2 G5,1 | E5,2 C5,1 | A4,1 D5,1 F#5,1 | G5,3 | D5,2 -,1"),
 K=("C | G/B | Am7 | D7 | G | C/G | G | G",None)),
3:dict(ten="Nến sáp",N=4,bpm=72,giong="F",
 A=("Fmaj7 | Dm7 | Bbmaj7 | C7sus C7 | Am7 | Dm7 | Gm7 C7 | F","A4,1 C5,1 F5,1.5 E5,.5 | D5,2 A4,1 C5,1 | D5,1.5 C5,.5 Bb4,1 D5,1 | C5,3 -,1 | C5,1 E5,1 G5,1.5 F5,.5 | F5,2 D5,1 A4,1 | D5,1 Bb4,1 C5,1 E5,1 | F5,3 -,1"),
 B=("Dm7 | Am7 | Bbmaj7 | F/A | Gm7 | Bbm6 | F/C | C7sus","F5,1.5 E5,.5 D5,2 | E5,1 C5,1 A4,2 | D5,1.5 C5,.5 Bb4,1 F5,1 | C5,3 -,1 | D5,1 G5,1 F5,1 D5,1 | Db5,2 F5,1 G5,1 | A5,2 F5,1 C5,1 | G5,3 -,1"),
 C=("Bbmaj7 | C/Bb | Am7 | Dm7 | Gm7 | C7sus C7",None),K=("Bbmaj7 | F/A | Gm7 C7sus | F | F",None)),
4:dict(ten="Con lắc",N=6,bpm=140,giong="Bb",
 A=("Bb | F/A | Gm | Dm/F | Eb | Bb/D | Cm7 | F7 | Bb | F/A | Gm | Dm/F | Eb | Cm7 F7 | Bb | Bb","F5,3 D5,3 | C5,3 A4,2 C5,1 | Bb4,3 D5,3 | A4,5 -,1 | G4,2 A4,1 Bb4,3 | F5,3 D5,3 | Eb5,2 D5,1 C5,3 | C5,5 -,1 | F5,3 D5,3 | C5,3 F5,3 | G5,3 F5,2 D5,1 | D5,3 A4,3 | Bb4,2 C5,1 Eb5,3 | Eb5,3 C5,2 A4,1 | Bb4,6 | ~Bb4,3 -,3"),
 B=("Eb | F/Eb | Dm7 | Gm7 | Cm7 | F7 | Bb | Bb7","G5,3 Bb5,3 | A5,3 F5,3 | F5,3 D5,3 | D5,2 C5,1 Bb4,3 | Eb5,3 G5,3 | F5,2 Eb5,1 C5,3 | D5,6 | ~D5,3 -,3"),
 K=("Eb | Bb/D | Cm7 | F7sus | Bb | Eb/Bb | Bb | Bb",None)),
5:dict(ten="Sương trên kính",N=4,bpm=61,giong="C",
 A=("Am | Fmaj7 | C/E | G | Am | Fmaj7 | Dm7 | E7sus E","E5,3 D5,1 | C5,2 A4,2 | G4,1 C5,1 E5,2 | D5,3 -,1 | E5,2 A5,1 G5,1 | E5,2 C5,2 | D5,1 F5,1 E5,1 D5,1 | B4,3 -,1"),
 B=("C | G/B | Am7 | Em7 | F | C/E | Dm7 | Gsus G","G5,2 E5,1 G5,1 | D5,3 B4,1 | C5,1 E5,1 A5,2 | G5,3 -,1 | A5,1.5 G5,.5 F5,1 C5,1 | E5,2 G4,1 C5,1 | F5,1.5 E5,.5 D5,2 | D5,3 -,1"),
 C=("Fmaj7 | G | Em7 | Am7 | Dm7 | Gsus G",None),K=("Fmaj7 | C/E | Dm7 Gsus | C | C",None)),
6:dict(ten="Điệu valse của ông",N=3,bpm=90,giong="Eb",
 A=("Eb | Bb/D | Cm | Cm/Bb | Ab | Eb/G | Fm7 | Bb7 | Eb | Bb/D | Cm | Gm | Ab | Bb7 | Eb | Eb","G5,1.5 F5,.5 Eb5,1 | D5,1 F5,2 | Eb5,1.5 D5,.5 C5,1 | G4,3 | C5,1 Eb5,1 Ab5,1 | G5,2 Eb5,1 | F5,1 Eb5,1 C5,1 | D5,3 | G5,1.5 F5,.5 Eb5,1 | D5,1 F5,1 Bb5,1 | C6,2 G5,1 | Bb5,2 G5,1 | Ab5,1 C5,1 Eb5,1 | D5,1 F5,1 D5,1 | Eb5,3 | -,3"),
 B=("Ab | Bb/Ab | Gm7 | Cm7 | Fm7 | Bb7 | Eb | Eb7 | Ab | Adim7 | Eb/Bb | Cm7 | Fm7 | Bb7sus | Eb | Bb7","C5,2 Eb5,1 | D5,2 F5,1 | F5,2 D5,1 | Eb5,3 | Ab5,2 G5,1 | F5,1 D5,1 Bb4,1 | G5,3 | ~G5,2 -,1 | C6,2 Ab5,1 | Eb5,1 Gb5,1 A5,1 | Bb5,2 G5,1 | Eb5,3 | Ab5,1 G5,1 F5,1 | Eb5,1 F5,2 | Eb5,3 | D5,2 -,1"),
 K=("Ab | Eb/G | Fm7 | Bb7 | Eb | Ab/Eb | Eb | Eb",None)),
7:dict(ten="Đôi tay kiên nhẫn",N=4,bpm=76,giong="C",
 A=("C | G/B | Am7 | Fmaj7 | C/E | Fmaj7 | Dm7 G | C","E5,1 E5,1 D5,1 E5,1 | D5,2 G4,2 | C5,1 C5,1 B4,1 C5,1 | A4,3 -,1 | G4,1 C5,1 E5,1 G5,1 | F5,1 E5,1 C5,2 | D5,1 F5,1 D5,1 B4,1 | C5,3 -,1"),
 B=("Am | Em | F | C | Dm7 | Am/C | Bbmaj7 | G7sus","A5,1.5 G5,.5 E5,2 | G5,1.5 E5,.5 B4,2 | A4,1 C5,1 F5,1.5 E5,.5 | E5,3 -,1 | F5,1.5 E5,.5 D5,1 A4,1 | C5,2 E5,2 | D5,1 F5,1 A5,1 F5,1 | G5,3 -,1"),
 C=("Fmaj7 | G | Am7 | C/E | Fmaj7 | G7sus G",None),K=("F | C/E | Dm7 G7sus | C | F/C | C",None)),
8:dict(ten="Đường về",N=4,bpm=80,giong="A",
 A=("A | E/G# | F#m7 | Dmaj7 | A/C# | Dmaj7 | Bm7 E7 | A","C#5,.5 E5,1.5 C#5,1 B4,1 | B4,2 G#4,1 B4,1 | A4,.5 C#5,1.5 E5,1 C#5,1 | C#5,2 A4,2 | E5,.5 A5,1.5 G#5,1 E5,1 | F#5,3 E5,1 | D5,1 F#5,1 E5,1 B4,1 | A4,3 -,1"),
 B=("F#m7 | C#m7 | D | A/C# | Bm7 | Dm6 | A/E | E7sus","A5,1.5 G#5,.5 F#5,1 E5,1 | E5,2 G#5,1 E5,1 | F#5,1.5 E5,.5 D5,1 A4,1 | C#5,3 -,1 | D5,1 F#5,1 A5,1 F#5,1 | F5,2 D5,1 B4,1 | C#5,1 E5,1 A5,2 | B5,1.5 A5,.5 E5,2"),
 C=("D | E/D | C#m7 | F#m7 | Bm7 | E7sus E7",None),K=("D | A/C# | Bm7 E7sus | A | D/A | A",None)),
9:dict(ten="Kim phút",N=4,bpm=70,giong="G",
 A=("Em7 | Cmaj7 | G | D/F# | Em7 | Cmaj7 | Am7 | Bm7","B4,2 E5,1 F#5,1 | G5,3 E5,1 | D5,2 B4,1 D5,1 | A4,3 -,1 | B4,2 E5,1 G5,1 | B5,2 G5,1 E5,1 | C5,1 E5,1 D5,1 C5,1 | B4,3 -,1"),
 B=("Cmaj7 | D | Bm7 | Em7 | Am7 | D7 | G | D/F#","E5,1.5 G5,.5 B5,2 | A5,2 F#5,1 D5,1 | F#5,2 D5,1 B4,1 | E5,3 G5,1 | E5,1 C5,1 E5,1 A5,1 | A5,1.5 G5,.5 F#5,2 | G5,2 D5,1 B4,1 | D5,3 -,1"),
 C=("Cmaj7 | D/C | Bm7 | Em7 | Am7 | D7sus D7",None),K=("Cmaj7 | G/B | Am7 D7sus | G | G",None)),
10:dict(ten="Phố ngủ yên",N=6,bpm=132,giong="Db",
 A=("Db | Gb/Db | Db | Ab/C | Bbm | Gb | Ebm7 | Ab7 | Db | Gb/Db | Fm7 | Bbm | Gb | Ab7 | Db | Db","F5,2 Ab5,1 F5,3 | Gb5,3 Db5,3 | F5,2 Eb5,1 Db5,3 | Eb5,5 -,1 | F5,3 Db5,3 | Bb4,2 Db5,1 Gb5,3 | Gb5,2 F5,1 Eb5,3 | C5,5 -,1 | F5,2 Ab5,1 F5,3 | Gb5,3 Bb5,3 | Ab5,2 F5,1 Eb5,3 | Db5,3 F5,3 | Gb5,2 F5,1 Db5,3 | Eb5,3 C5,3 | Db5,6 | ~Db5,3 -,3"),
 B=("Bbm7 | Ebm7 | Ab7 | Db/F | Gb | Gbm6 | Db/Ab | Ab7sus","Db5,2 F5,1 Ab5,3 | Gb5,3 Eb5,3 | Eb5,2 F5,1 Gb5,3 | F5,5 -,1 | Bb5,3 Gb5,3 | A5,3 Gb5,2 Eb5,1 | F5,3 Ab5,3 | Eb5,5 -,1"),
 K=("Gb | Db/F | Ebm7 | Ab7sus | Db | Gb/Db | Db | Db",None)),
"cot":dict(ten="Bài của Cót",N=4,bpm=68.5714,giong="D",
 M=("D | D",None),
 A=("D | A/C# | Bm7 | G | D/F# | G | Em7 A7 | D","A4,1 D5,1 F#5,1.5 E5,.5 | E5,2 C#5,1 A4,1 | B4,1 D5,1 F#5,1 A5,1 | G5,1.5 F#5,.5 D5,2 | A4,1 D5,1 F#5,1 A5,1 | B5,2 G5,2 | E5,1 G5,1 E5,1 C#5,1 | D5,3 -,1"),
 K=("G | A/G | F#m7 Bm7 | Em7 A7sus | D | D","B4,1 D5,1 G5,2 | A5,1.5 G5,.5 E5,2 | F#5,2 D5,1 F#5,1 | G5,1 E5,1 D5,2 | D5,4 | -,4"),
 K2=("G | D/F# | Em7 A7sus | D","B5,2 A5,1 G5,1 | F#5,3 D5,1 | E5,1 G5,1 E5,2 | D5,4")),
}
# ---------------- nhạc cụ: ("mau", tên mẫu) hoặc ("sf", số tiếng). k = kênh trái phải, vang = lượng vang
CU={"piano":dict(k="mau",pan=0,vang=.30),"dan_hac":dict(k="mau",ma="harp",pan=-.28,vang=.42),"vib":dict(k="mau",ma="vibes",pan=.22,vang=.40),"ctay":dict(k="mau",ma="chime",pan=.18,vang=.5),"phien":dict(k="mau",ma="glock",pan=.3,vang=.5),
 "day":dict(k="sf",p=49,pan=0,vang=.45,keo=1),"day2":dict(k="sf",p=48,pan=.1,vang=.45,keo=1),"cello":dict(k="sf",p=42,pan=.16,vang=.38,keo=1),"cla":dict(k="sf",p=71,pan=-.14,vang=.40,keo=1),"sao":dict(k="sf",p=73,pan=.12,vang=.42,keo=1),
 "gt":dict(k="sf",p=24,pan=-.2,vang=.28),"cel":dict(k="sf",p=8,pan=.25,vang=.42),"hop":dict(k="sf",p=10,pan=.2,vang=.42),"bas":dict(k="sf",p=32,pan=0,vang=.15),"cb":dict(k="sf",p=43,pan=.1,vang=.25,keo=1),"pizz":dict(k="sf",p=45,pan=.15,vang=.4)}
# ---------------- phối: mỗi đoạn = (tên đoạn, số ô lấy (None = hết), sức, {lớp: (kiểu, dB so với giai điệu, thêm)})
P=lambda k,db=-3.5,**q:(k,db,q); G=lambda db=0.,o=0,**q:("gia",db,dict(o=o,**q))
def phoi():
    F={}
    F["1a"]=[("A",4,.5,{"piano":P("tay8")}),("A",None,.6,{"piano":P("tay8"),"piano+":G()}),("A",None,.68,{"piano":P("tay8"),"piano+":G(hoa=1),"day":P("nen",-9)}),("B",None,.72,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-7),"cello":P("dem",-8)}),("A",None,.66,{"piano":P("tay8"),"cla":G(-1),"day":P("nen",-8)}),("C",None,.55,{"piano":P("thua"),"dan_hac":P("vet",-7),"day":P("nen",-7)}),("A",None,.74,{"piano":P("tay8"),"piano+":G(hoa=1),"cla":P("dem",-9,lo=62,hi=74),"day":P("nen",-6.5)}),("K",None,.5,{"piano":P("thua"),"day":P("nen",-8),"cel":P("lap",-11)})]
    F["1b"]=[("A",4,.5,{"dan_hac":P("hac8")}),("A",None,.6,{"dan_hac":P("hac8"),"piano":G()}),("B",None,.66,{"dan_hac":P("hac8"),"cla":G(-1),"day":P("nen",-8)}),("A",None,.66,{"dan_hac":P("hac8"),"piano":G(hoa=1),"cello":P("dem",-7)}),("C",None,.55,{"piano":P("thua"),"day":P("nen",-7)}),("B",None,.72,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-7)}),("A",None,.6,{"dan_hac":P("hac8"),"cla":G(-1),"cello":P("dem",-9)}),("K",None,.5,{"dan_hac":P("vet"),"piano":P("thua",-6),"day":P("nen",-9)})]
    F["2a"]=[("A",4,.5,{"gt":P("valse")}),("A",None,.6,{"gt":P("valse"),"cla":G(-1)}),("A",None,.66,{"gt":P("valse"),"cla":G(-1,hoa=1),"cello":P("dem",-7)}),("B",None,.7,{"gt":P("valse"),"piano":G(),"day":P("nen",-9)}),("A",None,.66,{"gt":P("valse"),"piano":G(hoa=1),"cello":P("dem",-7),"cel":P("lap",-11)}),("B",None,.72,{"gt":P("valse"),"cla":G(-1),"day":P("nen",-8),"bas":P("goc",-9)}),("A",8,.6,{"gt":P("valse"),"piano":G()}),("K",None,.5,{"gt":P("valse"),"cello":P("dem",-8)})]
    F["2b"]=[("A",4,.5,{"piano":P("valse")}),("A",None,.6,{"piano":P("valse"),"piano+":G()}),("B",None,.66,{"piano":P("valse"),"sao":G(-2),"day":P("nen",-9)}),("A",None,.62,{"dan_hac":P("valse"),"piano":G(hoa=1),"cello":P("dem",-7)}),("B",None,.7,{"piano":P("valse"),"piano+":G(),"day":P("nen",-8),"cello":P("dem",-9)}),("A",None,.66,{"piano":P("valse"),"cla":G(-1),"day":P("nen",-9)}),("K",None,.5,{"piano":P("valse"),"hop":P("lap",-12)})]
    F["3a"]=[("A",4,.5,{"gt":P("nhat")}),("A",None,.6,{"gt":P("nhat"),"piano":G()}),("A",None,.66,{"gt":P("nhat"),"piano":G(hoa=1),"bas":P("goc",-8)}),("B",None,.7,{"gt":P("nhat"),"piano":G(),"day":P("nen",-8),"bas":P("goc",-8)}),("C",None,.6,{"gt":P("nhat"),"vib":P("lap",-7),"day":P("nen",-8)}),("A",None,.68,{"gt":P("nhat"),"cla":G(-1),"cello":P("dem",-8),"bas":P("goc",-9)}),("B",None,.72,{"gt":P("nhat"),"piano":G(),"day":P("nen",-7.5),"bas":P("goc",-8)}),("A",None,.6,{"gt":P("nhat"),"piano":G()}),("K",None,.5,{"gt":P("nhat"),"day":P("nen",-9)})]
    F["3b"]=[("A",4,.5,{"piano":P("thua")}),("A",None,.58,{"piano":P("khoi"),"vib":G(-1)}),("B",None,.64,{"piano":P("khoi"),"vib":G(-1),"bas":P("goc",-8)}),("A",None,.66,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-9)}),("C",None,.6,{"piano":P("thua"),"cello":P("dem",-3),"day":P("nen",-8)}),("B",None,.7,{"piano":P("tay8"),"piano+":G(),"cello":P("dem",-8),"bas":P("goc",-9)}),("A",None,.62,{"piano":P("khoi"),"vib":G(-1),"day":P("nen",-9)}),("K",None,.5,{"piano":P("thua"),"vib":P("lap",-8)})]
    F["4a"]=[("A",4,.5,{"dan_hac":P("sau")}),("A",None,.62,{"dan_hac":P("sau"),"cello":G(0,o=-12)}),("B",None,.7,{"dan_hac":P("sau"),"cello":G(0,o=-12),"day":P("nen",-8)}),("A",None,.66,{"dan_hac":P("sau"),"piano":G(),"cello":P("dem",-7)}),("B",None,.74,{"dan_hac":P("sau"),"piano":G(),"cla":G(-7),"day":P("nen",-7)}),("A",None,.62,{"dan_hac":P("sau"),"cello":G(0,o=-12),"day":P("nen",-9)}),("K",None,.5,{"dan_hac":P("sau"),"day":P("nen",-8)})]
    F["4b"]=[("A",4,.5,{"piano":P("sau")}),("A",None,.62,{"piano":P("sau"),"piano+":G()}),("B",None,.68,{"piano":P("sau"),"cla":G(-1),"day":P("nen",-9)}),("A",None,.68,{"piano":P("sau"),"cla":G(-1),"cello":P("dem",-8)}),("B",None,.72,{"piano":P("sau"),"piano+":G(),"day":P("nen",-8)}),("A",None,.6,{"piano":P("sau"),"piano+":G(hoa=1),"cel":P("lap",-12)}),("K",None,.5,{"piano":P("sau"),"day":P("nen",-10)})]
    F["5a"]=[("A",2,.48,{"piano":P("thua")}),("A",None,.56,{"piano":P("thua"),"piano+":G()}),("A",None,.62,{"piano":P("khoi"),"piano+":G(),"day":P("nen",-8)}),("B",None,.68,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-7)}),("C",None,.55,{"piano":P("thua"),"ctay":P("lap",-7),"day":P("nen",-7)}),("B",None,.7,{"piano":P("tay8"),"cello":G(0,o=-12),"day":P("nen",-8)}),("A",None,.58,{"piano":P("thua"),"piano+":G(),"cello":P("dem",-9)}),("K",None,.48,{"piano":P("thua"),"day":P("nen",-8)})]
    F["5b"]=[("A",2,.48,{"dan_hac":P("vet")}),("A",None,.56,{"dan_hac":P("hac8"),"cla":G(-1)}),("B",None,.64,{"dan_hac":P("hac8"),"piano":G(),"day":P("nen",-8)}),("A",None,.6,{"piano":P("thua"),"piano+":G(),"cello":P("dem",-7)}),("C",None,.55,{"dan_hac":P("vet"),"day":P("nen",-6)}),("B",None,.7,{"piano":P("tay8"),"piano+":G(),"cla":P("dem",-9,lo=60,hi=72),"day":P("nen",-8)}),("K",None,.48,{"dan_hac":P("vet"),"ctay":P("lap",-9),"day":P("nen",-9)})]
    F["6a"]=[("A",4,.5,{"piano":P("valse")}),("A",None,.62,{"piano":P("valse"),"piano+":G()}),("B",None,.68,{"piano":P("valse"),"cla":G(-1),"cello":P("dem",-8)}),("A",None,.68,{"piano":P("valse"),"piano+":G(hoa=1),"day":P("nen",-9)}),("B",None,.72,{"piano":P("valse"),"piano+":G(),"day":P("nen",-8),"cla":P("dem",-9,lo=63,hi=75)}),("A",None,.64,{"piano":P("valse"),"cla":G(-1),"cello":P("dem",-9)}),("K",None,.5,{"piano":P("valse"),"cel":P("lap",-12)})]
    F["6b"]=[("A",4,.5,{"dan_hac":P("valse")}),("A",None,.6,{"dan_hac":P("valse"),"cello":G(0,o=-12)}),("B",None,.66,{"gt":P("valse"),"piano":G(),"cello":P("dem",-8)}),("A",None,.66,{"gt":P("valse"),"dan_hac":P("vet",-9),"piano":G(hoa=1)}),("B",None,.7,{"dan_hac":P("valse"),"cla":G(-1),"day":P("nen",-8)}),("A",None,.62,{"dan_hac":P("valse"),"cello":G(0,o=-12),"day":P("nen",-10)}),("K",None,.5,{"dan_hac":P("valse"),"day":P("nen",-9)})]
    F["7a"]=[("A",4,.5,{"piano":P("tay8")}),("A",None,.58,{"piano":P("tay8"),"piano+":G()}),("A",None,.64,{"piano":P("tay8"),"piano+":G(),"cello":P("dem",-6)}),("B",None,.72,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-7)}),("A",None,.66,{"piano":P("tay8"),"piano+":G(hoa=1),"cello":P("dem",-7),"phien":P("lap",-12)}),("C",None,.58,{"piano":P("tay8",-1),"day":P("nen",-6)}),("B",None,.74,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-6.5),"cello":P("dem",-8)}),("A",None,.6,{"piano":P("tay8"),"piano+":G()}),("K",None,.5,{"piano":P("tay8"),"day":P("nen",-9)})]
    F["7b"]=[("A",4,.5,{"gt":P("nhat")}),("A",None,.6,{"gt":P("nhat"),"cla":G(-1)}),("B",None,.66,{"gt":P("nhat"),"cla":G(-1),"cello":P("dem",-7)}),("A",None,.62,{"gt":P("nhat"),"vib":G(-1),"bas":P("goc",-8)}),("C",None,.6,{"gt":P("nhat"),"day":P("nen",-7),"cel":P("lap",-11)}),("B",None,.72,{"gt":P("nhat"),"piano":G(),"day":P("nen",-8),"bas":P("goc",-8)}),("A",None,.62,{"gt":P("nhat"),"piano":G(hoa=1),"cello":P("dem",-9)}),("K",None,.5,{"gt":P("nhat"),"day":P("nen",-9)})]
    F["8a"]=[("A",4,.52,{"gt":P("nhat")}),("A",None,.62,{"gt":P("nhat"),"piano":G()}),("A",None,.68,{"gt":P("nhat"),"piano":G(hoa=1),"bas":P("goc",-8)}),("B",None,.74,{"gt":P("nhat"),"piano":G(),"day":P("nen",-8),"bas":P("goc",-8)}),("A",None,.68,{"gt":P("nhat"),"sao":G(-2),"cello":P("dem",-8),"bas":P("goc",-9)}),("C",None,.62,{"gt":P("nhat"),"piano":P("lap",-6),"day":P("nen",-7)}),("B",None,.76,{"gt":P("nhat"),"piano":G(),"day":P("nen",-7),"bas":P("goc",-8)}),("A",None,.64,{"gt":P("nhat"),"piano":G()}),("K",None,.5,{"gt":P("nhat"),"day":P("nen",-9)})]
    F["8b"]=[("A",4,.5,{"piano":P("khoi")}),("A",None,.6,{"piano":P("khoi"),"piano+":G()}),("B",None,.68,{"piano":P("tay8"),"piano+":G(),"cello":P("dem",-8)}),("A",None,.66,{"piano":P("tay8"),"cla":G(-1),"day":P("nen",-9)}),("C",None,.6,{"dan_hac":P("hac8"),"day":P("nen",-7)}),("B",None,.72,{"dan_hac":P("hac8"),"piano":G(),"day":P("nen",-7.5)}),("A",None,.6,{"piano":P("khoi"),"piano+":G(hoa=1)}),("K",None,.5,{"piano":P("thua"),"day":P("nen",-9)})]
    F["9a"]=[("A",4,.5,{"dan_hac":P("hac8")}),("A",None,.6,{"dan_hac":P("hac8"),"piano":G()}),("B",None,.66,{"dan_hac":P("hac8"),"piano":G(),"day":P("nen",-8)}),("A",None,.66,{"dan_hac":P("hac8"),"cla":G(-1),"cello":P("dem",-7)}),("C",None,.6,{"piano":P("tay8",-1),"day":P("nen",-6.5)}),("B",None,.74,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-7),"cello":P("dem",-9)}),("A",None,.6,{"dan_hac":P("hac8"),"piano":G(),"vib":P("lap",-10)}),("K",None,.5,{"dan_hac":P("vet"),"day":P("nen",-8)})]
    F["9b"]=[("A",4,.5,{"piano":P("tay8")}),("A",None,.6,{"piano":P("tay8"),"sao":G(-2)}),("B",None,.66,{"piano":P("tay8"),"piano+":G(),"cello":P("dem",-7)}),("C",None,.6,{"piano":P("thua"),"vib":P("lap",-6),"day":P("nen",-7)}),("A",None,.64,{"gt":P("nhat"),"piano":G(hoa=1),"day":P("nen",-9)}),("B",None,.7,{"gt":P("nhat"),"cla":G(-1),"cello":P("dem",-8),"day":P("nen",-9)}),("A",None,.58,{"piano":P("tay8"),"piano+":G()}),("K",None,.48,{"piano":P("thua"),"day":P("nen",-9)})]
    F["10a"]=[("A",4,.5,{"piano":P("sau")}),("A",None,.58,{"piano":P("sau"),"hop":G(-3)}),("B",None,.64,{"piano":P("sau"),"piano+":G(),"day":P("nen",-8)}),("A",None,.62,{"piano":P("sau"),"piano+":G(),"cello":P("dem",-8)}),("B",None,.68,{"piano":P("sau"),"cla":G(-1),"day":P("nen",-8)}),("A",None,.56,{"piano":P("sau"),"cel":G(-3),"day":P("nen",-10)}),("K",None,.46,{"piano":P("sau"),"day":P("nen",-9)})]
    F["10b"]=[("A",4,.5,{"dan_hac":P("sau")}),("A",None,.58,{"dan_hac":P("sau"),"cla":G(-1)}),("B",None,.66,{"dan_hac":P("sau"),"cello":G(0,o=-12),"day":P("nen",-9)}),("A",None,.62,{"dan_hac":P("sau"),"piano":G(hoa=1),"day":P("nen",-9)}),("B",None,.68,{"piano":P("sau"),"piano+":G(),"cello":P("dem",-9),"day":P("nen",-9)}),("A",8,.54,{"dan_hac":P("sau"),"piano":G()}),("K",None,.46,{"dan_hac":P("sau"),"ctay":P("lap",-9)})]
    F["1t"]=[("A",4,.5,{"piano":P("tay8")}),("A",None,.6,{"piano":P("tay8"),"piano+":G()}),("B",None,.68,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-8)}),("A",None,.66,{"dan_hac":P("hac8"),"cla":G(-1),"cello":P("dem",-8)}),("C",None,.58,{"piano":P("thua"),"dan_hac":P("vet",-7),"day":P("nen",-7)}),("B",None,.72,{"dan_hac":P("hac8"),"cello":G(0,o=-12),"day":P("nen",-8)}),("A",None,.68,{"piano":P("tay8"),"piano+":G(hoa=1),"day":P("nen",-7.5)}),("A",None,.6,{"dan_hac":P("hac8"),"piano":G(),"cel":P("lap",-12)}),("K",None,.48,{"piano":P("thua"),"day":P("nen",-8)})]
    F["2n"]=F["2a"][:-1]+F["2b"][4:6]+F["2a"][6:7]+F["2a"][-1:]; F["6n"]=F["6a"][:-1]+F["6b"][3:6]+F["6a"][-1:]; F["8n"]=F["8a"][:-1]+F["8b"][4:7]+F["8a"][-1:]      # bản dài cho giờ nghỉ
    F["mo"]=[("M",None,.5,{"dan_hac":P("hac8"),"day":P("nen",-10)}),("A",None,.62,{"dan_hac":P("hac8"),"piano":G(),"day":P("nen",-8),"cello":P("dem",-9)}),("K",None,.6,{"dan_hac":P("hac8"),"cla":G(-2),"day":P("nen",-8),"cel":P("lap",-12)})]
    F["ket"]=[("A",None,.6,{"piano":P("tay8"),"piano+":G(),"day":P("nen",-8),"cello":P("dem",-9)}),("K2",None,.54,{"piano":P("thua"),"piano+":G(),"cla":G(-9),"day":P("nen",-7),"dan_hac":P("vet",-9)})]
    return F
PHOI=phoi(); NHIP_RIENG={"1t":60.,"ket":60.}                               # hai bài này nghe cùng tiếng tích tắc nên giữ đúng 60 nhịp/phút
THANG={"D":2,"G":7,"F":5,"Bb":10,"C":0,"Eb":3,"A":9,"Db":1}
# ---------------- viết nốt cho từng lớp. Mỗi nốt: (phách, cao, dài phách, lực 0..1, trễ giây)
def viet(ma):
    """trả (danh sách lớp {tên: [nốt]}, dB lớp theo đoạn, đường nhịp phách->giây, dài giây)"""
    so=ma[:-1] if ma[0].isdigit() else "cot"; B=BAI[int(so) if so!="cot" else so]; N=B["N"]; bpm=NHIP_RIENG.get(ma,B["bpm"]*({"b":.97}.get(ma[-1],1.) if ma[0].isdigit() else 1)); rg=np.random.default_rng(zlib.crc32(ma.encode())); thang={(THANG[B["giong"]]+k)%12 for k in (0,2,4,5,7,9,11)}
    L={}; t0=0; o=0; cuoi=[]; doan=PHOI[ma]
    for iz,(ten,so_o,suc,lop) in enumerate(doan):
        C,M=B[ten]; C=doc_cung(C,N); M=doc_gia(M,N) if M else []; n=so_o or round((C[-1][0]+C[-1][1])/N); C=[c for c in C if c[0]<n*N-1e-6]; M=[m for m in M if m[0]<n*N-1e-6]; het=iz==len(doan)-1; co_gia=any(v[0]=="gia" for v in lop.values())
        gm=M if co_gia else []; V=xep(C,gm,53,69); Vt=xep(C,gm,55,74); Vg=xep(C,gm,52,67)      # thế bấm piano, đàn hạc/dây, guitar
        for lp,(kieu,db,q) in lop.items():
            E=[]; a=lambda t,m,d,v,tre=0.: E.append([t,int(m),d,v,tre])
            vong=Vg if lp=="gt" else Vt if lp in("dan_hac","day") else V
            if kieu=="gia":                                              # giai điệu: hát theo câu, luyến, trễ một chút sau phần đệm
                H=list(M)
                if q.get("hoa"):                                         # nhắc lại thì thêm nốt lướt trong giọng
                    H2=[]
                    for i,(t,m,d) in enumerate(H):
                        nx=H[i+1][1] if i+1<len(H) and abs(H[i+1][0]-t-d)<1e-6 else None; k=[p for p in range(min(m,nx or m)+1,max(m,nx or m)) if p%12 in thang] if nx else []
                        if d>=1 and len(k)==1 and rg.random()<.6: H2+=[(t,m,d-.5),(t+d-.5,k[0],.5)]
                        else: H2.append((t,m,d))
                    H=H2
                tb=np.mean([m for _,m,_ in H]);
                for t,m,d in H: a(t,m+q.get("o",0),d*(1.02 if CU[lp.strip("+")].get("keo") else 1.0),.62+(m-tb)*.012+(.05 if (t%N)==0 else 0)+rg.normal(0,.02),.012)
            elif kieu in("tay8","hac8","nhat","valse","sau","thua","khoi","vet"):
                for i,((t,d,c,v),nx) in enumerate(zip(vong,vong[1:]+[None])):
                    o_=int(t//N); xong_cau=(o_%4==3); cc=het and t+d>=n*N-1e-6; b=tram(c["bas"],33 if lp!="dan_hac" else 38,46 if lp!="gt" else 51)
                    if lp=="gt" and b<40: b+=12
                    q5=[p for p in range(b+5,b+13) if p%12 in c["pcs"] and p<v[0] and not any(abs(p-m) in(1,13) for m in v)] or [b+12 if b+12<v[0] else v[0]]; q5=q5[-1]; e=t+d; gi=lambda x:max(.4,e-x+.12); k=len(v)
                    if cc:                                               # hợp âm kết: rải chậm rồi ngân
                        for j,m in enumerate([b,b+12 if b+12<v[0] else v[0]]+list(v)+[v[0]+12]): a(t+j*(.22 if kieu!="nhat" else .16),m,d+2-j*.2,.46-j*.015)
                        continue
                    if kieu in("tay8","hac8"):
                        mau=[(0,b,.50),(.5,q5,.34),(1,v[1],.36),(1.5,v[2],.38),(2,v[3 if k>3 else 2],.42),(2.5,v[2],.34),(3,v[1],.35),(3.5,v[0],.31)]
                        if kieu=="hac8": mau=[(0,b,.5),(.5,v[0],.38),(1,v[1],.40),(1.5,v[2],.42),(2,v[-1],.46),(2.5,v[2],.38),(3,v[1],.38),(3.5,v[2],.34)]
                        w=(o_*7+iz)%3
                        if w==1: mau[5],mau[6]=(2.5,v[1],.34),(3,v[2],.36)
                        if w==2: mau[1]=(.5,v[0],.33); mau[7]=(3.5,v[1],.30)
                        if xong_cau and o_%8==7: mau=mau[:5]+[(3,v[1],.32)]
                        for x,m,s in mau:
                            if x<d-1e-6: a(t+x,m,gi(t+x),s)
                    elif kieu=="khoi":
                        a(t,b,gi(t),.48); [a(t+1+j*.03,m,gi(t+1) if d<=2 else 1.95,.34+.02*j) for j,m in enumerate(v[-3:])] if d>1 else 0
                        if d>=4: [a(t+3+j*.025,m,1.05,.28) for j,m in enumerate(v[-3:-1])]; a(t+2,q5,2.05,.33)
                    elif kieu=="thua":
                        a(t,b,gi(t),.48); [a(t+.75+j*(.5 if d>=4 else .33),m,gi(t+.75+j*.5),.36-.015*j) for j,m in enumerate(v)]
                    elif kieu=="vet":                                    # đàn hạc vuốt nhẹ, mỗi hợp âm một lần
                        [a(t+j*.17,m,gi(t),.40-.012*j) for j,m in enumerate([b]+list(v)+([v[0]+12] if d>=3 else []))]
                    elif kieu=="nhat":                                   # guitar nhặt: ngón cái đi trầm, ngón khác xen
                        mau=[(0,b,.52),(.5,v[1],.32),(1,v[2],.38),(1.5,v[0],.30),(2,q5,.44),(2.5,v[2],.33),(3,v[-1],.40),(3.5,v[1],.30)]
                        w=(o_*5+iz)%3
                        if w==1: mau[2]=(1,v[-1],.38); mau[6]=(3,v[2],.38)
                        if w==2: mau.pop(1)
                        if d<=2: mau=mau[:4]
                        if xong_cau and o_%8==7: mau=mau[:5]+[(3,v[2],.34)]
                        [a(t+x,m,min(gi(t+x),2.4),s) for x,m,s in mau if x<d-1e-6]
                    elif kieu=="valse":
                        a(t,b,min(d,2.6) if lp=="gt" else gi(t),.50); up=v[-3:] if o_%2==0 else v[-2:]
                        if lp in("gt","dan_hac"): [a(t+x,m,gi(t+x),s) for x,m,s in (((.5,v[0],.28),(1,v[1],.36),(1.5,v[2],.30),(2,v[-1],.36),(2.5,v[1],.28)) if o_%8!=7 else ((1,v[1],.36),(1.5,v[2],.30),(2,v[-1],.34),(2.5,v[0],.26)))]
                        else: [a(t+1+j*.02,m,1.05,.31) for j,m in enumerate(v[-3:])]; [a(t+2+j*.02,m,.95,.27) for j,m in enumerate(up)] if o_%4!=3 else None
                    elif kieu=="sau":
                        mau=[(0,b,.5),(1,q5 if lp=="piano" else v[0],.33),(2,v[1],.35),(3,v[-1],.42),(4,v[2],.34),(5,v[1],.31)]
                        if (o_+iz)%2: mau[2],mau[4]=(2,v[2],.35),(4,v[1],.33)
                        if xong_cau and o_%8==7: mau=mau[:4]
                        [a(t+x,m,gi(t+x),s) for x,m,s in mau if x<d-1e-6]
            elif kieu=="nen":                                            # dây nền: nốt chung giữ nguyên qua hợp âm
                mo={};
                for t,d,c,v in Vt:
                    v=[p-12 if p>69 else p for p in v]; v=sorted(set(p for p in v if not (c["bay"] is not None and (c["bay"]-c["goc"])%12==11 and p%12==c["goc"])))[:3]; s=set(v)|{tram(c["bas"],40,51)}
                    for p in list(mo):
                        if p not in s: a(mo[p],p,t-mo[p]+.15,.5); del mo[p]
                    for p in s: mo.setdefault(p,t)
                for p,t in mo.items(): a(t,p,n*N-t+(2 if het else .1),.5)
            elif kieu=="dem":                                            # bè đối: bậc 3 / bậc 7 của hợp âm, đi gần nhất
                lo,hi=q.get("lo",50),q.get("hi",64); cu=(lo+hi)//2; U=[]
                for t,d,c,v in V:
                    chon=[p for p in range(lo,hi+1) if p%12 in ({c["ba"],c["bay"]}-{None} or set(c["pcs"]))]+[p for p in range(lo,hi+1) if p%12 in c["pcs"]]; me=[m for b,m,x in gm if b<t+d and b+x>t]
                    p=min(chon,key=lambda p:abs(p-cu)+(0 if p%12 in(c["ba"],c["bay"]) else 1.2)+(6 if any(abs(p-m)==1 or m-p==13 for m in me) else 0)+(6 if any(abs(p-m) in(1,13) for m in v) else 0)+(1 if p==cu else 0)); cu=p
                    if U and U[-1][1]==p: U[-1][2]+=d
                    else: U.append([t,p,d])
                for t,p,d in U: a(t,p,d*1.01,.5)
            elif kieu=="goc":
                for t,d,c,v in V: b=tram(c["bas"],28,39); a(t,b,d*.92,.5); (d>=4 and int(t//N)%2 and a(t+d-1,b+12 if b<34 else b+7 if (b+7)%12 in c["pcs"] else b,.8,.36))
            elif kieu=="lap":                                            # chấm sáng: đáp lại lúc giai điệu ngân
                for t,d,c,v in V:
                    if co_gia:
                        g=[(b+x*0,x) for b,m,x in M if t-1e-6<=b<t+d and x>=2.9*(N/4 if N!=6 else 1.5)]
                        if not g: continue
                        x0=g[0][0]+(1. if N!=6 else 2)
                    else: x0=t+(1 if N!=6 else 1)
                    if d<2: continue
                    U=[p for p in range(77,92) if p%12 in c["pcs"] and p%12!=(c["bay"] if c["bay"] is not None and c["ba"] is not None and (c["bay"]-c["goc"])%12==11 else -1)]; i=int(rg.integers(0,max(1,len(U)-3))); buoc=.5 if N!=6 else 1.
                    if lp in("vib","ctay","piano"): U=[p-12 for p in U]
                    for j,p in enumerate((U[i:i+3] if rg.random()<.6 else U[i:i+3][::-1])): a(x0+j*buoc,p,2.,.42-.04*j)
            # sắc thái: vồng theo câu 4 ô, to nhỏ theo đoạn, lệch tay
            tr=0.
            for x in sorted(E,key=lambda x:x[0]):
                f=(x[0]/N)%4/4; x[3]=float(np.clip(x[3]*(suc/.62)*(1+.09*np.sin(np.pi*f))+rg.normal(0,.018),.12,.95)); tr=.75*tr+rg.normal(0,.005); x[4]+=tr+abs(rg.normal(0,.003)); x[0]+=t0
            L.setdefault(lp,[]).append((t0,n*N,db+(suc-.66)*16,kieu,E))
        t0+=n*N; cuoi.append(t0)
    # đường nhịp: thở theo câu, chậm dần ở cuối bài
    het=t0; tt=np.arange(0,het+8,.25); f=np.ones(len(tt));
    if ma not in NHIP_RIENG:
        f+=.012*np.sin(2*np.pi*tt/(8*N)+1)+.010*np.sin(2*np.pi*tt/(4*N)-1.2); f-=.035*np.clip((tt%(8*N)-(8*N-1.5))/1.5,0,1)
        f-=.26*np.clip((tt-(het-3*N))/(2.2*N),0,1)**1.4
    g=np.r_[0,np.cumsum(.25*60/bpm/f)][:-1]; nhip=lambda b:np.interp(b,tt,g)
    return L,nhip,float(nhip(het)),B
# ---------------- chơi mẫu
@functools.lru_cache(None)
def mau(ma):
    R={}
    for f in os.listdir(O+"/tieng/nhac_cu"):
        m=re.match(ma+r"_(\d+)\.ogg$",f)
        if m: R[int(m[1])]=sf.read(f"{O}/tieng/nhac_cu/{f}",dtype="float32",always_2d=True)[0]
    return R
@functools.lru_cache(260)
def not_(ma,m,q):                                                      # q = lực 0..20
    v=q/20;
    def lay(k):
        R=mau(k); g=min(R,key=lambda x:(abs(x-m),x)); x=R[g]; r=2**((m-g)/12)
        if g==m: return x
        u=np.arange(0,len(x)-3,r); i=np.maximum(1,u.astype(int)); a=(u-i)[:,None].astype(np.float32); y0,y1,y2,y3=x[i-1],x[i],x[i+1],x[np.minimum(i+2,len(x)-1)]
        return y1+.5*a*(y2-y0+a*(2*y0-5*y1+4*y2-y3+a*(3*(y1-y2)+y3-y0)))              # nội suy bậc 3
    if ma=="piano":
        w=np.clip((v-.45)/.35,0,1); x=lay("piano1")
        if w>0: y=lay("piano2"); n=min(len(x),len(y)); x=x[:n]*np.cos(w*np.pi/2)+y[:n]*np.sin(w*np.pi/2)
        x=loc(x,1700+3600*v,o=1); x=loc(x,5200+4000*v,o=1)              # nỉ: dịu dải cao
    else: x=lay(ma); x=loc(x,3500+7000*v,o=1)
    return (x*(.30+.9*v)**1.7*1.6).astype(np.float32)
def choi_mau(ten,E,nhip,n):
    ma=CU[ten].get("ma",ten); y=np.zeros((n,2),np.float32); xa={"piano":.13,"harp":.5,"vibes":.3,"chime":.6,"glock":.8}.get(ma,.3)
    for b,m,d,v,tre in E:
        while m>98: m-=12
        s=max(0,nhip(b)+tre); e=nhip(b+d)+tre; x=not_(ma,m,int(round(v*20))); i=int(s*SR); k=int((e-s)*SR); r=int(xa*(1.6 if m<48 else 1)*4*SR); x=x[:min(k+r,n-i)].copy()
        if len(x)>k: x[k:]*=np.exp(-np.arange(len(x)-k)/(r/4.5))[:,None].astype(np.float32); h=min(400,len(x)); x[-h:]*=np.linspace(1,0,h,dtype=np.float32)[:,None]
        y[i:i+len(x)]+=x
    return y
def choi_sf(ten,E,nhip,n):
    c=CU[ten]; D=[]; keo=c.get("keo")
    for b,m,d,v,tre in E:
        s=max(0,nhip(b)+tre); e=nhip(b+d)+tre+(.03 if keo else 0); D+= [(s,2,"on",m,int(np.clip(28+v*92,20,112))),(e,1,"off",m,0)]
        if keo:                                                          # hơi / vĩ: nở ra rồi thu lại trong từng nốt
            L=e-s; K=np.linspace(0,1,max(3,int(L/.12))); nen=62+34*v; g=nen+(16*np.sin(np.pi*np.clip(K,0,1)**.8) if L>.9 else 8)
            if ten.startswith("day"): g=88+12*np.sin(2*np.pi*(s+K*L)/9.7)
            D+=[(s+k*L,0,"cc",11,int(np.clip(q,20,127))) for k,q in zip(K,np.broadcast_to(g,K.shape))]
    mf=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=1000000)); tr.append(mido.Message("program_change",program=c["p"])); tr+= [mido.Message("control_change",control=7,value=100),mido.Message("control_change",control=91,value=0),mido.Message("control_change",control=93,value=0)]; u=0
    dem={}
    for t,_,k,m,v in sorted(D):
        if k=="on": dem[m]=dem.get(m,0)+1
        if k=="off":
            dem[m]-=1
            if dem[m]>0: continue
        x=int(round(t*1000)); g=mido.Message("control_change",control=m,value=v) if k=="cc" else mido.Message("note_on",note=m,velocity=v); tr.append(g.copy(time=max(0,x-u))); u=max(u,x)
    tr.append(mido.MetaMessage("end_of_track",time=4000))
    with tempfile.TemporaryDirectory() as d:
        mf.save(d+"/n.mid"); subprocess.run(["fluidsynth","-ni","-q","-g",".6","-r",str(SR),"-o","synth.reverb.active=0","-o","synth.chorus.active=0","-o","synth.dynamic-sample-loading=1","-O","float","-F",d+"/n.wav",SF,d+"/n.mid"],check=True); y=sf.read(d+"/n.wav",dtype="float32")[0]
    y=y[:n]; return np.pad(y,((0,n-len(y)),(0,0)))
def vang(x,phong=.76):
    from pedalboard import Reverb
    x=loc(x,220,"high"); x=np.roll(x,int(.022*SR),axis=0); y=Reverb(room_size=phong,damping=.62,wet_level=1,dry_level=0,width=1)(x.astype(np.float32).T,SR).T; return loc(y,5200)
def nen_tay(y):                                                      # như người chỉnh tiếng: kéo đoạn quá nhỏ / quá to về gần nhau, rồi nén nhẹ
    from pedalboard import Compressor
    h=SR//2; n=len(y)//h; e=10*np.log10((loc(y,120,"high")[:n*h]**2).reshape(n,-1).mean(1)+1e-9); k=int(14/.5)|1; w=np.hanning(k+2)[1:-1]; w/=w.sum(); m=np.maximum(e,e.max()-26); q=np.convolve(np.pad(m,k//2,mode="edge"),w,"valid"); g=np.clip(-.45*(q-np.median(q)),-5,5); j=max(1,n-40); g[j:]=np.minimum(g[j:],g[j-1]);       # đuôi bài để tắt tự nhiên
    g=np.interp(np.arange(len(y)),np.arange(n)*h+h/2,g); y=y*10**(g/20)[:,None]
    y=y*10**((-20-lufs(y))/20); y=Compressor(threshold_db=-24,ratio=1.8,attack_ms=25,release_ms=280)(y.astype(np.float32).T,SR).T.astype(float); y=y*10**((-20-lufs(y))/20); return np.where(abs(y)>.4,np.sign(y)*(.4+.2*np.tanh((abs(y)-.4)/.2)),y)
def lam(ma,duoi=6.,muc=-20.5):
    """một bài -> float32 stereo 48 kHz, to `muc` LUFS"""
    L,nhip,dai,B=viet(ma); n=int((dai+duoi)*SR); kho=np.zeros((n,2),np.float32); gui=np.zeros((n,2),np.float32); T={}
    for lp,D in L.items():
        c=CU[lp.strip("+")]; E=[x for d in D for x in d[4]]
        if not E: continue
        y=(choi_mau if c["k"]=="mau" else choi_sf)(lp.strip("+"),E,nhip,n); K=D[0][3]
        g=np.interp(np.arange(0,n,480)/SR,*zip(*[p for t0,N,db,k,_ in D for p in ((float(nhip(t0))+.05,db),(float(nhip(t0+N))-.05,db))]))    # dB theo từng đoạn (nốt đã có sắc thái riêng)
        l=lufs(y); goc=-25.2 if K=="gia" and lp.startswith("piano") else -27. if K=="goc" else -23.; T[lp]=(K,round(l,1)); base=np.mean([d[2] for d in D]); h=10**((goc-l+base+(g-base)*.45)/20); h=np.interp(np.arange(n),np.arange(0,n,480),h).astype(np.float32)[:,None]
        p=c["pan"]; y*=h*np.array([[min(1,1-p),min(1,1+p)]],np.float32);
        if lp.startswith("day"): y=loc(y,4200).astype(np.float32)
        kho+=y; gui+=y*c["vang"]
    y=kho+vang(gui)*.75; y=loc(y,38,"high"); y=nen_tay(y); y=y*10**((muc-lufs(y))/20); h=int(4.5*SR); y[-h:]*=(np.cos(np.linspace(0,np.pi,h))[:,None]+1)/2
    return y.astype(np.float32),dai,T
def kiem():
    TEN="C C# D Eb E F F# G Ab A Bb B".split(); ten=lambda m:TEN[m%12]+str(m//12-1); xau=0
    for k,B in BAI.items():
        for s in ("A","B","M","K","K2"):
            if s not in B or not B[s][1]: continue
            C=doc_cung(B[s][0],B["N"]); M=doc_gia(B[s][1],B["N"]); assert C[-1][0]+C[-1][1]>=M[-1][0]+M[-1][2]-1e-6
            for b,m,d in M:
                c=[c for t,x,c in C if t<=b<t+x][0];
                if m%12 not in c["pcs"] and (d>=1.5 or (b%(B["N"]/2 if B["N"]!=3 else 3)==0 and d>=1)): print("bai",k,s,"o",int(b//B["N"])+1,ten(m),"ngoai",c["ten"],"dai",d)
    for ma in PHOI:                                                        # mọi nốt cùng vang: tìm nửa cung / quãng 9 thứ chồng lâu
        L,nhip,dai,B=viet(ma); E=[(x[0],x[0]+x[2],x[1],lp) for lp,D in L.items() for d in D for x in d[4] if d[3]!="lap"]; E.sort(); z={}
        for i,(a,b,m,l) in enumerate(E):
            for a2,b2,m2,l2 in E[i+1:]:
                if a2>=b: break
                q=min(b,b2)-a2
                if abs(m-m2) in(1,13) and q>.9: z.setdefault((min(m,m2)%12,max(m,m2)%12,l,l2),[]).append(round(a2/B["N"],1))
        print(ma,B["ten"],f"{dai:.0f}s","so not",len(E),"cham nua cung >0.9 phach:",{f"{TEN[k[0]]}-{TEN[k[1]]} {k[2]}/{k[3]}":len(v) for k,v in z.items()})
if __name__=="__main__":
    if sys.argv[1]=="kiem": kiem()
    elif sys.argv[1]=="tatca":                                             # python bai_nhac.py tatca <thư mục> [phần/tổng]
        i,n=map(int,(sys.argv[3] if len(sys.argv)>3 else "0/1").split("/")); os.makedirs(sys.argv[2],exist_ok=True)
        for ma in [m for m in PHOI if not os.path.exists(f'{sys.argv[2]}/{m}.npy')][i::n]: y,d,T=lam(ma); np.save(f"{sys.argv[2]}/{ma}.npy",y); print(ma,round(d,1),{k:float(v[1]) for k,v in T.items()},"dinh",round(float(abs(y).max()),2),flush=True)
    else: y,d,T=lam(sys.argv[1]); print(sys.argv[1],round(d,1),T,"dinh",abs(y).max()); wavfile.write(sys.argv[2],SR,(np.clip(y,-1,1)*32767).astype(np.int16))
