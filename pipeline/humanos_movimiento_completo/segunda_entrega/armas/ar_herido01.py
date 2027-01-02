"""walking hurt with the pistol in the hand: the hurt clips of the batch `heridos`, mirrored when the right hand is the one on the wound, with the right hand holding the pistol.   ar_herido.py NN..."""
import sys,os,json;sys.path[:0]=['/home/claude/work/V2/armas/sc'];from ar_arma import *;import h_rt,ar_prev;from h_rt import mc as mcc
V='/home/claude/work/V2/armas/H/';Q='/home/claude/work/V2/heridos/H/';MX_=np.diag([-1.,1,1])
def other(b): return b.replace('Left','#').replace('Right','Left').replace('#','Right') if ('Left' in b or 'Right' in b) else {'WeaponSocket_L':'WeaponSocket_R','WeaponSocket_R':'WeaponSocket_L'}.get(b,b)
def mirror(T,G,H):
    G2=np.empty_like(G)
    for i,b in enumerate(T.N): j=T.I[other(b)];G2[:,j]=MX_@(G[:,i]@T.RR[i].T)@MX_@T.RR[j]
    return G2,T.fk(G2,H[:,0]*[-1,1,1],H[:,T.I['Hips']]*[-1,1,1])
def run(n):
    T=h_rt.target(n) if n!='01' else rbase();J=T.I;O=f'{V}{n}/arm/';L={}
    for c in('Injured_Idle','Injured_Walk','Injured_Walk_Start','Injured_Walk_Stop'): d=np.load(f'{Q}{n}/cmp/{c}.npz');L[c]={k:d[k] for k in d.files}
    w=L['Injured_Walk'];G,H=w['G'].astype(float),w['H'].astype(float);g={}
    for k,F in FULL.items(): q,r=T.armpts(k,H[:,J[F+'UpperArm']],H[:,J[F+'LowerArm']],H[:,J[F+'Hand']],G[:,J[F+'Hand']]);l=T.totrunk(G,H,q);g[k]=float(np.median((T.gaptrunk(l)[0]-r)[:,5]));g[k+'z']=float(np.median(l[:,5,2]))
    mir=g['Rz']>g['Lz']+.05   # the higher hand is the one on the wound
    lo=np.load(f'{V}{n}/arm/Pistol_Low_Idle.npz');gl=lo['G'].astype(float);fb=[b for b in T.N if b.startswith('Right') and any(f in b for f in('Thumb','Index','Middle','Ring','Little'))];kit=tr(gl[:1,J['RightHand']])
    out={};Zc={}
    for c,d in L.items():
        G,H=d['G'].astype(float),d['H'].astype(float);H=H.copy();TV=np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0])
        if mir: G,H=mirror(T,G,H);TV=TV*[-1,1,1]
        else: G=G.copy()
        m=len(G);t=np.arange(m);F='Right';iU,iE,iH=J['RightUpperArm'],J['RightLowerArm'],J['RightHand'];D=G[:,J['UpperChest']]@T.RR[J['UpperChest']].T
        # the armed arm: her own hanging arm, heavier (its swing halved about the mean of the walk) and clear of the thigh
        loc=lambda i:tr(D)@G[:,i]
        if 'm' not in out: wl=w if not mir else dict(zip('GH',mirror(T,w['G'].astype(float),w['H'].astype(float))));Dw=np.asarray(wl['G'],float)[:,J['UpperChest']]@T.RR[J['UpperChest']].T;out['m']={i:(lambda M:(lambda u,_,v:u@v)(*np.linalg.svd(M)))((tr(Dw)@np.asarray(wl['G'],float)[:,i]).mean(0)) for i in(iU,iE)}
        lU,lE=loc(iU),loc(iE);tl=np.tile;M=out['m'];lU=arma.sl(tl(M[iU],(m,1,1)),lU,np.full(m,.55));lE=arma.sl(tl(M[iE],(m,1,1)),lE,np.full(m,.55));ab=arma.E('y',0)[None]@Ro.from_euler('y',np.full((m,1),6.),degrees=True).as_matrix();G[:,iU],G[:,iE]=D@ab@lU,D@ab@lE
        rest=T.RR[iE].T@T.RR[iH];G[:,iH]=G[:,iE]@rest@Ro.from_euler('y',np.full((m,1),14.),degrees=True).as_matrix()
        H=T.fk(G,H[:,0],H[:,J['Hips']])
        # clear of trunk and thigh
        XS=np.array([0,4,8,13,19,26.]);AX=D@np.array([0,1.,0]);ga=[]
        for x in XS:
            Qx=ex(AX*x);A=H[:,iU];E_=A+mv_(Qx,H[:,iE]-A);W=A+mv_(Qx,H[:,iH]-A);Hd=Qx@G[:,iH];q,r=T.armpts('R',A,E_,W,Hd);gp=np.array([[0,.02,.05],[0,.10,.05],[0,.15,.05]]);sR=Hd@(T.RR[iH].T@T.RR[J['WeaponSocket_R']]);so=W+mcc(Hd@T.RR[iH].T,T.RH[J['WeaponSocket_R']]-T.RH[iH]);gq=so[:,None]+np.einsum('nab,vb->nva',sR,gp);f=lambda q,r:np.minimum(T.gaptrunk(T.totrunk(G,H,q))[0],T.gapthigh(G,H,q))-r;ga.append(np.minimum(f(q,r)[:,1:].min(1),f(gq,.022).min(1)))
        M_=np.maximum.accumulate(np.stack(ga,1)+np.linspace(0,1e-5,6),axis=1);x=cross(M_,XS,np.full(m,.006));lp=c in('Injured_Idle','Injured_Walk');x=Smooth(G,(),loop=lp).v(x);Qx=ex(AX*np.maximum(x,0)[:,None])
        for i in(iU,iE,iH): G[:,i]=Qx@G[:,i]
        for b in fb: G[:,J[b]]=G[:,iH]@np.tile(kit[0]@gl[0,J[b]],(m,1,1))
        G[:,J['WeaponSocket_R']]=G[:,iH]@(T.RR[iH].T@T.RR[J['WeaponSocket_R']]);G[:,J['RightLowerArmTwist']]=G[:,iE]@Ro.from_euler('y',np.full((m,1),8.),degrees=True).as_matrix()@(T.RR[iE].T@T.RR[J['RightLowerArmTwist']]);G[:,J['RightElbowHelper']]=arma.sl(G[:,iU],G[:,iE],np.full(m,.5));H=T.fk(G,H[:,0],H[:,J['Hips']])
        # a mirrored boot may stand a hair higher or lower
        if 'z' not in Zc: Gw,Hw=mirror(T,w['G'].astype(float),w['H'].astype(float)) if mir else (w['G'].astype(float),w['H'].astype(float));Zc['z']=min(float(np.percentile(T.clear(k,Gw,Hw),8)) for k in'LR')
        z=Zc['z']
        if mir and abs(z)>.001: H[:,1:,2]-=z
        out[c]=(G,H,TV,d)
    return T,out,mir,g
