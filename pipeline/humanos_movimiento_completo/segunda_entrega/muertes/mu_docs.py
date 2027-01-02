"""asignacion.json, empalmes.json, eventos.json, parejas.txt"""
import json,os,glob,numpy as np
from mu_asig import A
O='/home/claude/work/V2/muertes/';E=json.load(open(O+'cand/eleccion.json'));T=[f'{i:02d}' for i in range(1,15)]
import re
src=open(O+'s/mu_hits.py').read();i=src.index("B={");j=src.index("\n}",i)+2;P_='planta';B=eval(src[i+2:j]);src=open(O+'s/mu_derribo.py').read();i=src.index("K={");j=src.index("\nIDb_",i);K=eval(src[i+2:j])
src=open(O+'s/mu_caida.py').read();l=[x for x in src.split('\n') if x.startswith('VB=')][0];ns={};exec(l,ns);VB,VF=ns['VB'],ns['VF']
H={'Hit_Front':{'a':('CMU 76_11 cuadros 60-218',0),'b':('CMU 76_03 cuadros 114-248',0),'c':('CMU 76_11 cuadros 60-218',1)},'Hit_Back':{'a':('CMU 19_05 cuadros 169-297',0),'b':('CMU 142_02 cuadros 284-452',0)},'Hit_Left':{'a':('CMU 19_06 cuadros 130-286',0),'b':('CMU 19_03 cuadros 210-372',0)},'Hit_Right':{'a':('CMU 19_06 cuadros 130-286',1),'b':('CMU 19_03 cuadros 210-372',1)},'Stagger_Back':{'a':('CMU 76_11 cuadros 59-347',0),'b':('CMU 76_03 cuadros 114-392',0)}}
PRE={'Hit_Front':H['Hit_Front']['a'],'Hit_Front__B':H['Hit_Front']['b'],'Hit_Front__b':H['Hit_Front']['b'],'Hit_Front__C':H['Hit_Front']['c'],'Hit_Back':H['Hit_Back']['a'],'Hit_Back__b':H['Hit_Back']['b'],'Hit_Left':H['Hit_Left']['a'],'Hit_Right':H['Hit_Right']['a'],'Hit_Left__B':H['Hit_Left']['b'],'Hit_Right__B':H['Hit_Right']['b'],'Stagger_Back':H['Stagger_Back']['a'],'Stagger_Back__B':H['Stagger_Back']['b'],'Idle':('el Idle de la persona (sin pasos)',0)}
G={'Back':{'a':('CMU 140_08 cuadros 120-657',0),'am':('CMU 140_08 cuadros 120-657',1),'b':('CMU 140_03 cuadros 114-718',0),'c':('CMU 139_18 cuadros 72-592',0)},'Front':{'a':('CMU 140_01 cuadros 114-627',0),'am':('CMU 140_01 cuadros 114-627',1),'b':('CMU 139_16 cuadros 188-488',0),'c':('CMU 139_17 cuadros 214-652',0)}}
est={'atras':'Hit_Front','frente':'Hit_Back'}
def ini(nm,kw):
    if nm.startswith('col'): return 'Idle'
    if nm.startswith('lenta'): return kw.get('pre_','Hit_Back')
    if nm=='lado_cruza': return 'Hit_Right__B' if kw.get('s',1)>0 else 'Hit_Left__B'
    if nm.startswith('lado'): return 'Hit_Right' if kw.get('s',1)>0 else 'Hit_Left'
    if nm=='frente_tropieza': return 'Hit_Back__b'
    if nm in('atras_pasos','atras_pecho'): return kw.get('nm','Stagger_Back')
    return est[nm.split('_')[0]]
