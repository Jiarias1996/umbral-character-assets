"""asignacion.json, empalmes.json, eventos.json, src/ of this batch"""
import sys,os,json,io,zipfile,glob;sys.path[:0]=['/home/claude/work/V2/armas/sc'];from ar_arma import *;import ar_manera as M,ar_punos as PU
O='/home/claude/work/V2/armas/';NS=[f'{i:02d}' for i in range(2,15)];AS={}
cl100=lambda q:' + '.join(f'{s} ({round(w*100)} %)' for s,w in q)
for n in NS:
    g,a,w,pu=M.G[n],M.A[n],M.W[n],PU.M[n];o=AS[n]={}
    for k in('cmp','arm','capas'):
        for f in sorted(glob.glob(f'{O}H/{n}/{k}/*.npz')):
            c=os.path.basename(f)[:-4];run='Run' in c;low='_Low_' in c or c.endswith(('Raise','Lower'))
            if c in PU.CL: d=dict(variante=f'guardia y manera de la {n}',fuente='la misma captura del humano 01 (work/PK)',a_mano=f"guardia {pu['L']} {pu['R']} m; giro x{pu['giro']}; ritmo antes/después del contacto {pu['antes']}/{pu['despues']}; patada x{pu['patada']}; el instante de contacto no se movió")
            elif c.startswith('Pistol_Injured'): d=dict(variante='herido con pistola',fuente=f'la tanda heridos ({c[7:]} de la {n})',a_mano='brazo derecho: su propio balanceo a la mitad, 6° más afuera, agarre de la pistola; espejado si la mano derecha era la de la herida')
            elif k=='cmp' and c.startswith('Turn_'): d=dict(variante='cabeza propia',fuente='la misma captura del humano 01',a_mano=f"la cabeza se adelanta {g['gira'][0]} cuadros; giro propio x{g['gira'][1]}")
            elif k=='cmp': d=dict(variante='torso y brazos de otra captura',fuente='pasos: CMU/100STYLE del humano 01; torso, brazos y cabeza: 100STYLE (CC BY 4.0), diferencia contra Neutral del mismo actor: '+(('FR '+cl100(g['run'])) if c.startswith('Run') else 'FW '+cl100(g['walk'])+(' y FR '+cl100(g['run']) if run else '')),a_mano=f"altura del pie en el aire x{g.get('lift',1)} caminando, x{g.get('rlift',1)} corriendo")
            else:
                d=dict(variante=(a['mano'] if c.endswith(('Reload','Load')) else 'postura propia'),fuente='pasos de la misma captura; '+('tirón y tiempos: Universal Animation Library CC0 / CMU 79_96' if any(x in c for x in('Fire','Pump','Reload','Raise','Lower')) else 'medido en 100STYLE Swat'),a_mano='postura, codos, pies y miras: sc/ar_manera.py; mano izquierda de la recarga con puntos puestos a mano')
            d.setdefault('espejo',False);o[c]=d
json.dump(AS,open(O+'asignacion.json','w'),indent=0,ensure_ascii=False)
L=json.load(open(O+'tmp/lista_empalmes.json'));E_=[dict(de=a,fin_cuadro=-1 if sa==-1 else round(sa*120),a=b,cuadro=-1 if sb==-1 else round(sb*120)) for a,sa,b,sb in L]
for a,i,b,j in(('Pistol_Injured_Idle',0,'Pistol_Injured_Idle',-1),('Pistol_Injured_Idle',0,'Pistol_Injured_Walk_Start',0),('Pistol_Injured_Walk_Start',-1,'Pistol_Injured_Walk',0),('Pistol_Injured_Walk',0,'Pistol_Injured_Walk',-1),('Pistol_Injured_Walk',0,'Pistol_Injured_Walk_Stop',0),('Pistol_Injured_Walk_Stop',-1,'Pistol_Injured_Idle',0)): E_.append({'de':a,'fin_cuadro':i,'a':b,'cuadro':j})
json.dump(E_,open(O+'empalmes.json','w'),indent=0)
ev=dict(nota='Ningún clip cambió de nombre ni de largo (en cuadros de 120 Hz) ni sus instantes: disparo en el cuadro 0, cargador visible del 60 al 107, cartucho del 80 al 159, contactos de puños y patadas en los mismos cuadros. Sirve el eventos.json que ya existe, regenerado con h_datos.py (las alturas y alcances de los golpes cambian y los mide solo). La matriz del cargador y del cartucho en la mano es la misma (dif. < 2,5 mm).',recarga={n:M.A[n]['mano'] for n in NS},retroceso_x={n:M.A[n]['rec'] for n in NS},nuevos={})
for n in NS:
    for c in('Idle','Walk','Walk_Start','Walk_Stop'):
        p=f'{O}H/{n}/arm/Pistol_Injured_{c}.npz'
        if os.path.exists(p): d=np.load(p);ev['nuevos'].setdefault(f'Pistol_Injured_{c}',{})[n]=dict(bucle=c in('Idle','Walk'),cuadros_120=len(d['H'])-1,duracion_s=round((len(d['H'])-1)/120,3),avance_m=round(float(-d['TV'][1]),3),entra='Pistol_Injured_Idle 0' if c!='Walk_Stop' else 'Pistol_Injured_Walk 0',sale={'Idle':'Pistol_Injured_Walk_Start','Walk':'Pistol_Injured_Walk_Stop','Walk_Start':'Pistol_Injured_Walk 0','Walk_Stop':'Pistol_Injured_Idle 0'}[c])
json.dump(ev,open(O+'eventos.json','w'),indent=1,ensure_ascii=False)
for n,v in(('10','prolija'),('02','apurada'),('12','lenta')):
    cf,f=M.cfgs(n);setup(M.G[n],cf,f);zero_sights(M.W[n]['mP'],M.W[n]['mS'])
    for c in('Pistol_Aim_Reload','Shotgun_Aim_Load'): b,G,H,x=one(c,M.A[n]);np.savez_compressed(f'{O}src/{c}__{v}_{n}.npz',names=N,G=G.astype(np.float32),H=H,fps=120.,TV=np.zeros(3),travel=0.,**x)
print('ok',sum(len(v) for v in AS.values()),len(E_))
