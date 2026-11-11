#!/usr/bin/env python3
"""Inspect ACTUAL owner-archived DAZ Genesis 9 GLB mesh and photo."""
from pathlib import Path
import hashlib, json, struct,collections,math
glb=Path('/tmp/jennie-g9-source/NewG9_3FT_FlatNeutralSource_V1.glb')
photo=Path('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Closeup_Original_20261111.jpg')
expected='732c6d5a4f322f4018a1ef907a42b89f442e349c4abf85beb4f4f19723ed8c65'
assert hashlib.sha256(photo.read_bytes()).hexdigest()==expected,'WRONG PHOTO!'
data=glb.read_bytes()
assert data[:4]==b'glTF' and struct.unpack_from('<I',data,8)[0]==len(data)
jl,k=struct.unpack_from('<I4s',data,12)
assert k==b'JSON'
d=json.loads(data[20:20+jl])
skins=d.get('skins',[])
meshes=d.get('meshes',[])
out=dict(photo_sha256=expected,source_sha256=hashlib.sha256(data).hexdigest(),
   source_size=len(data),skins=[{'name':s.get('name'),'joints':len(s.get('joints',[]))} for s in skins],
   mesh_count=len(meshes),nodes=[],meshes=[])
for n,o in enumerate(d.get('nodes',[])):
    if 'mesh' in o:out['nodes'].append({'name':o.get('name'),'index':n,'mesh':o['mesh'],'skin':o.get('skin'),'scale':o.get('scale')})
for im,m in enumerate(meshes):
    desc={'name':m.get('name'),'index':im,'morph_names':m.get('extras',{}).get('targetNames',[])[:35],'primitives':[]}
    for ip,p in enumerate(m['primitives']):
        acc=d['accessors'][p['attributes']['POSITION']]
        desc['primitives'].append({'index':ip,'vertex_count':acc['count'],'position_min':acc.get('min'),
                                 'position_max':acc.get('max'),'morph_targets':len(p.get('targets',[])),
                                 'material':p.get('material'),'attributes':list(p['attributes'])})
    out['meshes'].append(desc)
Path('/tmp/g9inspect.json').write_text(json.dumps(out,indent=2))
print('G9_SOURCE_INSPECT',json.dumps(out)[:18000])
