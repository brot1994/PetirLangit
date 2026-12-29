import json,struct,sys
src,dst=sys.argv[1],sys.argv[2]; keep=sys.argv[3].split(',')
d=open(src,'rb').read()
l=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+l])
off=20+l; bl=struct.unpack('<I',d[off:off+4])[0]; b=d[off+8:off+8+bl]
j['animations']=[a for a in j['animations'] if a['name'] in keep]
used=set()
def mark(i): used.add(i)
for m in j['meshes']:
  for p in m['primitives']:
    mark(p['indices']); [mark(v) for v in p['attributes'].values()]
    for t in p.get('targets',[]): [mark(v) for v in t.values()]
for s in j.get('skins',[]):
  if 'inverseBindMatrices' in s: mark(s['inverseBindMatrices'])
for a in j['animations']:
  for sm in a['samplers']: mark(sm['input']); mark(sm['output'])
amap={};nacc=[]
for i,a in enumerate(j['accessors']):
  if i in used: amap[i]=len(nacc); nacc.append(a)
vused={a['bufferView'] for a in nacc}|{im['bufferView'] for im in j.get('images',[])}
vmap={};nv=[];out=b''
for i,v in enumerate(j['bufferViews']):
  if i in vused:
    data=b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
    while len(out)%4: out+=b'\0'
    v=dict(v); v['byteOffset']=len(out); out+=data; vmap[i]=len(nv); nv.append(v)
while len(out)%4: out+=b'\0'
for a in nacc: a['bufferView']=vmap[a['bufferView']]
for im in j.get('images',[]): im['bufferView']=vmap[im['bufferView']]
for m in j['meshes']:
  for p in m['primitives']:
    p['indices']=amap[p['indices']]; p['attributes']={k:amap[v] for k,v in p['attributes'].items()}
for s in j.get('skins',[]):
  if 'inverseBindMatrices' in s: s['inverseBindMatrices']=amap[s['inverseBindMatrices']]
for a in j['animations']:
  for sm in a['samplers']: sm['input']=amap[sm['input']]; sm['output']=amap[sm['output']]
j['accessors']=nacc; j['bufferViews']=nv; j['buffers'][0]['byteLength']=len(out)
js=json.dumps(j,separators=(',',':')).encode()
while len(js)%4: js+=b' '
open(dst,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out)
print(dst,12+16+len(js)+len(out))
