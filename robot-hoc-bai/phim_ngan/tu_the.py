"""Đồ nghề viết tư thế dùng chung cho các truyện trong nhà."""
import math,numpy as np; pi=math.pi
class TuThe:
    def __init__(s,cn,giay):
        s.T=T=int(giay*24); s.t=t=np.arange(T)/24; s.cn=cn; ss=cn.ss
        s.S=lambda a,b:ss(t,a,b); s.w=lambda a,b,c,d:ss(t,a,b)*(1-ss(t,c,d))
        Z=lambda v=0.:np.full(T,float(v))
        s.C={k:Z() for k in("x","y","rz","pitch","roll","rung","bob","lift","tl","tn","rl","ax","ay","key","glow","mat","ex","ez","chanp","chant","ngoi")}
        for n,i in (("p",1),("t",-1)): s.C["h"+n]=np.tile([i*.047,.004,.047],(T,1)).astype(float); s.C["r"+n]=np.zeros((T,3))
    def em(s,*L):                         # chuyển mềm giữa các mốc (giây, trị)
        v=np.full(s.T,float(L[0][1]))
        for (a,x),(b,y) in zip(L,L[1:]): v+=(y-x)*s.cn.ss(s.t,a,b)
        return v
    def chop(s,*cs): return np.max([s.cn.ss((s.t-c)*24,-2.5,0)*(1-s.cn.ss((s.t-c)*24,1.5,5)) for c in cs],0)
    def nhay(s,*cs,d=.32): return sum(4*x*(1-x) for c in cs for x in [np.clip((s.t-c)/d,0,1)])
    def tay(s,ben,go,dich,xoay=(0,0,0)):  # ben=1 tay phải của Cót (bên trái hình), -1 tay kia; dich trong hệ thân
        k="p" if ben>0 else "t"; go=np.asarray(go)[:,None]
        s.C["h"+k]=s.C["h"+k]*(1-go)+np.broadcast_to(dich,(s.T,3))*go; s.C["r"+k]=s.C["r"+k]*(1-go)+np.broadcast_to(xoay,(s.T,3))*go
    def buoc(s,go):                       # nhịp chân khi đi
        x=np.sin(2*pi*s.t*2.2); s.C["lift"]+=.0030*np.abs(x)*go; s.C["chanp"]+=.006*np.maximum(0,x)*go; s.C["chant"]+=.006*np.maximum(0,-x)*go; s.C["roll"]+=.05*x*go
    def lo_xo(s):                         # ăng-ten lắc theo đầu
        acc=lambda x:np.gradient(np.gradient(x))*576; spring=s.cn.spring
        v=0.;x=0.; out=np.zeros(s.T); a_=acc(s.C["tl"])*.006+acc(s.C["bob"]+s.C["lift"])*.35
        for i in range(s.T):
            for _ in range(8): w=2*pi*2.8; v+=(w*w*(-a_[i]-x)-2*.12*w*v)/192; x+=v/192
            out[i]=x
        s.C["ax"]=np.clip(out,-.4,.4)
