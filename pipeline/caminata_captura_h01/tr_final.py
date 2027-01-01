"""Injured_Enter / Injured_Exit (eased blends on Idle's feet, made by hand), gaze limit on everything, final folder.   tr_final.py"""
import sys,os,subprocess,glob;sys.path.insert(0,'/home/claude/scripts');sys.argv=['x','/home/claude/work/TR/w'];os.environ['W_']='/home/claude/work/N/'
B='/home/claude/work/TR/';import numpy as np;PY='/home/claude/bpyenv/bin/python';S='/home/claude/scripts/'
import tr_stand as t
from compose import smoothstep,solve,save,slerp,I,RR,RH,hc,LEGS,full
for base,nE,nX,n in(('Injured_Idle','Injured_Enter','Injured_Exit',84),('Idle_Alert','Idle_Alert_Enter','Idle_Alert_Exit',66)):
    d=np.load(B+f'w/{base}.npz');G=d['G'].astype(float);H=d['H'].astype(float);DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);P=H[:,I['Hips']]-np.einsum('nij,j->ni',DR,RH[I['Hips']]-hc);L=len(G)-1;k=np.arange(n+1)
    for nm,a in((nE,1),(nX,0)):   # the trunk gives first and the arms arrive a little later; on the way out the arms go first
        i=np.mod(k-n,L) if a else np.mod(k,L);j=np.mod(k,t.LI) if a else np.mod(k-n,t.LI);wt=smoothstep(np.clip(k/n/.85,0,1)) if a else 1-smoothstep(np.clip((k/n-.15)/.85,0,1));wa=smoothstep(np.clip((k/n-.1)/.9,0,1)) if a else 1-smoothstep(np.clip(k/n/.9,0,1))
        g=slerp(t.IG[j],G[i],np.stack([wa if any(q in b for q in('Arm','Hand','Elbow','Thumb','Index','Middle','Ring','Little','Weapon')) else wt for b in t.N],1));p=t.IP[j]*(1-wt)[:,None]+P[i]*wt[:,None];t.put(nm,(g,p));os.rename(B+f'w/{nm}.npz',B+f'w/_{nm}.npz')
        subprocess.run([PY,S+'tr_hands.py',B+f'w/_{nm}.npz',B+f'w/{nm}.npz','{"order":"RL","step":5,"near":[0.0,0.012],"end_ease":24}'])
K=['Idle_Alert_Enter','Idle_Alert','Idle_Alert_Exit','Idle_Look_Around','Scared_Enter','Scared_Idle','Scared_Exit','Injured_Enter','Injured_Idle','Injured_Exit','Cower_Enter','Cower_Idle','Cower_Exit','Scared_Walk','Scared_Walk_Start','Scared_Walk_Stop','Injured_Walk','Injured_Walk_Start','Injured_Walk_Stop','Limp_Run','Limp_Run_Start','Limp_Run_Stop','Scared_Run','Scared_Run_Start','Scared_Run_Stop']
subprocess.run([PY,S+'fc_head.py',B+'cmp']+[B+f'w/{k}.npz' for k in K])
