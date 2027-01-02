"""asignacion.json, empalmes.json, eventos.json y limpieza de src"""
import sys,os,json,glob;sys.path.insert(0,'/home/claude/work/V2/estados/scr')
import numpy as np
from es_todo import GA,MIRA,ID_,GE,CO;from es_estado import ES;from es_andar import AW;from es_control import lista,une,ld,f_,NNS
O='/home/claude/work/V2/estados/'
def src(t): return ('100STYLE ' if t.split('_')[0][0].isalpha() else 'CMU ')+t
AMANO={'Idle':'respiracion, dedos, 0,67 s de mezcla con la pose de Idle en cada extremo, amplitud bajada','G':'dedos, mezcla de entrada y salida, manos apoyadas en la ropa de cada uno'}
ESP={'guardia':('CMU 76_04 cuadros 35-325 (piernas, tronco y brazos) y CMU 77_03 330-830 (movimiento del bucle)','la bajada recorrida al reves para la salida'),'ovillo':('CMU 113_08 cuadros 70-385 (se sienta) y 1382-1660 (se para); CMU 82_05 1250-1545 a 0,62 de velocidad (sentado, brazos en las piernas)','cabeza y espalda 15 a 33 grados mas cerradas que en la captura'),
 'arrodillado':('CMU 114_02 cuadros 1004-1420 (de rodillas a parado) y CMU 79_72 (tronco y brazos)','la bajada es la misma toma al reves a 1,35 de velocidad; las piernas del bucle estan quietas en un cuadro de la captura y la cadera acompana al tronco')}
AND={'abrazada':('CMU 91_32 cuadros 871-1175 (piernas y avance) y CMU 79_68 420-724 (tronco y brazos)','union de dos capturas'),'tientas':('100STYLE InTheDark_FW cuadros 1511-1651 (60 Hz)',''),
 'cubierta':('piernas, cadera y avance de Run (CMU 09_07); tronco y brazos CMU 76_04 232-258','union de dos capturas'),'desesperada':('piernas, cadera y avance de Run (CMU 09_07); tronco y brazos 100STYLE Rushed_FR 1871-1908 (60 Hz)','union de dos capturas, mismo paso')}
