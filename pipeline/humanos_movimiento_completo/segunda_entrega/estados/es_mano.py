"""manos que tocan: en cada cuerpo, lleva la mano hasta la superficie de SU malla (ropa, cabeza, el otro brazo, la otra mano), acomoda la palma, cierra los dedos hasta tocar
y abre el codo si el antebrazo se mete. Solo cambia el brazo; el momento en que toca sale de la captura. Retoque a mano, declarado."""
import sys;sys.path.insert(0,'/home/claude/scripts');sys.path.insert(0,'/home/claude/work/V2/estados/scr')
import numpy as np;from scipy.spatial import cKDTree;from scipy.spatial.transform import Rotation as Ro;from scipy.ndimage import gaussian_filter1d as gf;from scipy.interpolate import CubicSpline
FU={'L':'Left','R':'Right'};OT={'L':'R','R':'L'};FI=('Thumb','Index','Middle','Ring','Little');unit=lambda v:v/max(np.linalg.norm(v),1e-9);
def ex(a):
    x,y,z=float(a[0]),float(a[1]),float(a[2]);t=(x*x+y*y+z*z)**.5
    if t<1e-9: return np.eye(3)
    s,c=np.sin(t)/t,(1-np.cos(t))/(t*t);return np.array([[1-c*(y*y+z*z),c*x*y-s*z,c*x*z+s*y],[c*x*y+s*z,1-c*(x*x+z*z),c*y*z-s*x],[c*x*z-s*y,c*y*z+s*x,1-c*(x*x+y*y)]])
