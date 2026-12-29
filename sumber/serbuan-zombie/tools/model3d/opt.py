import json,struct,io,sys
from PIL import Image
src,dst,TS=sys.argv[1],sys.argv[2],int(sys.argv[3])
d=open(src,'rb').read()
l=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+l])
off=20+l; bl=struct.unpack('<I',d[off:off+4])[0]; b=d[off+8:off+8+bl]
views=[b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in j['bufferViews']]
# drop metallicRoughness
m=j['materials'][0]; mr=m['pbrMetallicRoughness'].pop('metallicRoughnessTexture',None)
m['pbrMetallicRoughness']['metallicFactor']=0.0; m['pbrMetallicRoughness']['roughnessFactor']=0.85
m['doubleSided']=False
for ii,im in enumerate(j['images']):
  bv=im['bufferView']; I=Image.open(io.BytesIO(views[bv])).convert('RGB')
  if mr and ii==j['textures'][mr['index']]['source']: views[bv]=b''; continue
  sz=TS if ii==j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source'] else TS//2
  o=io.BytesIO(); I.resize((sz,sz),Image.LANCZOS).save(o,'JPEG',quality=85); views[bv]=o.getvalue(); im['mimeType']='image/jpeg'
# remove unused image/texture: keep simple, leave empty view replaced by tiny jpeg
for ii,im in enumerate(j['images']):
  if views[im['bufferView']]==b'':
    o=io.BytesIO(); Image.new('RGB',(4,4)).save(o,'JPEG'); views[im['bufferView']]=o.getvalue(); im['mimeType']='image/jpeg'
out=b''
for v,data in zip(j['bufferViews'],views):
  while len(out)%4: out+=b'\0'
  v['byteOffset']=len(out); v['byteLength']=len(data); out+=data
while len(out)%4: out+=b'\0'
j['buffers'][0]['byteLength']=len(out)
js=json.dumps(j,separators=(',',':')).encode()
while len(js)%4: js+=b' '
glb=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out
open(dst,'wb').write(glb); print(dst,len(glb))
