import json
a=json.load(open('/home/claude/work/P2/medida_antes.json'));d=json.load(open('/home/claude/work/P2/medida_despues.json'));ca=json.load(open('/home/claude/work/PK/check.json'));cd=json.load(open('/home/claude/work/P2/check.json'))
r=lambda o:max([v[0] for v in o['roces_mm'].values()] or [0])
print('| Golpe | v al contacto m/s | v max | alcance m | alto m | codo | cadera gira | hombros giran | pico cadera/hombro/mano (cuadros antes del contacto) | giro pie L / R | roce mm |\n|'+'---|'*11)
for k in d:
    for i,(x,y) in enumerate(zip(a[k]['golpes'],d[k]['golpes'])):
        f=lambda n:f'{x[n]} > {y[n]}';p=lambda q:'/'.join(str(-q[n]) for n in('cadera_pico','hombros_pico','v_pico_cuadro'));g=lambda o,s:round(o['pies'][s]['pie_giro'][1]-o['pies'][s]['pie_giro'][0])
        print('|',k if i==0 else '',y['golpe'],'|',f('v_contacto'),'|',f('v_max'),'|',f('alcance'),'|',f('alto'),'|',f('codo'),'|',f('cadera_gira'),'|',f('hombros_giran'),'|',p(x),'>',p(y),'|',f"{g(a[k],'L')}/{g(a[k],'R')} > {g(d[k],'L')}/{g(d[k],'R')}",'|',f'{r(ca[k])} > {r(cd[k])}','|')
