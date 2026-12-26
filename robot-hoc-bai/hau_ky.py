"""Hậu kỳ: quầng sáng ấm quanh mắt và đèn, tối nhẹ 4 góc. python hau_ky.py thu_muc_khung ra.mp4 [fps] [bước]"""
import sys,glob,subprocess,numpy as np,cv2
F=sorted(glob.glob(sys.argv[1]+"/*.png"))[::int(sys.argv[4]) if len(sys.argv)>4 else 1]; fps=sys.argv[3] if len(sys.argv)>3 else "24"; h,w=cv2.imread(F[0]).shape[:2]; k=w/960
y,x=np.mgrid[0:h,0:w]; vg=(1-.20*np.clip(((x/w-.5)**2+(y/h-.5)**2)/.5,0,1)**1.3)[...,None].astype(np.float32)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r",fps,"-i","-","-vf","scale=1280:720:flags=lanczos","-c:v","libx264","-crf","15","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
for f in F:
    a=cv2.imread(f).astype(np.float32)/255; warm=np.clip(a.min(2)-.42,0,1)*(a[...,2]-a[...,0]>.10); m=np.clip((a[...,2]-.86)/.14,0,1)*np.clip((a[...,2]-a[...,0]-.10)/.15,0,1); g=a*m[...,None]; b=(cv2.GaussianBlur(g,(0,0),5*k)*.55+cv2.GaussianBlur(g,(0,0),18*k)*.60)*np.array([.35,.68,1.],np.float32); o=1-(1-a)*(1-np.clip(b,0,1)); p.stdin.write((np.clip(o*vg,0,1)*255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
