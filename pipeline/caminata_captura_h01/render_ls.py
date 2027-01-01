import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
CL={'sl':122,'sr':122,'k136':144};jobs=[]
for v in('front','side','back','feet'):
    for k,L in CL.items():
        full=sorted(set(range(0,L*3+1,4))|set(range(0,L+1,2)));fr={'front':full,'side':full,'back':list(range(0,L*2+1,4)),'feet':list(range(0,L+1,2))}[v]
        if (k!='k136' and v=='side'): fr=list(range(0,L*2+1,4))
        for w in'CAB': jobs.append((w,k,v,fr,416,(374 if v=='feet' else 666)))
def go(j):
    w,k,v,f,a,b=j;r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,f'{k}_120.blend',f'{k}.npz',f'RL/{k}_{v}_{w}',json.dumps(dict(view=v,frames=f,w=a,h=b,samples=6))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,k,v,len(f),r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if 'DONE' in l or 'Error' in l][-2:],flush=True)
print(sum(len(j[3]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
