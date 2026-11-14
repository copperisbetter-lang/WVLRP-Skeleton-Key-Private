"""Dad + original scanned shoulder shell to unmodified DAZ G9: measurement-first stage.
No cutting or bridge/fill; never overwrite two source GLBs.
Partial diagnostic, NOT approved wearable game character.
"""
import bpy, json, math, hashlib
from pathlib import Path
from mathutils import Matrix
OUT=Path('/tmp/dad-g9-shoulder-stage'); OUT.mkdir(exist_ok=True)
BODY=Path('/tmp/Cecil_1_Genesis9_Clean_Male.glb')
HEAD=Path('Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb')
EXPECTED_BODY='2a395e5679a0ec1614c3be9f1f3772457b61a64949921b128994203893ab8687'
EXPECTED_HEAD='9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3'
for f,expected in [(BODY,EXPECTED_BODY),(HEAD,EXPECTED_HEAD)]:
    assert hashlib.sha256(f.read_bytes()).hexdigest()==expected, ('SOURCE HASH MISMATCH',str(f))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(BODY))
body=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==138, 'Not native G9'
for n in ('DAZ_G9_head','DAZ_G9_neck1','DAZ_G9_neck2'):
    assert n in rig.data.bones,n
# Preserve body intact. Remove secondary imported G9 details ONLY from diagnostic scene,
# not the parent mesh or source body binary.
for o in list(bpy.data.objects):
    if o not in (body,rig): bpy.data.objects.remove(o,do_unlink=True)
body.name='G9_Cecil1_Body_Uncut_SourceGeometry'
rig.name='DAZ_Genesis9_Original_138_Bones'
original_body=[tuple(v.co) for v in body.data.vertices]
body_top=max(v[2] for v in original_body)
head_rest_z=float(rig.data.bones['DAZ_G9_head'].head_local.z)
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
new=set(bpy.data.objects)-before
scan=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.vertices))
# Remove imported scan's separate 23-bone armature from working scene only.
scan.parent=None
scan.matrix_world=Matrix.Identity(4)
scan.modifiers.clear()
scan.vertex_groups.clear()
for o in list(new):
    if o!=scan: bpy.data.objects.remove(o,do_unlink=True)
scan.name='Dad_Original_Head_Neck_AND_Shoulders_Uncut'
source_coords=[tuple(v.co) for v in scan.data.vertices]
n_original=len(source_coords)
assert n_original>=16000
src_top=max(p[2] for p in source_coords);src_low=min(p[2] for p in source_coords)
src_upper=[p for p in source_coords if p[2]>src_low+.60*(src_top-src_low)]
dst_upper=[p for p in original_body if p[2]>head_rest_z]
assert len(src_upper)>100 and len(dst_upper)>100
sw=max(p[1] for p in src_upper)-min(p[1] for p in src_upper)
dw=max(p[0] for p in dst_upper)-min(p[0] for p in dst_upper)
scale=dw/sw
assert .20<scale<.65,scale
src_center=(max(p[1] for p in src_upper)+min(p[1] for p in src_upper))/2
src_depth=(max(p[0] for p in src_upper)+min(p[0] for p in src_upper))/2
dst_depth=(max(p[1] for p in dst_upper)+min(p[1] for p in dst_upper))/2
offset_z=body_top-src_top*scale
# Single similarity transform on a WORKING COPY. No changes to face, beard,
# hair, chin, throat, lower scanned shoulders, or topology.
for v,(x,y,z) in zip(scan.data.vertices,source_coords):
    v.co=((y-src_center)*scale,-(x-src_depth)*scale+dst_depth,z*scale+offset_z)
assert len(scan.data.vertices)==n_original
assert all(tuple(v.co)==p for v,p in zip(body.data.vertices,original_body))
# QA uniform transform: protected geometry is unchanged apart from similarity mapping.
max_err=max(math.dist(tuple(v.co),((p[1]-src_center)*scale,-(p[0]-src_depth)*scale+dst_depth,p[2]*scale+offset_z))
            for v,p in zip(scan.data.vertices,source_coords))
