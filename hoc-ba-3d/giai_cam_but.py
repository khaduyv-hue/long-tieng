"""Giải thế cầm bút ba ngón: DUMP=hand.pkl python build_character.py /dev/null 1600, rồi python giai_cam_but.py cam_but.json <hạt giống>. Sửa đường dẫn hand.pkl bên dưới."""
import pickle,numpy as np,json,sys; from PIL import Image; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
D=pickle.load(open('/tmp/claude-0/s/719997967524/scratchpad/hand.pkl','rb')); R0=D['rest']; par=D['par']; co=np.array(D['co']); inv=np.linalg.inv
nl=np.asarray(Image.open('/home/user/long-tieng/hoc-ba-3d/textures/mpfb_fingernails.jpg').convert('L'))/255.; uv=np.array(D['uv'])
# móng tay -> hướng lòng ngón (ngược móng), theo hệ xương
wt={}
for b,pr in D['W'].items():
    for i,w in pr:
        if i<13380: wt.setdefault(i,{})[b]=w
pad={};rad={}
nor=np.zeros_like(co); vuv={}
for f,t in zip(D['faces'],D['vt']):
    n=np.cross(co[f[1]]-co[f[0]],co[f[2]]-co[f[0]]); 
    for i,j in zip(f,t): nor[i]+=n; vuv[i]=uv[j]
nor/=np.linalg.norm(nor,axis=1,keepdims=True)+1e-12
for k in range(1,6):
    b=f'finger{k}-3.R'; vs=[i for i in wt if wt[i].get(b,0)>.5]; nv=[i for i in vs if nl[min(2047,int((1-vuv[i][1])*2048)),min(2047,int(vuv[i][0]*2048))]>.4]
    M=inv(R0[b])[:3,:3]; up=(M@nor[nv].mean(0)); up[1]=0; up/=np.linalg.norm(up); pad[k]=-up; L=D['len'][b]
    q=(inv(R0[b])@np.c_[co[vs],np.ones(len(vs))].T).T[:,:3]; sel=(q[:,1]>.35*L)&(q[:,1]<.95*L); rad[k]=np.percentile((q[sel]@pad[k]),95); print(k,len(vs),len(nv),pad[k].round(2),'day',rad[k].round(4),'L',round(L,4))
def WR(x):
    m=D['wrist'].copy(); m[:3,:3]=Ro.from_rotvec(np.radians(24)*x[17:20]).as_matrix()@m[:3,:3]; m[2,3]+=x[20]*.012; return m
def FK(th,W):
    """th: dict bone->rotvec (hệ xương)"""
    P={'wrist.R':W}
    def g(b):
        if b in P: return P[b]
        p=g(par[b]); m=p@inv(R0[par[b]])@R0[b]; r=th.get(b)
        if r is not None: T=np.eye(4); T[:3,:3]=Ro.from_rotvec(r).as_matrix(); m=m@T
        P[b]=m; return m
    return P,g
HB=[f'finger{k}-{j}.R' for k in range(1,6) for j in (1,2,3)]; HB+=[b for b in D['W'] if b not in HB]
hv=np.array([i for i in wt if sum(wt[i].values())>.6]); WM=np.array([[wt[i].get(b,0) for b in HB] for i in hv]); WM/=WM.sum(1,keepdims=True); H1=np.c_[co[hv],np.ones(len(hv))]; RI=np.array([inv(R0[b]) for b in HB]); 
def skin(g): M=np.array([g(b) for b in HB])@RI; return np.einsum('vb,bij,vj->vi',WM,M[:,:3,:],H1)
flexax={k:np.cross([0,1,0],pad[k]) for k in pad}   # quay quanh trục này: ngón gập về phía lòng
def fl(b,k,deg,ab=0,tw=0):
    # trục gập biểu diễn trong hệ xương b
    a=inv(R0[b])[:3,:3]@R0[f'finger{k}-3.R'][:3,:3]@flexax[k]; a[1]=0; a/=np.linalg.norm(a); c=np.cross(a,[0,1,0]); return (Ro.from_rotvec(np.radians(tw)*np.array([0,1,0]))*Ro.from_rotvec(np.radians(ab)*c)*Ro.from_rotvec(np.radians(deg)*a)).as_rotvec()
