import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
r=lambda a,b,c:list(range(a,b,c));S=lambda *x:sorted(set(sum(x,[])));jobs=[]
for k,v,fr in(('sa','side',S(r(0,836,4),r(120,300,2),r(440,640,2))),('sb','side',S(r(0,552,4),r(170,380,2))),('sa','front',r(0,836,4)),('sb','front',r(0,552,4)),('sa','feet',r(130,280,2)),('sb','feet',r(180,370,2)),('sa','back',r(120,300,4)),('sb','back',r(160,440,4))):
    for w in'CAB': jobs.append((w,k,v,fr,384,346 if v=='feet' else 614))
def go(j):
    w,k,v,f,a,b=j;q=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,f'{k}_120.blend',f'{k}.npz',f'RW/{k}_{v}_{w}',json.dumps(dict(view=v,frames=f,w=a,h=b,samples=6))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,k,v,len(f),q.returncode,[l for l in (q.stdout+q.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
print(sum(len(j[3]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
