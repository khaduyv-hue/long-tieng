import bpy,math,random,sys
from mathutils import Vector as V, Matrix
bpy.ops.wm.open_mainfile(filepath='rb/b/ngamtuyet.blend')
a=sys.argv; PCT,SPP,CO=int(a[1]),int(a[2]),a[3]; sc=bpy.context.scene; sc.frame_set(48); rg=random.Random(5)
for o in list(bpy.data.objects):
    if o.name.startswith("ThanhPho"): o.hide_render=True
col=bpy.data.collections.new("Ngoai"); sc.collection.children.link(col)
MD=V((-.45,.55,.70)).normalized()
def mat(n,c,amb=.35,sun=.75,em=None,st=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); L=t.links.new
    out=t.nodes.new("ShaderNodeOutputMaterial"); e=t.nodes.new("ShaderNodeEmission"); L(e.outputs[0],out.inputs[0])
    if em: e.inputs[0].default_value=(*em,1); e.inputs[1].default_value=st; return m
    g=t.nodes.new("ShaderNodeNewGeometry"); d=t.nodes.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; L(g.outputs["Normal"],d.inputs[0]); d.inputs[1].default_value=MD
    r=t.nodes.new("ShaderNodeMapRange"); L(d.outputs["Value"],r.inputs[0]); r.inputs[1].default_value=0; r.inputs[3].default_value=amb; r.inputs[4].default_value=amb+sun
    e.inputs[0].default_value=(*c,1); L(r.outputs[0],e.inputs[1]); return m
def mesh(n,vs,fs,m):
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.materials.append(m); o=bpy.data.objects.new(n,me); col.objects.link(o); return o
def box(x,y,z0,z1,w,d,m): 
    vs=[(x+sx*w/2,y+sy*d/2,z) for z in (z0,z1) for sy in (-1,1) for sx in (-1,1)]
    return mesh("h",vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
snow=mat("tuyet",(.42,.52,.75),.30,.85); wall=[mat("tuong%d"%i,c,.25,.45) for i,c in enumerate(((.10,.09,.15),(.14,.08,.09),(.07,.11,.16),(.13,.11,.10)))]
win=[mat("cs%d"%i,(0,0,0),em=c,st=s) for i,(c,s) in enumerate((((1,.55,.16),3.2),((1,.72,.34),2.2),((1,.45,.10),1.6)))]; dark=mat("toi",(.015,.022,.045),.5,.3)
pine=mat("thong",(.012,.040,.045),.45,.8)
def house(x,y,base,w,h,d,rh,turn):
    z=base+h; m=rg.choice(wall)
    if turn:   # nóc chạy dọc x: thấy mái dốc
        box(x,y,base-.6,z,w,d,m)
        o=.035; vs=[(x-w/2-o,y+d/2+o,z),(x+w/2+o,y+d/2+o,z),(x+w/2+o,y,z+rh),(x-w/2-o,y,z+rh),(x-w/2-o,y-d/2-o,z),(x+w/2+o,y-d/2-o,z)]
        mesh("mai",vs,[(0,1,2,3),(3,2,5,4)],snow); mesh("hoi",vs,[(0,3,4),(1,5,2)],m)
    else:      # đầu hồi quay về phía cửa sổ
        box(x,y,base-.6,z,w,d,m)
        o=.035; f=y+d/2; b=y-d/2; vs=[(x-w/2-o,f+o,z),(x,f+o,z+rh),(x+w/2+o,f+o,z),(x-w/2-o,b,z),(x,b,z+rh),(x+w/2+o,b,z)]
        mesh("mai",vs,[(0,3,4,1),(1,4,5,2)],snow); mesh("hoi",[(x-w/2,f,z),(x,f,z+rh*.93),(x+w/2,f,z)],[(0,1,2)],m)
        for i in range(len(vs)): pass
    nx=max(2,int(w/.13))
    for j in range(2):
        for i in range(nx):
            wx=x-w/2+(i+.5)*w/nx; wz=z-.075-j*.13; q=rg.random()
            box(wx,y+d/2+.004,wz-.035,wz+.035,.052,.006,rg.choice(win) if q<.55 else dark)
            box(wx,y+d/2+.009,wz-.002,wz+.002,.054,.004,m); box(wx,y+d/2+.009,wz-.035,wz+.035,.004,.004,m); box(wx,y+d/2+.014,wz-.043,wz-.035,.064,.022,snow)
    cx=x+rg.uniform(-w*.3,w*.3); box(cx,y-.03,z,z+rh+.05,.05,.05,m); box(cx,y-.03,z+rh+.05,z+rh+.07,.066,.066,snow)
def tree(x,y,base,h):
    for k in range(4):
        r=h*.30*(1-.17*k); z=base+h*.2*k; top=z+h*.40; n=10
        ring=[(x+r*math.cos(2*math.pi*i/n)*(1+.12*(i%2)),y+r*math.sin(2*math.pi*i/n)*(1+.12*(i%2)),z) for i in range(n)]
        mesh("la",ring+[(x,y,top)],[(i,(i+1)%n,n) for i in range(n)],pine)
        cap=[(x+.45*r*math.cos(2*math.pi*i/n),y+.45*r*math.sin(2*math.pi*i/n)+.004,z+h*.40*.56) for i in range(n)]
        mesh("tuyetla",cap+[(x,y+.004,top+.008)],[(i,(i+1)%n,n) for i in range(n)],snow)
# hàng nhà gần -> xa
for y,base,sc_,xs in ((-2.35,.52,1.0,(-1.25,-.62,.04,.66,1.30)),(-3.25,.66,1.0,(-1.8,-1.12,-.45,.30,.98,1.75)),(-4.3,.80,.95,(-2.4,-1.65,-.95,-.2,.55,1.3,2.1))):
    for x in xs:
        w=rg.uniform(.38,.56)*sc_; house(x+rg.uniform(-.07,.07),y+rg.uniform(-.15,.15),base,w,rg.uniform(.20,.40),.34,rg.uniform(.13,.24),rg.random()<.5)
for x,y,b,h in ((-.36,-2.1,.45,.55),(.38,-2.75,.55,.5),(-1.0,-2.8,.55,.62),(1.05,-2.0,.45,.52),(-.05,-3.75,.75,.45),(.72,-3.8,.75,.5),(-1.5,-3.7,.75,.55),(-.75,-1.9,.3,.45)): tree(x,y,b,h)
# đèn đường
pole=mat("cot",(.02,.02,.03),.6,.4); glow=mat("den",(0,0,0),em=(1,.68,.28),st=14)
for x,y,top in ((.33,-2.0,1.03),(-.83,-2.6,1.08)):
    box(x,y,.2,top,.014,.014,pole); box(x,y,top,top+.05,.045,.045,glow); box(x,y,top+.05,top+.066,.075,.075,snow)
# trời, trăng, sao
m=bpy.data.materials.new("troi"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); L=t.links.new
g=t.nodes.new("ShaderNodeNewGeometry"); s=t.nodes.new("ShaderNodeSeparateXYZ"); L(g.outputs["Position"],s.inputs[0]); r=t.nodes.new("ShaderNodeMapRange"); L(s.outputs["Z"],r.inputs[0]); r.inputs[1].default_value=.8; r.inputs[2].default_value=2.4
cr=t.nodes.new("ShaderNodeValToRGB"); L(r.outputs[0],cr.inputs[0]); E=cr.color_ramp.elements; E[0].color=(.16,.17,.36,1); E[1].color=(.006,.012,.05,1); mid=cr.color_ramp.elements.new(.3); mid.color=(.055,.085,.22,1)
em=t.nodes.new("ShaderNodeEmission"); L(cr.outputs[0],em.inputs[0]); L(em.outputs[0],t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
mesh("troi",[(-6,-6.1,-1),(6,-6.1,-1),(6,-6.1,5),(-6,-6.1,5)],[(0,1,2,3)],m)
def ball(x,y,z,r,m):
    n,k=20,12; vs=[(x+r*math.sin(math.pi*j/k)*math.cos(2*math.pi*i/n),y+r*math.sin(math.pi*j/k)*math.sin(2*math.pi*i/n),z+r*math.cos(math.pi*j/k)) for j in range(k+1) for i in range(n)]
    mesh("c",vs,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k) for i in range(n)],m)
