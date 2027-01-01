"""Polishes the legs of a retargeted take against the capture it comes from: small smooth corrections of the pelvis (height, a little
forward/back), of where each foot lands (constant while planted) and of the feet in the air, solved together so that the knees bend
as the person's knees did. Nothing is invented: the target is the captured knee, with a minimum bend so that the leg never locks.
  polish.py in.npz out.npz '{"min":8,...}'"""
import sys,json;sys.path.insert(0,'/home/claude/scripts')
import numpy as np,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter1d as gf
from compose import N,I,par,RH,RR,full,LT,LS,hc,unit,rig,slerp
from src import ang
V,Wt=rig['v'],rig['W']
def sole(F):
    f,t=Wt[:,I[F+'Foot']],Wt[:,I[F+'Toes']];k=np.where((f+t>.5)&(V[:,2]<.035))[0];k=k[::max(1,len(k)//260)];return V[k],t[k]>.5
SOLE={s:sole(F) for s,F in full.items()}
def clearance(G,H):
    o={}
    for s,F in full.items():
        v,t=SOLE[s];f,j=I[F+'Foot'],I[F+'Toes'];a=np.einsum('nij,kj,vk->nvi',G[:,f],RR[f],v-RH[f])[:,:,2]+H[:,f,2][:,None];b=np.einsum('nij,kj,vk->nvi',G[:,j],RR[j],v-RH[j])[:,:,2]+H[:,j,2][:,None];o[s]=np.where(t[None],b,a).min(1)
    return o
def legs(G,P,A,mx=.9992):
    n=len(G);G=G.copy();DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);over=0
    for s,F in full.items():
        Hp=P+np.einsum('nij,j->ni',DR,RH[I[F+'UpperLeg']]-hc);d=A[s]-Hp;D=np.linalg.norm(d,axis=1);a,b=LT[s],LS[s];over=max(over,(D/(a+b)).max());D=np.minimum(D,(a+b)*mx);e=unit(d);hx=G[:,I[F+'UpperLeg'],:,0];hx=unit(hx-(hx*e).sum(1,keepdims=True)*e);x=(a*a-b*b+D*D)/(2*D);h=np.sqrt(np.maximum(a*a-x*x,0));fw=np.cross(hx,e);fw*=np.sign((fw*np.einsum('nij,j->ni',DR,[0,-1,0])).sum(1,keepdims=True));k=Hp+e*x[:,None]+fw*h[:,None]
        def fr(y): y=unit(y);return np.stack([hx,y,np.cross(hx,y)],-1)
        G[:,I[F+'UpperLeg']]=fr(k-Hp);G[:,I[F+'LowerLeg']]=fr(Hp+e*D[:,None]-k);G[:,I[F+'KneeHelper']]=slerp(G[:,I[F+'UpperLeg']],G[:,I[F+'LowerLeg']],.5)
    H=np.zeros((n,len(N),3))
    for i,b in enumerate(N):
        if b=='Root': continue
        if b=='Hips': H[:,i]=P+np.einsum('nij,j->ni',DR,RH[i]-hc)
        else: p=par[i];H[:,i]=H[:,p]+np.einsum('nij,kj,k->ni',G[:,p],RR[p],RH[i]-RH[p])
    return G,H,over
def knee(H,s): F=full[s];return ang(H[:,I[F+'LowerLeg']]-H[:,I[F+'UpperLeg']],H[:,I[F+'Foot']]-H[:,I[F+'LowerLeg']])
def target(k,mn,so=2.5,sg=0,cyc=1):
    k=k if not sg else (lambda q:np.r_[q,q[:1]])(gf(k[:-1],sg,mode='wrap')) if cyc else gf(k,sg,mode='nearest')
    return mn+np.logaddexp(0,(k-mn)/so)*so
def kD(s,k): a,b=LT[s],LS[s];return np.sqrt(a*a+b*b+2*a*b*np.cos(np.radians(k)))
DEF=dict(min=9.5,so=5.,sg=3.,wk=.6,wks=.6,pz=(100.,6.),py=(200.,1.),sw=(100.,.25),step=1.5,lat=4.,clear=.012,cyc=1,it=12)
def polish(G,H,TV,stance,tgt,c,pin=None):
    """stance[s]: bool per frame; tgt[s]: knee target; returns new G,H. pin: frames whose pose may not change"""
    c={**DEF,**c};n=len(G)-1 if c['cyc'] else len(G);DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);P=H[:,I['Hips']]-np.einsum('nij,j->ni',DR,RH[I['Hips']]-hc);A={s:H[:,I[F+'Foot']].copy() for s,F in full.items()};off={s:np.einsum('nij,j->ni',DR,RH[I[F+'UpperLeg']]-hc) for s,F in full.items()};cl=clearance(G,H)
    f=c.get('fwd');fw=np.tile([0,-1.],(n,1)) if f is None else f[:n]
    # unknowns: pelvis z, pelvis forward, then x,y,z of each foot
    X=np.zeros((8,n));ix=lambda k,i:k*n+(i%n);r_=np.arange(n)
    def D2(k,w,rows,cols,vals,rhs,m):
        if c['cyc']: i=r_
        else: i=r_[1:-1]
        rr=m+np.arange(len(i));rows+= [rr,rr,rr];cols+=[ix(k,i-1),ix(k,i),ix(k,i+1)];vals+=[np.full(len(i),w),np.full(len(i),-2*w),np.full(len(i),w)];rhs.append(np.zeros(len(i)));return m+len(i)
    def D1(k,w,i,rows,cols,vals,rhs,m):   # w array on the pair i,i+1
        rr=m+np.arange(len(i));rows+=[rr,rr];cols+=[ix(k,i),ix(k,i+1)];vals+=[-w,w];rhs.append(np.zeros(len(i)));return m+len(i)
    def Z(k,w,b,rows,cols,vals,rhs,m):
        rr=m+r_;rows.append(rr);cols.append(ix(k,r_));vals.append(np.broadcast_to(w,(n,)).astype(float));rhs.append(np.broadcast_to(w*b,(n,)).astype(float));return m+n
    fp=60.   # scale: metres to comparable units
    for it in range(c['it']):
        R,C,Va,B=[],[],[],[];m=0
        a=(R,C,Va,B)
        m=D2(0,c['pz'][0]*fp,*a,m);m=Z(0,c['pz'][1]*fp,X[0].mean(),*a,m);m=D2(1,c['py'][0]*fp,*a,m);m=Z(1,c['py'][1]*fp,0.,*a,m)
        for q,s in enumerate('LR'):
            st=stance[s][:n];k0=2+3*q
            for j in range(3): m=D2(k0+j,c['sw'][0]*fp,*a,m)
            for j in(0,1):
                if c.get('hold'): m=Z(k0+j,np.where((r_<c['hold'][0])|(r_>=n-c['hold'][1]),300.,0.)*fp,0.,*a,m)
                i=r_ if c['cyc'] else r_[:-1];i=i[st[i]&st[(i+1)%n]];m=D1(k0+j,np.full(len(i),60000.),i,*a,m);m=Z(k0+j,np.where(st,c['step'],c['sw'][1])*fp*(c['lat'] if abs(fw[:,j]).mean()<.5 else 1),0.,*a,m)
            m=Z(k0+2,np.where(st,40000.,c['sw'][1]*fp*.4),0.,*a,m)
            h=P[:n]+off[s][:n]+np.c_[fw[:,0]*X[1],fw[:,1]*X[1],X[0]];an=A[s][:n]+X[k0:k0+3].T;d=an-h;D=np.linalg.norm(d,axis=1);e=d/D[:,None];t=tgt[s][:n];Dt=kD(s,t);l=LT[s]+LS[s]
            sl_=LT[s]*LS[s]*np.sin(np.radians(np.maximum(t,c['min']+6)))/D*np.pi/180;w=np.where(st,c['wks'],c['wk'])/sl_;w=w*np.where(D>kD(s,c['min']-1.5),6,1)   # degrees; over-extension costs more
            rr=m+r_;rhs=w*(Dt-D+(e[:,0]*(X[k0]-fw[:,0]*X[1])+e[:,1]*(X[k0+1]-fw[:,1]*X[1])+e[:,2]*(X[k0+2]-X[0])))
            for kk,v in((k0,e[:,0]),(k0+1,e[:,1]),(k0+2,e[:,2]),(0,-e[:,2]),(1,-(e[:,0]*fw[:,0]+e[:,1]*fw[:,1]))): R.append(rr);C.append(ix(kk,r_));Va.append(w*v)
            B.append(rhs);m+=n
            # floor: a foot in the air keeps its clearance
            want=np.minimum(cl[s][:n],c['clear']);low=(~st)&(cl[s][:n]+X[k0+2]<want);m=Z(k0+2,np.where(low,1500.,0.),want-cl[s][:n],*a,m)
            if pin is not None:
                for j in range(3): m=Z(k0+j,np.where(pin[:n],1e5,0.),0.,*a,m)
        if pin is not None:
            for j in(0,1): m=Z(j,np.where(pin[:n],1e5,0.),0.,*a,m)
        M=sp.csr_matrix((np.concatenate(Va),(np.concatenate(R),np.concatenate(C))),shape=(m,8*n));X=spsolve((M.T@M+1e-9*sp.eye(8*n)).tocsc(),M.T@np.concatenate(B)).reshape(8,n)
    x=np.c_[X,X[:,:1]] if c['cyc'] else X;fw=np.r_[fw,fw[:1]] if c['cyc'] else fw;P2=P+np.c_[fw[:,0]*x[1],fw[:,1]*x[1],x[0]];A2={s:A[s]+x[2+3*q:5+3*q].T for q,s in enumerate('LR')};G2,H2,ov=legs(G,P2,A2);H2[:,I['Root']]=H[:,I['Root']];G2[:,I['Root']]=G[:,I['Root']];return G2,H2,dict(x=x,over=ov)
