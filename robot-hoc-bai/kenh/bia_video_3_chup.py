"""Nền ảnh bìa video 3 + avatar tiệm. S=thư mục nháp (có rb/b/*.blend). Chữ ở bia_video_3.py. Biến DOI: dời Cót sát đồng hồ, AN: vật ẩn, KEY: sáng chính, VUONG=1: ảnh vuông 840.
KEY=2.1 DOI=-.150,.09 DEN=.006,-.004,-80 AN=TD_Den,TD_Bong python bia_video_3_chup.py dien 122 4 bia_video_3_nen.png 100 140 -.165,.92,.175 -.133,.10,.137 74 5.5 -.150,.13,.146
KEY=2.1 DOI=-.115,-.07 AN=BanSach,Cuon,VoNho,DenDe,BongDe,BC,Muc python bia_video_3_chup.py vaytay 22 4 bia_video_3b_nen.png 100 140 -.08,.97,.150 -.137,.07,.130 74 6 -.160,.15,.13
KEY=1.6 DOI=0,0 VUONG=1 AN=BanSach,Cuon,VoNho,DenDe,BongDe,BC,Muc python bia_video_3_chup.py vaytay 64 4 avatar_tiem.png 100 110 -.135,.66,.155 -.049,.19,.151 110 4 -.045,.22,.146"""
import bpy,sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/tiem_dong_ho"); import tiem
from mathutils import Vector as V
a=sys.argv; S=os.environ["S"]+"/"; bpy.ops.wm.open_mainfile(filepath=S+f"rb/b/{a[1]}.blend"); s=tiem.dung(int(a[3]),"","tho"); D=bpy.data.objects; W=V(D["Goc"].location); v=lambda q:W+V([float(x) for x in q.split(",")])
c=bpy.data.cameras.new("BIA"); o=D.new("BIA",c); s.collection.objects.link(o); o.location=v(a[7]); o.rotation_euler=(v(a[8])-v(a[7])).to_track_quat("-Z","Y").to_euler(); c.lens=float(a[9]); c.clip_start=.005; c.dof.use_dof=True; c.dof.aperture_fstop=float(a[10]); c.dof.focus_distance=(v(a[11])-v(a[7])).dot((v(a[8])-v(a[7])).normalized()); s.camera=o
s.frame_set(int(a[2])); r=s.render; r.threads_mode="FIXED"; r.threads=4; r.resolution_x,r.resolution_y=1920,1080; r.resolution_percentage=int(a[5]); s.cycles.samples=int(a[6]); s.cycles.use_adaptive_sampling=True; s.cycles.max_bounces=6; r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.filepath=a[4]
# dời Cót lại sát đồng hồ, dọn bớt đồ, thêm sáng
dx=[float(x) for x in os.environ["DOI"].split(",")]; an=os.environ.get("AN","").split(",")
for x in D:
    n=x.name.split(".")[0]
    if n in an or n.startswith("ROI_") or n=="DHC_0_Gia": x.hide_render=True
if os.environ.get("DEN"):                                          # DEN=dx,dy,độ: dời + xoay đèn nhỏ quanh đế để chụp đèn không che bút chì
    from mathutils import Matrix as M; import math
    bpy.context.view_layer.update(); u,w,g=[float(x) for x in os.environ["DEN"].split(",")]; c0=D["Goc"].location+V((.070,.104,0)); X=M.Translation(c0+V((u,w,0)))@M.Rotation(math.radians(g),4,"Z")@M.Translation(-c0)
    for x in list(D):
        if x.name.split(".")[0] in("DenDe","BongDe","DeNho"): x.matrix_world=X@x.matrix_world
D["Goc"].location+=V((*dx,0))
if "DenDe" in an:
    for x in D:
        if x.type=="LIGHT" and x.name.split(".")[0]=="DeNho": x.hide_render=True
F=v(a[11])
def den(n,p,e,c,sz): l=bpy.data.lights.new(n,"AREA"); l.energy=e; l.color=c; l.size=sz; x=D.new(n,l); s.collection.objects.link(x); x.location=F+V(p); x.rotation_euler=(-V(p)).to_track_quat("-Z","Y").to_euler()
den("BKey",(.42,.50,.30),float(os.environ.get("KEY",1.6)),(1.,.80,.58),.22); den("BRim",(.30,-.30,.25),1.6,(1.,.72,.42),.12); den("BRim2",(-.10,-.35,.33),.9,(.55,.70,1.),.12)
if os.environ.get("VUONG"): r.resolution_x=r.resolution_y=840
bpy.ops.render.render(write_still=True)
