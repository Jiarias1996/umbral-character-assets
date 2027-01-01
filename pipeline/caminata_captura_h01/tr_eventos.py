"""eventos_tr.json: durations, travel, foot landings, hands on the body, how to enter and leave.   tr_eventos.py"""
import sys,json,os;sys.argv=['x','/tmp'];sys.path.insert(0,'/home/claude/scripts')
from tr_hands import *;import tr_bridge as b
B='/home/claude/work/TR/';C=B+'cmp/';O={};sd=lambda k:int(np.load(B+'st/'+k+'.npz')['sale_de'])
U=dict(Idle_Alert_Enter=('Idle cuadro 0, exacto','Idle_Alert cuadro 0, exacto'),Idle_Alert=('Idle_Alert_Enter','Idle_Alert_Exit, exacto desde el cuadro 0'),Idle_Alert_Exit=('Idle_Alert cuadro 0, exacto','Idle cuadro 0, exacto'),Idle_Look_Around=('Idle cuadro 0, exacto','Idle cuadro 0, exacto'),Scared_Enter=('Idle cuadro 0, exacto','Scared_Idle cuadro 0, exacto'),Scared_Idle=('Scared_Enter',f"Scared_Exit, exacto desde el cuadro {sd('Scared_Exit')} (o mezcla de 0,3 s desde cualquier otro)"),Scared_Exit=(f"Scared_Idle cuadro {sd('Scared_Exit')}, exacto",'Idle cuadro 0, exacto'),Injured_Enter=('Idle cuadro 0, exacto','Injured_Idle cuadro 0, exacto'),Injured_Idle=('Injured_Enter o Injured_Walk_Stop','Injured_Exit o Injured_Walk_Start, exactos desde el cuadro 0'),Injured_Exit=('Injured_Idle cuadro 0, exacto','Idle cuadro 0, exacto'),Cower_Enter=('Idle cuadro 0, exacto','Cower_Idle cuadro 0, exacto'),Cower_Idle=('Cower_Enter',f"Cower_Exit, exacto desde el cuadro {sd('Cower_Exit')}"),Cower_Exit=(f"Cower_Idle cuadro {sd('Cower_Exit')}, exacto",'Idle cuadro 0, exacto'),
Scared_Walk=('Scared_Walk_Start; o desde Walk con mezcla de 0,35 s cuando apoya el mismo pie','Scared_Walk_Stop, exacto desde el cuadro 0; a Walk con mezcla de 0,35 s en el mismo apoyo'),Scared_Walk_Start=('Idle cuadro 0, exacto','Scared_Walk cuadro 0, exacto'),Scared_Walk_Stop=('Scared_Walk cuadro 0, exacto','Idle cuadro 0, exacto'),Injured_Walk=('Injured_Walk_Start; o desde Walk con mezcla de 0,35 s en el mismo apoyo','Injured_Walk_Stop, exacto desde el cuadro 0'),Injured_Walk_Start=('Injured_Idle cuadro 0, exacto','Injured_Walk cuadro 0, exacto'),Injured_Walk_Stop=('Injured_Walk cuadro 0, exacto','Injured_Idle cuadro 0, exacto'),
Limp_Run=('Limp_Run_Start; o desde Injured_Walk con mezcla de 0,3 s en el mismo apoyo','Limp_Run_Stop, exacto desde el cuadro 0'),Limp_Run_Start=('Idle cuadro 0, exacto','Limp_Run cuadro 0, exacto'),Limp_Run_Stop=('Limp_Run cuadro 0, exacto','Idle cuadro 0, exacto'),Scared_Run=('Scared_Run_Start; o desde Run en el mismo cuadro (las piernas son iguales), con mezcla de 0,25 s del tronco para arriba','Scared_Run_Stop, exacto desde el cuadro 0; o a Run en el mismo cuadro módulo 90'),Scared_Run_Start=('Idle cuadro 0, exacto','Scared_Run cuadro 0, exacto'),Scared_Run_Stop=('Scared_Run cuadro 0, exacto','Idle cuadro 0, exacto'))
BU={'Idle_Alert','Scared_Idle','Injured_Idle','Cower_Idle','Scared_Walk','Injured_Walk','Limp_Run','Scared_Run'}
def spans(m):
    m=np.r_[0,(np.asarray(m)>.5).astype(int),0];return [[int(x),int(y-1)] for x,y in zip(np.where(np.diff(m)==1)[0],np.where(np.diff(m)==-1)[0])]
def gaps(G,H,F,frs,kind):
    o=[]
    for f in frs:
        P=skin(G[f],H[f]);oth='Right' if F=='Left' else 'Left';sel=(AW[F]+UW[F]<.3);tr=mesh(P,sel);o.append(min((tr.find_nearest(Vector(P[i]))[3] for i in HV[F][::3]),default=1)*1000)
    return np.array(o)
for k in U:
    d=np.load(C+k+'.npz');n=len(d['G'])-1;tv=d['H'][-1,0]-d['H'][0,0];e=dict(cuadros_120=n,segundos=round(n/120,3),bucle=k in BU,avance_m=round(float(-tv[1]),3)+0.,lado_m=round(float(tv[0]),3),velocidad_m_s=round(float(-tv[1]/(n/120)),2)+0. if k in BU else None,entra=U[k][0],sale=U[k][1])
    if k in('Scared_Walk','Injured_Walk','Limp_Run','Scared_Run'):
        w=b.clip(C+k+'.npz');s=b.swings(w);e['apoya']={q:sorted({int(y%n) for x,y in s[q] if -n<=x<0 and y-x>=20}) for q in'LR'};e['despega']={q:sorted({int(x%n) for x,y in s[q] if -n<=x<0 and y-x>=20}) for q in'LR'}
    g=lambda q:d['mano_'+q] if 'mano_'+q in d and np.ndim(d['mano_'+q]) else None
    if k in('Scared_Enter','Scared_Idle','Scared_Exit','Injured_Idle','Injured_Walk','Cower_Enter','Cower_Idle','Cower_Exit'):
        e['manos_apoyadas']={};G,H=d['G'].astype(float),d['H'].astype(float)
        for q,F in(('L','Left'),('R','Right')):
            m=g(q)
            if m is None: continue
            sp=spans(m);e['manos_apoyadas'][q]=sp;fr=[f for a,z in sp for f in range(a+4,z-3,14)]
            if fr: x=gaps(G,H,F,fr,0);e.setdefault('distancia_mano_ropa_mm',{})[q]=[round(float(np.median(x)),1),round(float(x.max()),1)]
    O[k]=e;print(k,{z:e[z] for z in e if z not in('entra','sale')},flush=True)
for k in('Breath_Calm','Breath_Heavy','Look_Left','Look_Right','Look_Up','Look_Down'):
    n=len(np.load(B+f'capas/{k}.npz')['G'])-1;O[k]=dict(capa_aditiva=True,cuadros_120=n,segundos=round(n/120,3),bucle='Breath' in k,hecha_a_mano=True,uso='peso 1 sobre quieto o caminata; 0,5 a 0,6 sobre Scared_Idle e Injured_Idle, que tienen las manos apoyadas' if 'Breath' in k else 'pose para mezclar por peso (espacio de mezcla de dos ejes): izquierda y derecha 70 grados, arriba 30, abajo 40')
json.dump(O,open(B+'eventos_tr.json','w'),indent=1,ensure_ascii=False)
