#!/usr/bin/env python3
import json, struct, hashlib
from pathlib import Path
root=Path("Character-Vault/Zin")
data=(root/"Zin_G8F_Rigged_Model.glb").read_bytes()
assert hashlib.sha256(data).hexdigest()=="6f7f43b937bff8eb6a3824cffd850319a4288411ba1e1beffe7d9eaf657115be"
length,kind=struct.unpack_from('<I4s',data,12)
gltf=json.loads(data[20:20+length])
nodes=gltf['nodes']
parents={}
for i,node in enumerate(nodes):
 for child in node.get('children',[]): parents[child]=i
compact=[]
for i,n in enumerate(nodes):
 name=n.get('name','')
 path=[];cur=i
 while cur in parents and len(path)<30:
  cur=parents[cur];path.append(nodes[cur].get('name','?'))
 compact.append({
 "index":i,"name":name,"parent":nodes[parents[i]].get('name') if i in parents else None,
 "translation":n.get('translation'),"rotation":n.get('rotation'),
 "scale":n.get('scale'),"chain":path[:7],
 })
focus_terms=('hip','pelvis','abdomen','chest','shoulder','collar','neck','head','thigh','shin','foot','forearm','arm','hand')
focus=[n for n in compact if any(term in n['name'].lower() for term in focus_terms)]
dump={"source_sha256":hashlib.sha256(data).hexdigest(),"skinned_mesh_count":len(gltf['skins']),"focus_nodes":focus,"all_bones":[n['name'] for n in compact]}
(root/'ZIN_POSE_SKELETON_DIAGNOSTICS.json').write_text(json.dumps(dump,indent=2)+'\n')
print("=== ZIN BONE SUMMARY ===")
for n in focus:
 if len(n['chain'])<7: print(n)
