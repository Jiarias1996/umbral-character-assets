import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
r=lambda a,b,c:list(range(a,b,c));S=lambda *x:sorted(set(sum(x,[])));jobs=[]
for k,v,fr in(('ta','front',S(r(0,532,4),r(60,200,2),r(270,420,2))),('tb','side',S(r(0,804,4),r(130,330,2),r(420,600,2))),('tb','front',r(0,804,4)),('ta','side',r(0,532,4)),('ta','feet',r(70,420,4)),('tb','feet',S(r(160,290,2),r(430,560,2))),('ta','back',r(40,440,4)),('tb','back',r(120,640,4))):
    for w in'CAB': jobs.append((w,k,v,fr,384,346 if v=='feet' else 614))
def go(j):
    w,k,v,f,a,b=j;q=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,f'{k}_120.blend',f'{k}.npz',f'RT/{k}_{v}_{w}',json.dumps(dict(view=v,frames=f,w=a,h=b,samples=6))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,k,v,len(f),q.returncode,[l for l in (q.stdout+q.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
print(sum(len(j[3]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
