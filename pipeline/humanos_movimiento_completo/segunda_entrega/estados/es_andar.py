"""caminatas y carreras de miedo: bucle, arranque y frenada.  es_andar.py [fuente] [pasar NN,..|todos]"""
import sys,os,json,subprocess;sys.path.insert(0,'/home/claude/work/V2/estados/scr');sys.path.insert(0,'/home/claude/scripts')
from es_todo import *
W='/home/claude/work/V2/estados/w/';PY=sys.executable;SC='/home/claude/work/V2/estados/scr/'
TR=['Spine','Chest','UpperChest','Neck','Head'];ARM=[i for i,x in enumerate(N) if any(q in x for q in('Shoulder','Arm','Hand','Elbow','Thumb','Index','Middle','Ring','Little','Weapon'))]
def rd(f): d=np.load(f);return d['G'].astype(float),d['H'].astype(float),(np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0]))
def encima(G,H,A,kt=1.,walk=1.):
    """tronco, cabeza y brazos de la captura A (cap) sobre una marcha: la marcha conserva su balanceo; el tronco se encorva lo que se encorvo el actor y los brazos van respecto del pecho"""
    G=G.copy();L0=G[:,I['UpperChest']].copy();m=len(G)
    for b in TR:
        i=I[b];D=A['G'][:,i]@G0[i].T;G[:,i]=rvm(lg(D)*kt)@(slerp(np.tile(G0[i],(m,1,1)),G[:,i],np.full(m,walk)) if walk!=1 else G[:,i])
    Q=G[:,I['UpperChest']]@T_(A['G'][:,I['UpperChest']])
    for i in ARM: G[:,i]=Q@A['G'][:,i]
    return G,B.fk(G,H[:,0],H[:,1])
def ciclo(t,a,L,ref,x=45,rate=1.,**k): c=cap(t,a-x*rate,a+L*rate,ref,rate=rate,**k);return loop(c,x)
def guarda(f,G,H,TV,**k): np.savez(f,names=N,G=G,H=H,TV=TV,travel=abs(float(TV[1])),fps=120.,ev=json.dumps({'L':[],'R':[]}),**k)
def clava(f,end,loopf,m=40):
    """el cuadro de union queda identico al del bucle; lo que falta (menos de 2 mm) se reparte en m cuadros"""
    G,H,TV=rd(f);A,HA,_=rd(loopf);n=len(G);i0=n-1 if end else 0;t=(n-1-np.arange(n)) if end else np.arange(n);w=1-ss(t/m);v=lg(T_(G[i0])@A[0]);G=G@rvm((w[:,None,None]*v[None]).reshape(-1,3)).reshape(n,61,3,3);h1=H[:,1]+w[:,None]*((HA[0,1]-HA[0,0])-(H[i0,1]-H[i0,0]));r=H[:,0].copy();H=B.fk(G,r,h1);guarda(f,G,H,TV);print('   clavado a',np.abs((H[i0]-H[i0,0])-(HA[0]-HA[0,0])).max()*1000)
