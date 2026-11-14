"""Inspect exact GLB material and image metadata; DO NOT modify source."""
import struct,json,hashlib,io
from pathlib import Path
from PIL import Image,ImageStat
def examine(path):
 raw=Path(path).read_bytes()
 assert raw[:4]==b'glTF'
 total=struct.unpack_from('<I',raw,8)[0];assert total==len(raw)
 off=12; js=None; bin_data=b''
 while off<len(raw):
  ln,typ=struct.unpack_from('<II',raw,off); off+=8
  if typ==0x4e4f534a: js=json.loads(raw[off:off+ln])
  if typ==0x004e4942: bin_data=raw[off:off+ln]
  off+=ln
 assert js is not None
 print('GLB',Path(path).name,'SHA',hashlib.sha256(raw).hexdigest(),
 'materials',len(js.get('materials',[])),'images',len(js.get('images',[])),
 'textures',len(js.get('textures',[])),'meshes',len(js.get('meshes',[])),flush=True)
 for i,v in enumerate(js.get('images',[])):
  data=None
  if 'bufferView' in v:
   view=js['bufferViews'][v['bufferView']]
   data=bin_data[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]
  if data:
   try:
    im=Image.open(io.BytesIO(data)).convert('RGB').resize((16,16))
    pixels=list(im.getdata()); avg=[round(sum(px[k] for px in pixels)/len(pixels)) for k in range(3)]
    brightness=round(sum(sum(px) for px in pixels)/(len(pixels)*3),1)
    print('IMAGE',i,v.get('name'),v.get('mimeType'),len(data),'mean_RGB',avg,'brightness',brightness,flush=True)
   except Exception as e:print('IMAGE_ERROR',i,str(e),flush=True)
  else: print('IMAGE_EXTERNAL',i,str(v)[:240],flush=True)
 for i,m in enumerate(js.get('materials',[])):
  pbr=m.get('pbrMetallicRoughness',{})
  entry=dict(index=i,name=m.get('name'),doubleSided=m.get('doubleSided',False),
     alphaMode=m.get('alphaMode','OPAQUE'),baseColorFactor=pbr.get('baseColorFactor'),
     metallicFactor=pbr.get('metallicFactor'),roughnessFactor=pbr.get('roughnessFactor'),
     tex=pbr.get('baseColorTexture'),normal=m.get('normalTexture'),
     emissive=m.get('emissiveFactor'),extensions=list(m.get('extensions',{})))
  if entry['tex'] is not None:
   t=js.get('textures',[])[entry['tex']['index']]
   entry['imageIdx']=t.get('source')
  print('MATERIAL',json.dumps(entry),flush=True)
 for i,m in enumerate(js.get('meshes',[])):
  primitives=[{'material':p.get('material'),'attributes':list(p.get('attributes',{})),'mode':p.get('mode',4)}
              for p in m.get('primitives',[])]
  print('MESH',i,m.get('name'),'PRIM',json.dumps(primitives),flush=True)
for p in ['/tmp/diagnostics/original-head.glb','/tmp/diagnostics/cecil-v8.glb','/tmp/diagnostics/cecil-v6.glb']:
 examine(p)
