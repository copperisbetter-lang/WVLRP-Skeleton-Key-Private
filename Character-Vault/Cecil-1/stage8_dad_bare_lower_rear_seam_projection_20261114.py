"""Stage8 PROVISIONAL *naked* geometry repair: preserve source Dad,
locally ease rough lower rear scanned neck onto native G9 anatomy.
This is a conservative first fit, NOT a topologically stitched seam and
NOT an approved character. No clothing, no head shape/UV edits.
"""
from pathlib import Path
import bpy,bmesh,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC=Path('/tmp/dad-stage8-source/Dad_G9_Stage3_Lowered_18mm_Working.blend')
OUT=Path('/tmp/dad-stage8-output');OUT.mkdir(parents=True,exist_ok=True)
SHA='fbb8c737c51309a273950ac85da6e31398057ef94e65273cba51b806548d9008'
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==SHA
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scan=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name)
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_BODY_below' in o.name)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(scan.data.vertices)==16298 and len(body.data.vertices)==20452 and len(rig.data.bones)==138
original_scan=[tuple(v.co) for v in scan.data.vertices]
original_body=[tuple(v.co) for v in body.data.vertices]
copy=scan.copy();copy.data=scan.data.copy()
bpy.context.collection.objects.link(copy)
copy.name='Dad_Original_Head_and_Neck_STAGE8_BACK_SEAM_DRAFT'
scan.hide_render=True;scan.hide_set(True)
bm=bmesh.new();bm.from_mesh(body.data)
bvh=BVHTree.FromBMesh(bm)
MODZ_LOW=1.470;MODZ_HIGH=1.545
MOD_Y_MIN=-.070;MOD_Y_FULL=0.0
TARGET_CLEARANCE=.0025
changed=[];total_dist=[]
def clamp(t):return max(0.,min(1.,t))
for idx,v in enumerate(copy.data.vertices):
 x,y,z=original_scan[idx]
 # Front face, chin, beard, throat, and everything above lower neck preserved.
 wz=clamp((MODZ_HIGH-z)/(MODZ_HIGH-MODZ_LOW))
 wy=clamp((y-MOD_Y_MIN)/(MOD_Y_FULL-MOD_Y_MIN))
 wt=wz*wy
 if wt<1e-5:continue
 hit,norm,fi,dist=bvh.find_nearest(Vector((x,y,z)))
 if hit is None or dist>0.075:continue
 # UV, triangles, weights remain EXACT; only rear/side low scan vertex XY/Z
 # position is shifted locally toward the real body surface.
 n=Vector(norm).normalized()
 target=Vector(hit)+TARGET_CLEARANCE*n
 dest=Vector((x,y,z)).lerp(target,wt)
 v.co=dest
 changed.append(idx);total_dist.append((dest-Vector((x,y,z))).length)
copy.data.update();bm.free()
assert 200 < len(changed) < 7000, 'Unexpected number of seam verts shifted; DO NOT SAVE'
max_shift=max(total_dist)
assert max_shift<0.08, 'Excessive seam deformation'
# Source mesh, face image, UVs and 138-bone rig must be completely untouched.
assert all(tuple(v.co)==pos for v,pos in zip(scan.data.vertices,original_scan))
assert all(tuple(v.co)==pos for v,pos in zip(body.data.vertices,original_body))
for i,v in enumerate(copy.data.vertices):
 x,y,z=original_scan[i]
 if z>=MODZ_HIGH or y<=MOD_Y_MIN:
  assert (v.co-Vector((x,y,z))).length<1e-7,'Protected head/face region changed'
assert len(copy.data.polygons)==len(scan.data.polygons)
assert len(copy.data.vertices)==len(scan.data.vertices)
assert [(u.name,len(u.data)) for u in copy.data.uv_layers]==[(u.name,len(u.data)) for u in scan.data.uv_layers]
qa={
 'stage':'Stage8 raw unshirted rear lower-neck geometry proximity trial',
 'source_stage3_sha256':SHA,
 'source_scan_and_G9_body_meshes_unchanged':True,
 'original_scan_vertices':len(original_scan),
 'source_G9_body_vertices':len(original_body),
 'new_scan_copy_vertices':len(copy.data.vertices),
 'scan_vertices_shifted_in_lower_back_side_only':len(changed),
 'max_shift_m':max_shift,
 'mean_shift_m':sum(total_dist)/len(total_dist),
 'modified_only_below_z_m':MODZ_HIGH,
 'unmodified_front_chin_beard_throat_y_below_m':MOD_Y_MIN,
 'original_face_and_photo_UVs_untouched':True,
 'native_DAZ_bone_count':138,
 'cloth_or_shirt_added':False,
 'mesh_physically_welded_to_body':False,
 'watertight_seam':False,
 'owner_approved':False,
 'pending':'real front/back/side/underneck visual QA; verify no floating back shelf or skin intersections',
}
p=OUT/'Dad_Stage8_Bare_Neck_Back_SeamTrial.blend'
glb=OUT/'Dad_Stage8_Bare_Neck_Back_SeamTrial.glb'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(p))
# Select only adjusted copy, original G9 body and rig, not hidden source scan.
bpy.ops.object.select_all(action='DESELECT')
scan.select_set(False)
for obj in (copy,body,rig):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(glb),use_selection=True,export_format='GLB',export_animations=False)
assert glb.stat().st_size>1000000
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
meshes=[o for o in bpy.data.objects if o.type=='MESH']
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
assert any('STAGE8_BACK_SEAM' in o.name for o in meshes),[x.name for x in meshes]
qa['independent_GLB_reimport_pass']=True
(OUT/'STAGE8_BARE_SEAM_TRIAL_QA.json').write_text(json.dumps(qa,indent=2))
print('ACTUAL_DAD_STAGE8_BARE_SEAM_WORKING_MODEL_NOT_FINAL',json.dumps(qa),flush=True)
