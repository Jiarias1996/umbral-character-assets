import sys,json,numpy as np;sys.path.insert(0,'/home/claude/umbral-character-assets/pipeline/reconstruccion_h01');from gltf_eval import Player
pl=Player('/home/claude/work/humano_01_locomocion_captura.glb');o={}
for a,z in(('Walk','c0702.npz'),('Run','r0907.npz')):
    T=pl.duration(a+'_InPlace');f=lambda an,t:{pl.nodes[j]['name']:pl.sample(an,t)[j][:3,3] for j in pl.joints};g=pl.sample(a+'_InPlace',0);h=pl.sample(a+'_InPlace',T);gap=max(np.linalg.norm(g[j][:3,3]-h[j][:3,3]) for j in pl.joints)*1000
    d=np.load('/home/claude/work/'+z);N=[str(x) for x in d['names']];L=len(d['G'])-1;m=0
    for u in(0,.25,.5,.75,1):
        G=pl.sample(a,T*u);q=L*u;i=min(int(q),L-1);H=d['H'][i]*(1-q+i)+d['H'][i+1]*(q-i)
        for j in pl.joints: v=G[j][:3,3];m=max(m,np.linalg.norm(np.array([v[0],-v[2],v[1]])-H[N.index(pl.nodes[j]['name'])]))
    o[a]=dict(duracion_s=round(float(T),4),salto_al_repetir_mm=round(float(gap),4),diferencia_max_mm=round(float(m)*1000,4))
print(o);json.dump(o,open('/home/claude/work/outr/glb_vs_retarget.json','w'),indent=1)
