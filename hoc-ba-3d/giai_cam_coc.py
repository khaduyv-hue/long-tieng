"""Giải thế cầm quai cốc: ngón trỏ + ngón giữa luồn quai, ngón cái đè trên, áp út đỡ dưới. python giai_cam_coc.py hand.pkl cam_coc.json <hạt giống>"""
import pickle,json,sys,numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
D=pickle.load(open(sys.argv[1],'rb')); R0=D['rest']; par=D['par']; co=np.array(D['co']); inv=np.linalg.inv; W0=R0['wrist.R']; r=.0402
wt={}
for b,pr in D['W'].items():
    for i,w in pr:
        if i<13380: wt.setdefault(i,{})[b]=w
H=lambda b:R0[b][:3,3]; w=H('wrist.R'); f=H('finger3-1.R')-w; f/=np.linalg.norm(f); la=H('finger2-1.R')-H('finger5-1.R'); n=-np.cross(f,la); n/=np.linalg.norm(n); la=np.cross(n,f)*1.; la*=np.sign(la@(H('finger2-1.R')-H('finger5-1.R')))
FB=[f'finger{k}-{j}.R' for k in range(1,6) for j in (1,2,3)]; HB=FB+[b for b in D['W'] if b not in FB]
hv=np.array([i for i in wt if sum(wt[i].values())>.6]); WM=np.array([[wt[i].get(b,0) for b in HB] for i in hv]); WM/=WM.sum(1,keepdims=True); H1=np.c_[co[hv],np.ones(len(hv))]; dom=np.array([HB[i] for i in WM.argmax(1)]); palm=np.array(['finger' not in d for d in dom])
seg={b:np.where(dom==b)[0] for b in FB}
def deform(x):
    """trả về phép dời G[b] trong không gian tư thế gốc (cổ tay đứng yên)"""
    G={b:np.eye(4) for b in HB}
    def rot(b,ax,deg,sub):
        T=np.eye(4); q=Ro.from_rotvec(np.radians(deg)*ax).as_matrix(); c=(G[b]@np.r_[H(b),1])[:3]; T[:3,:3]=q; T[:3,3]=c-q@c
        for s in sub: G[s]=T@G[s]
    for i,k in enumerate((2,3,4,5)):
        B=[f'finger{k}-{j}.R' for j in (1,2,3)]; a1,a2,sp=x[3*i:3*i+3]; rot(B[0],n,sp*8,B)
        for j,a in enumerate((52+a1*24,62+a2*24,30+a2*13)):
            d=G[B[j]][:3,:3]@(H(B[1])-H(B[0])); d/=np.linalg.norm(d); ax=np.cross(d,G[B[0]][:3,:3]@n if j==0 else np.cross(ax0,d)); ax/=np.linalg.norm(ax)
            if j==0: ax0=ax
            rot(B[j],ax0,a,B[j:])
    B=['finger1-1.R','finger1-2.R','finger1-3.R']; t=x[12:17]; rot(B[0],la,-t[0]*28,B); rot(B[0],n,t[1]*25,B); rot(B[0],f,t[2]*28,B)
    for j,a in ((1,t[3]),(2,t[4])):
        d=G[B[j]][:3,:3]@(H(B[2])-H(B[1])); d/=np.linalg.norm(d); ax=np.cross(d,n+f*.3); ax/=np.linalg.norm(ax); rot(B[j],ax,(14+a*16),B[j:])
    return G
L3={k:D['len'][f'finger{k}-3.R'] for k in range(1,6)}; TL={k:H(f'finger{k}-3.R')+R0[f'finger{k}-3.R'][:3,1]*L3[k] for k in L3}
th=np.linspace(-np.pi/2,np.pi/2,25); HX,HU,TR=.038+.034*np.cos(th),.030*np.sin(th),.0054       # quai: nửa hình bầu dục, khớp với room.py
def cup(x):
    al=np.radians(AL+25*x[17]); h0=-(n*np.cos(al)+f*np.sin(al)); q=Ro.from_rotvec(np.array([x[18]*.3,x[19]*.3,x[20]*.3])).as_matrix(); h=q@h0; u=q@la; bar=w+f*(.105+.02*x[21])+n*(.030+.015*x[22])+la*(.008+.012*x[23]); return bar-h*.056,h,u
