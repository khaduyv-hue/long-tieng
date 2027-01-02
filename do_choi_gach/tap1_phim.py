"""Tập 1 "Ordering coffee": 60 giây, 12 hình/giây. Dùng cảnh của tap1_khung.py.
python tap1_phim.py thu_muc [ti=50] [mau=12] [tho=2] [phan=0/2]   ;  do=1: chỉ đo va chạm
Khung giống hệt nhau chỉ dựng một lần (ghi trong thu_muc/bang.json)."""
import sys,os,json; G=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
exec(open(G+"/tap1_khung.py").read().split("cam.location=(.4,-23")[0])
exec(open(G+"/tap1_thoai.py").read())           # MOC, THOAI
ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
def duong(t,goc,K):                            # K: (bắt đầu, thời gian, đích) ; chuyển êm từ giá trị trước
    v=V(goc)
    for t0,d,x in K:
        if t>t0: v=v.lerp(V(x),ss(t0,t0+d,t))
    return v
A=MOC                                           # mốc đầu 8 cảnh + 60
noi={(i,ai):(t0,t0+d) for i,ai,t0,d,_ in THOAI}
R1,L1_,R2,L2_=(-.35,-2.1,3.55),(-3.65,-2.1,3.55),(4.0,-.85,4.45),(1.25,-.55,4.45)
an_=lambda i:noi[(i,"anh")][0]
# --- đường đi của cổ tay
H1R=[(0,.01,(-.9,-3.2,4.8)),(noi[(0,"co")][0]+.5,.45,(-.2,-3.0,4.2)),(noi[(0,"co")][0]+.95,.45,R1),(A[1]+.3,.6,(.15,-2.5,6.3)),(an_(1)+1.3,.6,R1),(A[2]+2.6,.6,(.15,-2.8,4.9)),(A[3]-.4,.5,R1),
     (an_(3)-.9,.6,(-.7,-3.75,5.1)),(A[4]-.3,.5,R1),(A[4]+1.2,.6,(.1,-2.8,4.75)),(A[5]-.3,.5,R1),
     (A[5]+.4,.7,(.55,-2.8,5.1)),(A[5]+1.6,.5,(.0,-2.9,4.8)),(an_(5)-.6,.6,(.0,-2.9,4.8)),(an_(5)+.2,.7,(.55,-2.6,5.0)),(A[6]-1.2,.6,R1),
     (A[7]+3.0,.6,(.1,-3.2,5.2)),(A[7]+3.7,.6,(-.85,-3.35,4.2))]
H1L=[(A[4]+.4,.6,(-2.9,-3.6,4.75)),(A[5]-.3,.5,L1_),(A[5]+1.8,.6,(-2.85,-3.5,4.5)),(A[6]-1.0,.6,L1_),(A[7]+3.4,.4,(-3.3,-3.7,4.1)),(A[7]+3.85,.4,(-2.7,-3.35,4.2))]
H2R=[(.3,.4,(4.6,-.9,6.1)),(noi[(0,"co")][1]+.3,.6,R2),(A[3]+.4,.6,(4.25,-.9,5.6)),(A[4]-.4,.5,R2),
     (A[6]+1.6,.5,(3.0,-2.1,5.15)),(A[7]-.4,.5,R2)]
