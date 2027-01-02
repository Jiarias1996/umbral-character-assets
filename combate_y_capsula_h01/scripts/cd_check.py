"""mediciones de las piezas: cd_check.py [Clip...]  -> CD/check.json"""
import sys,glob,json;sys.path.insert(0,'/home/claude/scripts')
from cd_build import *;import pk_check as PK_
PK_.PC=PC
ang=lambda A,B:float(np.degrees(Ro.from_matrix(tr(A)@B).magnitude()).max())
ALLV=np.arange(len(V));AV=ALLV[::2]
def one(k):
    z=np.load(OUT+k+'.npz');G,H=z['G'].astype(float),z['H'].astype(float);n=len(G);Cen.c=np.array(z['cen']);o={'s':round((n-1)/120,3)};ev=json.load(open(CD+f'ev/{k}.json'));idl=np.load(OUT+'Capsule_Desp_Idle.npz');a=(idl['G'][0].astype(float),idl['H'][0].astype(float));i0=(IG[0],IH[0])
    for e,nm,q in((0,'empieza',i0 if k.endswith('Enter') else a),(-1,'termina',i0 if k.endswith('Exit') else a)): o[nm]=[round(ang(G[e][1:],q[0][1:]),4),round(float(np.linalg.norm((H[e]-H[e][0])-(q[1]-q[1][0]),axis=1).max()*1000),3)]
    dv=lambda A:np.linalg.norm(A[1]-A[0]-(idl['H'][1]-idl['H'][0]),axis=1).max()*1000
    o['tiron_punta_mm_cuadro']=[round(float(np.linalg.norm((H[1]-H[0])-(idl['H'][1]-idl['H'][0]),axis=1).max()*1000),2),round(float(np.linalg.norm((H[-1]-H[-2])-(idl['H'][-1]-idl['H'][-2]),axis=1).max()*1000),2)]
    Z=np.concatenate([sk(G[q:q+40],H[q:q+40],AV) for q in range(0,n,40)]).astype(np.float32);r=rad(Z)-RAD;m=r.max(1)*1000;o['pasa_vidrio_mm']=[round(float(m.max()),1),int(m.argmax()),N[int(DOM[AV[r[m.argmax()].argmax()]])]];o['techo_m']=round(float(Z[...,2].max()),2)
    lo=Z[...,2].min(1)*1000;o['entra_piso_mm']=round(float(-lo.min()),1);o['flota_mm']=round(float(lo.max()),1)
    sl_=0;ipos={v:i for i,v in enumerate(AV)}
    for s in'LR':
        q=np.array([ipos[v] for v in SOLE[s] if v in ipos]);d=np.linalg.norm(np.diff(Z[:,q,:2],axis=0),axis=2)*1000;t=np.maximum(Z[1:,q,2],Z[:-1,q,2])<.002
        for f in range(n-1):
            if t[f].sum()>7: sl_=max(sl_,float(np.median(d[f][t[f]])))
    o['desliza_pie_mm_cuadro']=round(sl_,2)
    # contactos: luz y resbalon mientras apoya
    L=[];S_=[]
    for c in ev['contactos']:
        a_,b_=int(round(c['s']*120)),min(int(round(c['hasta']*120)),n-1);p=c['parte'];sd='L' if 'izquierd' in p else 'R';q=HANDV[sd] if any(w in p for w in('palma','puño','nudillos')) else FOOV[sd] if ('planta' in p or 'tal' in p) else SHO[sd] if 'hombro' in p else ELB[sd] if 'codo' in p else KNE[sd] if 'rodilla' in p else HEAD
        if 'frente' in p: q=HEAD
        Y=sk(G[a_:b_+1],H[a_:b_+1],q);g=-(rad(Y).max(1)-RAD)*1000;L.append((round(float(g.min()),1),round(float(g.max()),1),p,a_))
        if 'arrastra' not in p and b_>a_ and ('palma' in p or 'puño' in p or 'planta' in p): i=rad(Y[0]).argmax();S_.append(float(np.linalg.norm(np.diff(Y[:,i],axis=0),axis=1).max()*1000))
    if L: o['luz_contacto_mm']=[min(x[0] for x in L),max(x[1] for x in L),str(max(L,key=lambda x:x[1])[2:])];o['resbala_mano_mm_cuadro']=round(max(S_ or [0]),2)
    X={};fr=range(0,n,4);Zf={f:sk(G[f:f+1],H[f:f+1],ALLV)[0] for f in fr}
    for a_,b_ in(('armL','armR'),('legL','legR'),('armL','legL'),('armR','legR')):
        v=[PK_.depth(Zf[f],PK_.TP[a_],PK_.TP[b_]) for f in fr]
        if max(v)>3: X[a_+'>'+b_]=[round(max(v)),int(fr[int(np.argmax(v))])]
    v=[max(x[0] for x in PC.need(G,H,f).values())*1000 for f in fr];X['brazo>cuerpo']=[round(max(v)),int(fr[int(np.argmax(v))])];o['roces_mm']=X
    for nm,(u,l,sg) in {'rodilla':('UpperLeg','LowerLeg',-1),'codo':('UpperArm','LowerArm',1)}.items():
        rr=[]
        for F in('Left','Right'): A,B=G[:,I[F+u]],G[:,I[F+l]];be=np.degrees(np.arctan2((np.cross(A[:,:,1],B[:,:,1])*A[:,:,0]).sum(1),(A[:,:,1]*B[:,:,1]).sum(1)))*sg;rr+=[be.min(),be.max()]
        o[nm]=[round(float(min(rr))),round(float(max(rr)))]
    mu=0;tw=0
    for F in('Left','Right'):
        q=tr(RR[I[F+'Hand']])@RR[I[F+'LowerArm']];L_=tr(G[:,I[F+'LowerArm']])@G[:,I[F+'Hand']]@q;y=L_[:,:,1];b_=np.degrees(np.arccos(np.clip(y[:,1],-1,1)));mu=max(mu,b_.max());Q=Ro.from_matrix(L_).as_quat();t=np.degrees(2*np.arctan2(Q[:,1],Q[:,3]));t=(t+180)%360-180;tw=max(tw,np.abs(t).max())
    o['muneca_doblada']=round(float(mu));o['antebrazo_torsion']=round(float(tw))
    w=np.degrees(np.linalg.norm(np.diff(Ro.from_matrix((tr(G[:-1])@G[1:]).reshape(-1,3,3)).as_rotvec().reshape(n-1,-1,3),axis=0),axis=2));hitf=np.zeros(n-2,bool)
    for c in ev['contactos']: t=int(round(c['s']*120));hitf[max(0,t-3):t+5]=1
    q=[i for i in range(len(N)) if i not in FING and 'Socket' not in N[i] and 'Helper' not in N[i] and 'Twist' not in N[i]];ww=np.where(hitf[:,None],0,w[:,q]);g=np.unravel_index(ww.argmax(),ww.shape);o['tiron_giro_sin_golpes']=[round(float(ww.max()),1),N[q[g[1]]],int(g[0])+1]
    v=np.linalg.norm(np.diff(H[:,[I['LeftHand'],I['RightHand'],I['RightFoot'],I['LeftFoot']]],axis=0),axis=2)*120;o['vel_max_m_s']=round(float(v.max()),1)
    return k,o
if __name__=='__main__':
    from multiprocessing import Pool
    cl=['Capsule_Desp_'+k if not k.startswith('Capsule') else k for k in sys.argv[1:]] or sorted(os.path.basename(f)[:-4] for f in glob.glob(OUT+'*.npz'));J=CD+'check.json';D=json.load(open(J)) if os.path.exists(J) else {}
    with Pool(2) as p:
        for k,o in p.imap(one,cl): D[k]=o;print(k[13:],json.dumps(o,ensure_ascii=False))
    json.dump(D,open(J,'w'),indent=1,ensure_ascii=False)
