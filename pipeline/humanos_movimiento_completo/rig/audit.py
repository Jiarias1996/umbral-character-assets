import sys,struct,json,os
for p in sys.argv[1:]:
    with open(p,'rb') as f:
        magic,v,size=struct.unpack('<4sII',f.read(12))
        n,kind=struct.unpack('<I4s',f.read(8)); j=json.loads(f.read(n))
    acc=j.get('accessors',[])
    verts=0;tris=0;attrs=set()
    for m in j.get('meshes',[]):
        for pr in m['primitives']:
            attrs|=set(pr['attributes'])
            verts+=acc[pr['attributes']['POSITION']]['count']
            if 'indices' in pr: tris+=acc[pr['indices']]['count']//3
    pos=acc[j['meshes'][0]['primitives'][0]['attributes']['POSITION']]
    imgs=[(i.get('mimeType'),j['bufferViews'][i['bufferView']]['byteLength']//1024) for i in j.get('images',[])]
    mats=[m.get('name') for m in j.get('materials',[])]
    skins=j.get('skins',[]); anims=j.get('animations',[])
    print(os.path.relpath(p), f"meshes={len(j['meshes'])} nodes={len(j.get('nodes',[]))} verts={verts} tris={tris} attrs={sorted(attrs)} skins={len(skins)} joints={[len(s['joints']) for s in skins]} anims={[a.get('name') for a in anims]} mats={mats} imgs={imgs} bbox={pos.get('min')}..{pos.get('max')} gen={j.get('asset',{}).get('generator')} ext={j.get('extensionsUsed')}")
