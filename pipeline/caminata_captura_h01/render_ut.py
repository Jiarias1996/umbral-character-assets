import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
r=lambda a,b,c:list(range(a,b,c));S=lambda *x:sorted(set(sum(x,[])));jobs=[]
for k,v,fr in(('ua','front',S(r(0,490,4),r(74,194,2),r(290,400,2))),('ub','side',S(r(0,874,4),r(130,290,2),r(500,640,2))),('ub','front',r(0,874,4)),('ua','side',r(0,490,4)),('ua','feet',r(70,430,4)),('ub','feet',S(r(130,280,2),r(500,640,2))),('ub','back',r(100,700,4))):
    for w in'CAB': jobs.append((w,k,v,fr,384,346 if v=='feet' else 614))
def go(j):
    w,k,v,f,a,b=j;q=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,f'{k}_120.blend',f'{k}.npz',f'RU/{k}_{v}_{w}',json.dumps(dict(view=v,frames=f,w=a,h=b,samples=6))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,k,v,len(f),q.returncode,[l for l in (q.stdout+q.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
print(sum(len(j[3]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
