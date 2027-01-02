import bpy, os
TEX=os.path.join(os.path.dirname(os.path.abspath(__file__)),"textures")
class N:
    """Viết node gọn hơn."""
    def __init__(s,mat):
        mat.use_nodes=True; s.t=mat.node_tree; s.p=s.t.nodes.get("Principled BSDF"); s.out=s.t.nodes.get("Material Output")
    def n(s,kind,ins=None,**kw):
        x=s.t.nodes.new(kind)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in (ins or {}).items(): s.set(x.inputs[k],v)
        return x
    def set(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],sock)
        else: sock.default_value=v
    def P(s,**kw):
        for k,v in kw.items(): s.set(s.p.inputs[k.replace("_"," ")],v)
    def attr(s,name): return s.n("ShaderNodeAttribute",attribute_name=name).outputs["Fac"]
    def math(s,op,a,b=0.,c=None,clamp=False):
        x=s.n("ShaderNodeMath",operation=op,use_clamp=clamp); s.set(x.inputs[0],a); s.set(x.inputs[1],b)
        if c is not None: s.set(x.inputs[2],c)
        return x.outputs[0]
    def mix(s,f,a,b,mode="MIX"):
        x=s.n("ShaderNodeMix",data_type="RGBA",blend_type=mode); s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def ramp(s,f,stops):
        x=s.n("ShaderNodeValToRGB"); s.set(x.inputs[0],f); e=x.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(pos,c) in zip(e,stops): q.position=pos; q.color=c if len(c)==4 else (*c,1)
        return x.outputs[0]
    def rng(s,f,a,b,c,d): return s.n("ShaderNodeMapRange",{0:f,1:a,2:b,3:c,4:d}).outputs[0]
    def noise(s,vec,scale,detail=4,rough=.55): return s.n("ShaderNodeTexNoise",{"Vector":vec,"Scale":scale,"Detail":detail,"Roughness":rough}).outputs[0]
    def bump(s,h,dist,strength=1.,nrm=None):
        x=s.n("ShaderNodeBump",{"Height":h,"Distance":dist,"Strength":strength})
        if nrm: s.set(x.inputs["Normal"],nrm)
        return x.outputs[0]
    def img(s,file,cs="Non-Color"):
        x=s.n("ShaderNodeTexImage"); x.image=bpy.data.images.load(os.path.join(TEX,file),check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]

def new(name): return N(bpy.data.materials.new(name))
def simple(name,col,rough=.5,metal=0.,**kw):
    m=new(name); m.P(Base_Color=(*col,1),Roughness=rough,Metallic=metal,**kw); return m.t.id_data if False else bpy.data.materials[name]

def skin():
    m=new("Da"); v=m.n("ShaderNodeAttribute",attribute_name="rest").outputs["Vector"]
    base=m.ramp(m.noise(v,28,5),[(.3,(.56,.335,.225)),(.7,(.66,.425,.300))])
    ph=m.img("da_nam_chau_a.jpg","sRGB"); base=m.mix(.12,ph,base); base=m.mix(1.,base,(.97,.90,.84,1),"MULTIPLY")   # da chụp thật (CC0)
    lum=m.n("ShaderNodeRGBToBW",{0:ph}).outputs[0]
    red=m.math("MULTIPLY",m.attr("red"),m.rng(m.noise(v,60,4),.3,.7,.6,1.1))
    c=m.mix(red,base,(.56,.17,.115,1))
    c=m.mix(m.math("MULTIPLY",m.attr("beard"),m.rng(m.noise(v,900,2),.35,.65,.1,.55)),c,(.30,.20,.16,1))
    c=m.mix(m.attr("dark"),c,(.33,.15,.10,1))
    c=m.mix(m.math('MULTIPLY',m.attr('scalp'),.88),c,(.028,.018,.015,1))
    lips=m.math("MULTIPLY",m.img("mpfb_lips.jpg"),.38); c=m.mix(lips,c,(.46,.185,.150,1))
    c=m.mix(m.math("MULTIPLY",m.img("mpfb_fingernails.jpg"),.6),c,(.70,.42,.34,1))
    # nốt sắc tố nhỏ
    vo=m.n("ShaderNodeTexVoronoi",{"Vector":v,"Scale":95.}); sp=m.math("MULTIPLY",m.math("LESS_THAN",vo.outputs["Distance"],.085),m.math("GREATER_THAN",m.n("ShaderNodeSeparateColor",{0:vo.outputs["Color"]}).outputs[0],.87))
    c=m.mix(m.math("MULTIPLY",sp,.4),c,(.24,.11,.07,1))
    pores=m.n("ShaderNodeTexVoronoi",{"Vector":v,"Scale":1150.}).outputs["Distance"]
    pores=m.math("SMOOTH_MIN",pores,.45,.2)
    n=m.bump(m.noise(v,420,6,.65),.0006,.6); n=m.bump(lum,.0012,.45,n); n=m.bump(pores,.0003,m.rng(m.attr("oil"),0,1,.35,.8),n)
    r=m.math("ADD",m.rng(m.attr("oil"),0,1,.53,.39),m.rng(m.noise(v,300,3),.3,.7,-.06,.06))
    r=m.math("SUBTRACT",r,m.math("MULTIPLY",lips,.12))
    m.P(Base_Color=c,Roughness=r,Normal=n,Subsurface_Weight=.9,Subsurface_Scale=.0045,Subsurface_Radius=(1.,.32,.16),Specular_IOR_Level=.45,Coat_Weight=0.)
    m.p.subsurface_method="RANDOM_WALK"
    return bpy.data.materials["Da"]

