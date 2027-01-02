"""eventos.json, puntos_de_salida.json and captura_de_cada_clip.json of each human for the merged set; every frame at 60 fps and every second in his own time, as in the GLB. datos.py outdir"""
import sys,os,json,glob,copy;sys.path[:0]=['/home/claude/scripts/v2','/home/claude/scripts'];import numpy as np
from h_tempo import seg,frames
OUT=sys.argv[1];V='/home/claude/work/V2/';F='/home/claude/work/F/';L=lambda p:json.load(open(p))
CO=L('/mnt/project-files/umbral-piloto/combate_y_capsula/eventos.json');HE=L(V+'heridos/eventos.json');MU=L(V+'muertes/eventos.json');ES=L(V+'estados/eventos.json');PS=L('/home/claude/umbral-character-assets/golpes_terror_cara_h01/datos/puntos_de_salida.json')
AS={p:L(V+p+'/asignacion.json') for p in('heridos','muertes','estados','armas') if os.path.exists(V+p+'/asignacion.json')}
NS=[f'{i:02d}' for i in range(1,15)];PART={}
def clip(n,c):
    for d in('cmp','arm','capas'):
        p=f'{F}{n}/{d}/{c}.npz'
        if os.path.exists(p): return p
LEN={}
def bone(p):
    s='Left' if 'izq' in p else 'Right'
    if 'cuchillo' in p or 'filo' in p or 'hoja' in p or 'punta del cu' in p: return 'WeaponSocket_R'
    if 'rodilla' in p: return s+'LowerLeg'
    if any(x in p for x in('empeine','pie','tibia','talon','talón','planta','canilla','bota')): return s+'Foot'
    return s+'Hand'
def pose(n,c,f):
    z=np.load(clip(n,c),allow_pickle=True);N=list(z['names']);return N,z['G'][f].astype(float),z['H'][f].astype(float),z['H'][0][N.index('Root')].astype(float)