def res(x,full=False):
    G=deform(x); M=np.array([G[b] for b in HB]); sk=np.einsum('vb,bij,vj->vi',WM,M[:,:3,:],H1); c,h,u=cup(x); B=np.stack([h,np.cross(u,h),u]); q=(sk-c)@B.T; e=[]     # toạ độ cốc: h (quai), t, u (trục)
    dc=np.hypot(q[:,0],q[:,1]); ins=abs(q[:,2])<.045; p1=np.clip(r-dc,0,None)*ins
    dt=np.sqrt((q[:,None,0]-HX)**2+q[:,None,1]**2+(q[:,None,2]-HU)**2).min(1)-TR; p2=np.clip(-dt,0,None); e+=[np.sqrt((p1**2).sum())/.002,np.sqrt((p2**2).sum())/.002]
    pt=lambda k,j,a:B@((G[f'finger{k}-{j}.R']@np.r_[H(f'finger{k}-{j}.R')*(1-a)+(H(f'finger{k}-{j+1}.R') if j<3 else TL[k])*a,1])[:3]-c); info={}
    for k,z in ((2,.0105),(3,-.0085)):
        a=pt(k,2,.6); e+=[(a[0]-.0545)/.0025,a[1]/.005,(a[2]-z)/.0025]; i=np.r_[seg[f'finger{k}-2.R'],seg[f'finger{k}-3.R']]; g=np.sort(dt[i])[:5].mean(); e.append(g/.0015); info[f'ngon{k}']=round(g*1000,1)
    i=seg['finger1-3.R']; a=q[i].mean(0); g=np.sort(dt[i])[:5].mean(); e+=[(a[0]-.053)/.007,a[1]/.007,(a[2]-.041)/.004,g/.0012]; info['cai']=round(g*1000,1)
    i=np.r_[seg['finger4-2.R'],seg['finger4-3.R']]; g=np.sort(np.minimum(dt,np.where(ins,dc-r,1))[i])[:5].mean(); e.append(g/.003); info['aput']=round(g*1000,1)
    m={(k,j):sk[seg[f'finger{k}-{j}.R']].mean(0) for k in (1,2,3,4,5) for j in (2,3)}
    for a_,b_,lo,hi in ((2,3,.017,.021),(3,4,.017,.034),(4,5,.0165,.021)):
        for j in (2,3): dm=np.linalg.norm(m[a_,j]-m[b_,j]); e.append((max(0,lo-dm)+max(0,dm-hi))/.0025)
    dm=np.linalg.norm(sk[seg['finger1-3.R']][:,None]-sk[np.r_[seg['finger2-2.R'],seg['finger2-1.R']]][None],axis=2).min(); e.append(max(0,.003-dm)/.0015)
    for k in range(4): e.append(max(0,abs(x[3*k])-1.5)); e.append(max(0,x[3*k+1]-1.3)*2)
    e+=list(x*.22); info['xuyen']=(round(p1.max()*1000,1),round(p2.max()*1000,1)); return (np.array(e),G,c,h,u,info) if full else np.array(e)
rng=np.random.default_rng(int(sys.argv[3])); best=None
for t in range(6):
    AL=(25,50,75)[t%3]; o=least_squares(res,rng.normal(0,.5 if t>2 else .05,24),max_nfev=30)
    if best is None or o.cost<best[0].cost: best=(o,AL)
o,AL=best; e,G,c,h,u,info=res(o.x,True); print('cost',round(o.cost,2),AL,{k:(float(v) if not isinstance(v,tuple) else [float(z) for z in v]) for k,v in info.items()})
json.dump(dict(cost=o.cost,G={b:G[b].tolist() for b in FB},c=c.tolist(),u=u.tolist(),n=h.tolist(),f=f.tolist(),rest={b:np.array(R0[b]).tolist() for b in R0 if 'finger' in b or 'wrist' in b}),open(sys.argv[2],'w'))
