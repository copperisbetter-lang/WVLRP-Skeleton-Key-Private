import base64,json,struct,pathlib,hashlib
p=pathlib.Path('/tmp/hair-viewer-brown/realistic_brown_3d_hair__game_ready.glb')
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='a17ba0a115b18a05420b0a5264c1087592a6cda52be3f6f2aeb07b10fbc56807'
magic,version,length=struct.unpack_from('<4sII',raw,0)
assert magic==b'glTF' and length==len(raw)
n,t=struct.unpack_from('<I4s',raw,12)
doc=json.loads(raw[20:20+n])
stats={'asset_sha256':hashlib.sha256(raw).hexdigest(),'asset_size':len(raw),'mesh_count':len(doc.get('meshes',[])),'skin_count':len(doc.get('skins',[])),'animation_count':len(doc.get('animations',[])),'bounds':[]}
for m in doc.get('meshes',[]):
 for prim in m.get('primitives',[]):
  a=doc['accessors'][prim['attributes']['POSITION']]
  stats['bounds'].append({'min':a.get('min'),'max':a.get('max'),'vertices':a.get('count')})
base=pathlib.Path('reports/brown-transfer')
base.mkdir(parents=True,exist_ok=True)
base64s=base64.b64encode(raw).decode('ascii')
# 60KiB transfer pieces to stay within text API limits
chunks=[base64s[i:i+60_000] for i in range(0,len(base64s),60_000)]
for i,s in enumerate(chunks):
 (base/f'piece{i:02}.txt').write_text(s)
stats.update({'chunks':len(chunks),'b64len':len(base64s)})
(base/'manifest.json').write_text(json.dumps(stats,indent=2)+'\n')
print('HAIR_CHUNKS',len(chunks),stats)
