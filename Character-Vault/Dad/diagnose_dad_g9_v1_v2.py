#!/usr/bin/env python3
"""Compare actual Dad G9 V1/V2 mesh geometry, UV/material and skinned topology."""
import json,struct,numpy as np, hashlib
from pathlib import Path
paths=[Path('/tmp/dadqa/v1/Dad_G9_Male_Stout_Age73_Body_V1.glb'),Path('/tmp/dadqa/v2/Dad_G9_Male_Stout_Age73_Body_V1.glb')]
def parse(p):
 raw=p.read_bytes()
 assert raw[:4]==b'glTF'
 pos=12;ch=[]
 while pos<len(raw):
  size,typ=struct.unpack_from('<II',raw,pos);pos+=8;ch.append((typ,raw[pos:pos+size]));pos+=size
 assert ch[0][0]==0x4e4f534a and ch[1][0]==0x004e4942
 g=json.loads(ch[0][1]);bin=ch[1][1]
 def accessor(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
  t={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
  w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
  off=v.get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(bin,dtype=t,count=a['count']*w,offset=off).reshape(-1,w).copy()
 mesh=g['meshes'][0];p=mesh['primitives'];v=accessor(p[0]['attributes']['POSITION'])
 f=np.concatenate([accessor(x['indices']).astype('int32').reshape(-1,3) for x in p])
 return {'json':g,'mesh':mesh,'v':v,'f':f,'accessor':accessor,'sha':hashlib.sha256(raw).hexdigest()}
def pct(a):
 return {str(q):float(np.percentile(a,q)) for q in [0,25,50,75,90,95,99,99.9,100]}
def edges(v,f):
 t=v[f]
 return np.stack([np.linalg.norm(t[:,1]-t[:,0],axis=1),np.linalg.norm(t[:,2]-t[:,1],axis=1),np.linalg.norm(t[:,0]-t[:,2],axis=1)],axis=1)
a,b=[parse(p) for p in paths]
assert a['v'].shape==b['v'].shape and np.array_equal(a['f'],b['f'])
v=a['v'];w=b['v'];f=a['f']
e1=edges(v,f);e2=edges(w,f)
ratios=e2/np.maximum(e1,1e-6)
out={'v1_sha':a['sha'],'v2_sha':b['sha'],'vertex_count':len(v),'triangles':len(f),'same_triangle_indices':True,'v1_xyz_bounds':[v.min(axis=0).tolist(),v.max(axis=0).tolist()],'v2_xyz_bounds':[w.min(axis=0).tolist(),w.max(axis=0).tolist()],
 'vertex_displacement_m':pct(np.linalg.norm(w-v,axis=1)),'v1_edge_length_m':pct(e1.ravel()),'v2_edge_length_m':pct(e2.ravel()),'edge_stretch_factor_v2_over_v1':pct(ratios.ravel()),'edges_stretched_over_2x':int((ratios>2).sum()),'edges_stretched_over_5x':int((ratios>5).sum()),'edges_stretched_over_10x':int((ratios>10).sum()),'edges_over_0_15m_v2':int((e2>.15).sum()),
 'v2_morphs':b['mesh'].get('extras',{}).get('dadG9BodyV1',{}),
 'materials':[{'name':m.get('name',''),'baseColorTexture':m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')} for m in b['json']['materials']],
 'mesh_skin_attributes':{k:b['json']['accessors'][u].get('count') for k,u in b['mesh']['primitives'][0]['attributes'].items()},'skins_count':len(b['json'].get('skins',[])), 'skin_joints_count':len(b['json']['skins'][0]['joints'])}
# Mark vertex anomalies based on local connectivity, count broken per side
for name,mask in [('left',v[:,0]<0),('right',v[:,0]>=0)]:
 ix=np.where(mask)[0]
 out[name+'_vertex_displacement_m']=pct(np.linalg.norm(w[ix]-v[ix],axis=1))
 tri_mask=np.all(mask[f],axis=1)
 out[name+'_edges_over_15cm_v2']=int((e2[tri_mask]>.15).sum())
 out[name+'_v2_edge_p99_m']=float(np.percentile(e2[tri_mask],99)) if tri_mask.any() else None
bad=(ratios>5).any(axis=1)
out['bad_triangle_centroids']=[x.tolist() for x in w[f[bad]].mean(axis=1)[:30]]
Path('/tmp/dadqa/report.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2),flush=True)
