import json,subprocess,time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
W='/home/claude/work/pols/';L=lambda k:len(np.load(W+k+'.npz')['G']);lb=lambda k:list(np.load(W+k+'.npz')['lab']);jobs=[];r=lambda a,b,s:list(range(a,b,s))
def rng(k,t,s): x=[i for i,v in enumerate(lb(k)) if v==t];return r(x[0],x[-1]+1,s)
def add(k,v,fr,who,p='none'):
    fr=sorted(set(fr));m=3 if len(fr)>240 else 2 if len(fr)>120 else 1;jobs.extend((who,k,v,fr[i::m],p) for i in range(m))
for k in('wk','rn'):
    fr=r(0,261,2) if k=='wk' else r(0,270,4)+r(0,90,2)
    add(k+'b','side',fr,'A');add(k+'a','side',fr,'C');add(k+'b','side',fr,'C')
for v in('gunr','gunl','upper'): add('pr',v,r(0,120,4)+rng('pr','Recargar',2),'C','pistol');add('sg',v,r(0,174,4)+rng('sg','Cargar un cartucho',2),'C','shotgun')
n=L('sqa');add('sqa','side',r(0,n,4),'C');add('sqb','side',r(0,n,4),'C');add('sqb','front',r(0,n,4),'C')
n=L('twa');add('twa','front',r(0,n,4),'C');add('twb','front',r(0,n,4),'C');add('twb','side',r(0,n,4),'C')
def go(j):
    w,k,v,f,p=j;q=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'base_2k.blend',f'pols/{k}.npz',f'RP/{k}_{v}_{w}',json.dumps(dict(view=v,frames=f,w=336,h=538,samples=4,threads=1,prop=p))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,k,v,len(f),q.returncode,[l for l in (q.stdout+q.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
print(sum(len(j[3]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
