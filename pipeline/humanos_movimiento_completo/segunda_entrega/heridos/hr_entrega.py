"""src/, asignacion.json and eventos.json of the wounded batch"""
import sys,os,json,glob;sys.path.insert(0,'/home/claude/scripts');import numpy as np
import hr_people as PP,hr_cfg as CF
from hr_gait import *;from h_rt import *
from h_tempo import frames
B='/home/claude/work/V2/heridos/';os.makedirs(B+'src',exist_ok=True);CL=['Injured_Enter','Injured_Idle','Injured_Exit','Injured_Walk_Start','Injured_Walk','Injured_Walk_Stop','Injured_Stumble','Limp_Walk_Start','Limp_Walk','Limp_Walk_Stop','Limp_Run_Start','Limp_Run','Limp_Run_Stop'];LOOP={'Injured_Idle','Injured_Walk','Limp_Walk','Limp_Run'}
GO={'Injured_Enter':('Idle','Injured_Idle'),'Injured_Idle':('Injured_Enter, Injured_Walk_Stop','Injured_Exit, Injured_Walk_Start'),'Injured_Exit':('Injured_Idle','Idle'),'Injured_Walk_Start':('Injured_Idle','Injured_Walk'),'Injured_Walk':('Injured_Walk_Start, Injured_Stumble','Injured_Walk_Stop, Injured_Stumble'),'Injured_Walk_Stop':('Injured_Walk','Injured_Idle'),'Injured_Stumble':('Injured_Walk','Injured_Walk'),**{k+s:v for k in('Limp_Walk','Limp_Run') for s,v in(('_Start',('Idle',k)),('',(k+'_Start',k+'_Stop')),('_Stop',(k,'Idle')))}}
tak=lambda t:('100STYLE ' if not t[0].isdigit() else 'CMU ')+t
def src(tb,n): t,m=tb[n];w=CF.WALK[t];return f"{tak(w[0])} cuadros {w[1]}-{w[1]+w[2]}",bool(m),t
S0=base();AS,EV={}, {}
for n in PP.P:
    p=PP.P[n];T=target(n);a=AS[n]={};e=EV[n]={'herida':p['herida'],'pierna_que_apoya_mal':{'Injured':CF.BADLEG(*CF.INJ[n]),'Limp':CF.BADLEG(*CF.LIMP[n])}}
    for c in CL:
        d=dict(np.load(f'{B}b/{n}/{c}.npz'));d['G']=d['G'].astype(np.float32);d['H']=d['H'].astype(np.float32);np.savez_compressed(f'{B}src/{c}__{n}.npz',**d)
        tb=CF.INJ if c.startswith('Injured') else CF.LIMP if c.startswith('Limp_Walk') else CF.RUN;f,m,t=src(tb,n);mano=[];post={'Injured':p['post'],'Limp_Walk':PP.LIMP_POST[n],'Limp_Run':PP.RUN_POST[n]}[next(k for k in('Injured','Limp_Walk','Limp_Run') if c.startswith(k))]
        if post: mano.append('postura sumada en grados (adelante, costado, cabeza): '+', '.join(str(post.get(k,0)) for k in('fwd','side','head')))
        nm=c.replace('_Start','').replace('_Stop','');r=p.get('ritmo',{}).get(nm)
        if r and not c.endswith(('Idle','Enter','Exit')): mano.append(f'mismos pasos, {r} veces mas rapidos')
        if c=='Injured_Idle': i=p['idle'];f=f"vaiven: {tak(i[0])} cuadros {i[1]} en adelante, {i[2]} s (ganancia {i[4]}); postura: promedio de {f}";m=bool(i[3]);mano+=['respiracion corta','puntada de dolor','peso sobre la pierna sana y talon levantado']
        if c in('Injured_Enter','Injured_Exit'): i=p['enter' if 'Enter' in c else 'exit'];f=f"ritmo con que se dobla o endereza: {tak(i[0])} cuadros {i[1]}-{i[2]}; poses: Idle e Injured_Idle";m=False;mano.append('mezcla entre las dos poses, camino de la mano')
        if c=='Injured_Stumble': i=p['falla'];f+=f"; la pierna que cede: {tak(i[0])} cuadros {i[1]}-{i[2]}";mano.append('brazos que se abren')
        if c.endswith(('_Start','_Stop')): mano.append('los mismos pasos de la captura, llevados a la pisada del quieto; paso corto mas bajo')
        pr=p['press'] if c.startswith('Injured') else PP.LIMP_PRESS.get(n,{})
        if pr: mano.append('mano apoyada en la ropa: '+', '.join({'L':'izquierda','R':'derecha'}[k]+' en '+{'trunk':'el tronco','arm':'el otro brazo','thigh':'el muslo','head':'la cabeza'}[v['on']] for k,v in pr.items()))
        a[c]=dict(variante=f'{n} ({t}{"_m" if m and c not in("Injured_Idle","Injured_Enter","Injured_Exit") else ""})',fuente=f,espejo=m,a_mano='; '.join(mano))
        z=np.load(f'{B}H/{n}/cmp/{c}.npz');G,H=z['G'].astype(float),z['H'].astype(float);L=len(H)-1;nf=len(frames(n,c,L))-1;o=dict(bucle=c in LOOP,cuadros_120=L,duracion_s=round(L/120,3),duracion_con_su_ritmo_s=round(nf/60,3),entra_de=GO[c][0],sale_a=GO[c][1]);tv=np.array(z['TV'],float);o['avance_m']=round(float(-tv[1]),3)
        if c in('Injured_Walk','Limp_Walk','Limp_Run'): o['velocidad_m_s']=round(float(-tv[1])/(nf/60),3)
        if abs(tv[0])>.001: o['lado_izq_m']=round(float(tv[0]),3)
        if c not in('Injured_Enter','Injured_Idle','Injured_Exit'):
            ap={}
            for k,F in FULL.items():
                cl=T.clear(k,G,H)<.006;pv=H[:,T.I[F+'Toes'],:2];v=np.linalg.norm(np.gradient(pv,axis=0),axis=1)*120<.45;on=cl&v;ap[F]=[(int(x),int(y-1)) for x,y in runs(on,10)]
            o['pies_apoyados_cuadros_120']=ap
        if c=='Injured_Idle': w=z['puntada'];o['puntada_de_dolor_cuadro_120']=int(np.argmax(w));o['respiraciones']=p['br'][0]
        if c=='Injured_Stumble': o['peor_momento_cuadro_120']=int(np.load(f'{B}b/{n}/{c}.npz')['peor'])
        if c in('Injured_Enter','Injured_Exit'):
            w=np.load(f'{B}b/{n}/{c}.npz')['pw_L'];i=np.where(w>.98)[0];o['mano_apoyada_cuadros_120']=[int(i[0]),int(i[-1])]
        e[c]=o
json.dump(AS,open(B+'asignacion.json','w'),indent=1,ensure_ascii=False);json.dump(EV,open(B+'eventos.json','w'),indent=1,ensure_ascii=False);print('OK',len(glob.glob(B+'src/*.npz')),len(glob.glob(B+'H/*/cmp/*.npz')))
