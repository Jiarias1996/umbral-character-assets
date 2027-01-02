"""MUN=NN mu_eventos.py -> cand/ev_NN.json : duration, travel, instants measured on the real mesh (frames at 120 Hz)"""
from mu_final import *
import glob,json
from mu_asig import A
import mu_hits,mu_derribo,mu_caida
O='/home/claude/work/V2/muertes/';I0='Idle cuadro 0 exacto (desde otro cuadro del Idle, mezcla de 0.08 s)';MD=json.load(open(O+f'cand/med_{MUN}.json'));R={}
SIDE={'L':'Left','R':'Right'}
RG={'rodilla_izq':['LeftLowerLeg','LeftKneeHelper'],'rodilla_der':['RightLowerLeg','RightKneeHelper'],'mano_izq':[x for x in N if x.startswith('Left') and any(k in x for k in('Hand','Thumb','Index','Middle','Ring','Little'))],'mano_der':[x for x in N if x.startswith('Right') and any(k in x for k in('Hand','Thumb','Index','Middle','Ring','Little'))],'cadera':['Hips','LeftUpperLeg','RightUpperLeg'],'torso':['Chest','UpperChest','Spine','LeftShoulder','RightShoulder','LeftUpperArm','RightUpperArm'],'cabeza':['Head'],'pie_izq':['LeftFoot','LeftToes'],'pie_der':['RightFoot','RightToes']}
def toques(G,H):
    fr=np.arange(0,len(G),2);ix=np.where(~HAIR)[0];zz=np.concatenate([skin_(G[fr[a:a+20]],H[fr[a:a+20]],ix)[...,2] for a in range(0,len(fr),20)]);d=DOM[ix];o={}
    for k,b in RG.items():
        z=zz[:,np.isin(d,[I[x] for x in b])].min(1);c=z<.014;up=np.maximum.accumulate(z>.05) if 'pie' not in k else None
        if 'pie' in k:
            q=[];air=False
            for i in range(len(z)):
                if z[i]>.03: air=True
                elif z[i]<.008 and air: q.append(int(fr[i]));air=False
            if q: o[k]=q
        else:
            w=np.where(c&up)[0]
            if len(w): o[k]=int(fr[w[0]])
    return o
for f in sorted(glob.glob(f'{O}H/{MUN}/cmp/*.npz')):
    c=os.path.basename(f)[:-4];d=np.load(f);G,H=d['G'].astype(float),d['H'];n=len(G);e=dict(cuadros_120=n-1,segundos=round((n-1)/120,3),bucle=c.startswith('Down'),avance_m=round(float(-(H[-1,0]-H[0,0])[1]),3),lado_izq_m=round(float((H[-1,0]-H[0,0])[0]),3),giro=0)
    t=toques(G,H) if not c.startswith('Down') else {}
    sp=np.linalg.norm(np.gradient(H[:,DI],axis=0),axis=2).max(1)*120;qu=np.where(sp>.06)[0];qd=int(qu[-1]+1) if len(qu) else 0
    if c.startswith('Death'):
        k=c[6:];m=MD[k];b=[t[x] for x in('cadera','torso','cabeza') if x in t];son={'golpe_cuerpo':0,**t};
        e.update(golpe={'Back':'de frente: cae hacia atras','Front':'por la espalda o al vientre: cae hacia adelante','Left':'desde su derecha: cae hacia su izquierda','Right':'desde su izquierda: cae hacia su derecha','Collapse':'se desploma en el lugar','Slow':'herida mortal: se arrodilla, aguanta y cae'}[k],entra=I0,sale='queda en la pose final',vuelve_el_control_cuadro=None,impacto_piso=min(b) if b else None,cabeza_al_piso=t.get('cabeza'),soltar_arma=int(m['T0']+(20 if k!='Slow' else 50)),cae_desde=int(m['T0']),quieta_desde=min(qd,n-1),sonido=son)
    elif c.startswith('Knockdown'): b=[t[x] for x in('cadera','torso') if x in t];fr=c[10:];e.update(golpe='embestida '+('de frente' if fr=='Back' else 'por la espalda'),entra=I0,sale=f'Down_{fr}_Idle cuadro 0 exacto, o GetUp_{fr} directo',vuelve_el_control_cuadro=None,impacto_piso=min(b) if b else None,soltar_arma=12,quieta_desde=min(qd,n-1),sonido={'golpe_cuerpo':0,**t})
    elif c.startswith('Down'): fr=c.split('_')[1];e.update(entra=f'Knockdown_{fr} exacto',sale=f'GetUp_{fr} exacto en el cuadro 0; desde otro cuadro, mezcla de 0.15 s',sonido={'respiracion':[0,168,360]})
    elif c.startswith('GetUp'): fr=c[6:];hz=H[:,1,2];e.update(entra=f'Down_{fr}_Idle o Knockdown_{fr} exacto',sale='Idle cuadro 0 exacto',vuelve_el_control_cuadro=int(n-1-44),sonido={k:v for k,v in t.items() if 'pie' in k or 'mano' in k})
    else:
        pies=sorted(x for k in('pie_izq','pie_der') for x in t.get(k,[]));e.update(golpe={'Hit_Front':'recibido de frente','Hit_Back':'recibido por la espalda','Hit_Left':'recibido en su izquierda, sale hacia su derecha','Hit_Right':'recibido en su derecha, sale hacia su izquierda','Stagger_Back':'empujon fuerte de frente'}[c],entra=I0,sale='Idle cuadro 0 exacto',vuelve_el_control_cuadro=int(min(n-1,.64*n)) if 'Stagger' not in c else int(.72*n),otro_golpe_desde=int(min([x for x in pies if x>20] or [36])),sonido={'golpe_cuerpo':0,**{k:v for k,v in t.items() if 'pie' in k}})
    R[c]=e
json.dump(R,open(O+f'cand/ev_{MUN}.json','w'),ensure_ascii=False);print(MUN,len(R),{c:(R[c]['impacto_piso'],R[c]['cabeza_al_piso'],R[c]['quieta_desde']) for c in R if c.startswith('Death')},flush=True)
