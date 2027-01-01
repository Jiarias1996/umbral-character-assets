import json,subprocess,time
full=sorted(set(range(0,450,4))|set(range(70,161)));det=list(range(70,161,2))
jobs=[(w,v,full,480,768) for v in('side','front','back') for w in'CAB']+[(w,'feet',det,480,432) for w in'CAB']+[(w,'upper',det,480,768) for w in'CAB']
for w,v,f,a,b in jobs:
    r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'r0907_120.blend','r0907.npz',f'RR/{v}_{w}',json.dumps(dict(view=v,frames=f,w=a,h=b,samples=6))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,v,r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if 'DONE' in l or 'Error' in l][-2:],flush=True)
print('ALLDONE',flush=True)
