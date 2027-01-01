import json,subprocess,time
full=sorted(set(range(0,522,4))|set(range(70,202)));det=list(range(64,206,2))
jobs=[(w,v,full,480,768) for v in('side','front','back') for w in'CAB']+[(w,'feet',det,480,432) for w in'CAB']+[(w,'upper',det,480,768) for w in'CAB']
for w,v,f,a,b in jobs:
    r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'c0702_120.blend','c0702.npz',f'R/{v}_{w}',json.dumps(dict(view=v,frames=f,w=a,h=b,samples=6))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),w,v,r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if 'DONE' in l or 'Error' in l][-2:],flush=True)
print('ALLDONE',flush=True)
