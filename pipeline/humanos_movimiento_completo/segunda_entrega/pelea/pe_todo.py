"""new blows and knife on one human: pe_todo.py NN [regex]"""
import sys,os;sys.path[:0]=['/home/claude/work/V2/pelea/sc','/home/claude/work/V2/armas/sc'];from ar_arma import *;import h_rt,h_estilos,re,time
from h_tempo import KP,base as tb
import pe_punos as PU
n=sys.argv[1];rx_=sys.argv[2] if len(sys.argv)>2 else '.';O=f'/home/claude/work/V2/pelea/H/{n}/cmp';os.makedirs(O,exist_ok=True);S=rbase();T=h_rt.target(n);st=h_estilos.E[n];k_=st.get('stride',1.)*T.leg/S.leg;t0=time.time()
for c in PU.CL:
    if not re.match(rx_,c): continue
    d=PU.make(c,PU.M[n]);d['keys']=();G,H,i=h_rt.retarget(d,T,st);du=PU.BN(c) in('Punch_Desperate','Knee_Strike');G,H=knee(G,H,T,d['keys'],3. if du else 4.,du);TV=np.array(d['TV'],float)*k_;np.savez(f'{O}/{c}.npz',names=T.N,G=G.astype(np.float32),H=H,TV=TV,travel=-TV[1],fps=120.)
print(n,PU.MODE,'hecho',round(time.time()-t0))