H2L=[(A[3]+.4,.6,(1.15,-.9,5.6)),(A[4]-.4,.5,L2_),(A[6]+1.6,.5,(1.3,-1.6,5.0)),(A[7]-.4,.5,L2_)]
def dien(f):
    t=f/12; canh=max(i for i in range(8) if A[i]<=t)
    for e in DC.values(): an(e,True)
    def dang_noi(ai): return any(a<=t<b for (i,x),(a,b) in noi.items() if x==ai)
    # đầu và thân: nhìn điện thoại, quay sang cô, gật khi trả lời
    d1=duong(t,(.16,0,.30),[(noi[(0,"co")][0]+.25,.35,(-.04,0,.42)),(A[3]+1.6,.4,(.06,.14,.18)),(an_(3),.4,(.02,0,.35)),
        (A[4]+.8,.5,(.14,0,.38)),(an_(4),.4,(.02,0,.35)),(A[5]+3.0,.5,(.10,0,.20)),(an_(5),.4,(0,0,.38)),(A[7]+2.2,.5,(-.02,0,.40)),(A[7]+3.9,.5,(.20,0,.10)),(an_(7),.6,(.03,0,.22))])
    for i in (1,2,4,6):                                   # gật một cái khi nói
        u=(t-an_(i))/.7
        if 0<u<1: d1.x+=.09*math.sin(u*pi)
    d2=duong(t,(.04,0,-.22),[(A[2]+.2,.5,(.04,0,-.30)),(A[5]+1.5,.4,(.16,0,-.10)),(noi[(5,"co")][0],.4,(.04,0,-.28)),(A[6]+2.4,.5,(.18,0,-.10)),(an_(6)+.4,.5,(.18,0,-.05)),(A[7],.4,(.0,0,-.22))])
    DAU.rotation_euler=d1; DAU2.rotation_euler=d2; T.rotation_euler=(.03,0,0); T2.rotation_euler=(.04,0,0)
    bpy.context.view_layer.update()
    h1r=duong(t,R1,H1R); h1l=duong(t,L1_,H1L); h2r=duong(t,R2,H2R); h2l=duong(t,L2_,H2L)
    if A[6]+2.2<t<A[6]+4.2: h2r+=V((.12*math.sin(t*14),0,.05*math.sin(t*23)))        # viết tên
    tay1(0,h1r,(.5,.2,-1)); tay1(1,h1l,(-.7,.3,-1)); tay2(0,h2r,(1,.15,-.8)); tay2(1,h2l,(-1,.15,-.8))
    # mặt
    chop=any(a<=t<a+.17 for a in (2.4,5.1,9.6,12.9,17.3,21.0,25.2,28.1,32.6,37.9,42.5,46.0,50.4,55.3,58.6))
    mieng1="o" if canh==0 and t<noi[(0,"co")][0]+1.2 else "meu" if canh==5 and noi[(5,"co")][0]+.6<t<an_(5) else "ngang" if canh==7 and t>A[7]+2.2 and t<an_(7)+1.0 else "cuoi"
    mieng2="meu" if canh==5 and noi[(5,"co")][0]<t<an_(5)+1 else "cuoi"
    if dang_noi("anh"): mieng1="o" if (f//2)%2 else "ngang"
    if dang_noi("co"): mieng2="o" if (f//2)%2 else "cuoi"
    mat(M1,mieng1,chop); mat(M2,mieng2,any(a<=t<a+.17 for a in (3.6,8.0,15.5,23.8,31.0,40.2,48.9,57.0)))
    # đạo cụ: món cầm tay đi theo cổ tay
    def theo(n,cho,tay,goc,r=(0,0,0)): dat(n,V(cho)+(tay-V(goc)),r)
    if t<noi[(0,"co")][0]+1.3: theo("dt",(-.9,-3.6,5.4),h1r,(-.9,-3.2,4.8),(-.2,0,.2))
    if canh==2:
        if t>A[2]+.9: dat("lyS",(1.5,-2.6,MB+.47))
        if t>A[2]+1.2: dat("lyM",(2.75,-2.6,MB+.62))
        if t>A[2]+1.5: dat("lyL",(4.15,-2.6,MB+.80))
    if A[3]+.9<t<A[4]-.35: theo("sua",(1.0,-1.35,6.55),h2l,(1.15,-.9,5.6)); theo("yen",(4.45,-1.35,6.55),h2r,(4.25,-.9,5.6))
    if A[4]+1.0<t<A[5]: dat("banh",(1.9,-2.5,MB+.02))
    if A[5]<=t<A[6]-.6:
        dat("may_the",(1.55,-2.7,MB+.2))
        chu_x=[o for o in DC["may_the"].children if o.type=="FONT"]
        for o in chu_x: o.hide_render=t<A[5]+1.3
    if A[5]+.4<t<A[5]+1.9: theo("the",(.75,-3.1,5.15),h1r,(.55,-2.8,5.1),(0,-.15,0))
    if an_(5)-.5<t<A[6]-1.5:
        theo("tien",(.45,-3.35,5.0),h1r,(.0,-2.9,4.8),(0,-.2,0))
    if A[5]+1.8<t<A[6]-1.0: theo("vi",(-2.7,-4.05,4.45),h1l,(-2.85,-3.5,4.5),(0,.15,0))
    if canh==6 and t>A[6]+1.9: theo("ly7",(1.05,-2.15,5.25),h2l,(1.3,-1.6,5.0)); theo("but",(2.3,-2.8,5.25),h2r,(3.0,-2.1,5.15))
    if t>A[7]+1.0:                               # cô đặt ly lên quầy, anh cầm lên
        cho=duong(t,(1.9,-2.5,MB+.82),[(A[7]+3.4,.3,(1.9,-2.7,5.9)),(A[7]+3.7,.4,(.3,-3.9,5.7)),(A[7]+4.1,.5,(-1.75,-3.65,4.4))]); dat("lyW",cho)
    bpy.context.view_layer.update()
e=nhom("the"); hop((0,0,0),(.95,.05,.60),XANH,.02,2,e); hop((-.2,-.035,.06),(.22,.02,.16),VANG,.01,2,e); an(e,True)
cam.location=(.4,-23,8.6); nh=V((.4,-.9,6.2)); cam.rotation_euler=(nh-cam.location).to_track_quat("-Z","Y").to_euler(); K_.lens=46; K_.dof.focus_distance=(V((0,-2,5))-cam.location).length; K_.dof.aperture_fstop=1.0
c.samples=int(op.get("mau","12")); c.adaptive_threshold=.05; r.image_settings.file_format="PNG"; r.use_persistent_data=True; c.seed=1
N=int(A[-1]*12)
def dau_van():
    return tuple(sorted((o.name,tuple(round(x,3) for h in o.matrix_world for x in h)) for o in D.objects if o.type in("MESH","CURVE","FONT") and not o.hide_render))
bang=[]; thay={}
for f in range(N):
    dien(f); k=hash(dau_van()); thay.setdefault(k,f); bang.append(thay[k])
rieng=sorted(set(bang)); print("KHUNG",N,"RIENG",len(rieng),flush=True)
if "do" in op:
    from mathutils.bvhtree import BVHTree
    la=lambda e:[o for o in e.children_recursive if o.type=="MESH" and not o.name.startswith(("in","net"))]
    def cay(L,dg):
        vs,fs=[],[]
        for o in L:
            if o.hide_render: continue
            e=o.evaluated_get(dg); me=e.to_mesh(); n=len(vs); M=e.matrix_world; vs+=[M@v.co for v in me.vertices]; fs+=[[n+i for i in q.vertices] for q in me.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(vs,fs) if fs else None
    quay=[o for o in D.objects if o.parent is None and o.type=="MESH" and o.location.y<0 and o.location.x>.9 and o.location.z<4.1]
    than=lambda T_:[o for o in T_.children if o.type=="MESH" and o.data.materials[0] in(AO,VANG2,XANH,QUAN)]
    NH={"tay P anh":la(KH[0]),"tay T anh":la(KH[1]),"tay P cô":la(KH2[0]),"tay T cô":la(KH2[1]),"thân anh":than(T),"thân cô":than(T2),"đầu anh":la(DAU),"đầu cô":la(DAU2),"quầy":quay}
    DCT=["dt","lyS","lyM","lyL","lyW","ly7","sua","yen","banh","may_the","the","tien","vi","but"]
    for n in DCT: NH[n]=la(DC[n])
    cap=[(a+" anh",b) for a in("tay P","tay T") for b in("thân anh","đầu anh","quầy")]+[(a+" cô",b) for a in("tay P","tay T") for b in("thân cô","đầu cô","quầy")]+[("tay P anh","tay T anh"),("tay P cô","tay T cô")]
    cap+=[(n,b) for n in DCT for b in("quầy","thân anh","thân cô","đầu anh","đầu cô")]
    kq={}
    for f in rieng:
        dien(f); dg=bpy.context.evaluated_depsgraph_get(); B={k:cay(v,dg) for k,v in NH.items()}
        for a,b in cap:
            if B[a] and B[b] and B[a].overlap(B[b]): kq.setdefault(a+" x "+b,[]).append(f)
    for k,v in kq.items(): print("CHAM",k,len(v),"khung:",v[:12])
    print("DO XONG"); sys.exit(0)
json.dump(bang,open(OUT+"/bang.json","w"))
p_,n_=map(int,op.get("phan","0/1").split("/"))
for f in rieng[p_::n_]:
    p=f"{OUT}/{f:04d}.png"
    if os.path.exists(p): continue
    dien(f); r.filepath=p+".tam.png"; bpy.ops.render.render(write_still=True); os.replace(p+".tam.png",p); print("XONG_KHUNG",f,flush=True)
print("XONG PHAN",flush=True)
