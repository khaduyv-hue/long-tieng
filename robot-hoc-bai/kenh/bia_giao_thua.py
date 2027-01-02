# nền ảnh bìa video 2 (chưa chữ): python bia_giao_thua.py THU ra.png [giây pháo]; chữ ở bia_chu.py
import sys,os,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFilter
ra=sys.argv[2]; TG=float(sys.argv[3]) if len(sys.argv)>3 else 5.
sys.argv=["g",sys.argv[1],"x"]; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/giao_thua"); import ghep_gt as G
D=G.D; c=G.canh("G2"); f=c.nen.copy(); f[c.R]=c.v[0].astype(np.float32)/255; f=G.l2.phao_hoa(f,TG,G.PH,c.troi,phan_chieu=False,tai_cho=True); G.l2.tuyet(f,31.,hat=5,manh=.9,tranh=c.tranh,co=1.45,tai_cho=True)
cv2.imwrite(ra,(np.clip(f,0,1)*255+.5).astype(np.uint8))
