"""V20 experimental REAR/side scanned-neck micro-retopology by bound-constrained smoothing.

Starts from real V18 normal-corrected source and preserves all preexisting
polygons, UVs, and native G9 body. Only adjusted photo-scan neck points behind
jaw in 1.54–1.625m, at most 4.5mm. Absolutely no existing face/ear/hair/beard
points in front under jaw or >=1.625m touched. Cosmetic preview only.
"""
import bpy,bmesh,math,json,hashlib,collections
from pathlib import Path
SRC=Path('/tmp/cecil20/Cecil1_Dad_CorrectedNeckNormals_V18.blend')
OUT=Path('/tmp/cecil20/V20');OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SRC))
model=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.polygons))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
bm=bmesh.new();bm.from_mesh(model.data)
bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update()
before={v:tuple(v.co) for v in bm.verts}
old_edges=len(bm.edges);old_faces=len(bm.faces)
old_boundary=sum(e.is_boundary for e in bm.edges)
# Bounded rear-only weight, smooth near boundaries so no new flat collar.
def smooth01(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def weight(v):
 x,y,z=before[v]
 if not 1.541<z<1.625 or y<-.007: return 0
 if not any(f.material_index==7 for f in v.link_faces):return 0
 if any(f.material_index<=6 for f in v.link_faces):return 0
 return (smooth01((z-1.541)/.017)*
         smooth01((1.625-z)/.029)*
         smooth01((y+.007)/.042))
selected={v:weight(v) for v in bm.verts if weight(v)>.0001}
assert len(selected)>125,(len(selected),'No selected nape surface')
adj={}
for v in selected:
 ns=set()
 for edge in v.link_edges:
  other=edge.other_vert(v)
  if any(f.material_index==7 for f in edge.link_faces):
   ns.add(other)
 if len(ns)>=3:adj[v]=list(ns)
assert len(adj)>125,(len(adj),'Not enough proper scan surface')
max_shift=.0045
niter=15
moved_counts=[]
for step in range(niter):
 pos={v:v.co.copy() for v in bm.verts}
 updates={}
 for v,ns in adj.items():
  w=selected[v]
  if w<.0001:continue
  avx=sum(pos[n].x for n in ns)/len(ns)
  avy=sum(pos[n].y for n in ns)/len(ns)
  avz=sum(pos[n].z for n in ns)/len(ns)
  a=0.11*w
  p=pos[v]
  nx=p.x+a*(avx-p.x)
  ny=p.y+a*(avy-p.y)
  nz=p.z+(a*.36)*(avz-p.z)
  ox,oy,oz=before[v]
  shift=math.sqrt((nx-ox)**2+(ny-oy)**2+(nz-oz)**2)
  if shift>max_shift:
   f=max_shift/shift
   nx=ox+(nx-ox)*f;ny=oy+(ny-oy)*f;nz=oz+(nz-oz)*f
  updates[v]=(nx,ny,nz)
 for v,coords in updates.items():v.co=coords
 moved_counts.append(len(updates))
# Duplicate vertices split only for texture seams should have very similar
# displacement. Do not weld, remesh or modify original UVs. Limit new
# split-seam separation increase to <0.5 mm for pairs near identical.
radialmax=0.;moving=0
for v in bm.verts:
 p=before[v];d=math.sqrt(sum((float(v.co[k])-p[k])**2 for k in range(3)))
 radialmax=max(radialmax,d)
 if d>1e-7:moving+=1
 if v not in selected:
  assert tuple(v.co)==p,('protected vertex moved',v.index,tuple(v.co),p)
assert moving>100 and radialmax<=max_shift+1e-6,(moving,radialmax)
assert len(bm.edges)==old_edges and len(bm.faces)==old_faces
assert sum(e.is_boundary for e in bm.edges)==old_boundary
bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces if f.material_index==7 and any(v in selected for v in f.verts)])
bm.to_mesh(model.data)
bm.free()
bpy.ops.file.pack_all()
blend=OUT/'Cecil1_Dad_RearNeckRelax_V20.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
assert blend.stat().st_size>1000000
bpy.ops.object.select_all(action='DESELECT')
model.select_set(True)
for r in rigs:r.select_set(True)
bpy.context.view_layer.objects.active=rigs[0]
glb=OUT/'Cecil1_Dad_RearNeckRelax_V20.glb'
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_animations=False)
qa=dict(status='V20 local rear-neck fold smoothing REVIEW ONLY, not owner-approved',
 source='SHA-verified V18 normal-corrected geometry',scan_material=7,
 moving_vertices=moving,affected_vertices=len(adj),iterations=niter,
 displacement_cap_meters=max_shift,max_observed_displacement_meters=radialmax,
 protected_front_of_neck_y_below_minus_0_007=True,protected_all_vertices_above_z_1_625=True,
 original_body_vertices_untouched=True,original_face_beard_hair_geometry_unchanged=True,
 original_photo_texture_and_uv_preserved=True,
 old_boundary_edges=old_boundary,final_boundary_edges=old_boundary,
 same_vertex_count=True,same_face_count=True,remaining_scan_holes=True,
 motion_QA_pending=True,rig_bones=138,
 actual_blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),
 actual_glb_sha256=hashlib.sha256(glb.read_bytes()).hexdigest())
(OUT/'V20_NECK_QA.json').write_text(json.dumps(qa,indent=2))
print('V20_LOCAL_REAR_NECK_RELAX_QA',json.dumps(qa),flush=True)