def num(x): return isinstance(x,(int,float)) and not isinstance(x,bool)
RES={}
for n in NS:
    for d in('cmp','arm','capas'):
        for p in glob.glob(f'{F}{n}/{d}/*.npz'): LEN[n,os.path.basename(p)[:-4]]=len(np.load(p)['H'])-1
    f60=lambda c,x:int(round(seg(n,c,LEN[n,c],x/120)*60));sec=lambda c,x:round(seg(n,c,LEN[n,c],x),3);dur=lambda c:sec(c,LEN[n,c]/120)
    def fq(c,y): return f60(c,y) if num(y) else [fq(c,z) for z in y] if isinstance(y,list) else {k:fq(c,z) for k,z in y.items()} if isinstance(y,dict) else y
    def conv(c,d):
        o={'duracion_s':dur(c)}
        for k,v in d.items():
            if k in('segundos','duracion_s','cuadros_120','cuadros','duracion_con_su_ritmo_s'): continue
            if k.endswith('_cuadros_120'): o[k[:-4]]=fq(c,v)
            elif k.endswith('_cuadro_120'): o[k[:-4]]=fq(c,v)
            elif k in('impacto_piso','cabeza_al_piso','soltar_arma','cae_desde','quieta_desde','otro_golpe_desde','vuelve_el_control_cuadro','cuadro_de_salida'): o[k if 'cuadro' in k else k+'_cuadro']=fq(c,v)
            elif k=='sonido': o['sonido_cuadros']=fq(c,v)
            elif k.endswith('_s') and k!='velocidad_m_s': o[k]=sec(c,v) if num(v) else [sec(c,y) for y in v]
            elif k=='cara': o[k]=[[sec(c,a),b] for a,b in v]
            elif k=='contactos' and v and 'segundo' in v[0]: o[k]=[golpe(c,y) for y in v]
            elif k=='contactos': o[k]=[{a:(sec(c,b) if a.endswith('_s') else b) for a,b in y.items()} for y in v]
            elif k=='velocidad_m_s': o[k]=None if v is None else round(v*LEN[n,c]/120/max(dur(c),1e-6),3)
            else: o[k]=v
        return o
    def golpe(c,y):
        f=int(round(y['segundo']*120));o={k:w for k,w in y.items() if k not in('segundo','cuadro')};o['segundo']=sec(c,y['segundo']);o['cuadro']=int(round(o['segundo']*60))
        if 'ventana_dano_s' in o: o['ventana_dano_s']=[sec(c,w) for w in o['ventana_dano_s']]
        if n=='01': return o
        b=bone(y['parte']);N,G1,H1,r1=pose('01',c,f);i=N.index(b);M,G2,H2,r2=pose(n,c,f);j=M.index(b);R=G2[j]@G1[i].T
        for k in('punto_desde_Root_m','punta_m'):
            if y.get(k): o[k]=[round(float(q),3) for q in H2[j]+R@(np.array(y[k])+r1-H1[i])-r2]
        for k in('hoja_dir','filo_dir'):
            if y.get(k): o[k]=[round(float(q),2) for q in R@np.array(y[k])]
        for k in('punta_en_la_ventana','movimiento_dir','alcance_desde_cadera_m','velocidad_punta_max_m_s','velocidad_m_s','alcance_m'): 
            if k in('alcance_desde_cadera_m',) and k in y and o.get('punta_m'): o[k]=round(float(np.hypot(*(np.array(o['punta_m'])+r2-H2[M.index('Hips')])[:2])),2)
            else: o.pop(k,None)
        if 'altura_m' in o: o['altura_m']=round((o.get('punta_m') or o['punto_desde_Root_m'])[2],2)
        return o
    if n=='01': e={k:copy.deepcopy(CO[k]) for k in('hueso_del_arma','ejes','acciones','movimientos','acciones_en_movimiento','capas_aditivas')}
    else: d=L(f'/home/claude/work/H/datos/{n}/eventos.json');e={k:d[k] for k in('hueso_del_arma','ejes','acciones','movimientos','acciones_en_movimiento','capas_aditivas')}
    for g in('acciones','movimientos','acciones_en_movimiento'):
        for c,v in e[g].items():
            if (n,c) in LEN and 'duracion_s' in v and abs(v['duracion_s']-dur(c))>.02: v['duracion_s']=dur(c)
    h=HE[n];e['herida']=dict(que_tiene=h['herida'],pierna_que_apoya_mal=h.get('pierna_que_apoya_mal'));e['heridos']={c:conv(c,v) for c,v in h.items() if isinstance(v,dict) and (n,c) in LEN}
    for c in('Idle','Walk','Walk_Start','Walk_Stop'):
        if (n,'Pistol_Injured_'+c) in LEN: q='Pistol_Injured_'+c;z=np.load(clip(n,q));e['heridos'][q]=dict(duracion_s=dur(q),bucle=c in('Idle','Walk'),avance_m=round(float(-z['TV'][1]),3))
    e['golpes_caidas_muertes']={c:conv(c,v) for c,v in MU['personas'][n].items() if (n,c) in LEN};e['quietos_gestos_y_miedo']={c:conv(c,v) for c,v in ES[n].items() if (n,c) in LEN}
    for c in('Breath_Calm','Breath_Heavy','Look_Left','Look_Right','Look_Up','Look_Down'):
        if (n,c) in LEN and c in CO['estados_de_terror']: e['quietos_gestos_y_miedo'][c]=dict(duracion_s=dur(c),capa_aditiva=True)
    for (m,c) in list(LEN):   # clips that kept the version of the first delivery
        if m==n and c.startswith(('Cower','Scared','Idle_Look')) and c not in e['quietos_gestos_y_miedo']:
            e['quietos_gestos_y_miedo'][c]=conv(c,CO['estados_de_terror'][c]) if n=='01' else d['estados_de_terror'][c]
    for s in('punos_y_patadas','cuchillo'): e[s]={c:conv(c,v) for c,v in CO[s].items() if (n,c) in LEN}
    e['cuchillo']['_ejes']=CO['cuchillo']['_ejes'];e['nota_cuadros']='Todos los cuadros de este archivo van a 60 por segundo y todos los segundos son los de esta persona, como en sus GLB.'
    J=L(f'{F}{n}/joins.json')['J'];T=[]
    for a,i,b,j in J:
        if (n,a) in LEN and (n,b) in LEN: T.append(dict(desde=a,salida_s=dur(a) if i<0 else sec(a,i/120),a=b,entrada_s=dur(b) if j<0 else sec(b,j/120)))
    old=PS if n=='01' else L(f'/home/claude/work/H/datos/{n}/puntos_de_salida.json');P=dict(notas=old['notas'],salidas_por_ciclo=old['salidas_por_ciclo'],cruces=[t for t in old['transiciones'] if t.get('tipo')!='exacto'],durante_el_clip=old['durante_el_clip'],empalmes_exactos=T);P['notas']['ciclos']={c:dur(c) for c in P['notas']['ciclos']};P['notas']['empalmes_exactos']='la pose coincide: se corta sin cruce. Salida y entrada en segundos de cada clip de esta persona. Lo que entra a Idle o sale de Idle coincide en su cuadro 0; desde otro momento del Idle hace falta un cruce de 0,15 a 0,25 s'
    ce=e['quietos_gestos_y_miedo']
    if 'Cower_Idle' in ce and (n,'Cower_Idle') in LEN:
        k=f60('Cower_Idle',L(f'{F}{n}/joins.json')['KP']['Cower_Idle'])
        for c in('Cower_Idle','Cower_Exit'):
            for q in('entra','sale'):
                if isinstance(ce[c].get(q),str): import re;ce[c][q]=re.sub(r'cuadro [1-9]\d*',f'cuadro {k}',ce[c][q])
    os.makedirs(f'{OUT}/humano_{n}',exist_ok=True);json.dump(e,open(f'{OUT}/humano_{n}/eventos.json','w'),indent=1,ensure_ascii=False);json.dump(P,open(f'{OUT}/humano_{n}/puntos_de_salida.json','w'),indent=1,ensure_ascii=False)
    A={('marcha_y_armas' if p=='armas' else p):AS[p].get(n) or ({'nota':'las tomas están en las carpetas *_h01'} if p=='armas' else None) for p in AS};json.dump(A,open(f'{OUT}/humano_{n}/captura_de_cada_clip.json','w'),indent=1,ensure_ascii=False)
    dec=set().union(*[set(e[g]) for g in e if isinstance(e[g],dict)]);RES[n]=dict(sin_datos=sorted(c for (m,c) in LEN if m==n and c not in dec and not c.startswith(('Pistol_','Shotgun_','Add_'))),empalmes=len(T),cross=e['punos_y_patadas']['Punch_Cross']['contactos'][0],knife=e['cuchillo']['Knife_Slash']['contactos'][0]['punta_m'],asig={p:len(A[p] or {}) for p in A})
for n in NS: print(n,RES[n])
