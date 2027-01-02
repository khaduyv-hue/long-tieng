# nan.py canh.. : bu chenh hat nhieu o cho tho dung chay lai. v_goc = ban goc
import sys,cv2,numpy as np,os,re,shutil
for n in sys.argv[1:]:
    T=f"rb/gt/{n}"; cat=[]; last=0; moi=False; tt=0
    for l in open(f"rb/gt/{n}.log").read().splitlines():
        if l.startswith("TT"): tt+=1; moi=tt>1
        m=re.match(r"KHUNG (\d{4})\.png",l)
        if m:
            i=int(m[1])
            if moi and i>last and last: cat.append(i)
            moi=False; last=max(last,i)
    if not os.path.exists(T+"/v_goc"): shutil.copytree(T+"/v",T+"/v_goc")
    f=np.stack([cv2.imread(f"{T}/v_goc/{i:04d}.png",-1)[:,:,:3] for i in range(1,193)]).astype(np.float32); K=65535/255 if f.max()>255 else 1; f/=K
    ra=f.copy()
    for c in cat:
        tr,sa=ra[max(0,c-6):c-1],ra[c-1:c+4]                      # 5 khung truoc/sau (chi so 0)
        yen=((np.ptp(tr,0).max(2)<7)&(np.ptp(sa,0).max(2)<7)).astype(np.uint8); yen=cv2.erode(yen,np.ones((3,3))); m=cv2.GaussianBlur(yen.astype(np.float32),(0,0),1.2)*yen
        D=np.clip(np.median(sa,0)-np.median(tr,0),-25,25)*m[...,None]
        y=yen>0; e0=np.abs(ra[c-1]-ra[c-2])[y].mean(); nen=np.abs(ra[c-2]-ra[c-3])[y].mean()
        for i in range(c-1,192): ra[i]-=D*np.clip(1-(np.abs(ra[i]-ra[c-1]).max(2)-14)/14,0,1)[...,None]      # cho nao tay da di qua thi thoi bu
        print(n,"khung",c,"dung yen %.0f%%"%(y.mean()*100),"chenh %.2f -> %.2f (thuong %.2f)"%(e0,np.abs(ra[c-1]-ra[c-2])[y].mean(),nen))
    for i in range(192): cv2.imwrite(f"{T}/v/{i+1:04d}.png",np.clip(ra[i]*K+.5,0,255*K).astype(np.uint16 if K>1 else np.uint8))
    d=[float(np.abs(ra[i]-ra[(i+1)%192]).mean()) for i in range(192)]; print("   moi noi vong %.2f, tb %.2f"%(d[-1],np.mean(d)))