ss=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(np.clip(x,0,1))
class Cuerpo:
    def __init__(s,nn,m=26000):
        r=np.load('/home/claude/work/FC/rig.npz' if nn=='01' else f'/home/claude/work/H/{nn}/rig.npz');s.nn=nn;s.N=N=[str(x) for x in r['names']];s.I={n:i for i,n in enumerate(N)};s.par=r['par'];v,W,tri=r['v'].astype(float),r['W'].astype(float),r['tri'];s.RH,s.RR=r['head'].astype(float),r['R'].astype(float)
        T=v[tri];nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(nr,axis=1);g=np.random.default_rng(2);hand=np.array([('Hand' in n or any(q in n for q in FI)) for n in N]);hw=W[tri].mean(1)[:,hand].sum(1);p=ar*(1+5*(hw>.5));k=g.choice(len(tri),m,p=p/p.sum());u=g.random((m,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u)
        s.P=T[k,0]+u[:,:1]*(T[k,1]-T[k,0])+u[:,1:]*(T[k,2]-T[k,0]);s.n=nr[k]/ar[k][:,None];w=W[tri[k]];w=w[:,0]+u[:,:1]*(w[:,1]-w[:,0])+u[:,1:]*(w[:,2]-w[:,0]);ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);s.ix=ix;s.w=ww/ww.sum(1,keepdims=True);d=ix[:,0]
        import os;fc=f'/home/claude/work/V2/estados/tmp/vis_{nn}_{m}.npy'
        if os.path.exists(fc): vis=np.load(fc)
        else:
            import bpy;from mathutils import Vector;from mathutils.bvhtree import BVHTree
            tb=BVHTree.FromPolygons([tuple(p_) for p_ in v],[tuple(int(z) for z in x_) for x_ in tri]);vis=np.ones(m,bool);rg=np.random.default_rng(3)
            for i_ in range(m):
                q_=Vector(s.P[i_]+s.n[i_]*.0015);c_=0
                for z in range(3):
                    d_=s.n[i_]+(rg.normal(size=3)*.35 if z else 0);h_=tb.ray_cast(q_,Vector(d_).normalized(),.07);c_+=h_[0] is not None
                vis[i_]=c_<2
            np.save(fc,vis)
        def grp(n):
            if n in('Head','Neck'): return 'cabeza'
            for k_,F in FU.items():
                if n.startswith(F):
                    if 'Hand' in n or any(q in n for q in FI): return 'mano'+k_
                    if 'Arm' in n or 'Elbow' in n: return 'brazo'+k_
                    if 'Leg' in n or 'Knee' in n: return 'muslo'
                    if 'Shoulder' in n: return 'tronco'
                    return 'pie'
            return 'tronco'
        G=np.array([grp(n) for n in N])[d];s.g={q:np.where((G==q)&(vis|np.char.startswith(G.astype(str),'mano')))[0] for q in set(G)};s.ant={k_:np.where(vis&np.isin(d,[s.I[F+'LowerArm'],s.I[F+'LowerArmTwist']]))[0][::5] for k_,F in FU.items()}
        s.man={k_:s.g['mano'+k_][::8] for k_ in FU};s.fin={k_:[i for i in range(len(N)) if N[i].startswith(F) and any(q in N[i] for q in FI)] for k_,F in FU.items()};fd=d[:,None]
        s.ded={k_:s.g['mano'+k_][::4][np.isin(d[s.g['mano'+k_][::4]],s.fin[k_])][::2] for k_ in FU};s.L={k_:(np.linalg.norm(s.RH[s.I[F+'LowerArm']]-s.RH[s.I[F+'UpperArm']]),np.linalg.norm(s.RH[s.I[F+'Hand']]-s.RH[s.I[F+'LowerArm']])) for k_,F in FU.items()}
    def skin(s,G,H,q):
        A=G@np.swapaxes(s.RR,1,2);t=H-np.einsum('bij,bj->bi',A,s.RH);ix=s.ix[q];w=s.w[q];M=(A[ix]*w[...,None,None]).sum(1);return np.einsum('vij,vj->vi',M,s.P[q])+(t[ix]*w[...,None]).sum(1),np.einsum('vij,vj->vi',M,s.n[q])
    def brazo(s,G,H,k,x):
        """x: dw(3) phi rh(3) cierre"""
        F=FU[k];I=s.I;G=G.copy();H=H.copy();u_,l_,h_=I[F+'UpperArm'],I[F+'LowerArm'],I[F+'Hand'];S,E,W=H[u_].copy(),H[l_].copy(),H[h_].copy();a,b=s.L[k];T=W+x[:3];D=T-S;n=np.linalg.norm(D);m=np.clip(n,abs(a-b)+.02,(a+b)*.996);e=D/n;T=S+e*m;k0=E-S;k0=k0-(k0@e)*e;k0=unit(k0) if np.linalg.norm(k0)>1e-4 else unit(np.cross(e,[0,0,1.]));sg=1. if k=='L' else -1.
        kk=ex(e*x[3]*sg)@k0;c=(a*a-b*b+m*m)/(2*m);E2=S+e*c+kk*np.sqrt(max(a*a-c*c,0))
        def al(R,p,q):
            c=np.cross(p,q);z=np.linalg.norm(c);return R if z<1e-10 else ex(c/z*np.arctan2(z,p@q))@R
        Lt=G[l_].T@G[I[F+'LowerArmTwist']];hl=G[l_].T@G[h_];ol=G[l_].copy();G[u_]=al(G[u_],unit(E-S),unit(E2-S));G[l_]=al(G[l_],unit(W-E),unit(T-E2));H[l_]=E2;H[h_]=T;oh=G[h_].copy();G[h_]=ex(x[4:7])@G[h_]
        q=Ro.from_matrix((G[l_].T@G[h_])@hl.T).as_quat();tw=2*np.arctan2(q[1],q[3]);tw=(tw+np.pi)%(2*np.pi)-np.pi;G[I[F+'LowerArmTwist']]=G[l_]@ex(np.array([0,tw*.6,0]))@Lt;G[I[F+'ElbowHelper']]=G[u_]@ex(Ro.from_matrix(G[u_].T@G[l_]).as_rotvec()*.5);H[I[F+'LowerArmTwist']]=H[l_]+G[l_]@s.RR[l_].T@(s.RH[I[F+'LowerArmTwist']]-s.RH[l_]);H[I[F+'ElbowHelper']]=E2
        old={h_:oh};C1=ex((-x[7],0,0));C0=ex((-x[7]*.35,0,0))
        for i in s.fin[k]+[I['WeaponSocket_'+k]]:
            p=s.par[i];L=old[p].T@G[i];old[i]=G[i].copy();nm=s.N[i]
            if x[7] and 'Weapon' not in nm: L=L@(C0 if 'Thumb' in nm else C1)
            H[i]=H[p]+G[p]@s.RR[p].T@(s.RH[i]-s.RH[p]);G[i]=G[p]@L
        return G,H
def sdist(tr,P,Nn,X,k=3,lim=.075):
    if ((X.mean(0)-tr.maxes>.25)|(tr.mins-X.mean(0)>.25)).any(): return np.full(len(X),.5),np.zeros((len(X),3)),None
    d,i=tr.query(X,k=k,distance_upper_bound=.12);d=np.where(np.isinf(d),.5,d);i=np.where(i>=len(P),0,i);q=P[i].mean(1);n=Nn[i].mean(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6);s=((X-q)*n).sum(1);far=d[:,0]>lim;s=np.where(far,np.maximum(d[:,0],.02),s);s=np.where((s>0)&(d[:,0]>.025),d[:,0],s);return s,n,i[:,0]
