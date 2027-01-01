import json,subprocess,time,os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
W='/home/claude/work/todos/';L=lambda k:len(np.load(W+k+'.npz')['G']);jobs=[];r=lambda a,b,s:list(range(a,b,s));NB='/home/claude/work/FC/base_2k_cara.blend';OB='/home/claude/work/base_2k.blend'
def add(out,npz,v,fr,who='C',p='none',bl=NB,w=336,s=4):
    m=max(1,round(len(fr)*(w/336)/90));jobs.extend((who,bl,npz,out,v,fr[i::m],p,w,s) for i in range(m))
for k,v,fr,p in(('Walk','face',r(0,260,4),'none'),('Turn_Right_180','faceside',r(0,132,2),'none'),('Shotgun_Aim_Walk','face',r(0,260,4),'shotgun')):
    d='arm/' if 'Aim' in k else 'cmp/';add(f'ca_{k}',f'/home/claude/work/P/{d}{k}.npz',v,fr,p=p,bl=OB,w=504,s=6);add(f'cb_{k}',f'/home/claude/work/N/{d}{k}.npz',v,fr,p=p,w=504,s=6)
q=lambda k,v,who='C',p='none':add(f'{k}_{v}_{who}',W+k+'.npz',v,r(0,L(k),4),who,p)
q('bl','side','A');q('bl','side');q('bp','side',p='pistol');q('b0','side');q('b0','front')
for v in('side','gunr','upper'): q('mb',v,p='pistol');q('ms',v,p='shotgun');q('ml',v,p='shotgun')
for k in('f1','f2','f3','f4'):
    n=min(L(k+'a'),L(k+'b'))
    for x in'ab': add(f'{k}{x}',W+k+x+'.npz','side',r(0,n,4))
def go(j):
    w,bl,nz,o,v,f,p,wd,s=j;q=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/fc_abc.py',w,bl,nz,f'/home/claude/work/RO/{o}',json.dumps(dict(view=v,frames=f,w=wd,h=538,samples=s,threads=1,prop=p))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,o,len(f),q.returncode,[l for l in (q.stdout+q.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
if os.environ.get('TEST'): jobs=[j[:5]+(j[5][len(j[5])//2:][:1],)+j[6:] for j in {j[3]:j for j in jobs}.values()]
print(sum(len(j[5]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