def corre(*a): r=subprocess.run([PY,*a],capture_output=True,text=True);print((r.stdout+r.stderr[-800:]).strip()[:700],flush=True)
def fuente(solo=None):
    S0=('Scared_Walk','Scared_Run')
    if solo!='run':
     pass
    # 2: camina abrazandose. piernas CMU 91_32, tronco y brazos CMU 79_68
    corre('/home/claude/scripts/tr_roll.py',W+'w2.npz',W+'w2s.npz','213');G,H,TV=rd(W+'w2s.npz');n=len(G)-1;G,H=encima(G,H,dedos(ciclo('79_68',420,n,(0,90),hz=12)),.85);guarda(W+'abrazada0.npz',G,H,TV)
    # 3: a tientas, 100STYLE InTheDark_FW
    corre('/home/claude/scripts/tr_roll.py',W+'w3b.npz',W+'tientas0.npz','145')
    for v,ct in(('abrazada','Rt Lt'),('tientas','')):
        G,H,TV=rd(W+v+'0.npz');cc=[dict(s=s,on='tronco',a=-999,b=9999,w=1. if ct else 0.) for s in'RL'];G,H,X,i=M.resolver(cu('01'),G,H,cc,loop=True);print(v,i,flush=True);f=f'{O}src/Scared_Walk__{v}.npz';guarda(f,G,H,TV);json.dump(cc,open(f[:-3]+'json','w'))
        for m,z in(('start','Scared_Walk_Start'),('stop','Scared_Walk_Stop')): corre(SC+'es_tr_bridge.py',f'{O}src/{z}__{v}.npz',m,f,'/home/claude/work/M/cmp/Idle.npz','0');clava(f'{O}src/{z}__{v}.npz',m=='start',f)
    # carreras: piernas, cadera y avance de Run
    R,RHh,RTV=rd('/home/claude/work/M/cmp/Run.npz');L=len(R)-1;G=np.concatenate([R[:-1],R]);H=np.concatenate([RHh[:-1],RHh+RTV]);n=2*L
    k=np.arange(n+1);a=cap('76_04',0,1,(2,38),times=232+26*(1-np.cos(2*np.pi*k/n))/2,hz=9);G1,H1=encima(G,H,a,.55,.75);cc=[dict(s=s,on='cabeza',a=-999,b=9999) for s in'RL'];G1,H1,X,i=M.resolver(cu('01'),G1,H1,cc,loop=True);print('cubierta',i,flush=True);guarda(f'{O}src/Scared_Run__cubierta.npz',G1,H1,RTV*2);json.dump(cc,open(f'{O}src/Scared_Run__cubierta.json','w'))
    corre(W+'run_r4.py',W+'desesperada0.npz');G,H,TV=rd(W+'desesperada0.npz');cc=nada(n);[c.update(a=-999) for c in cc];G,H,X,i=M.resolver(cu('01'),G,H,cc,loop=True);guarda(f'{O}src/Scared_Run__desesperada.npz',G,H,TV);json.dump(cc,open(f'{O}src/Scared_Run__desesperada.json','w'))
    for v in('cubierta','desesperada'):
        os.makedirs(W+v,exist_ok=True);corre(SC+'es_tr_runss.py',f'{O}src/Scared_Run__{v}.npz',W+v)
        for z in('Scared_Run_Start','Scared_Run_Stop'): G,H,TV=rd(f'{W}{v}/{z}.npz');guarda(f'{O}src/{z}__{v}.npz',G,H,TV)
AW={'02':('tientas','desesperada'),'03':('abrazada','cubierta'),'05':('abrazada','desesperada'),'07':('tientas','cubierta'),'09':('abrazada','cubierta'),'11':('tientas','desesperada'),'12':('abrazada',None),'13':('tientas','cubierta'),'14':(None,'desesperada')}
def pasa(nns):
    for nn in nns:
        if nn not in AW: continue
        T=target(nn);st=h_estilos.E[nn];k_=st.get('stride',1.)*T.leg/B.leg;os.makedirs(f'{O}H/{nn}/cmp',exist_ok=True)
        for base_,v in zip(('Scared_Walk','Scared_Run'),AW[nn]):
            if not v: continue
            cc=json.load(open(f'{O}src/{base_}__{v}.json'));XL=None
            for z in('','_Start','_Stop'):
                g,h,TV=rd(f'{O}src/{base_}{z}__{v}.npz');q,p,_=retarget(dict(G=g,H=h,keys=()),T,st);m=len(q);ct=[dict(c) for c in cc]
                if z=='_Start': ct=[{**c,'a':m*.55,'b':9999,'ea':m*.4} for c in ct];pin={0:None,m-1:XL}
                elif z=='_Stop': ct=[{**c,'a':-999,'b':m*.35,'eb':m*.4} for c in ct];pin={0:XL,m-1:None}
                q,p,X,i=M.resolver(cu(nn),q,p,ct,ref=(cu('01'),g,h),loop=not z,pin=None if not z else pin)
                if not z: XL={s:X[s+'f'][0] for s in'LR'}
                np.savez(f'{O}H/{nn}/cmp/{base_}{z}.npz',names=N,G=q.astype(np.float32),H=p,TV=TV*k_,travel=abs(float(TV[1]))*k_,fps=120.);print(nn,base_+z,v,m,i,flush=True)
if __name__=='__main__':
    if 'fuente' in sys.argv: fuente()
    if 'pasar' in sys.argv: a=sys.argv[-1];pasa(TODOS if a=='todos' else a.split(','))
