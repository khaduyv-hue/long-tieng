"""Trộn tiếng cả tập Giao thừa. python tieng_gt.py THU thu_muc_nhac_cu ra.wav [t0,dài]  (chỉ trộn một đoạn để thử)"""
import sys,os,subprocess,numpy as np; from scipy.io import wavfile
A=sys.argv[:]; sys.argv=[A[0],A[1]]; import ghep_gt as G, am_giao_thua as am; SR=48000
t0,dai=[float(x) for x in A[4].split(",")] if len(A)>4 else (0,G.HET); N=int(dai*SR); y=np.memmap(A[3]+".f32",np.float32,"w+",shape=(N,2))
def cong(z,t,k=1.):
    a=int(round((t-t0)*SR)); i=max(0,-a); a=max(0,a); e=min(N,a+len(z)-i)
    if e>a: y[a:e]+=(z[i:i+e-a]*k).astype(np.float32)
B,X=120*SR,4*SR; r=np.sqrt(np.linspace(0,1,X))[:,None]                  # gió mái nhà liền mạch
for s in range(0,int(G.HET*SR),B):
    if (s+B+X)/SR<t0 or s/SR>t0+dai: continue
    z=am.gio_mai(s,B+X).copy()
    if s: z[:X]*=r
    z[-X:]*=r[::-1]; cong(z,s/SR)
def cu(c,t,L):                                                       # hiệu ứng có sẵn của tập 1 (đã kèm gió nên hạ gió nền)
    if not t0-L<t<t0+dai: return
    w=wavfile.read(f"{os.path.dirname(G.O)}/am-thanh/{c}.wav")[1][:int(L*SR)]/32768; h=int(.4*SR); g=np.ones(len(w)); g[:h]=np.linspace(0,1,h); g[-h:]=np.linspace(1,0,h); a=int((t-t0)*SR)
    if a>=0: b=min(N,a+len(w)); y[a:b]*=np.sqrt(1-.75*g[:b-a])[:,None].astype(np.float32)
    cong(w*g[:,None],t)
for a,b,c,che,p in G.DS:
    if c in("N_daycot","N_vuonvai") or c=="N_vaytay" and che=="intro": cu(c,a,b-a)
    if c=="N_nguoituyet": cong(am.nguoi_tuyet(),a)
    if c=="N_phaobong": cong(am.phao_bong(9),a,1.5)
q=np.arange(int(.5*SR))/SR
for i,(a,b,L) in enumerate(G.LOI):                                    # bong bóng chat
    pop=np.sin(2*np.pi*np.cumsum(420+380*np.minimum(1,q/.05))/SR)*np.exp(-q*38)*np.minimum(1,q/.002)*.05; cong(np.column_stack([pop*1.1,pop*.8]),a)
    for k,m in enumerate(((79,83),(76,81),(83,86),(74,79),(79,83),(76,81),(83,88))[i]): v=np.sin(2*np.pi*440*2**((m-69)/12)*q)*np.exp(-q*11)*np.minimum(1,q/.004)*.028; cong(np.column_stack([v*1.1,v*.8]),a+.9+.11*k)
toll=am.chuong_thap(1); moc=[G.S0+p*1800+d for p in range(4) for d in (0,G.HOC)]
for t in moc: cong(toll,t,1.35)
cong(am.dem_nguoc(),G.TM-10); cong(am.chuong_thap(12),G.TM); cong(am.phao_hoa(70),G.TM,1.4); cong(am.nhac_nam_moi(),G.TM,.55)
# nhạc: 4 bài mới xen 8 bài cũ; nhường chỗ cho tiếng chuông và tắt hẳn trước lúc đếm ngược
def cu_nhac(i): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{A[2]}/{i}.wav","-f","f32le","-ac","2","-ar",str(SR),"-"],stdout=-1,check=True).stdout,np.float32).reshape(-1,2)
th=["m0",0,"m1",3,"m2",1,"m3",6,"m0",4,"m1",2,"m2",7,"m3",5]; kho={}; t=1.; k=0; H=G.TM-11.5
while t<H-6:
    c=th[k%16]
    if c not in kho: kho[c]=am.nhac_hoc(int(c[1])) if isinstance(c,str) else cu_nhac(c)
    z=kho[c]; L=len(z)/SR
    if t+L>t0 and t<t0+dai:
        z=z.copy(); h=4*SR; z[:h]*=np.linspace(0,1,h)[:,None]**.5; z[-h:]*=np.linspace(1,0,h)[:,None]**.5; tt=t+np.arange(len(z))/SR; g=np.clip((H-tt)/9,0,1)
        for m in moc: g*=1-.45*np.clip((tt-m+.6)/.6,0,1)*np.clip((m+6.5-tt)/3.5,0,1)
        cong(z*g[:,None],t,.55)
    t+=L-4; k+=1
print("so luot bai nhac",k)
if t0==0: y[:SR]*=np.linspace(0,1,SR,dtype=np.float32)[:,None]
if t0+dai>=G.HET-.01: h=int(3*SR); y[-h:]*=np.linspace(1,0,h,dtype=np.float32)[:,None]
R=range(0,N,SR*60); d=max(float(np.abs(y[i:i+SR*60]).max()) for i in R); g=min(1,.9/d); print("dinh",round(d,3),"dai",N/SR)
with open(A[3],"wb") as f:
    f.write(b"RIFF"+(36+N*4).to_bytes(4,"little")+b"WAVEfmt "+(16).to_bytes(4,"little")+(1).to_bytes(2,"little")+(2).to_bytes(2,"little")+SR.to_bytes(4,"little")+(SR*4).to_bytes(4,"little")+(4).to_bytes(2,"little")+(16).to_bytes(2,"little")+b"data"+(N*4).to_bytes(4,"little"))
    for i in R: f.write((y[i:i+SR*60]*g*32767).astype("<i2").tobytes())
os.remove(A[3]+".f32")
