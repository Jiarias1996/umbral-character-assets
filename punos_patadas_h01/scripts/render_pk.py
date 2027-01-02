import json,subprocess,time,os,sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
W='/home/claude/work/seqp/';L=lambda k:len(np.load(W+k+'.npz')['G']);jobs=[];BL='/home/claude/work/M/base_2k_expr.blend' if os.path.exists('/home/claude/work/M/base_2k_expr.blend') else '/home/claude/work/X/base_2k_expr.blend';R='/home/claude/work/RPK'
def q(k,v,who='C',w=320,st=2,s=4,h=448):
    fr=list(range(0,L(k),st));m=max(1,round(len(fr)*(w/336)/70));jobs.extend((k,v,fr[i::m],who,w,s,h) for i in range(m))
B=['Punch_Jab','Punch_Cross','Punch_Hook','Punch_Uppercut','Punch_Combo','Punch_Desperate','Kick_Front','Kick_Round','Kick_Low','Knee_Strike','Kick_Shove']
q('p_pelea','q',w=576,h=538,st=4)
for k in('o_old','o_new'): q(k,'side',w=480,st=4)
for k in B: q('b_'+k,'side');q('b_'+k,'q',st=4);q('b_'+k,'side','A',st=4)
def go(j):
    k,v,f,who,wd,s,hh=j;r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/nn_abc.py',who,BL,W+k+'.npz',f'{R}/{k}_{v}{"_A" if who=="A" else ""}',json.dumps(dict(view=v,frames=f,w=wd,h=hh,samples=s,threads=1,prop=None if who=='A' else 'none'))],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),k,v,who,len(f),r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
if os.environ.get('TEST'): jobs=[j[:2]+([j[2][int(len(j[2])*.45)]],)+j[3:] for j in {(j[0],j[1],j[3]):j for j in jobs}.values() if j[0] in('b_Punch_Cross','o_old','o_new','b_Kick_Round','p_pelea')]
print(len(jobs),'tandas',sum(len(j[2]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