TX={'atras_desplome':'medio paso atras, ceden las rodillas, cae sentado y rueda de espaldas','atras_volado':'golpe fuerte: se le van los dos pies y cae de espaldas','atras_pasos':'tambalea hacia atras y una pierna falla','atras_pecho':'se lleva la mano al pecho o a la panza y cae de espaldas','atras_gira':'el golpe le da en un hombro: gira y cae de costado','atras_tabla':'se pone rigido y cae como una tabla','frente_rodillas':'de rodillas y despues de cara','frente_manos':'pone las manos y los brazos no aguantan','frente_tropieza':'sale a los tropezones y cae a lo largo','frente_doblado':'se dobla sobre la panza y cae de frente','frente_gira':'cae girando sobre un hombro','frente_tabla':'cae de cara sin doblarse','lado_cae':'da un paso al costado y cae de lado','lado_cruza':'cruza los pies y cae de lado','lado_brazo':'estira el brazo de ese lado y no lo sostiene','col_adelante':'se pliega y cae hacia donde venia inclinado','col_sentado':'se le doblan las piernas, queda sentado y se va de espaldas','col_rodillas':'cae de rodillas, el torso aguanta un instante y cae','col_torcido':'falla primero una pierna y cae girando sobre ella','lenta_frente':'se arrodilla, aguanta y cae hacia adelante','lenta_lado':'se arrodilla, aguanta y cae de costado','lenta_talones':'queda sentado sobre los talones, aguanta y se desploma'}
FIS='la caida es una simulacion fisica propia (MuJoCo), no captura: cuerpo con sus largos y el volumen de su ropa, musculos que se apagan por partes'
R={};EM=[]
for n in T:
    r={}
    for t,(nm,kw) in A[n].items():
        m=json.load(open(O+f'cand/med_{n}.json'))[t];p=ini(nm,kw);f,e=PRE[p];r['Death_'+t]=dict(variante=f'{nm}:{1000+E[f"{n}_{t}"]}',como=TX[nm],fuente=(f'{f}, hasta el cuadro {m["T0"]} del clip' if m['T0'] else f)+'; despues '+FIS,espejo=bool(e),a_mano='empuje, momento en que cede cada musculo y poses a las que tiende (manos, encogida)'+('; equilibrio de rodillas ayudado' if nm.startswith('lenta') else ''))
    for k,c in dict(F='Hit_Front',B='Hit_Back',L='Hit_Left',R='Hit_Right',S='Stagger_Back').items():
        b=B[n][k];f,e=('su Idle, pies plantados',0) if b[0]=='planta' else H[c][b[0]];r[c]=dict(variante=b[0],fuente=f+'; el sacudon de tronco, cabeza y brazos es simulacion fisica propia',espejo=bool(e),a_mano=f'fuerza {B[n]["f"]}, empuje {b[1]} N s (para 75 kg), ritmo {B[n]["v"]}'+('; mano al golpe' if len(b)>3 else ''))
    for fr,V_ in(('Back',VB),('Front',VF)):
        v=V_[n];f,e=G[fr][v];k=K[n][fr[0]];pf,pe=PRE[k[0]]
        r['Knockdown_'+fr]=dict(variante=f'{k[0]}>{v}',fuente=f'{pf} (arranque); despues simulacion fisica de un cuerpo despierto que termina en su Down_{fr}_Idle',espejo=bool(pe),a_mano='empuje, brazos que buscan el piso, medio segundo final llevado a la pose exacta')
        r[f'Down_{fr}_Idle']=dict(variante=v,fuente=f'pose de {f.split(" cuadros")[0]} asentada en el simulador sobre su cuerpo + temblor minimo de CMU {"113_08" if fr=="Back" else "114_02"}',espejo=bool(e),a_mano='respiracion con claves')
        r['GetUp_'+fr]=dict(variante=v,fuente=f,espejo=bool(e),a_mano='apoyo de manos, codos, rodillas y pies en el piso')
    R[n]=r
