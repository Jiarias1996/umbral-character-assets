"""eventos.json of P2 from the clips and the measures"""
import sys;sys.path.insert(0,'/home/claude/scripts')
import numpy as np,json,glob,os
D='/home/claude/work/P2/';C={}
def c(q,cap,tr,mano,cara,fz=None,enc=None): return dict(que_es=q,captura=cap,cuadros=tr,a_mano=mano,cara=cara,fuerza=fz,encadena=enc)
G=['dedos','muñeca en linea con el antebrazo al contacto','altura del golpe (repartida en omoplato, pecho y brazo)','pasito del pie de adelante','giro de los pies (sale del giro de la cadera capturada)','impulso extra de cadera']
E0=[[0,'miedo contenido, mirada fija']]
B={
'Fight_Enter':c('se pone en guardia','CMU 56_06','352-417',['huellas','guardia'],[[0,'alerta'],[.35,'miedo contenido']]),
'Fight_Idle':c('espera en guardia, asustada','CMU 56_04','226-356',['hombros subidos, pecho hundido, menton abajo, manos desparejas','respiracion corta, tres por vuelta','dedos'],[[0,'miedo contenido, mandibula apretada, respira por la boca']]),
'Fight_Exit':c('baja la guardia','CMU 56_04','3172-3262',['huellas','dedos'],[[0,'miedo contenido'],[.4,'alivio, sigue alerta']]),
'Punch_Jab':c('directo de izquierda, corto y rapido','CMU 14_03','4326-4393',G,E0+[[.1,'esfuerzo 50%'],[.3,'miedo contenido']],.5,30),
'Punch_Cross':c('directo de derecha, con el cuerpo','CMU 14_03','4349-4442',G+['codo algo mas estirado y levantado detras del puño'],E0+[[.08,'esfuerzo 80%, dientes apretados'],[.4,'miedo contenido']],.8,40),
'Punch_Hook':c('gancho de izquierda a la cara','CMU 14_01','2884-2982',[x for x in G if 'pasito' not in x]+['codo cerrado de 130 a 100 grados y levantado'],E0+[[.1,'esfuerzo 80%'],[.45,'miedo contenido']],.85,48),
'Punch_Uppercut':c('de abajo hacia arriba','CMU 14_03','2994-3100',G,E0+[[.18,'esfuerzo 90%, boca abierta'],[.5,'miedo contenido']],.9,58),
'Punch_Combo':c('derecha, izquierda, derecha','CMU 14_01','5292-5408',G+['primer golpe estirado: codo de 111 a 150 en la extension'],E0+[[.08,'esfuerzo 60%'],[.3,'esfuerzo 75%'],[.5,'esfuerzo 95%, grito'],[.75,'agotada, miedo']],.6,84),
'Punch_Desperate':c('se tira encima sin guardia','CMU 76_02','1052-1163',['dedos','altura: 30 grados repartidos entre omoplato, pecho y brazo, mas 13 de tronco enderezado','distancia del paso'],[[0,'panico'],[.2,'grito de esfuerzo 100%'],[.55,'panico, sin aire']],.8,None),
'Kick_Front':c('patada de frente a la panza','CMU 86_06','3452-3588',['dedos','giro del pie de apoyo','impulso de cadera'],E0+[[.2,'esfuerzo 70%'],[.5,'miedo contenido']],.8,80),
'Kick_Round':c('patada de costado','CMU 86_08','4005-4150',['dedos','giro del pie de apoyo','impulso de cadera'],E0+[[.2,'esfuerzo 80%'],[.55,'miedo contenido']],.85,88),
'Kick_Low':c('patada baja, a la rodilla o la canilla','CMU 143_24','580-690',['dedos','altura','giro del pie de apoyo'],E0+[[.12,'esfuerzo 60%'],[.45,'miedo contenido']],.6,66),
'Kick_Shove':c('empuja con el pie para sacarselo de encima','CMU 143_24','250-386',['dedos','giro del pie de apoyo'],[[0,'asco y miedo'],[.18,'esfuerzo 90%'],[.6,'miedo']],.9,None),
'Knee_Strike':c('agarra, tira hacia abajo y da un rodillazo','CMU 86_06','6200-6352 (subida a 1,7x)',['dedos que agarran','tronco que se dobla y tira','cadera 5 cm adelante'],E0+[[.15,'esfuerzo 90%, dientes apretados'],[.5,'miedo contenido']],.85,66),
'Fight_Step_Fwd':c('paso adelante en guardia','CMU 14_02 espejada','4608-4652',['distancia y huellas'],E0),
'Fight_Step_Back':c('paso atras en guardia','CMU 14_01','4692-4772',['distancia y huellas'],E0),
'Fight_Step_Left':c('paso a su izquierda','CMU 14_03 espejada','757-813',['direccion (la toma iba en diagonal), distancia y huellas'],E0),
'Fight_Step_Right':c('paso a su derecha','CMU 14_03','5419-5488',['direccion (la toma iba en diagonal), distancia y huellas'],E0),
'Fight_Block':c('se cubre con los dos antebrazos, aguanta el golpe y vuelve','CMU 14_03','2634-2722',['la sacudida del golpe recibido','dedos','giro de los pies'],[[0,'miedo contenido'],[.12,'ojos apretados'],[.5,'miedo contenido']]),
'Fight_Dodge_Back':c('se echa atras con las manos en la cara, sin mover los pies de lugar','CMU 13_18','744-845',['dedos abiertos','menton abajo','giro de los pies'],[[0,'miedo contenido'],[.15,'susto, ojos muy abiertos'],[.5,'miedo contenido']])}
PAR={'puño':('{}IndexProximal','{}MiddleProximal'),'pie':('{}Toes',),'rodilla':('{}LowerLeg',)};FU=dict(L='Left',R='Right');ES=dict(L='izquierd',R='derech');O={}
for f in sorted(glob.glob(D+'cmp/*.npz')):
    k=os.path.basename(f)[:-4];b=k.replace('_Impact','');I=k!=b;z=np.load(f);H=z['H'].astype(float);N=[str(x) for x in z['names']];n=len(H)-1;x=B[b];idle=b in('Punch_Desperate','Kick_Shove')
    o=dict(segundos=round(n/120,3),cuadros_120=n,bucle=b=='Fight_Idle',avance_xy_m=[round(float(v),3) for v in z['TV'][:2]],entra='Idle cuadro 0' if idle or b=='Fight_Enter' else 'Fight_Idle cuadro 0',sale='Idle cuadro 0' if idle or b=='Fight_Exit' else 'Fight_Idle cuadro 0',que_es=x['que_es']+(': frena contra un cuerpo blando, rebota y vuelve' if I else ''),captura=f"{x['captura']}, cuadros {x['cuadros']}",a_mano=x['a_mano']+(['todo lo que pasa despues del contacto: frenada, rebote y parte de la vuelta'] if I else []),cara=x['cara'],contactos=[])
    for s,p,c_ in (json.loads(str(z['hits'])) if 'hits' in z.files else []):
        P=np.mean([H[:,N.index(q.format(FU[s]))] for q in PAR[p]],0);v=np.linalg.norm(P[c_]-P[c_-1])*120;q=P[c_]-H[c_,0];o['contactos'].append(dict(segundo=round(c_/120,3),cuadro=c_,parte=p+' '+ES[s]+('o' if p!='rodilla' else 'a'),punto_desde_Root_m=[round(float(w),3) for w in q],velocidad_m_s=round(float(v),1),fuerza=x['fuerza']))
    if x['encadena']: o['encadena_otro_desde_s']=round(x['encadena']/120,3)
    if 'recibe' in z.files: o['contactos'].append(dict(segundo=round(int(z['recibe'])/120,3),cuadro=int(z['recibe']),parte='antebrazos (recibe el golpe)',fuerza=.7))
    if o['contactos'] and not I and os.path.exists(D+f'cmp/{k}_Impact.npz'): o['si_pega_cambiar_a']=f'{k}_Impact en el mismo cuadro: son identicos hasta el contacto'
    O[k]=o
json.dump(O,open(D+'eventos.json','w'),indent=1,ensure_ascii=False);print(len(O))
for k,o in O.items():
    if o['contactos'] : print(k,o['segundos'],[(c.get('parte'),c['segundo'],c.get('velocidad_m_s'),c.get('punto_desde_Root_m')) for c in o['contactos']])
    else: print(k,o['segundos'],o['avance_xy_m'])
