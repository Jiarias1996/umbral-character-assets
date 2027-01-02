"""the exact joins written in puntos_de_salida.json hold in the delivered GLB, and every clip named in eventos.json exists there. datoschk.py NN"""
import sys,json;sys.argv=['x',sys.argv[1]];n=sys.argv[1];import struct,numpy as np
O='/home/claude/work/F/out/';D=f'/home/claude/work/F/datos/humano_{n}/';A={}
for k in('locomocion','pistola','escopeta'):
    b=open(O+f'humano_{n}_{k}.glb','rb').read();q=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+q]);B=b[28+q:]
    for a in J['animations']: A.setdefault(a['name'],(J,B,a))
T={5126:('<f4',1.),5123:('<u2',1.),5122:('<i2',32767.)}
def acc(J,B,i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];t,d=T[a['componentType']];return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)/d
CA={}
def rot(c,t):
    if c not in CA:
        J,B,a=A[c];o={};
        for h in a['channels']:
            if h['target']['path']=='rotation': s=a['samplers'][h['sampler']];o[J['nodes'][h['target']['node']].get('name')]=(acc(J,B,s['input'])[:,0],acc(J,B,s['output']))
        CA[c]=o
    r={}
    for b,(x,y) in CA[c].items(): j=int(np.argmin(abs(x-t)));r[b]=(y[j],abs(x[j]-t))
    return r
P=json.load(open(D+'puntos_de_salida.json'));E=json.load(open(D+'eventos.json'));w=[];fr=0
for t in P['empalmes_exactos']:
    a,b=rot(t['desde'],t['salida_s']),rot(t['a'],t['entrada_s']);e=max(2*np.degrees(np.arccos(min(1,abs(float(a[k][0]@b[k][0]))/np.linalg.norm(a[k][0])/np.linalg.norm(b[k][0])))) for k in a if k in b and k not in('Root','root'));w.append((round(e,3),t['desde'],t['a']));fr=max(fr,min(max(v[1] for v in a.values()),1) if 0 else float(np.median([v[1] for v in a.values()])))
miss=[c for g in E.values() if isinstance(g,dict) for c in g if c[:1].isupper() and c not in A]
def du(c): J,B,a=A[c];return max(float(acc(J,B,s['input'])[-1,0]) for s in a['samplers'])
bad=[(c,v['duracion_s'],round(du(c),3)) for g in E.values() if isinstance(g,dict) for c,v in g.items() if isinstance(v,dict) and v.get('duracion_s') and c in A and abs(v['duracion_s']-du(c))>.02]
print(n,len(w),'peor',max(w),'lejos de un cuadro',round(fr,4),'faltan',miss,'duracion',bad[:6],len(bad))
