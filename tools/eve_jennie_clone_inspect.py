#!/usr/bin/env python3
"""Exact immutable clone and structural inspection of the real Eve V4 GLB."""
import json, pathlib, struct, hashlib, shutil
source=pathlib.Path('/tmp/eve-source/GameReady_Six_Skin_Texture_Shades_V4.glb')
dest=pathlib.Path('Character-Vault/Eve-JennieFace-Experiment/V0/Eve_JennieFace_V0_ORIGINAL_CLONE.glb')
dest.parent.mkdir(parents=True,exist_ok=True)
raw=source.read_bytes()
sha=hashlib.sha256(raw).hexdigest()
assert sha=='ba6987bb14815e6e74f1d453cf8f4afc13442ce6d56c95db86f5dc423eb7b2a6',sha
assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
shutil.copyfile(source,dest)
assert hashlib.sha256(dest.read_bytes()).hexdigest()==sha
cursor=12
length,kind=struct.unpack_from('<I4s',raw,cursor);cursor+=8
assert kind==b'JSON'
j=json.loads(raw[cursor:cursor+length])
meshinfo=[]
for i,m in enumerate(j.get('meshes',[])):
    items=[]
    for k,p in enumerate(m.get('primitives',[])):
        a=j['accessors'][p['attributes']['POSITION']]
        items.append(dict(primitive=k,mode=p.get('mode',4),verts=a['count'],
          bounds=[a.get('min'),a.get('max')],
          targets=len(p.get('targets',[])),attributes=list(p['attributes'])))
    meshinfo.append(dict(mesh=i,name=m.get('name'),morphNames=m.get('extras',{}).get('targetNames',[])[:80],parts=items))
nodes=[dict(index=i,name=n.get('name'),mesh=n.get('mesh'),skin=n.get('skin'),t=n.get('translation'),s=n.get('scale')) for i,n in enumerate(j.get('nodes',[])) if 'mesh' in n]
report=dict(source=str(source),source_sha256=sha,clone_sha256=sha,bytes=len(raw),
 original_files_untouched=True,clone_path=str(dest),reference_photo='Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Closeup_Original_20261111.jpg',
 mesh_count=len(meshinfo),skin_count=len(j.get('skins',[])),node_count=len(j.get('nodes',[])),
 skins=[dict(name=x.get('name'),joints=len(x.get('joints',[]))) for x in j.get('skins',[])],
 meshes=meshinfo,nodes=nodes,
 pose_morph_not_yet_applied=True)
out=dest.parent/'CLONE_INSPECTION_REPORT.json'
out.write_text(json.dumps(report,indent=2))
print('EVE_EXACT_CLONE',len(raw),sha)
print('RIG',report['skins'],'MESH_COUNT',len(meshinfo))
for m in meshinfo: print('MESH',m['mesh'],m['name'],'PARTS',[(p['verts'],p['targets'],p['bounds']) for p in m['parts']][:6],'MORPHNAMES',m['morphNames'][:20])
for n in nodes: print('MESH_NODE',n['index'],n['name'],n['mesh'],n['skin'])
