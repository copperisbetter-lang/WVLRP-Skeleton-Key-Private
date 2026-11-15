"""Read exact protected Stage3 GLB with Python stdlib only, preserving all bytes."""
from pathlib import Path
import hashlib,json,struct,collections
path=Path('/tmp/dad-seam8-fast/Dad_G9_Stage3_Lowered_18mm_Working.glb')
sha='9915d7b11032fb6f733f0e8e43eaaa1eb2fe96f18f8b72615baf0b0ac8919981'
assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
b=path.read_bytes()
magic,v,n=struct.unpack_from('<4sII',b)
assert magic==b'glTF' and v==2 and n==len(b)
offset=12
jslen,jtype=struct.unpack_from('<I4s',b,offset);offset+=8
assert jtype==b'JSON'
g=json.loads(b[offset:offset+jslen]);offset+=jslen
binlen,btype=struct.unpack_from('<I4s',b,offset);offset+=8
assert btype==b'BIN\x00'
def accesor_info(i):
 a=g['accessors'][i]
 view=g['bufferViews'][a['bufferView']]
 assert a.get('componentType')==5126 and a.get('type')=='VEC3'
 stride=view.get('byteStride',12)
 start=offset+view.get('byteOffset',0)+a.get('byteOffset',0)
 vals=[struct.unpack_from('<fff',b,start+j*stride) for j in range(a['count'])]
 return {'count':len(vals),'bounds':[[min(v[k] for v in vals),max(v[k] for v in vals)] for k in range(3)]}
meshes=[]
for mi,m in enumerate(g.get('meshes',[])):
 info=[]
 for p in m.get('primitives',[]):
  if 'POSITION' not in p.get('attributes',{}):continue
  idx=p['attributes']['POSITION']
  info.append(dict(accessor_index=idx,**accesor_info(idx)))
 meshes.append(dict(index=mi,name=m.get('name'),primitives=info))
nodes=[{'index':i,'name':n.get('name'),'mesh':n.get('mesh'),'skin':n.get('skin'),'matrix':n.get('matrix'),'translation':n.get('translation'),'rotation':n.get('rotation'),'scale':n.get('scale')}
       for i,n in enumerate(g.get('nodes',[])) if n.get('mesh') is not None]
d={'source_sha256':sha,'glb_bytes':len(b),'bin_chunk_bytes':binlen,'mesh_accessor_info':meshes,
   'mesh_nodes':nodes,'skins':len(g.get('skins',[])),
   'no_modifications':True}
out=Path('Character-Vault/Cecil-1/stage8-raw-seam-diagnostics/DAD_STAGE8_FAST_GLTF_ACCESSOR_REPORT.json')
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(d,indent=2))
print('GLTF_BINARY_SEAM_MESH_REPORT',json.dumps({'meshes':meshes,'nodes':nodes},indent=2),flush=True)
