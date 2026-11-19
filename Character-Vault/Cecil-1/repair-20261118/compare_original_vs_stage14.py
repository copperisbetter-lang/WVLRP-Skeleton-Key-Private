#!/usr/bin/env python3
"""Source-vs-Stage14 forensic mesh audit; no meshes modified."""
import numpy as np,trimesh,json,sys,datetime,hashlib,collections
from scipy.spatial import cKDTree
from pathlib import Path
original,stage,out=map(Path,sys.argv[1:4])
a=trimesh.load(original,force='scene',process=False)
b=trimesh.load(stage,force='scene',process=False)
h=b.geometry['Mesh_0']
source=[(name,m) for name,m in a.geometry.items()]
def mesh_info(name,m):
 p=np.asarray(m.vertices)
 return {'name':name,'vertices':len(p),'faces':len(m.faces),'bounds_m':np.asarray(m.bounds).round(6).tolist(),
         'center_m':p.mean(axis=0).round(6).tolist(),'unique_positions_6dp':len(np.unique(np.round(p,6),axis=0))}
p=np.asarray(h.vertices);source_all=np.vstack([m.vertices for name,m in source])
kd=cKDTree(source_all)
d,idx=kd.query(p)
# Inspect whether Stage14 takes an original subset within compatible coordinate space.
original_nn=cKDTree(p)
di,_=original_nn.query(source_all)
res={'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
     'original_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),
     'stage14_sha256':hashlib.sha256(stage.read_bytes()).hexdigest(),
     'original_all_parts':[mesh_info(n,m) for n,m in source],
     'combined_stage14_head':mesh_info('Mesh_0',h),
     'stage14_to_original_vertex_distances_mm':{n:float(v*1000) for n,v in zip(['median','p95','max'],np.percentile(d,[50,95,100]))},
     'original_to_stage14_vertex_distances_mm':{n:float(v*1000) for n,v in zip(['median','p95','max'],np.percentile(di,[50,95,100]))},
     'stage14_vertices_exactly_in_original_1micron':int(np.sum(d<.000001)),
     'original_vertices_exactly_in_stage14_1micron':int(np.sum(di<.000001)),
     'stage14_y_slices':{},'original_y_slices':{},
     'geometry_modified':False,'conclusion':'Not derived from counts alone; establish actual common-coordinate preservation of authentic shoulder cap before editing.'}
for label,pts in [('stage14_y_slices',p),('original_y_slices',source_all)]:
 for lo,hi in [(1.45,1.48),(1.48,1.50),(1.50,1.52),(1.52,1.55),(1.55,1.62),(1.62,1.8)]:
  s=pts[(pts[:,1]>=lo)&(pts[:,1]<hi)]
  res[label][f'{lo:.2f}-{hi:.2f}']={'count':len(s),'x_bounds':np.round([s[:,0].min(),s[:,0].max()],6).tolist() if len(s) else None,'z_bounds':np.round([s[:,2].min(),s[:,2].max()],6).tolist() if len(s) else None}
# Test whether raw original vertices correspond by original vertex ordering after a single affine transform.
q=source_all[:min(len(source_all),len(p))]
t=p[:len(q)]
A=np.column_stack([q,np.ones(len(q))])
M,_,_,_=np.linalg.lstsq(A,t,rcond=None)
fit=A@M
errors=np.linalg.norm(fit-t,axis=1)
res['vertex_index_affine_fit']={'matrix_local_to_stage14':M.round(9).tolist(),
  'median_residual_mm':float(np.median(errors)*1000),'p95_residual_mm':float(np.percentile(errors,95)*1000),
  'max_residual_mm':float(errors.max()*1000),'same_vertex_order_supported':bool(np.percentile(errors,95)<.00002)}
res['raw_first_vertices']=np.asarray(source_all[:6]).round(7).tolist()
res['stage14_first_vertices']=np.asarray(p[:6]).round(7).tolist()
out.write_text(json.dumps(res,indent=2))
print('ORIGINAL_HEAD_STAGE14_FORENSIC',json.dumps({'sources':res['original_all_parts'],'stage14':res['combined_stage14_head'],'matched_stage14_vertices':res['stage14_vertices_exactly_in_original_1micron'],'nearest_mm':res['stage14_to_original_vertex_distances_mm']}))
