"""arma y pasa a cada cuerpo.  es_todo.py [idle|gestos|...] NN,NN|todos [solo_fuente]   deja src/<Clip>__<variante>.npz y H/NN/cmp/<Clip>.npz"""
import sys,os,json,time;sys.path.insert(0,'/home/claude/work/V2/estados/scr');sys.path.insert(0,'/home/claude/scripts')
from es_cap import *;import es_mano as M;from es_idle import ID_,idle;from es_gestos import GE,crudo;import h_estilos;from es_rt import retarget,target
O='/home/claude/work/V2/estados/';TODOS=[f'{i:02d}' for i in range(1,15)]
CO=dict(boton='Rt Lt',cierre='Rt Lt',menton='Rc Lt',pelo='Rc Lc',frio='Rt Lt',cara='Rc',nuca='Rc La',bolsillo='Ra',jarras='Ra@9 La@9',jarras2='Ra@9 La@9',cintura='Ra@9 La@9',cruzados='Rb Lb',atras='Rm Lm',panza='Rt~3 Lt~3',
 nervio='Rt',lava='Rb Lb',ojos='Rb Lb',cabello='Ra La',lumbar='Rt~2 Lt~2',lumbar2='La@9 Ra@9',gorra='Rc Lc',otea='Rc@7 Lc@7',gira='Ra@6 La@6',frio2='Rm Lm',manga='Rb')
GA={'01':('reloj','pelo','frio2'),'02':('puno','hombros','bostezo'),'03':('frio','nervio','ojos'),'04':('jarras2','boton','lumbar2'),'05':('bolsillo','menton','panza'),'06':('cierre','cruzados','cuello'),
 '07':('cabello','jarras','boton-'),'08':('gorra','explica','cintura'),'09':('cara','lava','nuca'),'10':('atras','reloj-','senala'),'11':('estira','habla','mosca'),'12':('lumbar','menton-','frio-'),'13':('nuca-','ojos-','manga'),'14':('discute','jarras-','estira2')}
MIRA={'02':'otea','03':'gira','04':'espera','06':'otea-','07':'espera-','08':'gira-','10':'espera','11':'otea','12':'espera-','13':'gira','14':'otea-'}
KG=dict(explica=dict(abre=16),habla=dict(abre=12),hombros=dict(abre=20),mosca=dict(abre=18),bostezo=dict(abre=10),estira=dict(abre=14),estira2=dict(abre=14),senala=dict(abre=5,indice=('R',70,360)),discute=dict(abre=6),puno=dict(abre=4))
NOM={'t':'tronco','c':'cabeza','b':'brazo','m':'mano','a':'auto','p':'pierna'}
_B={}
def cu(nn):
    if nn not in _B: _B[nn]=M.Cuerpo(nn)
    return _B[nn]
