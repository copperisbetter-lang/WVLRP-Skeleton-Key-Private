"""V15: precision-weld tiny split scan boundaries in V14 at neck base only.

DO NOT remodel head, chin, beard or Cecil body; DO NOT fill broad openings.
Only merge true duplicate *scan-material boundary* vertices whose world
positions are within 0.15mm, source-image UVs agree, and existing normals
point the same way. Original protected vertices at/above z=1.565m are untouched.
Save an independent REAL Blender/GLB checkpoint; report all topology differences.
"""
import bpy,bmesh,json,hashlib,collections,math
from pathlib import Path
from mathutils.kdtree import KDTree
SRC=Path('/tmp/cecil15/Cecil1_Dad_LocalScanPatches_V14.blend')
OUT=Path('/tmp/cecil15/V15')
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SRC))
objects=[o for o in bpy.data.objects if o.type=='MESH']
model=max(objects,key=lambda o:len(o.data.polygons))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
bm=bmesh.new()
bm.from_mesh(model.data)
bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
bm.normal_update()
src_mat=7
assert model.data.materials[src_mat].name.lower().startswith('tripo')
original_vertices={v.index:tuple(v.co) for v in bm.verts}
protected={v.index:tuple(v.co) for v in bm.verts if v.co.z>=1.565-1e-8}
oldfaces=len(bm.faces)
oldverts=len(bm.verts)
before_edges=sum(e.is_boundary for e in bm.edges)
before_nonstrict=sum(not e.is_manifold and not e.is_boundary for e in bm.edges)
layer=bm.loops.layers.uv.active
assert layer is not None
def source_uv(v):
 pts=[]
 for f in v.link_faces:
  if f.material_index!=src_mat:continue
  for l in f.loops:
   if l.vert==v:pts.append((float(l[layer].uv.x),float(l[layer].uv.y)))
 return pts[0] if pts else None
def has_source_boundary(v):
 return any(e.is_boundary and any(f.material_index==src_mat for f in e.link_faces) for e in v.link_edges)
lower=1.538-1e-5;upper=1.565-1e-5
eligible=[v for v in bm.verts if lower<=v.co.z<=upper and has_source_boundary(v)]
tree=KDTree(len(eligible))
for i,v in enumerate(eligible):tree.insert(v.co,i)
tree.balance()
parent=list(range(len(eligible)))
def find(i):
 while parent[i]!=i:
  parent[i]=parent[parent[i]]
  i=parent[i]
 return i
def unite(i,j):
 a,b=find(i),find(j)
 if a!=b:parent[b]=a
matches=[];skips=collections.Counter()
for i,v in enumerate(eligible):
 uv=source_uv(v)
 if uv is None:continue
 for p,j,dist in tree.find_range(v.co,.00015):
  if j<=i:continue
  other=eligible[j]
  if other in (e.other_vert(v) for e in v.link_edges):
   skips['adjacent_edges']+=1;continue
  if any(f in other.link_faces for f in v.link_faces):
   skips['shared_face']+=1;continue
  uvb=source_uv(other)
  if uvb is None:continue
  ud=min(abs(uv[0]-uvb[0]),1-abs(uv[0]-uvb[0]))
  vd=min(abs(uv[1]-uvb[1]),1-abs(uv[1]-uvb[1]))
  if math.hypot(ud,vd)>.025:
   skips['uv_mismatch']+=1;continue
  if v.normal.dot(other.normal)<.60:
   skips['normal_mismatch']+=1;continue
  matches.append((i,j,float(dist)))
  unite(i,j)
groups=collections.defaultdict(list)
for i,v in enumerate(eligible):
 groups[find(i)].append(v)
targetmap={}
group_sizes=[]
for group in groups.values():
 if len(group)<2:continue
 if len(group)>4:
  skips['cluster_too_large']+=1;continue
 # Vertices are near-identical, but preserve representative's exact original location.
 primary=max(group,key=lambda v:len(v.link_faces))
 for v in group:
  if v is not primary:targetmap[v]=primary
 group_sizes.append(len(group))
assert len(targetmap)>=3,('No conservative split-vertex weld possible',len(matches),dict(skips))
assert max(math.dist(original_vertices[s.index],original_vertices[t.index]) for s,t in targetmap.items())<=.0001501
print('V15_SAFE_WELD_PLAN',json.dumps(dict(boundaryEligible=len(eligible),nearUVNormalPairs=len(matches),
 plannedMerges=len(targetmap),groupSizes=collections.Counter(group_sizes),skipped=dict(skips))),flush=True)
bmesh.ops.weld_verts(bm,targetmap=targetmap)
bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
assert all(tuple(v.co)==original_vertices[v.index] for v in bm.verts if v.index in original_vertices and original_vertices[v.index][2]>=1.565-1e-8), 'Protected source face/beard coordinate altered'
after_edges=sum(e.is_boundary for e in bm.edges)
after_nonstrict=sum(not e.is_manifold and not e.is_boundary for e in bm.edges)
degenerate=sum(f.calc_area()<1e-11 for f in bm.faces)
assert after_edges<=before_edges,('more open edges than before',before_edges,after_edges)
assert after_nonstrict<=before_nonstrict,('created nonmanifold edge',before_nonstrict,after_nonstrict)
assert degenerate==0,('degenerate triangles introduced',degenerate)
assert oldfaces==len(bm.faces),'face count changed, unexpected for precision weld'
assert len(bm.verts)<oldverts
bm.to_mesh(model.data)
bm.free()
bpy.ops.file.pack_all()
blend=OUT/'Cecil1_Dad_PrecisionNeckSeams_V15.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
assert blend.stat().st_size>1_000_000
bpy.ops.object.select_all(action='DESELECT')
model.select_set(True)
for a in rigs:a.select_set(True)
bpy.context.view_layer.objects.active=rigs[0]
glb=OUT/'Cecil1_Dad_PrecisionNeckSeams_V15.glb'
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_animations=False)
assert glb.stat().st_size>1_000_000
qa=dict(status='V15 restricted split-vertex weld diagnostic CANDIDATE; NOT owner approved',
 source='V14 real Blender SHA-verified in CI',
 original_approved_head_unedited=True,cecil_original_body_unedited=True,
 face_beard_hair_vertices_at_or_above_1_565_exactly_preserved=True,
 modification='tiny scan boundary vertex weld <=0.15mm, no direct face remodeling or large hole cap',
 eligible_source_neck_boundary_vertices=len(eligible),candidate_pair_count=len(matches),
 welded_vertex_count=len(targetmap),group_sizes=group_sizes,
 original_all_mesh_vertices=oldverts,after_all_mesh_vertices=len(model.data.vertices),
 boundary_before=before_edges,boundary_after=after_edges,
 nonmanifold_nonboundary_before=before_nonstrict,after_nonstrict=after_nonstrict,
 old_faces=oldfaces,new_faces=len(model.data.polygons),
 still_nonwatertight=after_edges>0,major_323_edge_hole_not_capped=True,
 visible_appearance_still_requires_closeup_review=True,
 additional_motion_QA_pending=True,rig_bones=138,
 blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),
 glb_sha256=hashlib.sha256(glb.read_bytes()).hexdigest())
(OUT/'V15_WELD_QA.json').write_text(json.dumps(qa,indent=2))
print('V15_PRECISION_NECK_WELD_MODEL_CHECKPOINT',json.dumps(qa),flush=True)
