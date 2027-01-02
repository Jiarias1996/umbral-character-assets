"""Knockdown_Back / Knockdown_Front: captured start, simulated fall of a living body (the head kept off the floor, the arms looking for it), ends exactly in his own Down pose"""
from mu_final import *
from mu_rec import _codo
import json
O='/home/claude/work/V2/muertes/'
VB=dict(zip('01 08 14 02 06 10 04 05 09 12 03 07 11 13'.split(),['a']*3+['am']*3+['b']*4+['c']*4));VF=dict(zip('01 04 09 06 05 12 10 02 08 14 03 07 11 13'.split(),['a']*4+['am']*3+['b']*4+['c']*3))
def down(fr):
    """first frame of his Down clip"""
    f=f'{O}H/{MUN}/cmp/Down_{fr}_Idle.npz';d=np.load(f if os.path.exists(f) else W+(f'H/{MUN}/cmp/' if MUN!='01' else 'M/cmp/')+f'Down_{fr}_Idle.npz');return d['G'][0].astype(float),d['H'][0].astype(float)
def lejos(s): return _codo(piso(s),s,AB[1],AB[2],AB[0])
AB=(45,30,0)
def caida(fr,nm,T0,imp,k=.12,kd=.06,fl=34,arms=True,giro=0,sd=0,dur=2.3,wake=.85,prot=.34):
    G,H=pre(nm);Gd,Hd=down(fr);g=np.random.default_rng(sd);Ld=LOC(Gd[None])[0];tgt={b:Ld[I[b]] for b in DRV[1:]}
    go=flexa(fl,giro)
    if arms: go.update({**(atras if fr=='Back' else lejos)('Left'),**(atras if fr=='Back' else lejos)('Right')})
    w=wake;leg_=lambda a:[(max(a-.05,0),1),(a+.12,.10),(w,.10),(w+.5,.5)]
    tn=dict(roL=leg_(k),roR=leg_(k+kd),ca=[(0,1),(.15,.9),(.45,.3),(w,.25),(w+.5,.6)],to=[(0,1),(.3,.15),(w+.5,.4)],tr=[(0,1.1),(.4,.9),(w,.6),(w+.5,.7)],ne=[(0,1.2),(.2,2.2),(w-.1,2.),(w+.5,.5)],ar=[(0,1),(.25,1.5),(w,.7),(w+.5,.9)],el=[(0,1),(.25,1.4),(w,.7),(w+.5,.9)],mu=[(0,1),(w+.5,.7)])
    sp=dict(T0=T0,dur=dur,tone=tn,imp=imp(g),goal=[((.02,prot),go),((w-.15,w+.45),tgt)],seed=sd,ruido=.4,hacia=([(w-.1,0),(w+.5,1.)],Gd[I['Hips']]));r=run(G,H,sp,hipball=True)
    if r is None: return None
    g_,p=r;n=len(g_);A_=g_[-1,1]@Gd[1].T;ps=np.arctan2(A_[1,0]-A_[0,1],A_[0,0]+A_[1,1]);res=np.degrees(Ro.from_matrix(Ro.from_euler('z',ps).as_matrix().T@A_).magnitude())
    L=LOC(g_);e=np.degrees(np.linalg.norm(Ro.from_matrix(tr(L[-1,DI[1:]])@Ld[DI[1:]]).as_rotvec(),axis=1))
    return dict(G=G,H=H,sp=sp,GG=g_,PP=p,yaw=np.degrees(ps),res=res,pose=e.max(),pm=e.mean(),Gd=Gd,Hd=Hd,cab=FK(g_,p,p*0)[:,I['Head'],2])
def cierra(r,fr,tb=.5,hold=.12):
    """turns the whole fall little by little so that it ends facing the root, and lands the last half second exactly on the Down pose"""
    T0=r['sp']['T0'];G,H,g_,p=r['G'],r['H'],r['GG'],r['PP'];g_,p,ts=final(G,H,r['sp'],g_,p,quiet=.1,hold=.0);n=len(g_);t=np.arange(n)
    a=-r['yaw']*smooth5((t-T0)/(.75*120));Rz=Ro.from_euler('z',a[:,None],degrees=True).as_matrix();g_=Rz[:,None]@g_;dp=np.diff(p,axis=0);p=np.concatenate([p[:1],p[:1]+np.cumsum(np.einsum('nij,nj->ni',Rz[1:],dp),0)])
    g_=fing(g_,T0);L=LOC(g_);m_=max(n,T0+int(1.9*120));
    if m_>n: L=np.concatenate([L,np.repeat(L[-1:],m_-n,0)]);p=np.concatenate([p,np.repeat(p[-1:],m_-n,0)]);n=m_;t=np.arange(n)
    w=smooth5((t-(n-1-(tb+hold)*120))/(tb*120));Ld=LOC(r['Gd'][None]);L=sl(L,np.broadcast_to(Ld,L.shape).copy(),w[:,None]);zd=r['Hd'][1,2];p[:,2]=p[:,2]*(1-w)+zd*w
    return L,p,n
if __name__=='__main__':
    import mu_viz;fr=sys.argv[1];rows=[];sk=mu_viz.Skin(MUN)
    for sd in range(int(sys.argv[2])):
        if fr=='Back': r=caida('Back','Hit_Front',10,lambda g:[blow(g,55,180,up=8),blow(g,16,180,'Hips')],sd=sd)
        else: r=caida('Front','Hit_Back',14,lambda g:[blow(g,42,0)],fl=8,sd=sd,wake=1.)
        print(sd,{k:round(float(r[k]),1) for k in('yaw','res','pose','pm')});L,p,n=cierra(r,fr);g=GLO(L);h=FK(g,p,p*0)
        for v in 'sf': rows.append((f'{fr}{sd}',sk,g,h,list(range(6,n,11)),v))
    mu_viz.strip(f'/tmp/kd_{MUN}.jpg',rows,sz=(112,100),zc=.5,scale=2.1)