def contactos(G,H,sp,espejo=False,thr=.055,mn=14):
    """ventanas de contacto medidas: donde la captura, ya en ella, trae la mano a menos de thr de esa parte"""
    B1=cu('01');o=[];fr=np.arange(0,len(G),6)
    for q in sp.split():
        q,*dz=q.split('~');q,*th=q.split('@');thr_=float(th[0])/100 if th else thr;s,on=q[0],NOM[q[1]];s={'L':'R','R':'L'}[s] if espejo else s;u={'L':'R','R':'L'}[s];zs={'brazo':['brazo'+u],'mano':['mano'+u],'pierna':['muslo'],'auto':['tronco','cabeza','muslo']}.get(on,[on]);d=[]
        for f in fr:
            g,h=G[f],H[f]
            # a hanging hand near the thigh is not a contact
            el=h[B1.I[M.FU[s]+'Hand'],2]-h[B1.I[M.FU[s]+'LowerArm'],2];p,_=B1.skin(g,h,B1.man[s]);m=9
            for z in zs: P,Nn=B1.skin(g,h,B1.g[z]);x,_,_=M.sdist(M.cKDTree(P),P,Nn,p);m=min(m,np.sort(x)[:5].mean())
            an=np.degrees(np.arccos(np.clip(-g[B1.I[M.FU[s]+'LowerArm'],2,1],-1,1)));d.append(m if an>38 else 9)
        k=np.array(d)<thr_;k=np.r_[0,k.astype(int),0];e=np.diff(k);iv=[[int(fr[a]),int(fr[b-1])] for a,b in zip(np.where(e==1)[0],np.where(e==-1)[0])];j=0
        while j<len(iv)-1:
            if iv[j+1][0]-iv[j][1]<30: iv[j][1]=iv[j+1][1];del iv[j+1]
            else: j+=1
        for a,b in iv:
            if b-a>=mn: a2=min(a+8,(a+b)//2-3);b2=max(b-8,(a+b)//2+3);o.append(dict(s=s,on=on,a=a2,b=b2,ea=24,eb=24,**(dict(dx=[float(dz[0])/100*(1 if s=='L' else -1),0,0]) if dz else {})))
    return o
def pasar(clip,var,G,H,ct,nns,loop=False,pins=None,extra=None,sub='cmp'):
    """G,H sobre la 01 ya resuelta -> cada cuerpo. pins: {nn:{cuadro:{s:x}}}"""
    R={}
    for nn in nns:
        os.makedirs(f'{O}H/{nn}/{sub}',exist_ok=True)
        if nn=='01': g,h,X,i=G,H,None,{}
        else:
            T=target(nn);g,h,_=retarget(dict(G=G,H=H,keys=()),T,h_estilos.E[nn])
            if ct: g,h,X,i=M.resolver(cu(nn),g,h,ct,ref=(cu('01'),G,H),loop=loop,pin=(pins or {}).get(nn))
            else: X,i=None,{}
        np.savez(f'{O}H/{nn}/{sub}/{clip}.npz',names=N,G=g.astype(np.float32),H=h,TV=np.zeros(3),travel=0.,fps=120.,**(extra or {}));R[nn]=X;print(nn,clip,var,len(g),i,flush=True)
    return R
def nada(n): return [dict(s=s,on='tronco',a=0,b=n,w=0.) for s in'RL']
def hacer(clip,var,a,sp,nns,esp=False,ded=None,penetra=False,mas=[]):
    a=dedos(a,sem=abs(hash(var))%1000 if 0 else sum(map(ord,var+clip)),**(ded or {}));G,H,o=finish(a);ct=(contactos(G,H,sp,esp) if sp else [])+list(mas)
    if ct or penetra: G,H,X,i=M.resolver(cu('01'),G,H,ct+[c for c in nada(len(G)) if all(z['s']!=c['s'] for z in ct)]);print('01',clip,var,len(G),[(c['s'],c['on'],c['a'],c['b']) for c in ct],i,flush=True)
    os.makedirs(O+'src',exist_ok=True);save(f'{O}src/{clip}__{var}.npz',G,H);json.dump(ct,open(f'{O}src/{clip}__{var}.json','w'));return pasar(clip,var,G,H,ct,nns)
if __name__=='__main__':
    q=sys.argv[1];nns=TODOS if sys.argv[2]=='todos' else sys.argv[2].split(',')
    if q=='idle':
        for nn in nns: hacer('Idle',nn+'_'+ID_[nn]['t'],idle(nn),{'04':'Ra@8~3 La@8~3','07':'Rm Lm'}.get(nn,''),[nn],ded=dict(amp=6.),mas=[dict(s=s,on='auto',a=a,b=b,ea=40,eb=40) for s in'RL' for a,b in((95,400),(705,1010))] if nn=='05' else [])
    if q=='mirar':
        for nn in nns:
            v=MIRA.get(nn)
            if v: e=v.endswith('-');b=v.rstrip('-');hacer('Idle_Look_Around',b+('_esp' if e else ''),crudo(b,mirror=e),CO.get(b,''),[nn],e,{})
    if q=='gestos':
        sol=sys.argv[3].split(',') if len(sys.argv)>3 else None
        for nn in nns:
            for L,v in zip('ABC',GA[nn]):
                e=v.endswith('-');b=v.rstrip('-')
                if sol and b not in sol: continue
                kg=dict(KG.get(b,{}));
                if e and 'indice' in kg: kg['indice']=({'L':'R','R':'L'}[kg['indice'][0]],)+kg['indice'][1:]
                hacer('Idle_Gesture_'+L,b+('_esp' if e else ''),crudo(b,mirror=e),CO.get(b,''),[nn],e,kg)
