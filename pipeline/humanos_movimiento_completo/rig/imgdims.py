import sys,struct,json
p=sys.argv[1]
f=open(p,'rb');f.read(12);n,_=struct.unpack('<I4s',f.read(8));j=json.loads(f.read(n));f.read(8);binstart=f.tell()
m=j['materials'][0];print(json.dumps(m)[:600])
for i,im in enumerate(j['images']):
    bv=j['bufferViews'][im['bufferView']];f.seek(binstart+bv.get('byteOffset',0));d=f.read(bv['byteLength'])
    # parse jpeg SOF
    k=2
    while k<len(d):
        if d[k]!=0xFF:k+=1;continue
        mk=d[k+1]
        if mk in(0xC0,0xC1,0xC2):h,w=struct.unpack('>HH',d[k+5:k+9]);print(i,w,h);break
        L=struct.unpack('>H',d[k+2:k+4])[0];k+=2+L
