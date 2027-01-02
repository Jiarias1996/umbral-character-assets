"""times of every blow for the game: contact, window, from when the next one can start, when it is over. Measured on the clips. -> PK/eventos_punos_patadas.json"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from pk_lib import *;import json,pk_moves as M,re
src=open('/home/claude/scripts/pk_moves.py').read();g=np.load(PK+'cmp/Fight_Idle.npz');GH=g['H'][0].astype(float);IDH=IH[0].astype(float);key=[I[b] for b in('Hips','Head','LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftFoot','RightFoot','LeftLowerLeg','RightLowerLeg')]
D=dict(Punch_Jab=('directo de izquierda, el rápido','cara',8,'Face_Effort al 50 por ciento'),Punch_Cross=('directo de derecha, con giro de cadera','cara',14,'Face_Effort'),Punch_Hook=('gancho de izquierda, abierto','costado de la cara',14,'Face_Effort'),Punch_Uppercut=('de abajo hacia arriba, con la derecha','mentón',18,'Face_Effort'),Punch_Combo=('tres seguidos: derecha, izquierda, derecha','cara',10,'Face_Effort'),Punch_Desperate=('se tira encima con la izquierda, sin guardia','pecho o cuello',16,'Face_Fear y Face_Effort al contacto'),
 Kick_Front=('patada de frente','panza',18,'Face_Effort'),Kick_Round=('patada de costado','costillas',20,'Face_Effort'),Kick_Low=('patada baja','muslo o rodilla',12,'Face_Effort al 60 por ciento'),Kick_Shove=('patada para sacárselo de encima, sin guardia','panza',20,'Face_Fear y Face_Effort al contacto'),Knee_Strike=('agarra, tira hacia abajo y da un rodillazo','panza, con el rival agarrado',16,'Face_Effort'))
O={}
for k in('Fight_Enter','Fight_Idle','Fight_Exit',*D):
    z=np.load(PK+f'cmp/{k}.npz');H=z['H'].astype(float);n=len(H);tv=z['TV'];o=dict(cuadros_120=n-1,segundos=round((n-1)/120,3),bucle=k=='Fight_Idle',avance_m=round(float(-tv[1]),3),lado_izq_m=round(float(tv[0]),3),giro=0)
    a,b=('Idle','Fight_Idle') if k=='Fight_Enter' else('Fight_Idle','Idle') if k=='Fight_Exit' else('Idle','Idle') if k in('Punch_Desperate','Kick_Shove') else('Fight_Idle','Fight_Idle');o['entra']=a+' cuadro 0 exacto (desde cualquier momento, mezcla de 0,08 a 0,1 s)';o['sale']=b+' cuadro 0 exacto'
    if k in D:
        hits=json.loads(str(z['hits']));q,w,hs,face=D[k];o.update(que_es=q,apunta_a=w);R=H-H[:,:1]+H[-1,0]*0;E=(IDH if b=='Idle' else GH);dd=np.linalg.norm((H-H[:,:1]*[1,1,0])[:,key]-(E-E[:1]*[1,1,0])[key],axis=2).max(1);gp=[]
        for s,part,f in hits:
            F=full[s];p=(H[:,I[F+'IndexProximal']]+H[:,I[F+'MiddleProximal']])/2 if part=='puño' else H[:,I[F+'LowerLeg']] if part=='rodilla' else H[:,I[F+'Toes']];bone=F+'Hand' if part=='puño' else F+'LowerLeg' if part=='rodilla' else F+'Foot';r=-(p[:,1]-H[:,0,1]*0)+0;r0=r-H[0,1,1]*-1;m=r[f];lo=f
            while lo>0 and r[lo-1]>m-.10: lo-=1
            hi=f
            while hi<n-1 and r[hi+1]>m-.08 and hi-f<14: hi+=1
            v=np.linalg.norm(np.gradient(p,axis=0),axis=1)*120
            gp.append(dict(con=f'{part} {"izquierd" if s=="L" else "derech"}{"a" if part=="rodilla" else "o"}',hueso=bone,contacto_cuadro=f,contacto_s=round(f/120,3),ventana_s=[round(lo/120,3),round(hi/120,3)],alcance_m=round(float(-(p[f,1]-H[0,1,1])),2),altura_m=round(float(p[f,2]),2),velocidad_max_m_s=round(float(v[max(0,f-14):f+1].max()),1)))
        last=hits[-1][2];c=next(f for f in range(last+4,n) if dd[f]<.26);e=next(f for f in range(last+4,n) if dd[f:].max()<.07);o.update(golpes=gp,encadena_otro_desde_s=round(c/120,3),vuelve_el_control_s=round(e/120,3),pausa_al_impacto_s=round(.045+.002*hs,3),cara=face)
    O[k]=o;print(k,o['segundos'],[(x['contacto_s'],x['ventana_s'],x['alcance_m'],x['altura_m'],x['velocidad_max_m_s']) for x in o.get('golpes',[])],o.get('encadena_otro_desde_s'),o.get('vuelve_el_control_s'))
json.dump(O,open(PK+'eventos_punos_patadas.json','w'),indent=1,ensure_ascii=False)