json.dump(R,open(O+'asignacion.json','w'),indent=1,ensure_ascii=False)
I0='Idle';D=lambda a,b:EM.append({'de':a,'fin_cuadro':0 if a==I0 or a.startswith('Down') else -1,'a':b,'cuadro':0})
for c in('Hit_Front','Hit_Back','Hit_Left','Hit_Right','Stagger_Back'): D(I0,c);D(c,I0)
for c in('Death_Back','Death_Front','Death_Left','Death_Right','Death_Collapse','Death_Slow'): D(I0,c)
for fr in('Back','Front'): D(I0,'Knockdown_'+fr);D('Knockdown_'+fr,f'Down_{fr}_Idle');D('Knockdown_'+fr,'GetUp_'+fr);D(f'Down_{fr}_Idle','GetUp_'+fr);D('GetUp_'+fr,I0);EM.append({'de':f'Down_{fr}_Idle','fin_cuadro':-1,'a':f'Down_{fr}_Idle','cuadro':0})
json.dump(EM,open(O+'empalmes.json','w'),indent=1)
ev={n:json.load(open(O+f'cand/ev_{n}.json')) for n in T};json.dump({'nota':'Cuadros a 120 por segundo, medidos sobre la malla de cada persona. Death_Left y Death_Right dicen hacia que lado (suyo) cae; los Hit dicen de que lado viene el golpe.','personas':ev},open(O+'eventos.json','w'),indent=1,ensure_ascii=False)
# checks of the joins and likeness
pth=lambda n,c:O+f'H/{n}/cmp/{c}.npz';w=(0,0,'');wg=(0,0,'')
from scipy.spatial.transform import Rotation as Ro
def rel(n,c,f):
    p=pth(n,c) if os.path.exists(pth(n,c)) else ('/home/claude/work/M/cmp/' if n=='01' else f'/home/claude/work/H/{n}/cmp/')+c+'.npz';d=np.load(p);return d['G'][f].astype(float),d['H'][f]-d['H'][f,0]
mx=mg=0;cnt=0
for n in T:
    for e in EM:
        if not all(os.path.exists(pth(n,c)) or c=='Idle' for c in(e['de'],e['a'])): continue
        a,b=rel(n,e['de'],e['fin_cuadro']),rel(n,e['a'],e['cuadro']);x=np.linalg.norm(a[1]-b[1],axis=1).max()*1000;g=np.degrees(Ro.from_matrix(np.swapaxes(a[0][1:],1,2)@b[0][1:]).magnitude()).max();cnt+=1
        if x>mx: mx=x;wx=(n,e['de'],e['a'])
        if g>mg: mg=g;wg=(n,e['de'],e['a'])
print('empalmes',cnt,'peor mm',round(mx,4),wx,'grados',round(mg,4),wg)
KEYS=['Head','UpperChest','LeftLowerArm','RightLowerArm','LeftHand','RightHand','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot'];MI=[0,1,3,2,5,4,7,6,9,8];F={}
for n in T:
    for f in glob.glob(O+f'H/{n}/cmp/Death_*.npz'):
        d=np.load(f);N=[str(x) for x in d['names']];H_=d['H'][-1];k=H_[[N.index(b) for b in KEYS]]-H_[1];v=H_[N.index('Neck')]-H_[1];a=np.arctan2(v[0],-v[1]);c,s=np.cos(-a),np.sin(-a);F[n,os.path.basename(f)[6:-4]]=k@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T
ks=list(F);q=sorted((round(float(min(np.linalg.norm(F[a]-F[b],axis=1).mean(),np.linalg.norm(F[a][MI]*[-1,1,1]-F[b],axis=1).mean()))*100,1),'_'.join(a),'_'.join(b)) for i,a in enumerate(ks) for b in ks[i+1:] if a[0]!=b[0])
same=[x for x in q if x[1][3:]==x[2][3:]];open(O+'parejas.txt','w').write('distancia media (cm) entre 10 articulaciones de la pose final, tambien en espejo\n'+'\n'.join(map(str,q[:60])));print('muertes',len(F),'mas parecidas',q[:6]);print('mismo tipo',same[:8])
ty={};[ty.setdefault(c,[]).append((n,ev[n][c]['cae_desde'],ev[n][c]['impacto_piso'],ev[n][c]['cabeza_al_piso'],ev[n][c]['segundos'])) for n in T for c in ev[n] if c.startswith('Death')]
for c,v in ty.items(): print(c,v)