def peso(c,t):
    a,b=c['a'],c['b'];return ss((t-a+c.get('ea',30))/max(c.get('ea',30),1))*ss((b+c.get('eb',30)-t)/max(c.get('eb',30),1))*c.get('w',1.)
def resolver(B,G,H,cont,ref=None,loop=False,pin=None,orden='RL',paso=8,dbg=False,alinea=.6):
    """cont: [dict(s,on,a,b,ea,eb,w[,palma=0][,cierra=rad max])]; ref=(Cuerpo01,G01,H01,) para anclar sobre brazo o mano; pin: {cuadro:{s:x}} uniones exactas"""
    n=len(G);fr=np.unique(np.r_[np.arange(0,n-1,paso),n-1]);X={s:np.zeros((len(fr),8)) for s in'LR'};pin=pin if pin is not None else ({} if loop else {0:None,n-1:None});act=[s for s in orden if any(c['s']==s for c in cont)];info={}
    if ref is not None:
        R,g1,h1=ref
        for c in cont:
            if c['on'] not in('brazo','mano'): continue
            s=c['s'];o=OT[s];iw,jw=B.I[FU[s]+'Hand'],B.I[FU[o]+'Hand'];w=peso(c,fr)
            if c['on']=='mano':
                both=any(z['s']==o and z['on']=='mano' for z in cont);tg=H[fr,jw]+(h1[fr,iw]-h1[fr,jw]);d=(tg-H[fr,iw])*(.5 if both else 1.)
            else:
                b=B.I[FU[o]+c.get('hueso','UpperArm')];e=B.I[FU[o]+('LowerArm' if c.get('hueso','UpperArm')=='UpperArm' else 'Hand')];rot=lambda B_,g:g[fr,b]@B_.RR[b].T;rel=np.einsum('nji,nj->ni',rot(R,g1),h1[fr,iw]-h1[fr,b]);ax_=unit(B.RH[e]-B.RH[b]);k_=np.linalg.norm(B.RH[e]-B.RH[b])/np.linalg.norm(R.RH[e]-R.RH[b]);al=rel@ax_;rel=rel+np.outer(al*(k_-1),ax_);tg=H[fr,b]+np.einsum('nij,nj->ni',rot(B,G),rel);d=tg-H[fr,iw]
            X[s][:,:3]+=d*w[:,None]
    for c in cont:
        if 'dx' in c: ax_=G[fr,B.I['Chest']]@B.RR[B.I['Chest']].T;X[c['s']][:,:3]+=np.einsum('nij,j->ni',ax_,np.array(c['dx'],float))*peso(c,fr)[:,None]
    grp=['tronco','cabeza','muslo'];X0={s:X[s].copy() for s in'LR'}
    def estado(j): 
        f=fr[j];g,h=G[f].astype(float),H[f].astype(float)
        for s in'LR':
            if s in act or np.abs(X[s][j]).max()>0: g,h=B.brazo(g,h,s,X[s][j])
        return g,h
    def suave(x,sg):
        if loop: z=np.concatenate([x[:-1]]*3);m=len(x)-1;y=gf(z,sg,axis=0)[m:2*m];return np.vstack([y,y[:1]])
        return gf(x,sg,axis=0,mode='nearest')
    def clavar(x,s):
        for f,v in pin.items():
            v=np.zeros(8) if v is None else v[s];j=int(np.argmin(abs(fr-f)));k=1-ss(np.abs(fr-f)/24.);x=x+k[:,None]*(v-x[j])
        return x
    cache={}
    def nube(j,z):
        if (j,z) not in cache: P,Nn=B.skin(G[fr[j]].astype(float),H[fr[j]].astype(float),B.g[z]);cache[j,z]=(cKDTree(P),P,Nn)
        return cache[j,z]
    def una(j,s,it,solo):
        f=fr[j];cs=[(c,float(peso(c,f))) for c in cont if c['s']==s];g,h=G[f].astype(float),H[f].astype(float);o=OT[s]
        if o in act: g,h=B.brazo(g,h,o,X[o][j])
        W=max([w for _,w in cs]+[0.]);con=[c for c,w in cs if w>.02];x=X[s][j].copy();N_={z:nube(j,z) for z in grp}
        for z in('brazo'+o,'mano'+o): P,Nn=B.skin(g,h,B.g[z]);N_[z]=(cKDTree(P),P,Nn)
        def sd(p,zs=None):
            best=None
            for z in(zs or N_):
                d,nv,i=sdist(*N_[z],p);
                if z=='mano'+o and zs is None: d=np.where(d<0,np.minimum(d+.008,0)*.6,d)
                best=(d,nv) if best is None else (np.where(d<best[0],d,best[0]),np.where((d<best[0])[:,None],nv,best[1]))
            return best
        zc=lambda c:{'brazo':['brazo'+o],'mano':['mano'+o],'auto':grp,'pierna':['muslo']}.get(c['on'],[c['on']])
        for _ in range(it):
            g2,h2=B.brazo(g,h,s,x);p,_n=B.skin(g2,h2,B.man[s]);d,nv=sd(p);mv=np.zeros(3);k=np.argsort(d)[:6];dm=d[k].mean()
            if dm<-.001: mv+=unit(nv[k].mean(0))*min(-dm,.05)*.9
            for c,w in cs:
                if w<.02: continue
                sdc,nq=sd(p,zc(c));k3=np.argsort(sdc)[:6]
                nt=unit(nq[np.argsort(sdc)[:25]].mean(0)+1e-9);e_=x[:3]-X0[s][j][:3];mv-=.4*w*(e_-(e_@nt)*nt)
                if sdc[k3].mean()>.0015:
                    bd=9
                    for z in zc(c):
                        t2,pp,nn=N_[z];d2,i2=t2.query(p);k2=np.argsort(d2)[:6]
                        if d2[k2].mean()<bd: bd=d2[k2].mean();v=(pp[i2[k2]]-p[k2]).mean(0)
                    mv+=v*w*(.85 if bd>.004 else .5)
                if c.get('palma',1) and not solo:
                    pw=g2[B.I[FU[s]+'Hand']]@B.RR[B.I[FU[s]+'Hand']].T@np.array([0,0,-1.]);nn_=unit(nq[np.argsort(sdc)[:40]].mean(0));v=np.cross(pw,-nn_);sn=np.linalg.norm(v);an=np.arctan2(sn,-pw@nn_)
                    if sn>1e-4: r=ex(v/sn*min(an,np.radians(50))*alinea*w*.5)@ex(x[4:7]);r=Ro.from_matrix(r).as_rotvec();a=np.linalg.norm(r);x[4:7]=r*min(1,np.radians(55)/max(a,1e-9))
            x[:3]+=mv
            if not solo:
                best=None
                for ph in np.radians([0,14,30,52,-10]):
                    y=x.copy();y[3]=ph;g2,h2=B.brazo(g,h,s,y);pf,_n=B.skin(g2,h2,B.ant[s]);df,_=sd(pf);co=max(-np.sort(df)[:5].mean()-.004,0)*1000+abs(np.degrees(ph))*.06+abs(np.degrees(ph-x[3]))*.02
                    if best is None or co<best[0]: best=(co,ph)
                x[3]=best[1]
        if W>.05 and not solo:
            mx=max(c.get('cierra',.5) for c in con) if con else 0;mn=min(c.get('abre',-.35) for c in con) if con else 0
            for cu in np.linspace(mx,mn,5):
                y=x.copy();y[7]=cu;g2,h2=B.brazo(g,h,s,y);p,_n=B.skin(g2,h2,B.ded[s]);d,_=sd(p);bc=cu
                if np.sort(d)[:5].mean()>-.0035: break
            x[7]=bc*W
        return x
    for vuelta in range(2):
        for s in act:
            for j in range(len(fr)): X[s][j]=una(j,s,3 if vuelta==0 else 2,False)
            X[s]=clavar(suave(X[s],1.3),s)
    for vuelta in range(3):
        for s in act:
            for j in range(len(fr)): X[s][j]=una(j,s,1 if vuelta else 2,True)
            X[s]=clavar(suave(X[s],.6),s)
    G2,H2=G.astype(float).copy(),H.astype(float).copy()
    for s in act:
        Y=CubicSpline(fr,X[s],axis=0,bc_type='periodic' if loop and np.allclose(X[s][0],X[s][-1]) else 'natural')(np.arange(n));X[s+'f']=Y
        for f in range(n):
            if np.abs(Y[f]).max()>1e-7: G2[f],H2[f]=B.brazo(G2[f],H2[f],s,Y[f])
    # medida: separacion y hundimiento en contacto
    for s in act:
        r=[]
        for c in [c for c in cont if c['s']==s]:
            for f in fr:
                if peso(c,f)>.95:
                    o=OT[s];z={'brazo':['brazo'+o],'mano':['mano'+o],'auto':grp,'pierna':['muslo']}.get(c['on'],[c['on']]);qq=np.concatenate([B.g[y] for y in z]);pp,nn=B.skin(G2[f],H2[f],qq);p,_=B.skin(G2[f],H2[f],B.man[s]);d,_,_=sdist(cKDTree(pp),pp,nn,p);r.append(np.sort(d)[:5].mean()*1000)
        if r: info[s]=(round(float(np.median(r)),1),round(float(np.min(r)),1),round(float(np.max(r)),1))
    return G2,H2,X,info
