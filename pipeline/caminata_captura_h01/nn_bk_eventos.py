"""events of the new clips, same format as eventos.json.   bk_eventos.py out.json"""
import sys,json,glob,os,numpy as np;os.environ.setdefault("N_","/home/claude/work/N/")
B=os.environ['N_']+'';A=json.load(open('/home/claude/work/poldat/eventos.json'))['acciones'];o={'movimientos':{},'acciones_en_movimiento':{},'capas_aditivas':{}}
for f in sorted(glob.glob(B+'cmp/*.npz')):
    d=np.load(f);n=len(d['G'])-1;r=d['H'][-1,0]-d['H'][0,0];o['movimientos'][os.path.basename(f)[:-4]]=dict(duracion_s=round(n/120,4),recorrido_m=[round(float(x),4) for x in r[:2]],velocidad_m_s=round(float(np.linalg.norm(r)/n*120),3))
for f in sorted(glob.glob(B+'arm/*.npz')+glob.glob(B+'arm_opcional/*.npz')):
    d=np.load(f)
    if 'acciones' not in d.files: continue
    k=os.path.basename(f)[:-4];n=len(d['G'])-1;e=dict(duracion_s=round(n/120,4),opcional='opcional' in f,empieza_y_termina_en='cuadro 0 del ciclo '+next(k[:-len(x)-1] for x in('Fire_Pump','Reload','Fire','Load') if k.endswith(x)),acciones=[dict(accion=a,desde_s=round(s/120,4),hasta_s=round((s+l)/120,4)) for a,s,l in json.loads(str(d['acciones']))])
    if 'objV' in d.files: q=np.where(d['objV'])[0];s='Pistol_Aim_Reload' if 'Pistol' in k else 'Shotgun_Aim_Load';e['objeto_en_la_mano']=dict(objeto=str(d['obj']),visible_desde_s=round(q[0]/120,3),visible_hasta_s=round(q[-1]/120,3),posicion='igual que '+s)
    if k.endswith('Reload'): e['suelta_cargador_s'],e['cargador_entra_s']=.15,.892
    if 'slide' in d.files: e['corredera_m_60fps']=[round(float(x),4) for x in d['slide'][::2]]
    o['acciones_en_movimiento'][k]=e
for f in sorted(glob.glob(B+'capas/*.npz')): k=os.path.basename(f)[:-4];d=np.load(f);o['capas_aditivas'][k]=dict(duracion_s=round((len(d['G'])-1)/120,4),eventos='iguales a '+k[4:],huesos=[str(x) for x in d['huesos']])
json.dump(o,open(sys.argv[1],'w'),indent=1)
for s in o: print(s,{k:{a:b for a,b in v.items() if a in('duracion_s','velocidad_m_s','recorrido_m','opcional')} for k,v in o[s].items()})
