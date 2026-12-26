"""Lọc nhiễu theo thời gian cho máy quay đứng yên: python loc_nhieu.py thư_mục_ảnh ra.mp4 fps. Chỗ chuyển động nhanh được giữ nguyên."""
import sys,glob,os,subprocess,tempfile,numpy as np; from PIL import Image; from scipy.ndimage import uniform_filter
fs=sorted(glob.glob(sys.argv[1]+"/*.png")); X=np.stack([np.asarray(Image.open(f).convert("RGB")) for f in fs]).astype(np.float32); n=len(X); B=np.stack([uniform_filter(x,(5,5,0)) for x in X]); R,ST,SV=6,3.,8.; t=tempfile.mkdtemp(); Y=[]
for i in range(n):
    W=0;A=0
    for j in range(max(0,i-R),min(n,i+R+1)): w=np.exp(-(i-j)**2/(2*ST*ST)-(np.abs(B[i]-B[j]).max(2,keepdims=True)/SV)**2/2); W=W+w; A=A+w*X[j]
    Y.append(A/W); Image.fromarray(np.clip(Y[-1]+.5,0,255).astype("uint8")).save(f"{t}/{i:04d}.png")
m=lambda Z:float(np.mean([np.abs(Z[i-1]+Z[i+1]-2*Z[i]).mean() for i in range(1,n-1)])); print("rung truoc",round(m(X),3),"sau",round(m(Y),3))
subprocess.run(["ffmpeg","-v","error","-y","-framerate",sys.argv[3],"-i",t+"/%04d.png","-vf","scale=960:540:flags=lanczos,format=yuv420p","-c:v","libx264","-crf","17","-movflags","+faststart",sys.argv[2]],check=True)
