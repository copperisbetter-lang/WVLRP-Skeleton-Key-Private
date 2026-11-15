#!/usr/bin/env python3
"""Private diagnostics only: list authentic DAZ Feminine skin image families available in archived Yan backup and GLB.
No source binaries moved or published.
"""
from pathlib import Path
import json,zipfile,re,struct,collections,hashlib
out=Path('Character-Vault/Jennie-Gen9/PhotoFace-V1/QA_V8')
out.mkdir(parents=True,exist_ok=True)
zipp=Path('/tmp/Yan_V1-V9_Rebuildable_Models_Viewers_2026-11-10.zip')
glbp=Path('/tmp/Yan_Genesis9_V5_4_Real_DAZ_Skins_Hair_FitTest.glb')
with zipfile.ZipFile(zipp) as z:
 items=z.infolist()
 candidate=[{'path':x.filename,'bytes':x.file_size,'compressed_bytes':x.compress_size}
            for x in items if re.search(r'(skin|femini|\bmap\b|texture|image|\.(png|jpe?g|webp|ktx2)$)',x.filename,re.I)]
 # Collect all path directories and sample inventory, no base64/private binary contents
 allpaths=[{'path':x.filename,'bytes':x.file_size} for x in items]
 # Review text source filenames and full case-insensitive texture candidates
 descriptions=[]
 for x in items:
  if (x.filename.lower().endswith(('.py','.js','.json','.md','.txt')) and x.file_size<500000):
   if re.search(r'yan|skin|texture|manifest|viewer|material',x.filename,re.I):
    try:
     raw=z.read(x)[:70000].decode('utf-8',errors='replace')
     lines=[ln[:600] for ln in raw.splitlines() if re.search(r'femini|skin.?0[1-4]|\bton(e|al)\b|texture|material|albedo|normal|roughness|sun',ln,re.I)]
     descriptions.append({'path':x.filename,'matching_lines':lines[:65]})
    except:pass
data=glbp.read_bytes(); magic,ver,sz=struct.unpack_from('<4sII',data,0)
assert magic==b'glTF' and sz==len(data)
length,chunk=struct.unpack_from('<I4s',data,12)
gltf=json.loads(data[20:20+length])
imgs=gltf.get('images',[]);textures=gltf.get('textures',[]);materials=gltf.get('materials',[])
report={
 'backup_bytes':zipp.stat().st_size,'zip_entries':len(items),
 'all_zip_paths':allpaths[:2500],
 'candidate_map_paths':candidate[:1300],
 'matching_source_lines':descriptions[:120],
 'Yan_V5_glb_bytes':len(data),
 'Yan_V5_glb_sha256':hashlib.sha256(data).hexdigest(),
 'Yan_V5_images':[{'index':i,'name':x.get('name'),'mimeType':x.get('mimeType'),'uri':x.get('uri'),'bufferView':x.get('bufferView')} for i,x in enumerate(imgs)],
 'Yan_V5_textures':textures[:100],
 'Yan_V5_materials':[{'index':i,'name':m.get('name'),'baseColorTexture':m.get('pbrMetallicRoughness',{}).get('baseColorTexture'),'normalTexture':m.get('normalTexture'),'occlusionTexture':m.get('occlusionTexture'),'extras':m.get('extras')} for i,m in enumerate(materials)],
 'Yan_V5_glb_extensions':gltf.get('extensionsUsed',[]),
 'Yan_V5_mesh_count':len(gltf.get('meshes',[]))
}
target=out/'JENNIE_V8_AUTHENTIC_DAZ_SKIN_SOURCE_AUDIT.json'
target.write_text(json.dumps(report,indent=2))
print('DAZ_SKINS_SOURCE_AUDIT',json.dumps({'zip_entries':len(items),'image_candidates':len(candidate),'Yan_images':len(imgs),'Yan_materials':len(materials),'audit_bytes':target.stat().st_size}),flush=True)
