"""cc_piernas by stretches of a long loop: cc_tramos.py in out [cuts s ...]"""
import sys;sys.path.insert(0,'/home/claude/scripts')
import cc_piernas as C;import numpy as np,json
a,b,*t=sys.argv[1:];z=dict(np.load(a));n=len(z['G']);t=[float(x) for x in t] or [x[0] for x in json.loads(str(z['secuencia']))];c=[round(x*120) for x in t]+[n-1]
for i,(p,q) in enumerate(zip(c,c[1:])):
    np.savez(f'/tmp/tr_{i}.npz',G=z['G'][p:q+1],H=z['H'][p:q+1]);C.run(f'/tmp/tr_{i}.npz',f'/tmp/to_{i}.npz');y=np.load(f'/tmp/to_{i}.npz');z['G'][p:q+1]=y['G'];z['H'][p:q+1]=y['H']
np.savez(b,**z)
