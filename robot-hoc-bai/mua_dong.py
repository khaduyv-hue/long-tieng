"""Đổi đêm mưa thành đêm tuyết: tuyết rơi lặp 192 khung, sương giá trên kính, tuyết đọng bệ cửa."""
import bpy,math,random,numpy as np
from mats import N,simple
def run(sc,PH):
    bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"; rg=random.Random(11); Y=-1.18
    for o in list(PH.objects):
        if o.name.split(".")[0] in("Mua","Hoi"): bpy.data.objects.remove(o)
    sm=simple("Tuyet",(.8,.86,.95),.8,0,Emission_Color=(.72,.82,1,1),Emission_Strength=1.5)
    for lop,(n,y0,y1,r0,r1,H,am) in enumerate(((800,.12,.9,.0032,.0068,3.2,.05),(2400,.9,3.6,.006,.013,4.0,.09))):
        vs=[];fs=[]
        for i in range(n):
            x,y,z,r=rg.uniform(-2.6,2.6),Y-rg.uniform(y0,y1),rg.uniform(0,H),rg.uniform(r0,r1)
            for dz in (0,H):
                k=len(vs); vs+=[(x+r,y,z+dz),(x-r,y,z+dz),(x,y+r,z+dz),(x,y-r,z+dz),(x,y,z+dz+r),(x,y,z+dz-r)]; fs+=[(k+a,k+b,k+c) for a,b,c in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
        me=bpy.data.meshes.new("TuyetRoi"); me.from_pydata(vs,[],fs); me.materials.append(sm); o=bpy.data.objects.new("TuyetRoi",me); PH.objects.link(o)
        for f in range(1,194,8): t=(f-1)/192; o.location=(am*math.sin(2*math.pi*t)+.4*am*math.sin(4*math.pi*t+lop),0,-H*t); o.keyframe_insert("location",frame=f)
    # tuyết đọng ngoài bệ cửa
    ph=simple("TuyetDong",(.80,.85,.93),.75,0,Subsurface_Weight=.25,Subsurface_Radius=(.01,.012,.016))
    for s in (1,-1):
        nx,ny=90,14; vs=[]
        for j in range(ny+1):
            for i in range(nx+1): x=s*.92-.42+.84*i/nx; v=j/ny; h=.030+.012*math.sin(x*9+s)+.008*math.sin(x*23)+.005*math.sin(x*51+v*3); vs.append((x,Y-.062-.13*v,.905+h*math.sin(math.pi*(.12+.80*v))**.6))
        fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me=bpy.data.meshes.new("TuyetBe"); me.from_pydata(vs,[],fs); me.polygons.foreach_set("use_smooth",[True]*len(fs)); me.materials.append(ph); PH.objects.link(bpy.data.objects.new("TuyetBe",me))
    # kính: trong, sương giá bám quanh mép
    mat=bpy.data.materials.new("KinhTuyet"); m=N(mat); uv=m.n("ShaderNodeSeparateXYZ",{0:m.n("ShaderNodeTexCoord").outputs["UV"]}); p=m.n("ShaderNodeNewGeometry").outputs["Position"]; e=lambda k:m.math("MINIMUM",uv.outputs[k],m.math("SUBTRACT",1.,uv.outputs[k])); d=m.math("MINIMUM",e(0),m.math("MULTIPLY",e(1),1.7)); nz=m.noise(p,26,9,.72); fr=m.rng(m.math("SUBTRACT",m.math("MULTIPLY",nz,.26),d),-.02,.10,0,.62)
    tr=m.n("ShaderNodeBsdfTransparent",{0:(.90,.94,.98,1)}); df=m.n("ShaderNodeBsdfTranslucent",{0:(.75,.86,1,1)}); mx=m.n("ShaderNodeMixShader",{0:fr}); L=m.t.links.new; L(tr.outputs[0],mx.inputs[1]); L(df.outputs[0],mx.inputs[2]); out=next((x for x in m.t.nodes if x.type=="OUTPUT_MATERIAL"),None) or m.n("ShaderNodeOutputMaterial"); L(mx.outputs[0],out.inputs[0])
    for o in PH.objects:
        if o.name.startswith("Kinh") and o.type=="MESH" and len(o.data.polygons)==1: o.data.materials.clear(); o.data.materials.append(mat)
