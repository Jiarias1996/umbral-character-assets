"""sequences of the video: refined blows, knife, capsule. seqcc.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');_o=sys.argv[1]
from pk_lib import *;import json
import cc_mapa as MP
CK=json.load(open(W+'EXC/clips_capsula.json'))['clips'];FN=MP.FN;EV={};[EV.update(json.load(open(W+d+'/eventos.json'))) for d in('P2','KN','CD','CR')]
def load(k):
    if k.startswith('v1_'): return np.load(W+f'PK/cmp/{k[3:]}.npz')
    p=W+f'K2/loco/{k}.npz';return np.load(p if os.path.exists(p) else W+f'K2/cap/{k}.npz')
def face(k,n):
    if k.startswith('v1_') or k not in EV: W_,E_=MP.track((n-1)/120,[[0,'miedo leve']])
    else: e=EV[k];bs=lambda s:next((b for b in sorted(MP.BASE,key=len,reverse=True) if s.startswith(b)),None);W_,E_=MP.track((n-1)/120,e['cara'],bs(e['entra']),bs(e['sale']),bool(e.get('bucle')))
    i=np.arange(n)/2.;return np.stack([np.interp(i,np.arange(len(W_)),W_[:,j]) for j in range(W_.shape[1])],1),np.stack([[np.interp(i,np.arange(len(E_)),E_[:,a,b]) for b in(0,1)] for a in(0,1)],0).transpose(2,0,1)
def put(nm,parts,cam='hips',fix=(0,-.12)):
    G=[];P=[];lab=[];o=np.zeros(3);FW=[];EE=[];KN_=[]
    for k,tx,*r in parts:
        d=load(k);g,h=d['G'].astype(float),d['H'].astype(float);n=len(g);a,b=r[0] if r and r[0] else(0,n-1);a=a%n if a<0 else a;b=b%n if b<0 else b;x=r[1] if len(r)>1 else 0;off=o-h[a,0]*[1,1,0];w_,e_=face(k,n);kn=d['knife'].astype(bool) if 'knife' in d.files else np.full(n,k=='Knife_Idle');sl_=slice(a,b);g=g[sl_];p=h[sl_,1]+off;w_=w_[sl_];e_=e_[sl_];kn=kn[sl_]
        if x:
            G0=np.concatenate(G);P0=np.concatenate(P);F0=np.concatenate(FW);E0=np.concatenate(EE);w=smooth5((np.arange(x)+1)/(x+1));L=sl(LOC(G0[-x:]),LOC(g[:x]),w[:,None]);g=np.concatenate([GLO(L),g[x:]]);p=np.concatenate([P0[-x:]*(1-w)[:,None]+p[:x]*w[:,None],p[x:]]);w_=np.concatenate([F0[-x:]*(1-w)[:,None]+w_[:x]*w[:,None],w_[x:]]);e_=np.concatenate([E0[-x:]*(1-w)[:,None,None]+e_[:x]*w[:,None,None],e_[x:]]);G=[G0[:-x]];P=[P0[:-x]];FW=[F0[:-x]];EE=[E0[:-x]];lab=lab[:-x];KN_=[np.concatenate(KN_)[:-x]]
        elif G:   # exact join: soften only the face
            q=np.minimum(np.arange(len(w_))/24.,1)[:,None];w_=FW[-1][-1]*(1-q)+w_*q;e_=EE[-1][-1]*(1-q[...,None])+e_*q[...,None]
        G.append(g);P.append(p);FW.append(w_);EE.append(e_);KN_.append(kn);lab+=[tx]*len(g);o=off+h[min(b,len(h)-1),0]*[1,1,0]
    G=np.concatenate(G);P=np.concatenate(P);n=len(G);H=FK(G,P,np.zeros((n,3)));c=np.c_[gf(P[:,:2],30,axis=0,mode='nearest'),np.zeros(n)];c=c if cam!='fix' else np.repeat(np.r_[fix,0.][None]+[P[0,0]*0,0,0],n,0);E=np.concatenate(EE)
    np.savez(f'{_o}/{nm}.npz',names=N,G=G,H=H,slide=np.zeros(n),fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),ref_TV=np.array([0,-1e-9,0]),ref_travel=0.,cam=c,lab=np.array(lab),knife=np.concatenate(KN_),fn=np.array(FN),fw=np.concatenate(FW),eyL=E[:,0],eyR=E[:,1]);print(nm,n,round(n/120,1),'s')
def capsule(nm,k,a=0,b=None):
    d=np.load(W+f'K2/cap/{k}.npz');G,H=d['G'].astype(float),d['H'].astype(float)+np.r_[d['cap0'][:2],0.];q=CK[k];n=len(G);b=b or n-1;t=np.arange(n)/120;T=np.array(q['tiempos_s']);fw=np.stack([np.interp(t,T,q['formas'].get(f,np.zeros(len(T)))) for f in FN],1);ey={s:np.stack([np.interp(t,T,np.array(q['ojos'][s])[:,j]) for j in(0,1)],1) for s in'LR'};s=slice(a,b)
    np.savez(f'{_o}/{nm}.npz',names=N,G=G[s],H=H[s],slide=np.zeros(b-a),fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),cam=np.zeros((b-a,3)),knife=np.zeros(b-a,bool),fn=np.array(FN),fw=fw[s],eyL=ey['L'][s],eyR=ey['R'][s]);print(nm,b-a,round((b-a)/120,1),'s')
BL=[('Punch_Cross','Directo de derecha'),('Punch_Hook','Gancho'),('Punch_Uppercut','De abajo hacia arriba'),('Knee_Strike','Rodillazo')]
KL=[('Knife_Slash','Tajo'),('Knife_Slash_Back','Revés'),('Knife_Stab','Puntazo'),('Knife_Stab_Up','De abajo hacia arriba'),('Knife_Overhead','De arriba hacia abajo'),('Knife_Lunge','Se tira adelante'),('Knife_Stab_Grab','Agarra y apuñala'),('Knife_Down_Stab','Al rival caído'),('Knife_Desperate','Puñaladas en pánico'),('Knife_Combo','Tres seguidos')]
if __name__=='__main__':
    for k,t in BL: put('v_'+k,[('v1_Fight_Idle',t,(-14,-1)),('v1_'+k,t),('v1_Fight_Idle',t,(0,14))],'fix');put('n_'+k,[('Fight_Idle',t,(-14,-1)),(k,t),('Fight_Idle',t,(0,14))],'fix')
    for k,t in KL: put('k_'+k,[('Knife_Idle',t,(-14,-1)),(k,t),('Knife_Idle',t,(0,14))],'hips' if k=='Knife_Lunge' else 'fix',(0,-.15))
    I='Con frenada al impactar';e=lambda k:int((EV[k].get('encadena_otro_desde_s') or EV[k].get('segundos',EV[k].get('s',1)))*120)
    put('p_pelea',[('Fight_Idle','En guardia',(-30,-1)),('Fight_Step_Fwd','Pasos en guardia'),('Fight_Step_Left','Pasos en guardia'),('Fight_Block','Se cubre'),('Punch_Jab_Impact','Golpes que frenan al impactar'),('Punch_Cross_Impact','Golpes que frenan al impactar'),('Punch_Hook_Impact','Golpes que frenan al impactar'),('Fight_Dodge_Back','Esquiva hacia atrás'),('Kick_Front_Impact','Patada y rodillazo que frenan'),('Knee_Strike_Impact','Patada y rodillazo que frenan'),('Fight_Idle','En guardia',(0,40))])
    put('p_cuchillo',[('Idle','Saca el cuchillo',(-24,-1)),('Knife_Enter','Saca el cuchillo'),('Knife_Threat','Amenaza para mantener distancia'),('Knife_Step_Fwd','Avanza'),('Knife_Slash','Encadena',(0,e('Knife_Slash'))),('Knife_Stab','Encadena',None,10),('Knife_Step_Back','Retrocede'),('Knife_Exit','Lo guarda'),('Idle','Lo guarda',(0,20))])
    capsule('c_desp','Capsule_Desp_Loop_A');capsule('c_sad','Capsule_Sad_Loop_A');capsule('c_rest','Capsule_Rest_Loop_A')
