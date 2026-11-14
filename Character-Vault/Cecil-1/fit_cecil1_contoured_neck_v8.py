import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector, Matrix
out=Path('/tmp/cecil-out');out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/tmp/Cecil_1_Genesis9_Clean_Male.glb')
body=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for o in list(bpy.data.objects):
 if o not in (body,rig):bpy.data.objects.remove(o,do_unlink=True)
body.name='Cecil1_OriginalBody_NeckSocketOnly';rig.name='Cecil1_Native_G9_138'
assert len(rig.data.bones)==138
original=[tuple(v.co) for v in body.data.vertices]
top=max(v[2] for v in original)
neck1=rig.data.bones['DAZ_G9_neck1'].head_local.z
neck2=rig.data.bones['DAZ_G9_neck2'].head_local.z
cut=(neck1+neck2)/2
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath='Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb')
new=set(bpy.data.objects)-before
head=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.vertices))
head.parent=None;head.matrix_world=Matrix.Identity(4);head.modifiers.clear();head.vertex_groups.clear()
for o in list(new):
 if o!=head:bpy.data.objects.remove(o,do_unlink=True)
head.name='Dad_ApprovedHead_UniformRegistration'
src=[tuple(v.co) for v in head.data.vertices]
# Source is a scanned head with shoulders, Z up, face toward +X.
# Measure upper cranium widths, apply one uniform transform only.
src_top=max(p[2] for p in src);src_low=min(p[2] for p in src)
src_upper=[p for p in src if p[2]>src_low+.60*(src_top-src_low)]
dst_upper=[p for p in original if p[2]>rig.data.bones['DAZ_G9_head'].head_local.z]
sw=max(p[1] for p in src_upper)-min(p[1] for p in src_upper)
dw=max(p[0] for p in dst_upper)-min(p[0] for p in dst_upper)
scale=dw/sw
assert .20<scale<.65,scale
src_center=(max(p[1] for p in src_upper)+min(p[1] for p in src_upper))/2
src_depth=(max(p[0] for p in src_upper)+min(p[0] for p in src_upper))/2
dst_depth=(max(p[1] for p in dst_upper)+min(p[1] for p in dst_upper))/2
offset_z=top-src_top*scale
for v in head.data.vertices:
 x,y,z=v.co;v.co=((y-src_center)*scale,-(x-src_depth)*scale+dst_depth,z*scale+offset_z)
head_before=[tuple(v.co) for v in head.data.vertices]

# V7 PROTOTYPE — NO SKIRT/BRIDGE. Preserve original source face, beard,
# and native Cecil G9 neck as overlapping independently skinned surfaces.
# A cosmetic intersection may remain; do not claim a sealed watertight neck.
# Avoid ANY new faces connecting scanned beard rim directly to G9 neck.
# V8 anatomical CONTOURED CUT (not a horizontal collar). Both surfaces
# remain independently G9-skinned: no artificial beard-to-neck triangles.
# Trim the scan HIGHER BEHIND THE EARS, but keep the genuine lower beard IN FRONT.
# Extend the untouched native Cecil neck up behind the scanned hairline.
# v.co.z is only temporarily warped while bisecting, restored exactly afterward.
front_landmark=dst_depth-0.055
back_landmark=dst_depth+0.060
assert back_landmark-front_landmark>.10
def back_weight(y):
 t=max(0.0,min(1.0,(y-front_landmark)/(back_landmark-front_landmark)))
 return t*t*(3.0-2.0*t)
def contoured_cut(obj,base,back_raise,keep_upper):
 bm=bmesh.new();bm.from_mesh(obj.data)
 exact_original_z={v:v.co.z for v in bm.verts} # restore original coordinates byte-exact
 # Make variable cut z=base+back_raise*smoothstep(Y). This discards extra
 # scanned NECK/shoulder skin in back, NOT Dad's upper face/hair/beard.
 for v in bm.verts:v.co.z-=back_raise*back_weight(v.co.y)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
     dist=1e-7,plane_co=(0,0,base),plane_no=(0,0,1),
     clear_inner=keep_upper,clear_outer=not keep_upper)
 for v in bm.verts:
  if v in exact_original_z:v.co.z=exact_original_z[v]
  else:v.co.z+=back_raise*back_weight(v.co.y)  # newly interpolated ring only
 bm.to_mesh(obj.data);bm.free()