PAGE=.7574; r=.0043
nat=np.array([48,42,12,0, 52,55,28,0, 5,0,0,18,22]); sc=np.array([18,18,10,9, 18,18,12,9, 25,25,25,18,20])
def unpack(x):
    q=nat+x[:13]*sc; th={}
    th['finger2-1.R']=fl('finger2-1.R',2,q[0],q[3]); th['finger2-2.R']=fl('finger2-2.R',2,q[1]); th['finger2-3.R']=fl('finger2-3.R',2,q[2])
    th['finger3-1.R']=fl('finger3-1.R',3,q[4],q[7]); th['finger3-2.R']=fl('finger3-2.R',3,q[5]); th['finger3-3.R']=fl('finger3-3.R',3,q[6])
    th['finger1-1.R']=fl('finger1-1.R',1,q[8],q[9],q[10]); th['finger1-2.R']=fl('finger1-2.R',1,q[11]); th['finger1-3.R']=fl('finger1-3.R',1,q[12])
    th['finger4-1.R']=fl('finger4-1.R',4,q[4]+7,q[7]); th['finger4-2.R']=fl('finger4-2.R',4,q[5]+6); th['finger4-3.R']=fl('finger4-3.R',4,q[6]+4)
    th['finger5-1.R']=fl('finger5-1.R',5,q[4]+8,q[7]); th['finger5-2.R']=fl('finger5-2.R',5,q[5]+4); th['finger5-3.R']=fl('finger5-3.R',5,q[6]+4)
    return th,q
W0=D['wrist'][:3,3]
def pen(x): tip=np.array([W0[0]+.13+x[13]*.03,W0[1]-.07+x[14]*.03,PAGE]); d=np.array([-.62+x[15]*.25,.15+x[16]*.25,.80]); return tip,d/np.linalg.norm(d)
def lines(P):
    out=[]
    for k in (1,2,3):
        for j in (1,2,3):
            m=P[f'finger{k}-{j}.R']; L=D['len'][f'finger{k}-{j}.R']
            for t in (.0,.33,.66): out.append((k,j,t,m[:3,3]+m[:3,1]*L*t))
    return out
def res(x,full=False):
    th,q=unpack(x); Wm=WR(x); P,g=FK(th,Wm); [g(f'finger{k}-3.R') for k in range(1,6)]; tip,d=pen(x); e=[]
    up=np.array([0,0,1.])-d*d[2]; up/=np.linalg.norm(up); side=np.cross(d,up)      # khung quanh bút
    C={}
    for k,s0 in ((2,.033),(1,.040),(3,.026)):
        m=P[f'finger{k}-3.R']; L=D['len'][f'finger{k}-3.R']; t=.62 if k!=3 else .55; axp=m[:3,3]+m[:3,1]*L*t; s=(axp-tip)@d; v=axp-tip-s*d; dist=np.linalg.norm(v); C[k]=v/dist
        e.append((s-s0)/.004); Rk=rad[k]*(1. if k!=3 else .92); e.append((dist-(r+Rk-.0007))/.0006)
        pd=m[:3,:3]@pad[k]
        if k!=3: e+=list((pd+v/dist)*2.2)                                    # mặt trong đầu ngón áp vào bút
    e+=[(C[2]@C[1]+.35)*2.2,(C[2]@C[3]+.45)*1.6,(C[1]@C[3]+.4)*1.6, (1-max(-1,C[2]@up))*2.0]
    for k,j,t,p in lines(P):
        if j==3 : continue
        s=(p-tip)@d; 
        if s<.02 or s>.14: continue
        dd=np.linalg.norm(p-tip-s*d); need=r+(.0092 if j==2 else .0112)-.0008*(k==1); e.append(max(0,need-dd)/.0012)
    a=P['finger2-1.R'][:3,3]; a5=P['finger5-1.R'][:3,3]; ra=(a-a5)/np.linalg.norm(a-a5); mm=P['finger2-1.R'][:3,1]; ra=ra-mm*(ra@mm); ra/=np.linalg.norm(ra)     # phía ngón cái của khớp ngón trỏ
    s=(a+mm*.012-tip)@d; o_=tip+s*d-(a+mm*.012); e.append((o_@ra-(r+.0115))/.0018)
    sk=skin(g); ss=(sk-tip)@d; dd=np.linalg.norm(sk-tip-ss[:,None]*d,axis=1); pn=np.clip(r-.0002-dd,0,None)*((ss>.028)&(ss<.138)); e.append(np.sqrt((pn**2).sum())/.0012)
    pg=np.clip(PAGE+.0004-sk[:,2],0,None); e.append(np.sqrt((pg**2).sum())/.002); e.append((sk[:,2].min()-PAGE-.0005)/.002)
    for k in (3,4,5):
        m=P[f'finger{k}-3.R']; z=(m[:3,3]+m[:3,1]*D['len'][f'finger{k}-3.R'])[2]; e.append(max(0,PAGE+.0065-z)/.002)
        z2=m[2,3]; e.append(max(0,PAGE+.0075-z2)/.002)
    m=P['finger5-2.R']; e.append((m[2,3]-(PAGE+.0095))/.006)
    m=P['finger5-1.R']; e.append((m[2,3]-(PAGE+.0135))/.004); e.append(max(0,PAGE+.027-Wm[2,3])/.003); e.append((d[2]-.86)/.05); e.append(max(0,d[0]+.28)/.05); e.append(max(0,d[1]-.35)/.05); e.append(max(0,-.05-d[1])/.05)
    fp=lambda k,j,t:(P[f'finger{k}-{j}.R'][:3,3]+P[f'finger{k}-{j}.R'][:3,1]*D['len'][f'finger{k}-{j}.R']*t)
    for (k1,k2) in ((1,2),(2,3),(1,3)):                      # ngón không lún vào nhau
        for t in (.2,.7):
            dm=min(np.linalg.norm(fp(k1,3,t)-fp(k2,jj,u)) for jj in (2,3) for u in (.1,.4,.7,.95)); e.append(max(0,.0155-dm)/.002)
    e+=list(x*.30)
    e+=[max(0,-q[2]-5)/6, max(0,q[0]-75)/6]
    return (np.array(e),th,q,tip,d,P,C) if full else np.array(e)
