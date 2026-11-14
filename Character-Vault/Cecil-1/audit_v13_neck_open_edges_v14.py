"""Audit ACTUAL V13 Blender topology around the chin, nape and neck.

No mesh mutations, exports or sculpting. Diagnostic-only, owner original
head and Cecil pristine body remain untouched.
"""
import bpy,bmesh,collections,json,math
from pathlib import Path
from mathutils.kdtree import KDTree
inp=Path('/tmp/cecil-audit/Cecil1_Dad_ProportionalNeck_V13.blend')
out=Path('/tmp/cecil-audit/V13_NECK_TOPOLOGY_DIAGNOSTIC.json')
bpy.ops.wm.open_mainfile(filepath=str(inp))
meshes=[obj for obj in bpy.data.objects if obj.type=='MESH']
obj=max(meshes,key=lambda o:len(o.data.polygons))
bm=bmesh.new();bm.from_mesh(obj.data)
bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
slices=[(-10,1.5287),(1.5287,1.538),(1.538,1.55),(1.55,1.565),(1.565,1.58),(1.58,1.605),(1.605,1.64),(1.64,10)]
def summary_edges(edges):
 vals=[(sum(v.co.z for v in e.verts)/2) for e in edges]
 return len(edges),round(sum(vals)/len(vals),5) if vals else None
boundary=[e for e in bm.edges if e.is_boundary]
loose=[e for e in bm.edges if e.is_wire]
nonmanifold=[e for e in bm.edges if not e.is_manifold]
b_v=set(v for e in boundary for v in e.verts)
adj=collections.defaultdict(set)
for e in boundary:
 a,b=e.verts
 adj[a].add(b);adj[b].add(a)
seen=set();comps=[]
for seed in b_v:
 if seed in seen:continue
 todo=[seed];seen.add(seed);vs=[]
 while todo:
  v=todo.pop();vs.append(v)
  for u in adj[v]:
   if u not in seen:seen.add(u);todo.append(u)
 pts=[tuple(map(float,v.co)) for v in vs]
 edgesn=sum(len(adj[v]) for v in vs)//2
 bands=collections.Counter(round(v.co.z/.01)*.01 for v in vs)
 comps.append(dict(vertices=len(vs),edges=edgesn,
  zMin=round(min(p[2] for p in pts),5),zMax=round(max(p[2] for p in pts),5),
  xMin=round(min(p[0] for p in pts),5),xMax=round(max(p[0] for p in pts),5),
  yMin=round(min(p[1] for p in pts),5),yMax=round(max(p[1] for p in pts),5),
  averageZ=round(sum(p[2] for p in pts)/len(pts),5),
  cycles=all(len(adj[v])==2 for v in vs),
  edgeDegreeHistogram=dict(collections.Counter(len(adj[v]) for v in vs)),
  topZbands=bands.most_common(6)))
comps.sort(key=lambda c:c['edges'],reverse=True)
stats=[]
for low,high in slices:
 edges=[e for e in boundary if any(low<=v.co.z<high for v in e.verts)]
 faces=[f for f in bm.faces if any(low<=v.co.z<high for v in f.verts)]
 areaSmall=sum(f.calc_area()<1e-10 for f in faces)
 stats.append(dict(zRange=[low,high],boundaryEdges=len(edges),facesTouchingBand=len(faces),facesNearZeroArea=areaSmall,
   boundaryLengthMeters=round(sum(e.calc_length() for e in edges),3)))
# Count radius/scale of material edges on neck and inspect class of damaged
# triangles; identify which material slot belongs to native neck vs scan.
neck_faces=[f for f in bm.faces if min(v.co.z for v in f.verts)<1.59 and max(v.co.z for v in f.verts)>1.52]
materialCounts=collections.Counter(f.material_index for f in neck_faces)
maxEdge=[]
for f in neck_faces:
 lengths=sorted(e.calc_length() for e in f.edges)
 if not lengths or lengths[0]<1e-10:continue
 if lengths[-1]>0.015 or lengths[-1]/lengths[0]>20:
  maxEdge.append(dict(face=f.index,mat=f.material_index,z=round(sum(v.co.z for v in f.verts)/len(f.verts),4),
   maxLength=round(lengths[-1],5),minLength=round(lengths[0],6),ratio=round(lengths[-1]/lengths[0],2)))
maxEdge.sort(key=lambda q:q['ratio'],reverse=True)
# Nearest *nonincident* scanned boundary points within 0.0005 / .002 /
# .005 meter help distinguish stitchable cracks from true missing faces.
bandpoints=[v for v in b_v if 1.50<v.co.z<1.62]
tree=KDTree(len(bandpoints))
for i,v in enumerate(bandpoints):tree.insert(v.co,i)
tree.balance()
nearest=[]
for i,v in enumerate(bandpoints):
 close=[]
 for co,j,dist in tree.find_range(v.co,.007):
  if i==j or bandpoints[j] in adj[v]:continue
  close.append(dist)
 if close:nearest.append(min(close))
nearStats={str(limit):sum(v<=limit for v in nearest) for limit in [.0001,.0005,.001,.002,.005]}
report=dict(status='DIAGNOSTIC ONLY: NO MESH MODIFIED',objectName=obj.name,
 meshes=[dict(name=m.name,vertices=len(m.data.vertices),faces=len(m.data.polygons)) for m in meshes],
 vertices=len(bm.verts),edges=len(bm.edges),faces=len(bm.faces),
 boundaryEdges=len(boundary),looseEdges=len(loose),nonmanifoldEdges=len(nonmanifold),
 boundaryComponentsTotal=len(comps),componentsTop30=comps[:30],
 boundaryByHeight=stats,faceMaterialsAtNeck=dict(materialCounts),
 materialNames=[m.name for m in obj.data.materials],
 neckSuspiciousFacesTop30=maxEdge[:30],suspiciousNeckFacesTotal=len(maxEdge),
 bandBoundaryVertices=len(bandpoints),nonIncidentNearestBoundaryDistancesMeters=nearStats,
 sourceScanHolesAccepted=False,ownerApproved=False,
 note='Use component Z and face material to isolate only defects near neck; never global remesh face/beard.')
out.write_text(json.dumps(report,indent=2))
print('DAD_V13_ACTUAL_BOUNDARY_COMPONENTS',len(comps),'BY_Z',json.dumps(stats),flush=True)
print('DAD_V13_NECK_DIAGNOSTIC_TOP_COMPONENTS',json.dumps(comps[:12]),flush=True)
print('DAD_V13_NECK_MATERIALS',json.dumps(dict(materialCounts)),flush=True)
print('DAD_V13_GAP_PROXIMITY',json.dumps(nearStats),flush=True)
print('DAD_V13_DIAGNOSTIC_SAVED',out.stat().st_size,flush=True)
bm.free()
