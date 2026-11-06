#!/usr/bin/env python3
"""Original Ara website hair-only comparison. Never modify the saved four masters."""
import json,subprocess,hashlib,struct,pathlib
root=pathlib.Path(__file__).resolve().parent
base=json.loads((root/'out/Ara_Female18_Neutral.effective.params.json').read_text())
out=root/'hair_trials'
out.mkdir(exist_ok=True)
results={}
for hair in ('bob01','long01'):
 p={**base,'name':'Ara_Female18_HairTest_'+hair,'hair':hair,'underwear':True}
 pp=out/(p['name']+'.params.json')
 pp.write_text(json.dumps(p,indent=2)+'\n')
 command=['npm','run','export','--','--params',str(pp),'--detail','medium','--formats','glb','--out',str(out)]
 v=subprocess.run(command,cwd='/tmp/ara3dgen',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=500)
 print(v.stdout[-5000:],flush=True)
 if v.returncode:raise RuntimeError('Official Ara failed hair test '+hair)
 f=out/(p['name']+'.glb')
 d=f.read_bytes()
 assert d[:4]==b'glTF' and len(d)>2000000
 json_len,chunk_typ=struct.unpack_from('<II',d,12)
 assert chunk_typ==0x4E4F534A
 gltf=json.loads(d[20:20+json_len])
 results[hair]={'sha256':hashlib.sha256(d).hexdigest(),'bytes':len(d),
  'animations':len(gltf.get('animations',[])),'joints':[len(i['joints']) for i in gltf.get('skins',[])]}
 (out/'HAIR_TRIAL_QA.json').write_text(json.dumps(results,indent=2)+'\n')
 print('HAIR_TRIAL_COMPLETED',hair,results[hair],flush=True)