A={};KP={};EV={}
comun='dedos, respiracion, manos apoyadas en la ropa de cada uno, mezclas de entrada y salida'
for nn in NNS:
    d=A[nn]={};i=ID_[nn];d['Idle']=dict(variante=i['t'],fuente=f"{src(i['t'])} cuadros {i['a']}-{i['b']} (a 120 Hz)",espejo=False,a_mano=AMANO['Idle'])
    for L,v in zip('ABC',GA[nn]): b=v.rstrip('-');g=GE[b];d['Idle_Gesture_'+L]=dict(variante=b,fuente=src(g['t'])+' cuadros '+' y '.join(f'{a}-{c}' for a,c in g['tr']),espejo=v.endswith('-'),a_mano=AMANO['G'])
    v=MIRA.get(nn)
    d['Idle_Look_Around']=dict(variante=v.rstrip('-'),fuente=src(GE[v.rstrip('-')]['t'])+' cuadros '+' y '.join(f'{a}-{c}' for a,c in GE[v.rstrip('-')]['tr']),espejo=v.endswith('-'),a_mano=AMANO['G']) if v else dict(variante='la de la tanda anterior (no se toca)',fuente='CMU 77_04',espejo=False,a_mano='')
    for cl,viejo in((('Scared_Enter','Scared_Idle','Scared_Exit'),'CMU 79_73'),(('Idle_Alert_Enter','Idle_Alert','Idle_Alert_Exit'),'CMU 140_06'),(('Cower_Enter','Cower_Idle','Cower_Exit'),'CMU 77_09')):
        q=[(k,e,n) for k,e in ES.items() if e['c']==cl for n in e['nn'] if n.rstrip('-')==nn]
        for c in cl:
            if not q: d[c]=dict(variante='la de la tanda anterior (no se toca)',fuente=viejo,espejo=False,a_mano='');continue
            k,e,n=q[0]
            if k in ESP: f,m=ESP[k]
            else: f=f"{src(e['t'])} cuadros "+(f"{e['en'][0]}-{e['en'][1]}" if 'Enter' in c else f"{e['lo'][0]}-{e['lo'][1]} a {e['lo'][3]} de velocidad" if not 'Exit' in c else (f"{e['ex'][0]}-{e['ex'][1]}" if e['ex'] and not isinstance(e['ex'][0],str) else 'sigue el bucle y afloja'));m='' if 'Exit' not in c or (e['ex'] and not isinstance(e['ex'][0],str)) else 'la salida es una mezcla de 0,95 a 1,1 s desde el bucle hasta Idle'
            d[c]=dict(variante=k,fuente=f,espejo=n.endswith('-'),a_mano=(m+'; ' if m else '')+comun)
    for j,(w,viejo) in enumerate((('Scared_Walk','CMU 142_17'),('Scared_Run','CMU 09_07 y 100STYLE Followed_FR'))):
        v=AW.get(nn,(None,None))[j]
        for z in('','_Start','_Stop'): d[w+z]=dict(variante=v,fuente=AND[v][0],espejo=False,a_mano=AND[v][1]) if v else dict(variante='la de la tanda anterior (no se toca)',fuente=viejo,espejo=False,a_mano='')
    KP[nn]={b:int(ld(nn,c)['sale_de']) if 'sale_de' in ld(nn,c) else s for b,c,s in(('Scared_Idle','Scared_Exit',275),('Idle_Alert','Idle_Alert_Exit',0),('Cower_Idle','Cower_Exit',184))}
    e=EV[nn]={}
    for p in sorted(glob.glob(f'{O}H/{nn}/cmp/*.npz')):
        c=os.path.basename(p)[:-4];n=len(np.load(p)['H'])-1;v=d[c]['variante'];esp=d[c]['espejo'];cl=('Idle_Alert','Scared_Idle','Cower_Idle','Scared_Walk','Scared_Run','Idle');lp=c in cl
        j=[f for f in glob.glob(f'{O}src/{c}__*.json') if f.endswith(f"__{v}{'_esp' if esp else ''}.json") or f.endswith(f'__{nn}_{v}.json')];ct=json.load(open(j[0])) if j else []
        fam=c.split('_Enter')[0].split('_Exit')[0];entra={'Idle':['cualquiera que termine en Idle']}.get(c) or (['Idle'] if 'Enter' in c or 'Start' in c or 'Gesture' in c or 'Look_Around' in c else [x for x in e0] if 0 else [{'Scared_Idle':'Scared_Enter','Idle_Alert':'Idle_Alert_Enter','Cower_Idle':'Cower_Enter','Scared_Exit':'Scared_Idle','Idle_Alert_Exit':'Idle_Alert','Cower_Exit':'Cower_Idle','Scared_Walk':'Scared_Walk_Start','Scared_Run':'Scared_Run_Start','Scared_Walk_Stop':'Scared_Walk','Scared_Run_Stop':'Scared_Run'}[c]])
        sale={'Scared_Enter':'Scared_Idle','Scared_Idle':'Scared_Exit','Idle_Alert_Enter':'Idle_Alert','Idle_Alert':'Idle_Alert_Exit','Cower_Enter':'Cower_Idle','Cower_Idle':'Cower_Exit','Scared_Walk_Start':'Scared_Walk','Scared_Walk':'Scared_Walk_Stop','Scared_Run_Start':'Scared_Run','Scared_Run':'Scared_Run_Stop'}.get(c,'Idle')
        e[c]=dict(bucle=lp,cuadros=n,duracion_s=round(n/120,3),entra_desde=entra,sale_a=[sale],contactos=[dict(mano='izquierda' if x['s']=='L' else 'derecha',sobre=x['on'],desde_s=round(max(x['a'],0)/120,2),hasta_s=round(min(x['b'],n)/120,2)) for x in ct if x.get('w',1)>0])
        if c in('Scared_Idle','Idle_Alert','Cower_Idle'): e[c]['cuadro_de_salida']=KP[nn][c]
json.dump(A,open(O+'asignacion.json','w'),indent=1,ensure_ascii=False)
T={}
for nn in NNS:
    for a,fa,b,fb in lista(nn): r=une(nn,a,fa,b,fb);T.setdefault((a,b,fb),{})[nn]=(fa,r)
L=[]
for (a,b,fb),q in T.items():
    fs={v[0] for v in q.values()};L.append(dict(de=a,fin_cuadro=fs.pop() if len(fs)==1 else {n:v[0] for n,v in q.items()},a=b,cuadro=fb,peor_mm=round(max(v[1][0] for v in q.values()),4),peor_grados=round(max(v[1][1] for v in q.values()),4)))
json.dump(dict(nota='fin_cuadro y cuadro en cuadros de 120 Hz del npz; -1 es el ultimo; cuando fin_cuadro depende de la persona viene por numero. cuadros_de_salida es lo que tiene que usar h_tempo.KP, por persona',cuadros_de_salida=KP,empalmes=L),open(O+'empalmes.json','w'),indent=1,ensure_ascii=False)
json.dump(EV,open(O+'eventos.json','w'),indent=1,ensure_ascii=False);print('empalmes',len(L),'peor',max(x['peor_mm'] for x in L),max(x['peor_grados'] for x in L),{n:len(v) for n,v in EV.items()})