def stance_of(ev,n,cyc,trim=(0,0)):
    o={}
    for s in'LR':
        m=np.zeros(n,bool)
        for e in ev[s]:
            i=np.arange(e[0]+trim[0],e[0]+e[3]-trim[1]);m[i%n]=True
        o[s]=np.r_[m,m[:1]] if cyc else m
    return o
def report(nm,G,H,G2,H2,st,tg,x):
    b,a=clearance(G,H),clearance(G2,H2);A=lambda q:np.linalg.norm(np.diff(q,2,axis=0),axis=-1).max()*14400
    for s,F in full.items():
        k0,k1=knee(H,s),knee(H2,s);f=I[F+'Foot'];sl_=lambda q:np.linalg.norm(np.diff((q[:,f]-H[:,f])[:,:2],axis=0),axis=1)[st[s][:-1]&st[s][1:]].max()*1000
        print(f"{nm} {s} rodilla contra captura {np.abs(k0-tg[s]).mean():.1f} -> {np.abs(k1-tg[s]).mean():.1f}, peor {np.abs(k0-tg[s]).max():.0f} -> {np.abs(k1-tg[s]).max():.0f} | min {k1.min():.0f} | desliza +{sl_(H2):.2f} mm | piso {b[s].min()*1000:.1f} -> {a[s].min()*1000:.1f} | acel rodilla {A(H[:,I[F+'LowerLeg']]):.0f} -> {A(H2[:,I[F+'LowerLeg']]):.0f} pie {A(H[:,f]):.0f} -> {A(H2[:,f]):.0f}")
    print('   acel rodilla en la captura',[round(A(x['src'][s])) for s in 'LR'] if 'src' in x else '','pelvis z',(x['x'][0].min()*1000).round(),(x['x'][0].max()*1000).round(),'adelante',(x['x'][1].min()*1000).round(),(x['x'][1].max()*1000).round(),'pie L xyz',np.abs(x['x'][2:5]).max(1).round(3),'R',np.abs(x['x'][5:8]).max(1).round(3),'acel pelvis',round(A(H[:,1])),round(A(H2[:,1])),'alcance',round(x['over'],4))
if __name__=='__main__':
    f,o=sys.argv[1:3];c=json.loads(sys.argv[3]) if len(sys.argv)>3 else {};d=dict(np.load(f));G,H=d['G'],d['H'];n=len(G)-1;cyc=c.get('cyc',1);ev=json.loads(str(d['ev']));st=stance_of(ev,n if cyc else n+1,cyc,c.get('trim',(0,0)));mn=c.get('min',DEF['min']);tg={s:target(ang(d[f'ref_{s}sh']-d[f'ref_{s}th'],d[f'ref_{s}ft']-d[f'ref_{s}sh']),mn,c.get('so',5.),c.get('sg',3.),cyc) for s in'LR'}
    G2,H2,x=polish(G,H,d.get('TV'),st,tg,c);x['src']={s:d[f'ref_{s}sh']*float(d['scale']) for s in'LR'};report(f.split('/')[-1],G,H,G2,H2,st,tg,x);d['G'],d['H']=G2,H2;np.savez(o,**d)
