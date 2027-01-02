"""Scared_Run_Start / Scared_Run_Stop: legs, pelvis and travel of the captured Run_Start / Run_Stop already in use; trunk, head and arms go from Idle to Scared_Run (and back) following the same steps.
tr_runss.py scared_run.npz outdir"""
import sys;_a=sys.argv[1:];sys.argv=['x','/tmp'];sys.path.insert(0,'/home/claude/scripts');import os
sys.path.insert(0,'/home/claude/work/V2/estados/scr');from es_tr_run import *
S=np.load(_a[0]);sg=S['G'].astype(float);L=len(sg)-1;up=[i for i in range(2,len(N)) if not any(q in N[i] for q in('Leg','Foot','Toes','Knee'))];loc=lambda g:{i:np.einsum('nji,njk->nik',g[:,par[i]],g[:,i]) for i in up};ls=loc(sg)
Rn=np.load('/home/claude/work/N/cmp/Run.npz')['G']
for k,nm,(a,b) in(('Run_Start','Scared_Run_Start',(.12,.72)),('Run_Stop','Scared_Run_Stop',(.25,.95))):
    d=dict(np.load(f'/home/claude/work/N/cmp/{k}.npz'));G,H=d['G'].astype(float),d['H'].astype(float);n=len(G)-1;t=np.arange(n+1);e=G[-1 if k=='Run_Start' else 0];print(k,n,'une con Run cuadro 0, grados',np.degrees(max(np.linalg.norm(Ro.from_matrix(e[i]@Rn[0,i].T).as_rotvec()) for i in range(1,len(N)))).round(4))
    idx=(t-n)%L if k=='Run_Start' else t%L;w=smoothstep((t/n-a)/(b-a));w=w if k=='Run_Start' else 1-w;l0=loc(G)
    for i in up: G[:,i]=G[:,par[i]]@slerp(l0[i],ls[i][idx],w)
    h=fk(G,H[:,1]);h[:,0]=H[:,0];d['G'],d['H']=G,h;d.pop('fc_head',None);np.savez(f'{_a[1]}/{nm}.npz',**d)
