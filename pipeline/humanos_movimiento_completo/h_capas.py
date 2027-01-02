"""additive layers of humano 01 on the others: only joint deltas from rest, plus the hands kept on the weapon by their own recoil.  h_capas.py NN..."""
import sys,os,glob;sys.path.insert(0,'/home/claude/scripts')
from h_rt import *
for n in sys.argv[1:]:
    T=target(n);O=f'{HW}{n}/capas';os.makedirs(O,exist_ok=True)
    for f in sorted(glob.glob('/home/claude/work/M/capas/*.npz')):
        d=np.load(f);d={k:d[k] for k in d.files};G,H=layer(d,T);np.savez(f'{O}/{os.path.basename(f)}',names=T.N,G=G.astype(np.float32),H=H,TV=np.zeros(3),travel=0.,**{k:v for k,v in d.items() if k in('fps','huesos')})
    print(n,'capas',len(os.listdir(O)))
