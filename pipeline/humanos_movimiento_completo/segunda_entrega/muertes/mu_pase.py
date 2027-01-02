"""new bases (src, humano 01) carried to each body with h_rt"""
import sys,os,glob;sys.path.insert(0,'/home/claude/scripts')
from h_rt import *;import h_estilos
B='/home/claude/work/V2/muertes/'
for n in (sys.argv[2].split(',') if len(sys.argv)>2 else [f'{i:02d}' for i in range(1,15)]):
    T=target(n);S=base();st=h_estilos.E.get(n,{});os.makedirs(B+f'pase/{n}',exist_ok=True);k_=st.get('stride',1.)*T.leg/S.leg
    for f in sorted(glob.glob(B+'src/*.npz')):
        c=os.path.basename(f)[:-4]
        if len(sys.argv)>1 and sys.argv[1]!='-' and not c.startswith(tuple(sys.argv[1].split(','))): continue
        d=np.load(f);d={k:d[k] for k in d.files}
        if n=='01': np.savez(B+f'pase/01/{c}.npz',**d);continue
        G,H,i=retarget(d,T,st);np.savez(B+f'pase/{n}/{c}.npz',names=T.N,G=G.astype(np.float32),H=H,TV=np.array(d['TV'],float)*k_,travel=float(d['travel'])*k_,fps=120.)
    print(n,end=' ',flush=True)