ball(-1.15,-6.0,1.95,.17,mat("trang",(0,0,0),em=(1,.90,.62),st=2.6))
star=mat("sao",(0,0,0),em=(.8,.88,1),st=2.5)
for i in range(140): ball(rg.uniform(-4,4),-6.05,rg.uniform(1.35,2.9),rg.uniform(.004,.009),star)
DX=.74
for o in col.objects: o.location.x+=DX
# Cót lên bệ cửa, quay lưng lại
than=bpy.data.objects["Than"]; root=than.parent
bpy.context.view_layer.update()
chan=[o for o in bpy.data.objects if o.parent==root and (o.name.startswith("Chan") or o.name.startswith("Ong_chan") or o==than)]
feet=than.matrix_world.translation-V((0,0,.042)); goal=V((.86,-1.15,.924))
mv=bpy.data.objects.new("mv",None); col.objects.link(mv); mv.parent=root; mv.location=root.matrix_world.to_3x3().inverted()@(goal-feet)
for o in chan: o.parent=mv; o.matrix_parent_inverse=Matrix()
if CO=="0":
    def hide(o):
        o.hide_render=True
        for c in o.children: hide(c)
    hide(mv)
cam=bpy.data.cameras.new("CS"); cam.lens=30; cam.dof.use_dof=True; cam.dof.aperture_fstop=5.6
c=bpy.data.objects.new("CS",cam); col.objects.link(c); c.location=(.85,-.46,1.24); tg=V((.84,-1.24,1.15)); c.rotation_euler=(tg-c.location).to_track_quat('-Z','Y').to_euler(); cam.dof.focus_distance=.82; sc.camera=c
r=sc.render; r.resolution_percentage=100; r.resolution_x=1920*PCT//100; r.resolution_y=1080*PCT//100; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.use_motion_blur=False
cy=sc.cycles; cy.samples=SPP; cy.max_bounces=5; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02
r.filepath=f"/tmp/claude-0/s/719997967524/scratchpad/rb/cs_{CO}.png"; bpy.ops.render.render(write_still=True)
