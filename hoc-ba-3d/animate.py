"""Vòng lặp 8 giây (192 khung, 24 fps): thở, viết, gật nhẹ theo chữ, chớp mắt, mưa rơi. Khung cuối nối liền khung đầu."""
import bpy,math,numpy as np
from mathutils import Matrix,Quaternion,Vector
N=192
def run(sc,rain):
    sc.frame_start,sc.frame_end=1,N; arm=bpy.data.objects["Xuong"]; pb=arm.pose.bones; tau=2*math.pi
    def rot(b,axis,deg,f):
        p=pb[b]; p.rotation_mode="QUATERNION"; M=p.bone.matrix_local.to_3x3(); q=Quaternion((1,0,0,0))
        for a,d in zip(axis,deg): q=Quaternion(a,math.radians(d))@q
        p.rotation_quaternion=(M.inverted()@q.to_matrix()@M).to_quaternion(); p.keyframe_insert("rotation_quaternion",frame=f)
    X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
    # thở: áo phồng nhẹ ở ngực và vai
    sw=bpy.data.objects["AoLen"]; sw.shape_key_add(name="Basis"); k=sw.shape_key_add(name="Tho"); n=len(sw.data.vertices); co=np.empty(n*3); sw.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); no=np.empty(n*3); sw.data.vertices.foreach_get("normal",no); no=no.reshape(-1,3)
    w=np.exp(-((co[:,2]-.90)/.13)**2-(co[:,0]/.17)**2); k.data.foreach_set("co",(co+no*(.0055*w)[:,None]+np.array([0,0,.0028])*w[:,None]).ravel())
    blink=(52,139); wr=pb["wrist.R"]; Mw=wr.bone.matrix_local.to_3x3().inverted()
    for f in range(1,N+2):
        t=(f-1)/N
        if f%2==1 or f==N+1:
            k.value=.5-.5*math.cos(tau*2*t); k.keyframe_insert("value",frame=f)
            line=math.sin(tau*t)                                   # tay lướt theo dòng chữ rồi quay lại
            rot("lowerarm01.R",(Z,),(2.4*line,),f)
            rot("neck02",(X,Z),(.5*math.sin(tau*2*t+.6),.7*line),f); rot("head",(X,Z,Y),(.7*math.sin(tau*t+1.1),1.1*math.sin(tau*t-.3),.5*math.sin(tau*t+2)),f)
            pb["finger2-1.L"].rotation_mode="QUATERNION"; rot("finger2-1.L",(X,),(1.6*max(0,math.sin(tau*2*t))**2,),f)
        on=.5+.5*math.tanh(4*math.sin(tau*2*t+.9))                 # viết, dừng nghĩ, viết tiếp
        d=Vector((.0016*math.sin(tau*22*t),.0032*math.sin(tau*27*t+.7),0))*on; wr.location=Mw@d; wr.keyframe_insert("location",frame=f)
        b=max(math.exp(-((f-c)/(1.6 if f<c else 2.6))**2) for c in blink)
        if f in(1,N+1) or any(-8<=f-c<=11 for c in blink):
            for s in "LR": rot("orbicularis03."+s,(X,),(24*b if b>.01 else 0,),f)
        rain.location.z=-3.2*(((f-1)%12)/12); rain.keyframe_insert("location",index=2,frame=f)
    sc.frame_set(1)
