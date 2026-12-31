"""Builds the validation tables for the full move set (markdown) from work/ JSON reports."""
import json
W=os.environ.get('WORK','work');out=[]
out.append('| Humano | Acciones | Patinaje máx. (mm) | Dedos: peor acción | Agarres de armas | Choques de brazos o piernas (>10 mm) |')
out.append('|---|---|---|---|---|---|')
for i in range(1,15):
    N=f'{i:02d}';a=json.load(open(f'{W}/h{N}/anim2_anim_report.json'));f=json.load(open(f'{W}/h{N}/fingers2.json'))['results'];d=json.load(open(f'{W}/h{N}/anim2_depth_report.json'))
    sl=max(v['max_slide_mm'] for k,v in a.items() if 'InPlace' not in k)
    fa=[(k[5:],v['new_verts_inside_other_finger'],v['max_new_depth_mm']) for k,v in f.items() if k.startswith('anim:')]
    fw=max(fa,key=lambda x:(x[1],x[2]));gr=[x for x in fa if x[0].startswith(('Pistol','Shotgun'))];gw=max(gr,key=lambda x:(x[1],x[2]))
    bad=[(k,v['n10']) for k,v in d.items() if v['n10']>10 and 'InPlace' not in k]
    bs=', '.join(f'{k} ({n} vért.)' for k,n in sorted(bad,key=lambda x:-x[1])[:3]) or 'ninguno'
    out.append(f'| {N} | {len(a)} | {sl:.1f} | {fw[0]}: {fw[1]} vért., {fw[2]} mm | {gw[1]} vért., {gw[2]} mm | {bs} |')
out.append('')
out.append('| Robot | Acciones | Patinaje máx. (mm, sin InPlace) | Choques nuevos entre piezas |')
out.append('|---|---|---|---|')
for N in ['01','02','03','04','05']:
    m=json.load(open(f'{W}/r{N}_anim2_mesh_anim_report.json'));acts=[k for k,v in m.items() if isinstance(v,dict)]
    if N=='04': a=json.load(open(f'{W}/r04_anim2_anim_report.json'));sl=max(v['max_slide_mm'] for k,v in a.items() if 'InPlace' not in k)
    elif N=='05': sl=None
    else: a=json.load(open(f'{W}/r{N}_leg2.json'));sl=max(v['max_slide_mm'] for k,v in a.items() if 'InPlace' not in k)
    worst=sorted([(k,m[k]['new_far_intersections_max'],m[k]['top_pairs'][0][0] if m[k]['top_pairs'] else None) for k in acts],key=lambda x:-x[1])
    ws=', '.join(f'{k} ({n}, {p[0]} con {p[1]})' for k,n,p in worst if n>0)[:200] or 'ninguno'
    out.append(f"| {N} | {len(acts)} | {'no aplica (orugas)' if sl is None else f'{sl:.1f}'} | {ws} |")
print('\n'.join(out))
