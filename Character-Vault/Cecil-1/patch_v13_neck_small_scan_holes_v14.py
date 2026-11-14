"""V14 controlled LOCAL scan-hole patches, NO vertex reshape and NO mask surgery.

Use the V13 saved Blender source as immutable input. Only fill small CLOSED
edge loops in 1.538-1.665 m neck/underbeard area with original photo material.
Never cap the major 323-edge neck opening: its size requires manual retopology.
No source vertex moved; no body geometry moved.
"""
import bpy,bmesh,collections,json,math,hashlib
from pathlib import Path
SRC=Path('/tmp/cecil14/Cecil1_Dad_ProportionalNeck_V13.blend')
OUT=Path('/tmp/cecil14/V14')
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SRC))
obj=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda q:len(q.data.polygons))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
bm=bmesh.new();bm.from_mesh(obj.data)
bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
origverts={v.index:tuple(v.co) for v in bm.verts}
origface=len(bm.faces)
boundary=[e for e in bm.edges if e.is_boundary]
before=len(boundary)
adj=collections.defaultdict(set)
for e in boundary:
 v1,v2=e.verts
 adj[v1].add(v2);adj[v2].add(v1)
seen=set();components=[]
for seed in list(adj):
 if seed in seen:continue
 work=[seed];seen.add(seed);vv=[]
 while work:
  v=work.pop();vv.append(v)
  for n in adj[v]:
   if n not in seen:seen.add(n);work.append(n)
 compset=set(vv)
 egroup=[e for e in boundary if e.verts[0] in compset and e.verts[1] in compset]
 components.append((vv,egroup))
uv_layer=bm.loops.layers.uv.active
assert uv_layer is not None
matched=[];skipped=[];created=[]
scan_material=7
assert obj.data.materials[scan_material].name.lower().startswith('tripo')
def uv_for_original_scan(v):
 found=[]
 for f in v.link_faces:
  if f.material_index!=scan_material:continue
  for loop in f.loops:
   if loop.vert==v:found.append(tuple(loop[uv_layer].uv))
 if not found:
  for f in v.link_faces:
   for loop in f.loops:
    if loop.vert==v:found.append(tuple(loop[uv_layer].uv))
 return found[0] if found else (0.,0.)
for vs,edges in components:
 if not all(len(adj[v])==2 for v in vs):
  skipped.append(('notCycle',len(edges)));continue
 n=len(edges)
 zs=[float(v.co.z) for v in vs]
 xs=[float(v.co.x) for v in vs]
 ys=[float(v.co.y) for v in vs]
 diag=math.sqrt((max(xs)-min(xs))**2+(max(ys)-min(ys))**2+(max(zs)-min(zs))**2)
 perimeter=sum(e.calc_length() for e in edges)
 mats=collections.Counter(f.material_index for e in edges for f in e.link_faces)
 # PROTECT all original face/beard/hair geometry. Add faces only at small
 # localized missing surfaces near native neck, and NEVER cap the main hole.
 if not(3<=n<=100 and min(zs)>=1.538-1e-4 and max(zs)<=1.665 and diag<.105 and perimeter<.24):
  skipped.append(('sizeOrZ',n));continue
 if mats[scan_material] < int(.85*n):
  skipped.append(('notScan',n));continue
 orig_uv={v:uv_for_original_scan(v) for v in vs}
 try:
  res=bmesh.ops.holes_fill(bm,edges=edges,sides=0)
  filled=res.get('faces',[])
  if not filled:
   skipped.append(('noFill',n));continue
  tri=bmesh.ops.triangulate(bm,faces=filled,quad_method='BEAUTY',ngon_method='BEAUTY')
  tris=tri.get('faces',[]) or filled
  for f in tris:
   f.material_index=scan_material
   f.smooth=True
   for l in f.loops:l[uv_layer].uv=orig_uv.get(l.vert,(0,0))
   created.append(f)
  matched.append(dict(boundaryEdges=n,diameter=round(diag,4),perimeter=round(perimeter,4),newTriangles=len(tris),
     zRange=[round(min(zs),4),round(max(zs),4)],
     yRange=[round(min(ys),4),round(max(ys),4)]))
 except Exception as exc:
  skipped.append(('fillFailed:'+str(exc)[:80],n))
# Only new patch faces normals are recalculated, never remesh Dad facial surfaces.
if created:bmesh.ops.recalc_face_normals(bm,faces=created)
after=sum(e.is_boundary for e in bm.edges)
assert after<before,(before,after)
assert len(matched)>=3,('No meaningful local repair; stop rather than publish',len(matched))
assert len(created)>=10
# Exact coordinate equivalence, including facial hair, skull, G9 shoulders and torso.
assert all(tuple(v.co)==origverts[v.index] for v in bm.verts if v.index in origverts)
bm.verts.index_update();bm.faces.index_update()
bm.to_mesh(obj.data);bm.free()
assert len(obj.data.vertices)>=len(origverts)
bpy.ops.file.pack_all()
blend=OUT/'Cecil1_Dad_LocalScanPatches_V14.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
assert blend.stat().st_size>1_000_000
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
for a in rigs:a.select_set(True)
bpy.context.view_layer.objects.active=rigs[0]
glb=OUT/'Cecil1_Dad_LocalScanPatches_V14.glb'
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_animations=False)
assert glb.stat().st_size>1_000_000
qa=dict(status='V14 CONSERVATIVE PATCH REVIEW. Owner appearance NOT approved',
 source='V13 real editable Blender exact SHA checked in CI',
 original_vertices_untouched=True,original_face_beard_unmodified=True,cecil_body_unmodified=True,
 source_boundary_edges_before=before,source_boundary_edges_after=after,
 scan_holes_patched=len(matched),added_patch_triangles=len(created),
 patch_parameters=dict(maxComponentEdges=100,maxSpanMeters=.105,maxPerimeterMeters=.24,maxZ=1.665),
 loops_patched=matched,loops_skipped=dict(collections.Counter(s[0] for s in skipped)),
 major_323_edge_hole_intentionally_not_filled=True,
 nonWatertight=after>0,rig_bones=len(rigs[0].data.bones),
 blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),
 glb_sha256=hashlib.sha256(glb.read_bytes()).hexdigest())
(OUT/'V14_PATCH_QA.json').write_text(json.dumps(qa,indent=2))
print('V14_LOCAL_SCAN_HOLES_PATCHED',json.dumps({k:qa[k] for k in
 ['source_boundary_edges_before','source_boundary_edges_after','scan_holes_patched','added_patch_triangles',
 'original_vertices_untouched','major_323_edge_hole_intentionally_not_filled']}),flush=True)
print('V14_HOLES_DETAILS',json.dumps(matched),flush=True)
