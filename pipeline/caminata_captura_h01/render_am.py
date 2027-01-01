import json,subprocess,time,re
import numpy as np
from concurrent.futures import ThreadPoolExecutor
W='/home/claude/work/arms/';L=lambda k:len(np.load(W+k+'.npz')['G']);lb=lambda k:list(np.load(W+k+'.npz')['lab']);jobs=[]
def rng(k,t,s): x=[i for i,v in enumerate(lb(k)) if v==t];return list(range(x[0],x[-1]+1,s))
def add(k,v,fr,who,p): jobs.extend((w,k,v,fr,p) for w in who)
for k in('wa1','wa2'):
    add(k,'side',list(range(0,L(k),4)),'ABC','shotgun')
for v in('gunr',): add('wb',v,list(range(0,L('wb'),2)),'ABC','shotgun')
for k,p in(('wp','pistol'),('ws','shotgun')):
    for v in('front','side','back'): add(k,v,list(range(0,L(k),4)),'C',p)
for v in('gunr','gunl','upper'): add('wp',v,rng('wp','Recargar',2),'C','pistol')
for i in range(1,10): k=f'c{i}';add(k,'q',list(range(0,min(L(k),270),4)),'C','pistol' if 'Pistol' in lb(k)[0] else 'shotgun')
jobs=[(w,k,v,f[i::2] if len(f)>150 else f,p) for w,k,v,f,p in jobs for i in((0,1) if len(f)>150 else(0,))]
def go(j):
    w,k,v,f,p=j;q=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'base_2k.blend',f'arms/{k}.npz',f'RA/{k}_{v}_{w}',json.dumps(dict(view=v,frames=f,w=336,h=538,samples=4,threads=1,prop=p))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,k,v,len(f),q.returncode,[l for l in (q.stdout+q.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
print(sum(len(j[3]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
