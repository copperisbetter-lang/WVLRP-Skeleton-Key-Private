#!/usr/bin/env python3
"""Measure ACTUAL scanned neck cross-sectional loops vs native G9 upper open arcs.
No mesh editing. This selects by measured topology, not guessed cut height."""
from pathlib import Path
import json,hashlib,datetime,numpy as np,trimesh
from scipy.spatial import cKDTree
src=Path('/tmp/cecil1/source/Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
sc=trimesh.load(src,force='scene',process=False);scan=sc.geometry['Mesh_0']
def border_stats(mesh):
 v=np.asarray(mesh.vertices);f=np.asarray(mesh.faces)
 q,inv=np.unique(np.round(v,6),axis=0,return_inverse=True)
 faces=inv[f];ee=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1)
 ed,n=np.unique(ee,axis=0,return_counts=True);boundary=ed[n==1]
 adj={}
 for a,b in boundary:
  a=int(a);b=int(b);adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
 seen=set();loops=[]
 for seed in adj:
  if seed in seen:continue
  st=[seed];seen.add(seed);component=[]
  while st:
   a=st.pop();component.append(a)
   for b in adj[a]:
    if b not in seen:seen.add(b);st.append(b)
  p=q[component]
  loops.append(dict(vertices=len(component),closed=all(len(adj[i])==2 for i in component),bounds=np.asarray([p.min(0),p.max(0)]).round(6).tolist(),center=p.mean(0).round(6).tolist()))
 return sorted(loops,key=lambda c:-c['vertices'])
donor={}
for name,mesh in sc.geometry.items():
 if name=='Mesh_0':continue
 b=border_stats(mesh)
 donor[name]=b[:10]
print('DONOR_TRUE_BOUNDARY',json.dumps(donor),flush=True)
# Calculate physical 3D intersection of real scan mesh with y = plane, with actual triangle pairs.
v=np.asarray(scan.vertices);f=np.asarray(scan.faces);tri=v[f]
def section(y):
 seg=[]
 for t in tri:
  ds=t[:,1]-y
  if np.all(ds>=0) or np.all(ds<=0):continue
  pt=[]
  for i,j in [(0,1),(1,2),(2,0)]:
   if ds[i]*ds[j]<0:
    u=-ds[i]/(ds[j]-ds[i])
    pt.append(t[i]*(1-u)+t[j]*u)
  if len(pt)==2 and np.linalg.norm(pt[0]-pt[1])>.000001:seg.append(pt)
 if not seg:return []
 # Position weld 3D mesh-plane segments at 0.025 mm tolerance.
 p=np.asarray(seg).reshape(-1,3);unique,inv=np.unique(np.round(p,5),axis=0,return_inverse=True)
 e=inv.reshape(-1,2)
 adj={}
 for a,b in e:
  a=int(a);b=int(b)
  if a==b:continue
  adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
 seen=set();comps=[]
 for seed in adj:
  if seed in seen:continue
  st=[seed];seen.add(seed);component=[]
  while st:
   a=st.pop();component.append(a)
   for b in adj[a]:
    if b not in seen:seen.add(b);st.append(b)
  q=unique[component]
  comps.append({'vertices':len(component),'closed':all(len(adj[i])==2 for i in component),'bounds':np.asarray([q.min(0),q.max(0)]).round(6).tolist(),'center':q.mean(0).round(6).tolist()})
 return sorted(comps,key=lambda x:-x['vertices'])
# Original clean G9 real donor neck upper bounds and surface at contact (selected by source mesh name _4).
native=sc.geometry['Yan_Genuine_DAZ_Genesis9_BaseFeminine_25182v_V1_4']
nverts=np.asarray(native.vertices);npairs=np.asarray(native.faces)
neck_top=nverts[nverts[:,1]>1.520]
sections=[]
for y in np.arange(1.514,1.557,.002):
 c=section(float(y))
 viable=[x for x in c if x['vertices']>=24 and abs(x['center'][0])<.08 and -.15<x['center'][2]<.15]
 sections.append({'height_m':round(float(y),4),'components':len(c),'plausible_neck_components':len(viable),'loops':viable[:4]})
result={'checkpoint':'Cecil1_20261118_exact_source_cut_section_native_edges','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
'scan_open_edges':border_stats(scan)[:12],
'donor_actual_position_welded_boundary':donor,
'measured_scan_sections':sections,
'original_native_neck_high_vertices':len(neck_top),
'native_neck_high_bounds_m':np.asarray([neck_top.min(0),neck_top.max(0)]).round(6).tolist(),
'geometry_modified':False,
'next':'Pick only source-supported upper neck boundary matching actual source donor open arcs; neither flat fake cylinder nor overlapping curtain is acceptable.'}
file=Path('Character-Vault/Cecil-1/repair-20261118/checkpoint007_true_neck_crosssections.json')
file.write_text(json.dumps(result,indent=2))
print('SCANNED_SECTION_SUMMARY',json.dumps([{'height':x['height_m'],'all':x['components'],'plausible':x['plausible_neck_components'],'first':x['loops'][:1]} for x in sections]),flush=True)
