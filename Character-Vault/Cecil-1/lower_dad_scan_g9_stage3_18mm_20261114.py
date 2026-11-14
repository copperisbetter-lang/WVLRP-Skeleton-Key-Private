"""Dad Genesis 9: owner-requested slight DOWN placement, measured 18 mm.
Produce a new STAGE3 model without touching the saved Stage2 or either original.
This is a rigid translation of the entire original Dad scan working mesh only.
"""
import bpy,json,hashlib,math
from pathlib import Path

SOURCE=Path('/tmp/dad-g9-stage3-input/Dad_G9_Original_Shoulders_HeadReplacement_Working.blend')
ORIGINAL_SHA='84135f3aa7000920dfa7c4d4d758697fb8fc834f3a3bb4d389199d22c0827fc2'
OUT=Path('/tmp/dad-g9-stage3-out');OUT.mkdir(exist_ok=True,parents=True)
DROP_METERS=.018
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==ORIGINAL_SHA, 'Stage2 backup hash mismatch'
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
scan=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name)
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_BODY_below' in o.name)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==138
assert len(scan.data.vertices)==16298
before_scan=[tuple(v.co) for v in scan.data.vertices]
before_body=[tuple(v.co) for v in body.data.vertices]
before_polygons=len(scan.data.polygons)
before_uv=[(u.name,len(u.data)) for u in scan.data.uv_layers]
before_materials=[m.name if m else None for m in scan.data.materials]
before_weights={g.name:g.index for g in scan.vertex_groups}
# No scale, no sculpt, no rotation, no destructive neck cut, no weight or UV editing.
for vertex in scan.data.vertices:
    vertex.co.z=vertex.co.z-DROP_METERS
scan.data.update()
after_scan=[tuple(v.co) for v in scan.data.vertices]
max_coordinate_error=max(math.dist(actual,(old[0],old[1],old[2]-DROP_METERS))
                         for actual,old in zip(after_scan,before_scan))
assert max_coordinate_error<2e-7,max_coordinate_error
assert len(scan.data.polygons)==before_polygons
assert [(u.name,len(u.data)) for u in scan.data.uv_layers]==before_uv
assert [m.name if m else None for m in scan.data.materials]==before_materials
assert {g.name:g.index for g in scan.vertex_groups}==before_weights
assert all(tuple(v.co)==p for v,p in zip(body.data.vertices,before_body)), 'G9 body changed'
assert any(m and m.use_nodes and any(n.type=='TEX_IMAGE' and n.image and n.image.name=='Image_1' for n in m.node_tree.nodes) for m in scan.data.materials), 'Original photo image lost'
qa={
 'stage':'STAGE3 LOWERING 18 mm - owner request - provisional position for visual review',
 'source_blend_sha256':ORIGINAL_SHA,
 'delta_z_meters':-DROP_METERS,
 'delta_z_inches':-DROP_METERS*39.37007874,
 'source_dad_scan_vertex_count':len(before_scan),
 'stage3_dad_scan_vertex_count':len(after_scan),
 'protected_face_beard_chin_neck_shoulders':'All original working scan vertices transformed by EXACT same vertical offset only; no deformation',
 'scan_scale_change':0,'scan_rotation_change':0,
 'max_vs_exact_rigid_translation_error_m':max_coordinate_error,
 'g9_original_lower_body_unchanged':True,
 'source_scan_top_z_before_m':max(p[2] for p in before_scan),
 'source_scan_top_z_after_m':max(p[2] for p in after_scan),
 'source_scan_lower_edge_before_m':min(p[2] for p in before_scan),
 'source_scan_lower_edge_after_m':min(p[2] for p in after_scan),
 'scan_materials_untouched':True,
 'scan_uvs_and_138_bone_rig_untouched':True,
 'physical_neck_seam_stitched':False,
 'shirt_added':False,
 'animation_validated':False,
 'owner_approved':False,
 'production_deployed':False
}
(OUT/'STAGE3_LOWERED_18MM_QA.json').write_text(json.dumps(qa,indent=2))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Dad_G9_Stage3_Lowered_18mm_Working.blend'))
bpy.ops.object.select_all(action='DESELECT')
for obj in (body,scan,rig): obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(OUT/'Dad_G9_Stage3_Lowered_18mm_Working.glb'),
                          export_format='GLB',use_selection=True,export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(OUT/'Dad_G9_Stage3_Lowered_18mm_Working.glb'))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
meshes=[o for o in bpy.data.objects if o.type=='MESH']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
assert any('Dad_Original_Head' in o.name for o in meshes)
qa['independent_export_glb_reimport_138_bones']=True
(OUT/'STAGE3_LOWERED_18MM_QA.json').write_text(json.dumps(qa,indent=2))
print('STAGE3_G9_REAL_DAD_HEAD_SHOULDERS_LOWERED_18MM_CHECKPOINT',json.dumps(qa),flush=True)
