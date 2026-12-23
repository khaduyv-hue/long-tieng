"""Giải thế ôm cốc: ngón và lòng bàn tay áp vào thành cốc, không xuyên. python giai_cam_coc.py hand.pkl cam_coc.json"""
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
        for j,a in enumerate((45+a1*20,38+a2*18,22+a2*10)):
            d=G[B[j]][:3,:3]@(H(B[1])-H(B[0])); d/=np.linalg.norm(d); ax=np.cross(d,G[B[0]][:3,:3]@n if j==0 else np.cross(ax0,d)); ax/=np.linalg.norm(ax)
            if j==0: ax0=ax
            rot(B[j],ax0,a,B[j:])
    B=['finger1-1.R','finger1-2.R','finger1-3.R']; t=x[12:17]; rot(B[0],la,-t[0]*28,B); rot(B[0],n,t[1]*25,B); rot(B[0],f,t[2]*28,B)
    for j,a in ((1,t[3]),(2,t[4])):
        d=G[B[j]][:3,:3]@(H(B[2])-H(B[1])); d/=np.linalg.norm(d); ax=np.cross(d,n+f*.3); ax/=np.linalg.norm(ax); rot(B[j],ax,(14+a*16),B[j:])
    return G
def cup(x):
    c=w+f*(.080+.02*x[17])+n*(.058+.012*x[18])+la*(.012+.012*x[19]); u=la+f*x[20]*.35+n*x[21]*.25; return c,u/np.linalg.norm(u)
def res(x,full=False):
    G=deform(x); M=np.array([G[b] for b in HB]); sk=np.einsum('vb,bij,vj->vi',WM,M[:,:3,:],H1); c,u=cup(x); v=sk-c; s=v@u; rr=v-s[:,None]*u; dd=np.linalg.norm(rr,axis=1); e=[]; ins=(s<.045)&(s>-.047)
    p=np.clip(r-dd,0,None)*ins; e.append(np.sqrt((p**2).sum())/.0025); info={}
    for k in (1,2,3,4,5):
        for j in ((2,3) if k>1 else (3,)):
            q=seg[f'finger{k}-{j}.R']; g=np.sort(dd[q])[:6].mean()-r; e.append((g-.0002)/(.0018 if j==3 else .004)); info[(k,j)]=round(g*1000,1)
    g=np.sort(dd[palm])[:10].mean()-r; e.append(g/.003); info['long ban tay']=round(g*1000,1)
    c3={k:rr[seg[f'finger{k}-3.R']].mean(0) for k in (1,2,3,4,5)}; h={k:s[seg[f'finger{k}-3.R']] for k in c3}; uv={k:q/np.linalg.norm(q) for k,q in c3.items()}
    e.append(max(0,uv[1]@uv[3]+.35)/.15); e.append(max(0,h[1].max()-.026)/.004); e.append(max(0,h[2].max()-.028)/.004); e.append(max(0,-.046-h[5].min())/.004)
    for a,b in ((2,3),(3,4),(4,5)):                        # các ngón xếp khít, không lún
        for j in (2,3): dm=np.linalg.norm(sk[seg[f'finger{a}-{j}.R']].mean(0)-sk[seg[f'finger{b}-{j}.R']].mean(0)); e.append((dm-.0175)/.004)
    e+=list(x*.22); info['ngon cai cao']=round(h[1].max()*1000); info['goc cai-giua']=round(np.degrees(np.arccos(uv[1]@uv[3]))); info['xuyen']=round(p.max()*1000,1)
    return (np.array(e),G,c,u,info) if full else np.array(e)
rng=np.random.default_rng(int(sys.argv[3]) if len(sys.argv)>3 else 0); best=None
for t in range(7):
    o=least_squares(res,rng.normal(0,.6 if t else .01,22),max_nfev=25)
    if best is None or o.cost<best.cost: best=o
e,G,c,u,info=res(best.x,True); print('cost',round(best.cost,2),info)
json.dump(dict(cost=best.cost,G={b:G[b].tolist() for b in FB},c=c.tolist(),u=u.tolist(),n=n.tolist(),f=f.tolist(),rest={b:np.array(R0[b]).tolist() for b in R0 if 'finger' in b or 'wrist' in b}),open(sys.argv[2],'w'))
