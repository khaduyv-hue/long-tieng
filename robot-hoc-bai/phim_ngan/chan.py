"""Bước chân: bàn chân đứng yên trên mặt bàn, lệch xa chỗ nên đứng thì nhấc lên bước (không lướt)."""
import math,numpy as np
BUOC=6                                                   # một bước dài 6 khung (1/4 giây)
HO=.0334                                                 # tâm hai bàn chân không gần nhau hơn mức này (bàn chân rộng .0256)
def tron(x): x=min(max(x,0.),1.); return x*x*(3-2*x)
def tinh(c,T,W):
    muon={}
    for i in (1,-1):
        rz=c["rz"]; ng=c["ngoi"]; lx=i*(.0178+.006*ng); ly=.001+.054*ng
        muon[i]=np.column_stack([W.x+c["x"]+np.cos(rz)*lx-np.sin(rz)*ly, W.y+c["y"]+np.sin(rz)*lx+np.cos(rz)*ly, rz-i*(.13+.2*ng)])
    o={i:muon[i].copy() for i in muon}; cao={i:np.zeros(T) for i in muon}
    cur={i:muon[i][0].copy() for i in muon}; dang={i:None for i in muon}; truoc=-1; f=0
    while f<T:
        if c["ngoi"][f]>.001:                             # một lần ngồi (và đứng dậy): duỗi chân ra rồi co về
            b=f
            while b+1<T and c["ngoi"][b+1]>.001: b+=1
            dinh=f+int(np.argmax(c["ngoi"][f:b+1])); dau={i:cur[i].copy() for i in muon}; cuoi={i:muon[i][min(T-1,b+1)].copy() for i in muon}
            for g in range(f,b+1):
                k=tron(c["ngoi"][g]*1.3); goc=dau if g<=dinh else cuoi       # *1.3: chân ra trước hơi sớm hơn thân hạ, khỏi đụng bụng
                for i in muon: o[i][g]=goc[i]*(1-k)+muon[i][g]*k; cao[i][g]=.001*math.sin(math.pi*k)
            cur={i:o[i][b].copy() for i in muon}; dang={i:None for i in muon}; f=b+1; continue
        lech={i:np.hypot(*(muon[i][f,:2]-cur[i][:2]))+.012*abs(muon[i][f,2]-cur[i][2]) for i in muon}
        if all(v is None for v in dang.values()):
            i=max(lech,key=lambda k:lech[k]+(0 if k!=truoc else -.002))
            if lech[i]>.0035:
                d=muon[i][min(T-1,f+BUOC+4)].copy(); v=d[:2]-cur[-i][:2]; n=np.hypot(*v)
                if n<HO: d[:2]=cur[-i][:2]+v/max(n,1e-6)*HO                # đích không đè lên chân kia
                dang[i]=(f,cur[i].copy(),d); truoc=i
        for i in muon:
            if dang[i] is not None:
                f0,a,b=dang[i]; u=(f-f0+1)/BUOC; s=tron(u); p=a+(b-a)*s
                v=p[:2]-cur[-i][:2]; n=np.hypot(*v)
                if n<HO: p[:2]=cur[-i][:2]+v/max(n,1e-6)*HO                # vòng qua chân trụ
                cur[i]=p; cao[i][f]=.0055*math.sin(math.pi*min(u,1))
                if u>=1: dang[i]=None
            o[i][f]=cur[i]
        f+=1
    return o,cao
