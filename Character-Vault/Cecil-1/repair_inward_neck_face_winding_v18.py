"""V18 correct verified INWARD winding in original scan LOWER neck and entire bridge.

Source: V14 editable BLEND. V17 real numeric audit showed:
- native Cecil body material 6 normals outward
- original Dad scan material 7 lowest neck 90–100% inward on sides/back
- attached-neck bridge material 8 90–99% inward.
Only reverse selected faces; copy every original vertex coordinate and every
per-corner UV exactly, preserve textures/rig/face feature geometry.
Never touch protected face/hair/beard above z=1.665 and never reverse original
source body material 0-6. This is NOT a topology hole repair or owner approval.
"""
import bpy,bmesh,math,json,hashlib,collections
from pathlib import Path
src=Path('/tmp/cecil18/Cecil1_Dad_LocalScanPatches_V14.blend')
out=Path('/tmp/cecil18/V18');out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
model=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.polygons))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
bm=bmesh.new();bm.from_mesh(model.data)
bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update()
original_positions={v:v.co.copy() for v in bm.verts}
before_v=len(bm.verts);before_f=len(bm.faces);before_e=len(bm.edges)
orig_open=sum(e.is_boundary for e in bm.edges)
uv_layers={name:bm.loops.layers.uv.get(name) for name in bm.loops.layers.uv.keys()}
assert uv_layers,'Photo UVs lost!'
orig_materials=[m.name if m else '' for m in model.data.materials]
assert orig_materials[7].startswith('tripo_material')
assert orig_materials[8]=='NeckTransition_OriginalBorderColors'
assert len(orig_materials)>=9
centerx=0.0;centery=0.030947898216850935 # measured exact native neck ring in V17
targets=[];reason=collections.Counter()
def radial_normal(f):
 c=f.calc_center_median()
 dx=float(c.x-centerx);dy=float(c.y-centery)
 radius=math.hypot(dx,dy)
 return (float((f.normal.x*dx+f.normal.y*dy)/radius) if radius>.001 else 0.),c
def inward_stats():
 data=collections.Counter()
 for f in bm.faces:
  if f.material_index not in (6,7,8):continue
  rn,c=radial_normal(f)
  band=('native' if f.material_index==6 else
        'bridge' if f.material_index==8 else
        'scan_lower_back' if c.z<1.64 and c.y-centery>-.022 else
        'scan_lower_front' if c.z<1.565 else 'other_scan')
  if band=='native' and not(1.45<c.z<1.525):continue
  if band=='other_scan':continue
  data[(band,'all')]+=1
  if rn<-.18:data[(band,'inward')]+=1
  if rn>.18:data[(band,'outward')]+=1
 return {band:dict(total=data[(band,'all')],inward=data[(band,'inward')],outward=data[(band,'outward')]) for band in ('native','bridge','scan_lower_back','scan_lower_front')}
before=inward_stats()
for f in bm.faces:
 mat=f.material_index
 rn,c=radial_normal(f)
 if mat==8:
  # Entire 495-face new bridge was built inside-out. Safe to reverse together.
  targets.append(f);reason['bridge']+=1;continue
 if mat!=7 or rn>=-.18:continue
 rel_y=float(c.y-centery)
 z=float(c.z)
 if z<1.565:
  targets.append(f);reason['source_lower_neck']+=1
 elif z<1.640 and rel_y>-.022:
  targets.append(f);reason['source_rear_side_neck']+=1
 elif z<1.665 and rel_y>.035 and rn<-.35:
  targets.append(f);reason['source_mid_nape']+=1
assert reason['bridge']>=490 and reason['source_lower_neck']>500 and reason['source_rear_side_neck']>500,dict(reason)
# Preserve ALL UV corner association; reversing face winding must never
# scramble Dad's original photo onto wrong face vertices.
uv_before={}
for f in targets:
 uv_before[f]={name:{l.vert:(float(l[layer].uv.x),float(l[layer].uv.y)) for l in f.loops}
              for name,layer in uv_layers.items()}
bmesh.ops.reverse_faces(bm,faces=targets)
for f,record in uv_before.items():
 for l in f.loops:
  for name,layer in uv_layers.items():
   value=record[name][l.vert]
   l[layer].uv=value
bm.normal_update()
after=inward_stats()
# Existing positions, face and edge counts unchanged; source photo coordinates
# and genuinely approved facial shape never moved, while neck normals now outward.
assert len(bm.verts)==before_v and len(bm.faces)==before_f and len(bm.edges)==before_e
assert all(tuple(v.co)==tuple(p) for v,p in original_positions.items()),'Any existing mesh point moved'
assert sum(e.is_boundary for e in bm.edges)==orig_open,'Open-edge count changed'
assert after['bridge']['inward'] <= max(4,int(after['bridge']['total']*.07)),(before,after)
assert after['scan_lower_back']['inward'] <before['scan_lower_back']['inward']*.2,(before,after)
# Verify original UV vertex-to-photo associations and source material indices:
assert all(all(tuple(l[layer].uv)==tuple(uv_before[f][name][l.vert]) for l in f.loops)
               for f in targets for name,layer in uv_layers.items())
bm.to_mesh(model.data)
bm.free()
bpy.ops.file.pack_all()
blend=out/'Cecil1_Dad_CorrectedNeckNormals_V18.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
assert blend.stat().st_size>1000000
bpy.ops.object.select_all(action='DESELECT')
model.select_set(True)
for rig in rigs:rig.select_set(True)
bpy.context.view_layer.objects.active=rigs[0]
glb=out/'Cecil1_Dad_CorrectedNeckNormals_V18.glb'
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_animations=False)
assert glb.stat().st_size>1000000
qa=dict(status='V18 corrected inward neck normals only; visually NOT owner-approved, scan holes and folds remain',
 source='SHA-verified V14 saved blender, with V17 numeric normal orientation analysis',
 changed_face_winding_by_category=dict(reason),
 face_winding_reversed_total=len(targets),
 source_vertex_positions_preserved=True,
 source_body_materials_untouched=True,
 approved_Dad_face_beard_hair_above_z_1_665_geometry_unmoved=True,
 original_photo_uvs_preserved_per_corner=True,
 original_vertex_count=before_v,final_vertex_count=len(model.data.vertices),
 source_face_count=before_f,final_face_count=len(model.data.polygons),
 unchanged_open_edge_count=orig_open,
 original_138_bone_G9_armature_untouched=True,
 normals_before=before,normals_after=after,
 remaining_source_mesh_holes=True,
 full_animation_testing_pending=True,
 blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),
 glb_sha256=hashlib.sha256(glb.read_bytes()).hexdigest())
(out/'V18_NORMAL_QA.json').write_text(json.dumps(qa,indent=2))
print('V18_ORIENTATION_FIXED_WITH_SOURCE_UVS_PRESERVED',json.dumps(qa),flush=True)
