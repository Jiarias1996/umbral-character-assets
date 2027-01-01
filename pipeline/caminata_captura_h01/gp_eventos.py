"""GP/eventos_gp.json from the final clips. Frames at 120 Hz"""
import sys,json;sys.path.insert(0,'/home/claude/scripts')
import numpy as np
W='/home/claude/work/GP/'
I0='Idle cuadro 0 exacto (desde cualquier momento del Idle, mezcla de 0.08 s)'
E={
'Hit_Front':dict(golpe='recibido de frente',entra=I0,sale='Idle cuadro 0 exacto',control=80,otro_golpe_desde=37,sonido={'golpe_cuerpo':0,'pie_izq':37,'pie_der':80}),
'Hit_Back':dict(golpe='recibido por la espalda',entra=I0,sale='Idle cuadro 0 exacto',control=79,otro_golpe_desde=32,sonido={'golpe_cuerpo':0,'pie_der':[32,79],'pie_izq':70}),
'Hit_Left':dict(golpe='recibido en su izquierda, sale hacia su derecha',entra=I0,sale='Idle cuadro 0 exacto',control=84,otro_golpe_desde=44,sonido={'golpe_cuerpo':0,'pie_izq':[14,58],'pie_der':44}),
'Hit_Right':dict(golpe='recibido en su derecha, sale hacia su izquierda',entra=I0,sale='Idle cuadro 0 exacto',control=93,otro_golpe_desde=40,sonido={'golpe_cuerpo':0,'pie_der':[15,55],'pie_izq':[40,93]}),
'Stagger_Back':dict(golpe='empujon fuerte de frente',entra=I0,sale='Idle cuadro 0 exacto',control=176,otro_golpe_desde=108,sonido={'golpe_cuerpo':0,'pie_izq':[37,165],'pie_der':108}),
'Knockdown_Back':dict(golpe='embestida de frente',entra=I0,sale='Down_Back_Idle cuadro 0 exacto, o GetUp_Back directo',control=None,impacto_piso=57,soltar_arma=10,sonido={'golpe_cuerpo':0,'manos':54,'cadera':57,'espalda':64,'cabeza':71,'brazo':[106,112]},quieta_desde=188),
'Down_Back_Idle':dict(entra='Knockdown_Back exacto',sale='GetUp_Back exacto en el cuadro 0; desde otro cuadro, mezcla de 0.15 s',bucle=True,sonido={'respiracion':[0,168,360]}),
'Down_Front_Idle':dict(entra='Death_Front exacto (sirve de caida hacia adelante para quien sigue viva)',sale='GetUp_Front exacto en el cuadro 0; desde otro cuadro, mezcla de 0.15 s',bucle=True,sonido={'respiracion':[0,168,360]}),
'GetUp_Back':dict(entra='Down_Back_Idle o Knockdown_Back exacto',sale='Idle cuadro 0 exacto',control=396,sonido={'manos':[144,150],'ropa':[35,246,344]}),
'GetUp_Front':dict(entra='Down_Front_Idle o Death_Front exacto',sale='Idle cuadro 0 exacto',control=396,sonido={'ropa':[28,102],'pie_izq':199,'pie_der':283}),
'Death_Back':dict(golpe='de frente',entra=I0,sale='queda en la pose final',control=None,impacto_piso=110,soltar_arma=60,sonido={'golpe_cuerpo':0,'pie_izq':36,'mano':84,'cadera':110,'espalda':132,'cabeza':147,'pierna':170},quieta_desde=230),
'Death_Front':dict(golpe='al vientre o por la espalda',entra=I0,sale='queda en la pose final, que es Down_Front_Idle cuadro 0 exacto',control=None,impacto_piso=83,soltar_arma=40,sonido={'golpe_cuerpo':0,'rodilla_der':83,'mano_izq':99,'mano_der':112,'rodilla_izq':115,'pecho':137,'cabeza':149},quieta_desde=217)}
out={}
for k,e in E.items():
    z=np.load(W+f'cmp/{k}.npz');n=len(z['G']);d=z['H'][-1,0]-z['H'][0,0];ctl=e.pop('control',0);o=dict(cuadros_120=n-1,segundos=round((n-1)/120,3),bucle=e.pop('bucle',False),avance_m=round(float(-d[1]),3),lado_izq_m=round(float(d[0]),3),giro=0)
    if ctl!=0: o['vuelve_el_control_cuadro']=ctl
    out[k]={**o,**e}
for k in('Front','Back','Left','Right'): out['Add_Hit_'+k]=dict(cuadros_120=60,segundos=.5,bucle=False,aditiva=True,huesos='Spine, Chest, UpperChest, Neck, Head (los demas del torso van sin giro propio)',uso='encima de cualquier animacion con arma; las dos manos no se separan del arma. Mientras dura, el arma se desvia hasta 11 grados',pico=6,sonido={'golpe_cuerpo':0})
json.dump(out,open(W+'eventos_gp.json','w'),indent=1,ensure_ascii=False);print(len(out))
