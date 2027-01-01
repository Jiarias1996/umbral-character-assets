import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
r=lambda a,b,c:list(range(a,b,c));jobs=[]
for k,v,fr in(('seq','side',sorted(set(r(0,1280,4))|set(r(200,500,2))|set(r(880,1120,2)))),('seq','front',r(0,1280,4)),('seq','feet',r(220,420,2)+r(900,1060,2)),('seq','back',r(180,500,4)+r(760,1160,4)),('idq','front',r(0,764,4))):
    for w in'CAB': jobs.append((w,k,v,fr,384,346 if v=='feet' else 614))
def go(j):
    w,k,v,f,a,b=j;q=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,f'{k}_120.blend',f'{k}.npz',f'RQ/{k}_{v}_{w}',json.dumps(dict(view=v,frames=f,w=a,h=b,samples=6))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,k,v,len(f),q.returncode,[l for l in (q.stdout+q.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
print(sum(len(j[3]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