best=None; rng=np.random.default_rng(int(sys.argv[2])); SEEDS=range(int(sys.argv[2])*10,int(sys.argv[2])*40+9)
for t in SEEDS:
    o=least_squares(res,rng.normal(0,.5 if t else 0.01,21),max_nfev=32)
    print('ung vien',t,o.cost.round(1),res(o.x,True)[4].round(2),flush=True)
    if best is None or o.cost<best.cost: best=o
    
e,th,q,tip,d,P,C=res(best.x,True); print('cost',best.cost.round(2),'goc',q.round(0)); print('tip',tip.round(4),'d',d.round(3))
for k,s0 in ((2,0),(1,0),(3,0)):
    m=P[f'finger{k}-3.R']; L=D['len'][f'finger{k}-3.R']; a=m[:3,3]+m[:3,1]*L*.6; s=(a-tip)@d; print(k,'s',s.round(4),'cach truc',np.linalg.norm(a-tip-s*d).round(4),'huong',C[k].round(2))
Wm=WR(best.x); iw=inv(Wm); g=FK(th,Wm)[1]; dR=Wm[:3,:3]@inv(D['wrist'][:3,:3]); f=g('finger3-1.R')[:3,3]-Wm[:3,3]; f/=np.linalg.norm(f)
json.dump(dict(rot={b:Ro.from_rotvec(v).as_quat()[[3,0,1,2]].tolist() for b,v in th.items()},tip=(iw@np.r_[tip,1])[:3].tolist(),dir=(iw[:3,:3]@d).tolist(),wrist=Wm[:3,3].tolist(),fwd=f.tolist(),palm=(dR@D['n']).tolist()),open(sys.argv[1],'w'))
sk=skin(g); ss=(sk-tip)@d; dd=np.linalg.norm(sk-tip-ss[:,None]*d,axis=1)[(ss>.028)&(ss<.138)]; print('FINAL',best.cost.round(2),'da-truc min',dd.min().round(4),'tay thap',sk[:,2].min().round(4),'co tay',Wm[:3,3].round(3),'z ngon ut',[P[b][2,3].round(4) for b in ('finger5-1.R','finger5-2.R','finger5-3.R')])