def eye():
    m=new("Mat"); v=m.n("ShaderNodeAttribute",attribute_name="ang").outputs["Vector"]; s=m.n("ShaderNodeSeparateXYZ",{0:v}); a=s.outputs[0]  # x: bán kính góc 0..1, yz: hướng
    nn=m.n("ShaderNodeCombineXYZ",{0:s.outputs[1],1:s.outputs[2],2:m.math("MULTIPLY",a,.35)})
    fib=m.noise(nn,9,5,.7)
    ir=m.mix(fib,(.010,.004,.002,1),(.060,.024,.010,1))
    ir=m.mix(m.rng(a,.36,.475,0,.9),ir,(.008,.004,.003,1))
    ir=m.mix(m.rng(a,.165,.195,1,0),ir,(.001,.001,.001,1))
    vein=m.noise(v,14,8,.75); scl=m.mix(m.rng(a,.7,1.6,0,.45),(.70,.665,.63,1),(.62,.36,.30,1)); scl=m.mix(m.rng(vein,.56,.68,0,.22),scl,(.6,.2,.15,1))
    c=m.mix(m.rng(a,.455,.505,0,1),ir,scl)
    m.P(Base_Color=c,Roughness=.35,Coat_Weight=1.,Coat_Roughness=.015,Coat_IOR=1.38,Subsurface_Weight=.15,Subsurface_Scale=.002)
    return bpy.data.materials["Mat"]

def hair(name,melanin=.985,red=.35,rough=.28):
    mat=bpy.data.materials.new(name); m=N(mat)
    h=m.n("ShaderNodeBsdfHairPrincipled",parametrization="MELANIN"); 
    h.inputs["Melanin"].default_value=melanin; h.inputs["Melanin Redness"].default_value=red; h.inputs["Roughness"].default_value=rough; h.inputs["Radial Roughness"].default_value=.35
    for k,val in (("Random Color",.25),("Random Roughness",.2)): h.inputs[k].default_value=val
    m.t.links.new(h.outputs[0],m.out.inputs[0]); return mat

def lens():
    mat=bpy.data.materials.new("TrongKinh"); m=N(mat); g=m.n("ShaderNodeBsdfAnisotropic",{"Color":(1,1,1,1),"Roughness":.02}); t=m.n("ShaderNodeBsdfTransparent",{0:(.97,.98,.98,1)})
    fr=m.n("ShaderNodeFresnel",{"IOR":1.35}); lp=m.n("ShaderNodeLightPath"); f=m.math("MULTIPLY",fr.outputs[0],m.math("MULTIPLY",lp.outputs["Is Camera Ray"],.10))
    x=m.n("ShaderNodeMixShader",{0:f}); m.t.links.new(t.outputs[0],x.inputs[1]); m.t.links.new(g.outputs[0],x.inputs[2]); m.t.links.new(x.outputs[0],m.out.inputs[0]); return mat

def knit(name,c1,c2,f=230.,rib=False):
    """Vân len: từng mũi đan chữ V theo UV tính bằng mét."""
    mat=bpy.data.materials.new(name); m=N(mat); uv=m.n("ShaderNodeUVMap",uv_map="len").outputs[0]; s=m.n("ShaderNodeSeparateXYZ",{0:uv})
    u=m.math("MULTIPLY",s.outputs[0],f); v=m.math("MULTIPLY",s.outputs[1],f*1.25)
    x=m.math("ABSOLUTE",m.math("SUBTRACT",m.math("FRACT",u),.5))
    a=m.math("ABSOLUTE",m.math("SINE",m.math("MULTIPLY",m.math("ADD",v,m.math("MULTIPLY",x,1.3)),3.14159)))
    b=m.math("SINE",m.math("MULTIPLY",x,6.28318)); h=m.math("MULTIPLY",m.math("POWER",a,.6),m.math("POWER",m.math("MAXIMUM",b,.001),.5))
    if rib: h=m.math("ABSOLUTE",m.math("SINE",m.math("MULTIPLY",u,1.5)))
    ob=m.n("ShaderNodeNewGeometry").outputs["Position"]; fz=m.noise(ob,1500,4,.7)
    n=m.bump(h,.0016,.85); n=m.bump(fz,.0005,.6,n)
    c=m.mix(m.rng(h,.1,.8,0,1),c1,c2); c=m.mix(m.rng(m.noise(ob,70,5),.35,.7,0,.35),c,c1)
    m.P(Base_Color=c,Roughness=.92,Normal=n,Sheen_Weight=.35,Sheen_Roughness=.45,Specular_IOR_Level=.2); return mat
def fabric(name,col,scale=900.,rough=.9,sheen=.2):
    mat=bpy.data.materials.new(name); m=N(mat); o=m.n("ShaderNodeTexCoord").outputs["Object"]; a=m.noise(o,scale,3); b=m.noise(o,14,5)
    m.P(Base_Color=m.mix(m.rng(b,.3,.7,0,.35),(*col,1),(*[x*.55 for x in col],1)),Roughness=rough,Sheen_Weight=sheen,Normal=m.bump(a,.0006,.5)); return mat
