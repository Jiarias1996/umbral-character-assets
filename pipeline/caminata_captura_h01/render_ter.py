import json,subprocess,time,os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
W='/home/claude/work/terr/';L=lambda k:len(np.load(W+k+'.npz')['G']);jobs=[];BL='/home/claude/work/M/base_2k_expr.blend'
def q(k,v,p='none',w=504,s=4):
    fr=list(range(0,L(k),4));m=max(1,round(len(fr)*(w/336)/80));jobs.extend((k,v,fr[i::m],p,w,s) for i in range(m))
q('c1','facef');q('c1','faceq')
for k in('g1','g2','g3','g4'): q(k,'side');q(k,'q')
q('t1','q');q('t1','face');q('t2','side');q('t2','q');q('t3','side');q('t3','front');q('t4','side');q('t4','front')
for k in('t5','t6'): q(k,'side',w=336)
q('t7','front',w=336);q('c2','face','shotgun',s=6);q('a1','gunr','pistol',w=336);q('a2','gunr','shotgun',w=336);q('a2','side','shotgun',w=336)
def go(j):
    k,v,f,p,wd,s=j;r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/nn_abc.py','C',BL,W+k+'.npz',f'/home/claude/work/RT3/{k}_{v}',json.dumps(dict(view=v,frames=f,w=wd,h=538,samples=s,threads=1,prop=p))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),k,v,len(f),r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
if os.environ.get('TEST'): jobs=[j[:2]+([j[2][int(len(j[2])*.45)]],)+j[3:] for j in {j[:2]:j for j in jobs}.values()]
print(sum(len(j[2]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
