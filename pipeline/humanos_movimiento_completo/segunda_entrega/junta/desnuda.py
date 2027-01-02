"""a delivered GLB of humano 01 without its body animations (the face ones stay): desnuda.py in.glb out.glb"""
import sys,json,struct
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];N=J['nodes'];eye={i for i,x in enumerate(N) if x.get('name','').startswith('Eye_')}
J['animations']=[a for a in J['animations'] if all(q['target']['path']=='weights' or q['target']['node'] in eye for q in a['channels'])]
use=set()
for m in J['meshes']:
    for p in m['primitives']: use|=set(p['attributes'].values())|{p['indices']}|{v for t in p.get('targets',[]) for v in t.values()}
use|={s['inverseBindMatrices'] for s in J['skins']}|{v for a in J['animations'] for s in a['samplers'] for v in(s['input'],s['output'])};use=sorted(use);mp={a:i for i,a in enumerate(use)};A=[J['accessors'][i] for i in use]
for m in J['meshes']:
    for p in m['primitives']:
        p['attributes']={k:mp[v] for k,v in p['attributes'].items()};p['indices']=mp[p['indices']]
        if 'targets' in p: p['targets']=[{k:mp[v] for k,v in t.items()} for t in p['targets']]
for s in J['skins']: s['inverseBindMatrices']=mp[s['inverseBindMatrices']]
for a in J['animations']:
    for s in a['samplers']: s['input'],s['output']=mp[s['input']],mp[s['output']]
bv={a['bufferView'] for a in A if 'bufferView' in a}|{x['bufferView'] for a in A if 'sparse' in a for x in(a['sparse']['indices'],a['sparse']['values'])}|{i['bufferView'] for i in J.get('images',[]) if 'bufferView' in i};bv=sorted(bv);mb={a:i for i,a in enumerate(bv)};O=bytearray();V=[]
for i in bv: v=dict(J['bufferViews'][i]);o=v.get('byteOffset',0);O+=b'\0'*(-len(O)%4);v['byteOffset']=len(O);O+=B[o:o+v['byteLength']];V.append(v)
for a in A:
    if 'bufferView' in a: a['bufferView']=mb[a['bufferView']]
    if 'sparse' in a:
        for k in('indices','values'): a['sparse'][k]['bufferView']=mb[a['sparse'][k]['bufferView']]
for i in J.get('images',[]):
    if 'bufferView' in i: i['bufferView']=mb[i['bufferView']]
J['accessors'],J['bufferViews']=A,V;O+=b'\0'*(-len(O)%4);J['buffers']=[dict(byteLength=len(O))];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(sys.argv[2],'wb').write(b'glTF'+struct.pack('<II',2,28+len(j)+len(O))+struct.pack('<I',len(j))+b'JSON'+j+struct.pack('<I',len(O))+b'BIN\0'+O);print(len(J['animations']),'caras',round(len(O)/1e6,1),'MB')
