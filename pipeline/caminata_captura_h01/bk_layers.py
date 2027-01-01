"""upper-body layers of fire, pump and reload, to play over ANY aiming movement.
Additive form: each bone from the spine up holds rest * (pose at frame 0)^-1 * pose, local. At rest it adds nothing, so the loop keeps its own aim and
its damped bounce (replacing the bones with the standing action would make the muzzle wander up to 13 degrees). This is how Godot's Add2/OneShot(add) reads
a clip; in Unity: additive, reference pose frame 0.      bk_layers.py outdir   -> npz with G,H of the additive pose on the rest body + huesos
then it measures each layer over each loop against the baked clip."""
import sys,os;sys.path.insert(0,'/home/claude/scripts');out=sys.argv[1];sys.argv=['x'];from bk_actions import *
os.makedirs(out,exist_ok=True);A_=W_+'arm/';C_='/home/claude/work/BK/arm/'
loc=lambda G,b:tr(G[:,par[I[b]]])@G[:,I[b]]
RL={b:RR[par[I[b]]].T@RR[I[b]] for b in UP};ACTIONS=['Pistol_Aim_Fire','Pistol_Aim_Reload','Shotgun_Aim_Fire','Shotgun_Aim_Pump','Shotgun_Aim_Load'];DE={}
for a in ACTIONS:
    d=np.load(A_+a+'.npz');G=d['G'];n=len(G);g=np.tile(RR,(n,1,1,1));h=np.tile(RH,(n,1,1)).astype(float);DE[a]={}
    for b in UP:
        l=loc(G,b);e=tr(l[:1])@l;DE[a][b]=e;p=par[I[b]];g[:,I[b]]=g[:,p]@RL[b]@e;h[:,I[b]]=h[:,p]+np.einsum('nij,kj,k->ni',g[:,p],RR[p],RH[I[b]]-RH[p])
    x={k:d[k] for k in('slide','obj','objV') if k in d.files}
    if 'objR' in d.files: s=I['WeaponSocket_L'];x['objR_zocalo']=tr(G[:,s])@d['objR'];x['objP_zocalo']=np.einsum('nji,nj->ni',G[:,s],d['objP']-d['H'][:,s])
    np.savez(f'{out}/Add_{a}.npz',names=N,G=g,H=h,fps=120.,TV=np.zeros(3),travel=0.,huesos=UP,aditiva=1,**x)
print(len(UP),'huesos en la capa')
def over(G,H,a,f0):
    G,H=G.copy(),H.copy();n=len(DE[a]['Spine']);q=slice(f0,f0+n);L={b:loc(G,b) for b in UP};g,h=G[q],H[q]
    for b in UP: g[:,I[b]]=g[:,par[I[b]]]@L[b][q]@DE[a][b];h[:,I[b]]=h[:,par[I[b]]]+np.einsum('nij,kj,k->ni',g[:,par[I[b]]],RR[par[I[b]]],RH[I[b]]-RH[par[I[b]]])
    return g,h
for a in ACTIONS:
    w,act=a[:a.index('_Aim')+4],a.split('_')[-1]
    for n in MOV:
        k={'Fire':'Fire' if 'Pistol' in a else 'Fire_Pump','Pump':'Fire_Pump'}.get(act,act);f0=54 if act=='Pump' else 0;d=np.load(f'{C_}{w}_{n}_{k}.npz');G,H=d['G'],d['H'];b=np.load((C_ if 'Back' in n else A_)+f'{w}_{n}.npz');l=len(b['G'])-1;t=np.arange(len(G));i=t%l;BG=b['G'][i];BH=b['H'][i]+(t//l)[:,None,None]*Base(n).TV;g,h=over(BG,BH,a,f0);m=len(g);G,H=G[f0:f0+m],H[f0:f0+m];s,e=I['WeaponSocket_R'],I['WeaponSocket_L'];an=np.degrees(np.arccos(np.clip((g[:,s,:,1]*G[:,s,:,1]).sum(1),-1,1)));lw=lambda g,h:np.einsum('nji,nj->ni',g[:,s],h[:,e]-h[:,s]);er=np.linalg.norm(lw(g,h)-lw(G,H),axis=1)*1000;print(f'{a} sobre {n}: boca {an.max():.1f} grados max, arma {np.linalg.norm(h[:,s]-H[:,s],axis=1).max()*1000:.0f} mm, mano izquierda respecto del arma {er.max():.0f} mm'+(f', al meter el cargador {er[100:112].max():.0f} mm' if act=='Reload' else f', al meter el cartucho {er[143:161].max():.0f} mm' if act=='Load' else ''))
