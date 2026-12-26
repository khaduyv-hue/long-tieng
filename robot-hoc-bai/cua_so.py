"""Xóm nhỏ phủ tuyết ngoài cửa sổ cho cảnh nhintuyet. Vật liệu tự sáng (trăng + đèn tính sẵn) nên ít nhiễu; tuyết và khói lặp vòng 192 khung."""
import bpy,math,random
from mathutils import Vector as V
DX=.74; MD=V((-.45,.55,.70)).normalized(); DEN=[(.33,-2.0,1.05),(-.83,-2.6,1.10)]; pi=math.pi
def run(sc,cam,trang=(-1.10,-6.0,1.95)):
    rg=random.Random(5); col=bpy.data.collections.new("Ngoai"); sc.collection.children.link(col)
    for o in list(bpy.data.objects):
        if o.name.startswith("ThanhPho"): o.hide_render=True
        if o.name.startswith("TuyetRoi"): q=o.modifiers.new("tron","SUBSURF"); q.levels=0; q.render_levels=2; o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    def nt(n): m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes.clear(); return m,m.node_tree,m.node_tree.links.new
    def node(t,L,k,ins={},**kw):
        n=t.nodes.new(k)
        for a,b in kw.items(): setattr(n,a,b)
        for i,v in ins.items():
            if isinstance(v,bpy.types.NodeSocket): L(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n
    def mt(t,L,op,a,b): return node(t,L,"ShaderNodeMath",{0:a,1:b},operation=op).outputs[0]
    def mat(n,c,amb,sun,warm=1.,tex=0.):
        m,t,L=nt(n); g=node(t,L,"ShaderNodeNewGeometry"); P=g.outputs["Position"]; d=node(t,L,"ShaderNodeVectorMath",{0:g.outputs["Normal"],1:MD},operation="DOT_PRODUCT").outputs["Value"]
        k=node(t,L,"ShaderNodeMapRange",{0:d,1:-.2,2:1.,3:amb,4:amb+sun}).outputs[0]
        if tex: k=mt(t,L,"MULTIPLY",k,node(t,L,"ShaderNodeMapRange",{0:node(t,L,"ShaderNodeTexNoise",{"Vector":P,"Scale":9.,"Detail":5.}).outputs[0],1:.3,2:.7,3:1-tex,4:1+tex}).outputs[0])
        b=node(t,L,"ShaderNodeVectorMath",{0:tuple(c)},operation="SCALE"); L(k,b.inputs["Scale"]); a=b.outputs[0]
        for x,y,z in DEN:      # đèn đường hắt ánh ấm
            v=node(t,L,"ShaderNodeVectorMath",{0:(x+DX,y,z),1:P},operation="SUBTRACT").outputs[0]; r=node(t,L,"ShaderNodeVectorMath",{0:v},operation="LENGTH").outputs["Value"]; nn=node(t,L,"ShaderNodeVectorMath",{0:v},operation="NORMALIZE").outputs[0]; co=node(t,L,"ShaderNodeVectorMath",{0:nn,1:g.outputs["Normal"]},operation="DOT_PRODUCT").outputs["Value"]
            q=mt(t,L,"DIVIDE",mt(t,L,"MAXIMUM",mt(t,L,"ADD",co,.25),0.),mt(t,L,"ADD",1.,mt(t,L,"POWER",mt(t,L,"DIVIDE",r,.17),2.))); w=node(t,L,"ShaderNodeVectorMath",{0:tuple(warm*(.12+.88*min(1,u*2)) *e for u,e in zip(c,(1.9,1.0,.36)))},operation="SCALE"); L(q,w.inputs["Scale"]); a=node(t,L,"ShaderNodeVectorMath",{0:a,1:w.outputs[0]},operation="ADD").outputs[0]
        y=node(t,L,"ShaderNodeSeparateXYZ",{0:P}); hz=node(t,L,"ShaderNodeMapRange",{0:y.outputs["Y"],1:-1.9,2:-5.2,3:0.,4:.55}).outputs[0]; mx=node(t,L,"ShaderNodeMix",{0:hz},data_type="RGBA"); L(a,mx.inputs[6]); mx.inputs[7].default_value=(.13,.16,.34,1)      # càng xa càng chìm vào sương xanh
        e=node(t,L,"ShaderNodeEmission",{0:mx.outputs[2]}); node(t,L,"ShaderNodeOutputMaterial",{0:e.outputs[0]}); return m
    def sang(n,c,s): m,t,L=nt(n); node(t,L,"ShaderNodeOutputMaterial",{0:node(t,L,"ShaderNodeEmission",{0:(*c,1),1:s}).outputs[0]}); return m
    def mesh(n,vs,fs,m,smooth=False):
        me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.materials.append(m); me.polygons.foreach_set("use_smooth",[smooth]*len(fs)); o=bpy.data.objects.new(n,me); o.location.x=DX; col.objects.link(o); return o
    def day(o,th,bv):
        q=o.modifiers.new("day","SOLIDIFY"); q.thickness=th; q.offset=1; q=o.modifiers.new("vat","BEVEL"); q.width=bv; q.segments=4; q.limit_method="ANGLE"; o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o
    def box(x,y,z0,z1,w,d,m): return mesh("h",[(x+sx*w/2,y+sy*d/2,z) for z in (z0,z1) for sy in (-1,1) for sx in (-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    snow=mat("tuyet",(.34,.44,.70),.22,.80,.9,.10); wall=[mat("tuong%d"%i,c,.30,.55,1.6,.18) for i,c in enumerate(((.10,.09,.17),(.17,.075,.075),(.06,.12,.17),(.16,.12,.085)))]
    win=[sang("cs%d"%i,c,s) for i,(c,s) in enumerate((((1,.50,.13),2.6),((1,.62,.24),2.0),((1,.40,.08),1.5)))]; dark=mat("toi",(.02,.03,.065),.6,.4); pine=mat("thong",(.012,.050,.050),.45,.9,1.3,.25); pole=mat("cot",(.02,.02,.035),.6,.5); glow=sang("den",(1,.62,.22),9)
    khoi=[]
    def house(x,y,base,w,h,d,rh,turn):
        z=base+h; m=rg.choice(wall); box(x,y,base-.6,z,w,d,m); o=.035; f=y+d/2; b=y-d/2
        if turn: vs=[(x-w/2-o,f+o,z-.012),(x+w/2+o,f+o,z-.012),(x+w/2+o,y,z+rh),(x-w/2-o,y,z+rh),(x-w/2-o,b-o,z-.012),(x+w/2+o,b-o,z-.012)]; fs=[(0,1,2,3),(3,2,5,4)]; mesh("hoi",[(x-w/2,f,z),(x-w/2,y,z+rh),(x-w/2,b,z),(x+w/2,f,z),(x+w/2,y,z+rh),(x+w/2,b,z)],[(0,1,2),(3,4,5)],m)
        else: vs=[(x-w/2-o,f+o,z-.02),(x,f+o,z+rh),(x+w/2+o,f+o,z-.02),(x-w/2-o,b,z-.02),(x,b,z+rh),(x+w/2+o,b,z-.02)]; fs=[(0,1,4,3),(1,2,5,4)]; mesh("hoi",[(x-w/2,f,z),(x,f,z+rh),(x+w/2,f,z)],[(0,1,2)],m)
        day(mesh("mai",vs,fs,snow),.026,.010); nx=max(2,int(w/.13))
        if not turn: box(x,f+.004,z+rh*.24,z+rh*.24+.055,.045,.006,rg.choice(win))
        for j in range(2):
            for i in range(nx):
                wx=x-w/2+(i+.5)*w/nx; wz=z-.075-j*.13; box(wx,f+.004,wz-.035,wz+.035,.052,.006,rg.choice(win) if rg.random()<.62 else dark)
                box(wx,f+.009,wz-.002,wz+.002,.054,.004,m); box(wx,f+.009,wz-.035,wz+.035,.004,.004,m); day(box(wx,f+.014,wz-.043,wz-.037,.060,.020,snow),.002,.003)
        cx=x+rg.uniform(-w*.3,w*.3); box(cx,y-.03,z,z+rh+.05,.05,.05,m); day(box(cx,y-.03,z+rh+.05,z+rh+.062,.056,.056,snow),.006,.006); khoi.append((cx,y-.03,z+rh+.07))
    def tree(x,y,base,h):
        n=22
        for k in range(5):
            r=h*.29*(1-.17*k); z=base+h*.16*k; top=z+h*.36; R=lambda i,q:q*(1+.10*math.sin(i*2*pi*5/n+k)+.06*math.sin(i*2.7+k))
            c=[(x+R(i,r)*math.cos(2*pi*i/n),y+R(i,r)*math.sin(2*pi*i/n),z+.012*math.sin(i*2*pi*5/n)) for i in range(n)]; mesh("la",c+[(x,y,top)],[(i,(i+1)%n,n) for i in range(n)],pine,True)
            c=[(x+R(i,r*.62)*math.cos(2*pi*i/n),y+R(i,r*.62)*math.sin(2*pi*i/n)+.004,z+h*.36*.42+.010*math.sin(i*2.1+k)) for i in range(n)]; mesh("tl",c+[(x,y+.004,top+.010)],[(i,(i+1)%n,n) for i in range(n)],snow,True)
    for y,base,k,xs in ((-2.35,.52,1.,(-1.25,-.62,.04,.66,1.30)),(-3.25,.66,1.,(-1.8,-1.12,-.45,.30,.98,1.75)),(-4.3,.80,.95,(-2.4,-1.65,-.95,-.2,.55,1.3,2.1))):
        for x in xs: w=rg.uniform(.38,.56)*k; house(x+rg.uniform(-.07,.07),y+rg.uniform(-.15,.15),base,w,rg.uniform(.20,.40),.34,rg.uniform(.13,.24),rg.random()<.5)
    for q in ((-.36,-2.1,.45,.55),(.38,-2.75,.55,.5),(-1.,-2.8,.55,.62),(1.05,-2.,.45,.52),(-.05,-3.75,.75,.45),(.72,-3.8,.75,.5),(-1.5,-3.7,.75,.55),(-.75,-1.9,.3,.45)): tree(*q)
    m,t,L=nt("quang"); u=node(t,L,"ShaderNodeTexCoord").outputs["Object"]; r=node(t,L,"ShaderNodeVectorMath",{0:u},operation="LENGTH").outputs["Value"]; a=mt(t,L,"POWER",mt(t,L,"MAXIMUM",mt(t,L,"SUBTRACT",1.,r),0.),2.6); ad=node(t,L,"ShaderNodeAddShader",{0:node(t,L,"ShaderNodeBsdfTransparent").outputs[0],1:node(t,L,"ShaderNodeEmission",{0:(1,.55,.18,1),1:mt(t,L,"MULTIPLY",a,.55)}).outputs[0]}); node(t,L,"ShaderNodeOutputMaterial",{0:ad.outputs[0]}); quang=m
    def tam(n,m,p,s): o=mesh(n,[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],m); o.location=p; o.scale=(s,s,s); return o
    for x,y,z in DEN: top=z-.025; box(x,y,.2,top,.013,.013,pole); day(box(x,y,top,top+.046,.036,.036,glow),.003,.006); day(box(x,y,top+.052,top+.062,.060,.060,snow),.005,.008); tam("Quang",quang,(x+DX,y+.06,z),.30)
    # khói ống khói: cụm mờ bay lên, nở ra rồi tan, mỗi cụm lệch pha
    m,t,L=nt("khoi"); u=node(t,L,"ShaderNodeTexCoord").outputs["Object"]; r=node(t,L,"ShaderNodeVectorMath",{0:u},operation="LENGTH").outputs["Value"]; oi=node(t,L,"ShaderNodeObjectInfo"); of=node(t,L,"ShaderNodeVectorMath",{0:u},operation="ADD"); L(node(t,L,"ShaderNodeVectorMath",{0:(9,3,7)},operation="SCALE").outputs[0],of.inputs[1]); L(oi.outputs["Random"],of.inputs[1].links[0].from_node.inputs["Scale"])
    nz=node(t,L,"ShaderNodeTexNoise",{"Vector":of.outputs[0],"Scale":1.5,"Detail":3.}).outputs[0]; a=node(t,L,"ShaderNodeMapRange",{0:mt(t,L,"ADD",r,mt(t,L,"MULTIPLY",nz,.7)),1:1.05,2:.35,3:0.,4:1.},interpolation_type="SMOOTHSTEP").outputs[0]; a=mt(t,L,"MULTIPLY",a,oi.outputs["Alpha"])
    node(t,L,"ShaderNodeOutputMaterial",{0:node(t,L,"ShaderNodeMixShader",{0:a,1:node(t,L,"ShaderNodeBsdfTransparent").outputs[0],2:node(t,L,"ShaderNodeEmission",{0:(.30,.34,.52,1)}).outputs[0]}).outputs[0]}); mk=m
    for j,(x,y,z) in enumerate(khoi):
        if j%2: continue
        for i in range(7):
            o=tam("Khoi",mk,(0,0,0),1); p0=i/7+j*.13
            for f in range(1,194,4):
                q=(p0+(f-1)/192)%1; o.location=(x+DX-.16*q**1.4+.012*math.sin(2*pi*q*2+j),y+.02+i*.002,z+.34*q); s=.016+.075*q**.8; o.scale=(s,s,s); o.color=(1,1,1,.42*min(1,q/.10)*(1-q)**1.5)
                for w in ("location","scale","color"): o.keyframe_insert(w,frame=f)
    # trời, trăng có quầng, sao
    m,t,L=nt("troi"); P=node(t,L,"ShaderNodeNewGeometry").outputs["Position"]; s=node(t,L,"ShaderNodeSeparateXYZ",{0:P}); cr=node(t,L,"ShaderNodeValToRGB",{0:node(t,L,"ShaderNodeMapRange",{0:s.outputs["Z"],1:.8,2:2.4}).outputs[0]}); E=cr.color_ramp.elements; E[0].color=(.17,.18,.37,1); E[1].color=(.007,.013,.055,1); E.new(.3).color=(.06,.09,.23,1); tr=(trang[0]+DX,trang[1],trang[2])
    r=node(t,L,"ShaderNodeVectorMath",{0:P,1:tr},operation="DISTANCE").outputs["Value"]; h=mt(t,L,"MULTIPLY",mt(t,L,"POWER",mt(t,L,"MAXIMUM",mt(t,L,"SUBTRACT",1.,mt(t,L,"DIVIDE",r,1.1)),0.),3.),.45); ad=node(t,L,"ShaderNodeAddShader",{0:node(t,L,"ShaderNodeEmission",{0:cr.outputs[0]}).outputs[0],1:node(t,L,"ShaderNodeEmission",{0:(1,.80,.52,1),1:h}).outputs[0]}); node(t,L,"ShaderNodeOutputMaterial",{0:ad.outputs[0]}); mesh("troi",[(-6,-6.1,-1),(6,-6.1,-1),(6,-6.1,5),(-6,-6.1,5)],[(0,1,2,3)],m)
    def ball(x,y,z,r,m,n=32,k=16): mesh("c",[(x+r*math.sin(pi*j/k)*math.cos(2*pi*i/n),y+r*math.sin(pi*j/k)*math.sin(2*pi*i/n),z+r*math.cos(pi*j/k)) for j in range(k+1) for i in range(n)],[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k) for i in range(n)],m)
    ball(tr[0]-DX,tr[1],tr[2],.17,sang("trang",(1,.86,.55),2.0)); star=sang("sao",(.8,.88,1),1.6)
    for i in range(120): ball(rg.uniform(-4,4),-6.05,rg.uniform(1.4,2.9),rg.uniform(.003,.007),star,8,5)
    # viền sáng ánh trăng + chút ấm trong phòng cho Cót
    for n,p,c,e,s in (("VienTrang",(.60,-1.205,1.30),(.55,.70,1),1.1,.12),("AmPhong",(1.15,-.62,1.32),(1,.70,.42),1.0,.25)):
        l=bpy.data.lights.new(n,"AREA"); l.color=c; l.energy=e; l.size=s; o=bpy.data.objects.new(n,l); col.objects.link(o); o.location=p; o.rotation_euler=(V((.86,-1.15,1.02))-V(p)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; o.light_linking.receiver_collection=bpy.data.collections["Robot"]      # chỉ chiếu Cót, không làm loá sương trên kính
    sc.cycles.transparent_max_bounces=24
