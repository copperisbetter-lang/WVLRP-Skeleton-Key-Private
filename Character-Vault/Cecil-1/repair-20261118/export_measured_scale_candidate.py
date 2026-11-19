#!/usr/bin/env python3
"""Cecil1 REAL GLB edited scale-candidate; keep native donor and all source bytes immutable.
Source is the exact original combined Stage14, not rejected Stage24 geometry.
Owner test candidate only: physically scale original scan POSITION attributes by a
measured trial 1.08 about genuine 136-position original photographed lower rim centroid.
DOES NOT pretend head/neck are welded. Verifies new GLB after export and existing viewer.
"""
import base64,datetime,hashlib,json,re,struct,sys
from pathlib import Path
import numpy as np
import trimesh

src=Path(sys.argv[1]); viewer=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
ORIG='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
VIEW='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
raw=src.read_bytes(); original_sha=hashlib.sha256(raw).hexdigest()
assert original_sha==ORIG
assert hashlib.sha256(viewer.read_bytes()).hexdigest()==VIEW
assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
json_len=struct.unpack_from('<I',raw,12)[0];assert raw[16:20]==b'JSON'
g=json.loads(raw[20:20+json_len])
offset=20+json_len
bin_len=struct.unpack_from('<I',raw,offset)[0]
assert raw[offset+4:offset+8]==b'BIN\x00'
orig_binary=raw[offset+8:offset+8+bin_len]
data=bytearray(orig_binary)
original_meshes=json.loads(json.dumps(g['meshes']))
original_skins=json.dumps(g.get('skins'),sort_keys=True)
original_materials=json.dumps(g.get('materials'),sort_keys=True)
original_images=json.dumps(g.get('images'),sort_keys=True)
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
assert len(g['meshes'][0]['primitives'])>=1
scan=g['meshes'][0]['primitives'][0]
assert 'POSITION' in scan['attributes'] and 'JOINTS_0' in scan['attributes'] and 'WEIGHTS_0' in scan['attributes']
accessor_i=scan['attributes']['POSITION']
a=g['accessors'][accessor_i]
assert a['componentType']==5126 and a['type']=='VEC3'
v=g['bufferViews'][a['bufferView']]
start=int(v.get('byteOffset',0)+a.get('byteOffset',0))
stride=int(v.get('byteStride',12))
pos=np.ndarray((a['count'],3),dtype=np.dtype('<f4'),buffer=orig_binary,offset=start,strides=(stride,4)).copy()
# The authentic original lower rim was identified by welding position-duplicates in Stage14.
# Recompute this exact contour from the actual indexed original scanned mesh at runtime.
scene=trimesh.load(src,force='scene',process=False)
scan_source=scene.geometry['Mesh_0']
vert=np.asarray(scan_source.vertices)
uniq,inv=np.unique(np.round(vert,6),axis=0,return_inverse=True)
faces=inv[np.asarray(scan_source.faces)]
edges=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=0 if False else 1)
edges,counts=np.unique(edges,axis=0,return_counts=True)
adj={}
for i,j in edges[counts==1]:
 i=int(i);j=int(j);adj.setdefault(i,set()).add(j);adj.setdefault(j,set()).add(i)
comps=[];seen=set()
for seed in adj:
 if seed in seen:continue
 stack=[seed];seen.add(seed);c=[]
 while stack:
  i=stack.pop();c.append(i)
  for j in adj[i]:
   if j not in seen:seen.add(j);stack.append(j)
 points=uniq[c]
 if len(c)==136 and np.allclose([points[:,1].min(),points[:,1].max()],[1.476077,1.522691],atol=0.0001):
  comps.append(points)