# Restore native G9 body higher at the BACK of neck but keep placeholder
# DAZ chin/face cut LOW at front, under original Dad beard.
BODY_FRONT_CUT=1.586;BODY_BACK_CUT=1.635
HEAD_FRONT_CUT=1.548;HEAD_BACK_CUT=1.618
bpy.context.view_layer.objects.active=body
body.shape_key_clear()
contoured_cut(body,BODY_FRONT_CUT,BODY_BACK_CUT-BODY_FRONT_CUT,False)
contoured_cut(head,HEAD_FRONT_CUT,HEAD_BACK_CUT-HEAD_FRONT_CUT,True)
native_present={tuple(v.co) for v in body.data.vertices}
assert all(tuple(p) in native_present for p in original if p[2]<1.585-1e-5)
# Protect all original Dad facial geometry IN FRONT (above z=1.56)
# and entire original head above z=1.64 (hair/top/face).
head_after={tuple(v.co) for v in head.data.vertices}
head_protected={tuple(p) for p in head_before
                if p[2]>=1.64 or (p[2]>=1.56 and p[1]<front_landmark)}
assert head_protected.issubset(head_after),(
 'Original face/hair point removed or altered by contoured cut',
 len(head_protected-head_after))
print('V8_CONTOUR',json.dumps({
 'front_landmark_y':front_landmark,'back_landmark_y':back_landmark,
 'body_front_cut_z':BODY_FRONT_CUT,'body_back_cut_z':BODY_BACK_CUT,
 'head_front_cut_z':HEAD_FRONT_CUT,'head_back_cut_z':HEAD_BACK_CUT,
 'body_vertices':len(body.data.vertices),
 'head_vertices':len(head.data.vertices)}),flush=True)
head_group=head.vertex_groups.new(name='DAZ_G9_head')
neck_group=head.vertex_groups.new(name='DAZ_G9_neck2')
for v in head.data.vertices:
    t=max(0.0,min(1.0,(v.co.z-1.55)/0.075))
    if t>1e-6:head_group.add([v.index],t,'REPLACE')
    if (1-t)>1e-6:neck_group.add([v.index],1-t,'REPLACE')
arm=head.modifiers.new("Cecil1_NativeG9HeadRig",'ARMATURE')
arm.object=rig
head.parent=rig
head.name='Dad_Approved_OriginalBeard_SeparateSurface'
body.name='Cecil1_Native_Neck_NoArtificialBridge'
# Remove metallicness and restore source photogrammetry color without editing
# original image, face topology, body proportions or actual beard.
for mat in head.data.materials:
    if not mat.use_nodes:continue
    bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if bs is None:continue
    for field in ('Metallic','Normal'):
        for link in list(bs.inputs[field].links):mat.node_tree.links.remove(link)
    bs.inputs['Metallic'].default_value=0
    bs.inputs['Roughness'].default_value=.80
    tex=mat.node_tree.nodes.get('Image Texture')
    if tex and tex.type=='TEX_IMAGE':
        mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
# Pack textures and checkpoint editable source BEFORE further inspection work.
qa={
  'status':'V8 ANATOMICALLY CONTOURED two-surface native neck prototype; NOT joined watertight and NOT owner approved',
  'model_method':'two independently skinned G9 surfaces with front-to-back anatomically rising cut; no beard bridge; visual candidate',
  'native_g9_bones':len(rig.data.bones),
  'native_neck_front_top_z':BODY_FRONT_CUT, 'native_neck_back_top_z':BODY_BACK_CUT,
  'head_front_cut_z':HEAD_FRONT_CUT,'head_back_cut_z':HEAD_BACK_CUT,
  'front_overlap_m':BODY_FRONT_CUT-HEAD_FRONT_CUT,'back_overlap_m':BODY_BACK_CUT-HEAD_BACK_CUT,
  'new_beard_bridge_faces':0,
  'body_below_1_585_preserved':True,
  'original_face_in_front_above_1_56_and_all_head_above_1_64_preserved':True,
  'face_and_beard_sculpted':False,
  'not_watertight':True,
  'original_sources_not_overwritten':True,
  'visual_neck_and_beard_review_required':True
}
assert len(rig.data.bones)==138
for obj in (body,head):
    assert any(m.type=='ARMATURE' and m.object==rig for m in obj.modifiers)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Cecil1_Dad_ContouredNeck_Overlay_V8.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in (body,head,rig):o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(out/'Cecil1_Dad_ContouredNeck_Overlay_V8.glb'),
 use_selection=True,export_format='GLB',export_animations=False)
# Clean reimport is an actual proof of valid saved model and armature;
# it DOES NOT certify visual anatomy (that's why multiple renders follow).
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out/'Cecil1_Dad_ContouredNeck_Overlay_V8.glb'))
rigs=[obj for obj in bpy.data.objects if obj.type=='ARMATURE']
meshes=[obj for obj in bpy.data.objects if obj.type=='MESH']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
assert len(meshes)>=2
qa.update(glb_reimport_verified=True,exported_meshes=len(meshes),exported_rigs=len(rigs))
(out/'QA.json').write_text(json.dumps(qa,indent=2))
print('CECIL_NATIVE_NECK_V7_QA',json.dumps(qa),flush=True)