mv_=lambda A,v:np.einsum('nij,nj->ni',A,v)
if __name__=='__main__':
    import io,zipfile
    for n in sys.argv[1:]:
        T,o,mir,g=run(n);f=lambda a:np.round(np.asarray(a,float),5).astype(np.float32);os.makedirs(f'{V}{n}/arm',exist_ok=True)
        for c,v in o.items():
            if c=='m': continue
            G,H,TV,d=v;k=dict(names=T.N,G=f(G),H=f(H),TV=TV,travel=-TV[1],fps=120.)
            with zipfile.ZipFile(f'{V}{n}/arm/Pistol_{c}.npz','w',zipfile.ZIP_LZMA) as z:
                for q,a in k.items(): b=io.BytesIO();np.save(b,np.asfortranarray(np.asarray(a)));z.writestr(q+'.npy',b.getvalue())
        e=lambda a,i,b,j:round(float(np.abs((o[a][1][i]-o[a][1][i,0])-(o[b][1][j]-o[b][1][j,0])).max()*1000),3);print(n,'espejo' if mir else 'directo',{k:round(v,3) for k,v in g.items()},'empalmes mm',e('Injured_Idle',0,'Injured_Idle',-1),e('Injured_Idle',0,'Injured_Walk_Start',0),e('Injured_Walk_Start',-1,'Injured_Walk',0),e('Injured_Walk',0,'Injured_Walk',-1),e('Injured_Walk',0,'Injured_Walk_Stop',0),e('Injured_Walk_Stop',-1,'Injured_Idle',0),flush=True)