assert len(comps)==1,'Failed to find unique authentic original 136 vertex open rim'
center=np.mean(comps[0],axis=0)
factor=1.08
new_positions=(center+(pos-center)*factor).astype('<f4')
assert len(new_positions)==len(pos)
assert np.max(np.abs(new_positions-pos))>0.001
# Append separate accessors, never edit original BIN payload or touch native donor.
while len(data)%4:data.append(0)
new_start=len(data);data.extend(np.ascontiguousarray(new_positions).tobytes())
g['bufferViews'].append({'buffer':0,'byteOffset':new_start,'byteLength':len(new_positions)*12,'target':34962})
g['accessors'].append({'bufferView':len(g['bufferViews'])-1,'byteOffset':0,'componentType':5126,'count':len(new_positions),'type':'VEC3','min':new_positions.min(axis=0).astype(float).tolist(),'max':new_positions.max(axis=0).astype(float).tolist()})
scan['attributes']['POSITION']=len(g['accessors'])-1
assert all(g['meshes'][1]['primitives'][i]==original_meshes[1]['primitives'][i] for i in range(len(original_meshes[1]['primitives'])))
assert json.dumps(g.get('skins'),sort_keys=True)==original_skins
assert json.dumps(g.get('materials'),sort_keys=True)==original_materials
assert json.dumps(g.get('images'),sort_keys=True)==original_images
assert np.array_equal(pos,np.ndarray((a['count'],3),dtype='<f4',buffer=data,offset=start,strides=(stride,4)))
# Repack GLB with accurate aligned JSON/BIN header, GLTF 2.0.
g['buffers'][0]['byteLength']=len(data)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
jb+=b' '*((-len(jb))%4)
total=12+8+len(jb)+8+len(data)
result=struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(data),b'BIN\x00')+data
assert len(result)==total
filename='Dad_Cecil1_Stage14_Scan108_Percent_Measured_Scale_CANDIDATE.glb'
dest=out/filename
dest.write_bytes(result)
# INDEPENDENT reopen and check head change / donor untouched and skins load.
reopened=trimesh.load(dest,force='scene',process=False)
assert len(reopened.geometry)>=len(scene.geometry)
actual=np.asarray(reopened.geometry['Mesh_0'].vertices)
expected=np.asarray(scan_source.vertices)
assert len(actual)==len(expected)
assert np.max(np.abs(actual-(center+(expected-center)*factor)))<0.00001
for key in scene.geometry:
 if key=='Mesh_0':continue
 assert key in reopened.geometry,'Lost native Genesis9 donor '+key
 old=scene.geometry[key];new=reopened.geometry[key]
 assert np.array_equal(old.faces,new.faces),'Changed G9 donor indices '+key
 assert np.allclose(old.vertices,new.vertices,atol=1e-7,rtol=0),'Changed G9 donor geometry '+key
assert len(g['skins'][0]['joints'])==138
# Original familiar HTML viewer: replace ONLY its embedded GLB; controls/layout untouched.
html=viewer.read_text(encoding='utf8')
pattern=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pattern,html,re.S)
assert m,'Familiar viewer GLB payload not found'
html=html[:m.start(2)]+base64.b64encode(result).decode('ascii')+html[m.end(2):]
# Update title only, preserve layout and controls.
html=re.sub(r'<title>.*?</title>','<title>Cecil1 — Stage14 scale 108% measured candidate, SEAM NOT WELDED</title>',html,count=1,flags=re.I|re.S)
html_name='Dad_Cecil1_Stage14_108pct_MeasuredCandidate_OriginalViewer.html'
(out/html_name).write_text(html)
parsed=re.search(pattern,html,re.S);assert parsed
assert hashlib.sha256(base64.b64decode(''.join(parsed.group(2).split()))).hexdigest()==hashlib.sha256(result).hexdigest()
report={'status':'REAL EDIT CANDIDATE — original scanned head geometry uniformly scaled 8%; donor original; seam remains UNWELDED',
'original_stage14_sha256':original_sha,'original_viewer_sha256':VIEW,
'head_original_position_count':len(pos),'actual_unique_rim_count':136,'authentic_rim_center_m':center.tolist(),
'scan_uniform_scale_applied':factor,'head_bounds_original_m':scan_source.bounds.tolist(),
'head_bounds_candidate_m':reopened.geometry['Mesh_0'].bounds.tolist(),
'native_genesis9_donor_unchanged_by_exact_vertex_and_index_comparison':True,'original_g9_joint_count':138,
'original_skin_materials_images_unchanged':True,'all_source_original_bytes_preserved':True,
'glb_reopened_and_validated':True,'candidate_glb':filename,
'candidate_glb_bytes':len(result),'candidate_glb_sha256':hashlib.sha256(result).hexdigest(),
'original_layout_viewer_glb_embedded_verified':True,'candidate_viewer_html':html_name,
'viewer_sha256':hashlib.sha256(html.encode()).hexdigest(),
'limitations':'NOT a corrected joined neck seam. Scale reduced numerical rim contact mismatch but may alter elderly head/body proportions. No skin deformation animation or front/back 3D render QA, no owner approval. Explicit weld/texture/rig acceptance still needed.',
'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(out/'Cecil1_Stage14_108_Percent_ActualGLB_QA.json').write_text(json.dumps(report,indent=2))
print('REAL_EDIT_CANDIDATE_GLB_EXPORTED',json.dumps({k:report[k] for k in ['candidate_glb','candidate_glb_sha256','candidate_glb_bytes','head_original_position_count','native_genesis9_donor_unchanged_by_exact_vertex_and_index_comparison']}),flush=True)
