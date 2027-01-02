"""sequences of the video of punches and kicks. seqpk.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');_o=sys.argv[1]
from pk_lib import *;import json
C=json.load(open('/home/claude/work/M/ex/clips.json'))['clips'];FN=sorted({k for c in C.values() for k in c['formas']});ns={}
src=open('/home/claude/scripts/seqter.py').read();a=src.index('def samp');b=src.index('def w(');exec("n_=lambda c:len(next(iter(C[c]['formas'].values()))) if C[c]['formas'] else len(C[c]['ojos']['L'])\n"+src[a:b])
RK=['hips','sp1','sp2','sp3','neck','neck1','head','headend']+[s+k for s in'LR' for k in('cla','ua','fa','hand','th','sh','ft','toe','toeend')]
def load(k): f=PK+f'cmp/{k}.npz';f=f if os.path.exists(f) else W+f'M/cmp/{k}.npz' if not k.startswith('old_') else W+f'seqp/{k}.npz';return np.load(f)
def put(nm,parts,face=(),ref=None,cam='hips'):
    """parts: (clip, label, (a,b) or None, crossfade frames into it)"""
    G=[];P=[];lab=[];o=np.zeros(3);R=[]
    for k,tx,*r in parts:
        d=load(k);g,h=d['G'].astype(float),d['H'].astype(float);a,b=r[0] if r and r[0] else(0,len(g)-1);x=r[1] if len(r)>1 else 0;off=o-h[a,0]*[1,1,0];g=g[a:b];p=h[a:b,1]+off
        if x:   # crossfade in local space: the last x frames of what is there play under the first x of this one
            G0=np.concatenate(G);P0=np.concatenate(P);w=smooth5((np.arange(x)+1)/(x+1));L=sl(LOC(G0[-x:]),LOC(g[:x]),w[:,None]);g=np.concatenate([GLO(L),g[x:]]);p=np.concatenate([P0[-x:]*(1-w)[:,None]+p[:x]*w[:,None],p[x:]]);G=[G0[:-x]];P=[P0[:-x]];lab=lab[:-x]
        G.append(g);P.append(p);lab+=[tx]*(b-a);o=off+h[min(b,len(h)-1),0]*[1,1,0]
    G=np.concatenate(G);P=np.concatenate(P);n=len(G);H=FK(G,P,np.zeros((n,3)));c=np.c_[gf(P[:,:2],30,axis=0,mode='nearest'),np.zeros(n)];c=c if cam!='fix' else np.repeat(c.mean(0)[None]*[1,1,0]+[0,-.12,0],n,0);x={}
    if ref:
        rz=np.load(PK+f'ref/{ref[0]}.npz');m=len(rz['ref_hips']);i=np.clip(np.arange(n)-ref[1],0,m-1);x={k:rz[k][i] for k in rz.files};x['camA']=c
    np.savez(f'{_o}/{nm}.npz',names=N,G=G,H=H,slide=np.zeros(n),fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),ref_TV=np.array([0,-1e-9,0]),ref_travel=0.,cam=c,lab=np.array(lab),**x,**track(n,face or [(0,'Face_Alert',0,1,0)]));print(nm,n,round(n/120,2),'s')
NAM=dict(Punch_Jab='Directo de izquierda',Punch_Cross='Directo de derecha',Punch_Hook='Gancho',Punch_Uppercut='Gancho de abajo hacia arriba',Punch_Combo='Tres golpes seguidos',Punch_Desperate='Trompada desesperada',Kick_Front='Patada de frente',Kick_Round='Patada de costado',Kick_Low='Patada baja',Knee_Strike='Rodillazo',Kick_Shove='Patada para sacárselo de encima')
if __name__=='__main__':
    E=json.load(open(PK+'eventos_punos_patadas.json'));fi=len(load('Fight_Idle')['G'])-1;ii=len(load('Idle')['G'])-1;PRE=16
    for k,t in NAM.items():
        b,L=('Idle',ii) if k in('Punch_Desperate','Kick_Shove') else('Fight_Idle',fi);c=E[k]['golpes'][0]['contacto_s'];cl=E[k]['golpes'][-1]['contacto_s'];f0='Face_Fear' if b=='Idle' else 'Face_Alert'
        put('b_'+k,[(b,t,(L-PRE,L)),(k,t),(b,t,(0,PRE))],[(0,f0,0,1,0),(PRE/120+max(c-.16,0),'Face_Effort',.5,1,.1),(PRE/120+cl+.25,f0,1,1,.25)],ref=(k,PRE),cam='fix' if k!='Punch_Desperate' else 'hips')
    gL=len(load('old_Guard')['G'])-1
    put('o_old',[('old_Guard','x',(gL-30,gL)),('old_Punch_Jab','x'),('old_Punch_Cross','x'),('old_Guard','x',(0,30)),('old_Kick_Front','x'),('old_Guard','x',(0,70))],cam='fix');F=[(0,'Face_Alert',0,1,0)]
    put('o_new',[('Fight_Idle','x',(fi-30,fi)),('Punch_Jab','x'),('Punch_Cross','x'),('Fight_Idle','x',(0,38)),('Fight_Idle','x',(fi-8,fi)),('Kick_Front','x'),('Fight_Idle','x',(0,58))],cam='fix')
    e=lambda k:int(E[k]['encadena_otro_desde_s']*120)+12;X=12
    S=[('Idle','Se pone en guardia',(ii-30,ii)),('Fight_Enter','Se pone en guardia'),('Fight_Idle','En guardia',(0,150),0),('Fight_Idle','En guardia',(fi-20,fi),14),('Punch_Jab','Izquierda, derecha y gancho, encadenados',(0,e('Punch_Jab'))),('Punch_Cross','Izquierda, derecha y gancho, encadenados',(0,e('Punch_Cross')),X),('Punch_Hook','Izquierda, derecha y gancho, encadenados',None,X),
       ('Fight_Idle','En guardia',(0,40)),('Kick_Low','Patada baja y de abajo hacia arriba',(0,e('Kick_Low')),12),('Punch_Uppercut','Patada baja y de abajo hacia arriba',None,X),('Punch_Combo','Tres seguidos y patada de costado',(0,e('Punch_Combo'))),('Kick_Round','Tres seguidos y patada de costado',None,X),('Fight_Idle','En guardia',(0,60)),('Fight_Exit','Baja la guardia',None,10),('Idle','Baja la guardia',(0,40))]
    put('p_pelea',S,[(0,'Face_Alert',0,1,0),(2.2,'Face_Effort',0,1,.15),(4.3,'Face_Alert',1,1,.4),(4.7,'Face_Effort',0,1,.15),(9.6,'Face_Alert',0,1,.4)])