assert max_err<1e-5,max_err
lower_shell=[p for p in source_coords if p[2]<src_low+.25*(src_top-src_low)]
assert len(lower_shell)>150,'Expected actual scanned lower neck and shoulder shell'
# Avoid the previous COLOR_0 darkening imported photographic texture.
removed_colors=[a.name for a in scan.data.color_attributes]
for a in list(scan.data.color_attributes): scan.data.color_attributes.remove(a)
# Provisional binding for diagnostic pose ONLY: preserve geometry and G9 native rig.
# The scanned shoulders have not received individually verified clavicle/arm weights.
headg=scan.vertex_groups.new(name='DAZ_G9_head')
n2=scan.vertex_groups.new(name='DAZ_G9_neck2')
n1=scan.vertex_groups.new(name='DAZ_G9_neck1')
mapped_low=src_low*scale+offset_z
mapped_top=src_top*scale+offset_z
for v in scan.data.vertices:
    z=float(v.co.z)
    # Provisional smooth 3-weight field; NOT final functional shoulder skinning.
    head_w=max(0.,min(1.,(z-1.56)/.105))
    low_w=max(0.,min(1.,(1.555-z)/.080))*(1.-head_w)
    neck_w=max(0.,1.-head_w-low_w)
    entries=((headg,head_w),(n2,neck_w),(n1,low_w))
    for grp,w in entries:
        if w>1e-8: grp.add([v.index],w,'REPLACE')
mod=scan.modifiers.new('Provisional_G9_Scan_Binding_NOT_FINAL','ARMATURE')
mod.object=rig;scan.parent=rig
scan_bottom=min(v.co.z for v in scan.data.vertices)
scan_bounds={
  'x':[min(v.co.x for v in scan.data.vertices),max(v.co.x for v in scan.data.vertices)],
  'y':[min(v.co.y for v in scan.data.vertices),max(v.co.y for v in scan.data.vertices)],
  'z':[scan_bottom,max(v.co.z for v in scan.data.vertices)]}
body_bounds={
  'x':[min(v.co.x for v in body.data.vertices),max(v.co.x for v in body.data.vertices)],
  'y':[min(v.co.y for v in body.data.vertices),max(v.co.y for v in body.data.vertices)],
  'z':[min(v.co.z for v in body.data.vertices),body_top]}
qa={
 'stage':'MEASURED NONDESTRUCTIVE OVERLAY / PROVISIONAL RIG / NOT A COMPLETED GRAFT',
 'body_source_sha256':EXPECTED_BODY,'head_source_sha256':EXPECTED_HEAD,
 'body_geometry_unchanged':True,'g9_head_not_cut':True,
 'scanned_lower_neck_and_shoulders_retained':True,
 'scan_source_vertex_count':n_original,'scan_staged_vertex_count':len(scan.data.vertices),
 'original_lower_quarter_scan_vertices_preserved':len(lower_shell),
 'head_similarity_transform_only':True,'max_coordinate_transform_error_m':max_err,
 'uniform_scale':scale,'source_head_top_z':src_top,'translation_reference_z':offset_z,
 'native_g9_rig_bones':len(rig.data.bones),'mapped_scan_z_bounds':scan_bounds,
 'g9_body_bounds':body_bounds,'g9_neck1_z':float(rig.data.bones['DAZ_G9_neck1'].head_local.z),
 'g9_neck2_z':float(rig.data.bones['DAZ_G9_neck2'].head_local.z),
 'g9_head_z':head_rest_z,'scan_vertex_color_layers_removed_on_work_copy':removed_colors,
 'potential_body_scan_overlap':'PENDING VISUAL REVIEW: both whole geometries intentionally coexist',
 'neck_joint_finished':False,'shoulder_skinning_finished':False,
 'button_up_shirt_present':False,'seated_fishing_test_passed':False,
 'owner_approval':False,'production_deployed':False
}
(OUT/'FIT_AND_SHOULDER_MEASUREMENTS.json').write_text(json.dumps(qa,indent=2))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Dad_G9_Uncut_Head_Shoulders_Prefit.blend'))
# Save true 3D diagnostic for independent import; expect G9 face overlaps.
bpy.ops.object.select_all(action='DESELECT')
for o in [body,scan,rig]:o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(OUT/'Dad_G9_Uncut_Head_Shoulders_DIAGNOSTIC.glb'),export_format='GLB',use_selection=True,export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(OUT/'Dad_G9_Uncut_Head_Shoulders_DIAGNOSTIC.glb'))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
meshes=[o for o in bpy.data.objects if o.type=='MESH']
assert len(rigs)==1 and len(rigs[0].data.bones)==138,[(o.name,len(o.data.bones)) for o in rigs]
assert any('Dad_Original_Head' in o.name for o in meshes),[o.name for o in meshes]
qa['diagnostic_glb_reimport_138_bone_rig']=True
qa['diagnostic_glb_scan_mesh_present']=True
(OUT/'FIT_AND_SHOULDER_MEASUREMENTS.json').write_text(json.dumps(qa,indent=2))
print('DAD_G9_UNCUT_SHOULDER_REGISTRATION_SAVED',json.dumps(qa),flush=True)
