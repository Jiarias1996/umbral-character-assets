"""eventos.json and puntos_de_salida.json of each human: same fields as humano 01, in his own times and distances. h_datos.py outdir"""
import sys,os,json,glob,re,copy;sys.path.insert(0,'/home/claude/scripts');import numpy as np
from h_rt import *
import h_estilos
from h_tempo import seg,frames,keys,KP,base as tb,TEMPO
OUT=sys.argv[1];S=base();EV=json.load(open('/mnt/project-files/umbral-piloto/punos_patadas/eventos.json'));PS=json.load(open('/home/claude/umbral-character-assets/golpes_terror_cara_h01/datos/puntos_de_salida.json'));LN={}
for f in glob.glob('/home/claude/work/M/cmp/*.npz')+glob.glob('/home/claude/work/PK/*.npz')+glob.glob('/home/claude/work/N/arm/*.npz')+glob.glob('/home/claude/work/M/capas/*.npz'): LN[os.path.basename(f)[:-4]]=len(np.load(f)['H'])-1
RES={}
for n in [f'{i:02d}' for i in range(2,15)]:
    T=target(n);st=h_estilos.E[n];k_=st.get('stride',1.)*T.leg/S.leg;e=copy.deepcopy(EV);d=f'{OUT}/{n}';os.makedirs(d,exist_ok=True)
    def sec(c,s): return seg(n,c,LN[c],s)
    def fr(c,x): return round(sec(c,x/120)*60)
    def dur(c): return sec(c,LN[c]/120)
    def conv(c,x,key=''):
        if isinstance(x,dict):
            o={}
            for k,v in x.items():
                if k in('duracion_s','segundos'): o['duracion_s']=dur(c)
                elif k=='cuadros_120': o['cuadros_60']=round(dur(c)*60)
                elif k in('matriz_en_el_hueso','distancia_mano_ropa_mm') or k=='pausa_al_impacto_s':
                    if k!='distancia_mano_ropa_mm': o[k]=v
                elif k in('avance_m','lado_m','lado_izq_m'): o[k]=round(v*k_,3) if v is not None else None
                elif k=='recorrido_m': o[k]=[round(y*k_,4) for y in v]
                elif k=='velocidad_m_s': o[k]=round(v*k_*(LN[c]/120)/max(dur(c),1e-6),3) if v else v
                elif k.endswith('_60fps'): a=np.array(v,float);o[k]=[round(float(y),4) for y in np.interp(frames(n,c,LN[c])/2,np.arange(len(a)),a)]
                elif k in('golpes',): o[k]=[hit(c,y) for y in v]
                elif k.endswith('_s'): o[k]=sec(c,v) if isinstance(v,(int,float)) else [sec(c,y) for y in v] if v else v
                elif k in('impacto_piso','otro_golpe_desde','pico','quieta_desde','soltar_arma','vuelve_el_control_cuadro'): o[k+('' if k.endswith('cuadro') else '_cuadro')]=fr(c,v) if v is not None else None
                elif k in('sonido','apoya','despega','manos_apoyadas'): o[k]={q:fr(c,y) if isinstance(y,(int,float)) else [fr(c,z) if isinstance(z,(int,float)) else [fr(c,w) for w in z] for z in y] for q,y in v.items()}
                elif k=='contacto_cuadro': o[k]=fr(c,v)
                elif k=='sale' and 'desde el cuadro 184' in str(v): o[k]=f"Cower_Exit, exacto desde el cuadro {fr(c,184)}"
                elif k=='sale' and 'desde el cuadro' in str(v) and c=='Scared_Idle': o[k]=f"Scared_Exit, exacto desde el cuadro {keys(n,c,LN[c])[1][1]}"
                else: o[k]=conv(c,v)
            return o
        if isinstance(x,list): return [conv(c,v) for v in x]
        return x
    def hit(c,y):
        z=np.load(f'{HW}{n}/cmp/{c}.npz');H=z['H'];G=z['G'].astype(float);I=T.I;f=y['contacto_cuadro'];b=y['hueso'];F='Left' if b.startswith('Left') else 'Right';p=(H[:,I[F+'IndexProximal']]+H[:,I[F+'MiddleProximal']])/2 if b.endswith('Hand') else H[:,I[b]] if b.endswith('LowerLeg') else H[:,I[F+'Toes']];tp=frames(n,c,LN[c]);r=(LN[c]/120)/dur(c);v=np.linalg.norm(np.gradient(p,axis=0),axis=1)*120*r
        o=conv(c,{k:w for k,w in y.items() if k not in('alcance_m','altura_m','velocidad_max_m_s')});o.update(alcance_m=round(float(-(p[f,1]-H[0,1,1])),2),altura_m=round(float(p[f,2]),2),velocidad_max_m_s=round(float(v[max(0,f-14):f+1].max()),1));return o
    for g in('acciones','movimientos','acciones_en_movimiento','capas_aditivas','golpes_caidas_muertes','estados_de_terror','punos_y_patadas'): e[g]={c:conv(c,v) for c,v in e[g].items()}
    e['nota_cuadros']='Todos los cuadros de este archivo van a 60 por segundo, como en los GLB.';json.dump(e,open(d+'/eventos.json','w'),indent=1,ensure_ascii=False)
    p=copy.deepcopy(PS);Lw=LN['Walk'];sc=lambda c,s:s if not isinstance(s,(int,float)) else sec(c,s)
    for t in p['transiciones']: t['salida_s']=sc(t['desde'],t['salida_s']);t['entrada_s']=sc(t['a'],t['entrada_s'])
    for c,v in p['salidas_por_ciclo'].items(): v['cuadros_s']=[sc(c,s) for s in v['cuadros_s']];q=v['cuadros_s']+[dur(c)];v['espera_maxima_s']=round(max(np.diff(q)),4)
    for c in p['notas'].get('ciclos',{}): p['notas']['ciclos'][c]=dur(c)
    for c,v in p['durante_el_clip'].items():
        if 'libre_desde_s' in v: v['libre_desde_s']=sc(c,v['libre_desde_s'])
        if 'de_s' in v: v['de_s']=sc(c,v['de_s'])
        for q in v.get('pases_anticipados',[]): q['en_s']=sc(c,q['en_s']);q['cuadro_s']=sc(q['equivale_a'],q['cuadro_s'])
    json.dump(p,open(d+'/puntos_de_salida.json','w'),indent=1,ensure_ascii=False)
    w=e['movimientos'];RES[n]=dict(caminar=w['Walk']['velocidad_m_s'],correr=w['Run']['velocidad_m_s'],sigilo=w['Stealth']['velocidad_m_s'],walk_s=w['Walk']['duracion_s'],run_s=w['Run']['duracion_s'],jab=e['punos_y_patadas']['Punch_Jab']['golpes'][0],front=e['punos_y_patadas']['Kick_Front']['golpes'][0]);print(n,RES[n]['caminar'],RES[n]['correr'],w['Walk']['duracion_s'],p['salidas_por_ciclo']['Walk'],p['salidas_por_ciclo']['Run']['cuadros_s'],RES[n]['jab']['alcance_m'],RES[n]['front']['alcance_m'])
json.dump(RES,open('/home/claude/work/H/resumen.json','w'),indent=1)
