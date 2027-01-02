"""Vẽ viền nét + ghép nền tranh: python anime_ghep.py nhan_vat.exr nen.png ra.png [rộng]"""
import sys,numpy as np,OpenEXR; from PIL import Image,ImageFilter; from scipy.ndimage import uniform_filter,binary_dilation,gaussian_filter,zoom
ch={k:np.asarray(c.pixels,np.float32) for p in OpenEXR.File(sys.argv[1]).parts for k,c in p.channels.items()}
g=lambda s:next(v for k,v in ch.items() if s in k)
C=g("Combined"); N=np.dstack([g("Normal."+a) for a in "XYZ"]); Z=np.minimum(g("Depth"),50); I=g("Material Index"); A=C[...,3]; fg=A>.5
def edge(X,th):
    e=np.zeros(fg.shape,bool); d=np.abs(X[:,1:]-X[:,:-1]); d=d.max(2) if d.ndim==3 else d; e[:,1:]|=d>th; d=np.abs(X[1:]-X[:-1]); d=d.max(2) if d.ndim==3 else d; e[1:]|=d>th; return e
out=edge(A,.5); im=edge(I,.5)&fg; dz=edge(Z*fg,.022)&fg; cr=edge(gaussian_filter(N,(1.2,1.2,0)),.20)&fg&(I>0); L=fg.shape[1]/3840
rd=lambda m,r:binary_dilation(m,iterations=max(1,int(r*L))); line=np.maximum(np.maximum(rd(out|dz,2.6)*1.,rd(im,1.8)*.9),rd(cr,.9)*.55); line=gaussian_filter(line.astype(np.float32),.8)
s=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,0,None)**(1/2.4)-.055); rgb=np.clip(s(C[...,:3]/np.maximum(A[...,None],1e-4)),0,1); ink=np.array([.16,.10,.14]); sk=np.array([.45,.20,.20]); al=np.clip(A,0,1)[...,None]
BG=Image.open(sys.argv[2]).convert("RGB"); W=int(sys.argv[4]) if len(sys.argv)>4 else 1920; Hh=W*9//16
def kuwa(x,r):
    x=x.astype(np.float32); m=[];v=[]; q=uniform_filter(x,(r,r,0)); q2=uniform_filter(x*x,(r,r,0)); va=(q2-q*q).sum(2); h=r//2
    for dy,dx in ((-h,-h),(-h,h),(h,-h),(h,h)): m.append(np.roll(q,(dy,dx),(0,1))); v.append(np.roll(va,(dy,dx),(0,1)))
    w=1/(np.array(v)+1e-5)**2; return (np.array(m)*w[...,None]).sum(0)/w.sum(0)[...,None]
b=np.asarray(BG.resize((W,Hh),Image.LANCZOS))/255.; b=np.minimum(b,.55+.45*np.tanh((b-.55)/.75)*1.0) if 0 else b; b=np.pad(b,((12,12),(12,12),(0,0)),'edge'); b=kuwa(kuwa(b,7),5)[12:-12,12:-12]; l=b.mean(2,keepdims=True); b=np.clip(l+(b-l)*1.35,0,1); b=np.where(b>.5,.5+(b-.5)*.80,b); b=np.clip(b*1.10+.02,0,1)**.93; b=b*.97+gaussian_filter(np.clip(b-.6,0,1),(14,14,0))*.45; b=np.clip(b,0,1)
dn=lambda x:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype("uint8")).resize((W,Hh),Image.LANCZOS))/255.
rgb=rgb*(1-line[...,None])+ink*line[...,None]; la=np.maximum(al[...,0],line*rd(fg,3)); pm=np.dstack([dn(rgb*la[...,None]),dn(la)]); amb=np.array([1.0,.955,.90]); o=b*(1-pm[...,3:])+pm[...,:3]*amb; Image.fromarray((np.clip(o,0,1)*255).astype("uint8")).save(sys.argv[3])
