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
native_neck_top=1.590
scan_lower_cut=1.548
assert 1.56<native_neck_top<1.63
assert 1.52<scan_lower_cut<1.56
bpy.context.view_layer.objects.active=body
body.shape_key_clear()
def trim(obj,z,remove_above):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
        dist=1e-7, plane_co=(0,0,z),plane_no=(0,0,1),
        clear_outer=remove_above,clear_inner=not remove_above)
    bm.to_mesh(obj.data)
    bm.free()
trim(body,native_neck_top,True)
trim(head,scan_lower_cut,False)
# Restore *natural* geometry of Cecil neck from below scalp all the way up.
# Do not add new polygons or any fixed cylindrical bridge to the beard.
native_present={tuple(v.co) for v in body.data.vertices}
assert all(tuple(p) in native_present for p in original if p[2]<native_neck_top-1e-5)
# Original approved head remains exactly unchanged above z=1.56.
head_protected={tuple(p) for p in head_before if p[2]>=1.56}
head_after={tuple(v.co) for v in head.data.vertices}
assert head_protected.issubset(head_after)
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
  'status':'V7 unbridged native neck OVERLAP candidate; NOT joined watertight and NOT owner approved',
  'model_method':'two independently skinned G9 mesh surfaces overlapping by 42mm; no beard curtain bridge',
  'native_g9_bones':len(rig.data.bones),
  'native_neck_top_z':native_neck_top,
  'head_lower_cut_z':scan_lower_cut,
  'approx_overlap_vertical_m':native_neck_top-scan_lower_cut,
  'new_beard_bridge_faces':0,
  'body_lower_1_59_preserved':True,
  'original_scan_above_1_56_preserved':True,
  'head_beard_faces_remodelled':False,
  'not_watertight':True,
  'original_sources_not_overwritten':True,
  'visual_neck_and_beard_review_required':True
}
assert len(rig.data.bones)==138
for obj in (body,head):
    assert any(m.type=='ARMATURE' and m.object==rig for m in obj.modifiers)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Cecil1_Dad_NativeNeck_Overlay_V7.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in (body,head,rig):o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(out/'Cecil1_Dad_NativeNeck_Overlay_V7.glb'),
 use_selection=True,export_format='GLB',export_animations=False)
# Clean reimport is an actual proof of valid saved model and armature;
# it DOES NOT certify visual anatomy (that's why multiple renders follow).
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out/'Cecil1_Dad_NativeNeck_Overlay_V7.glb'))
rigs=[obj for obj in bpy.data.objects if obj.type=='ARMATURE']
meshes=[obj for obj in bpy.data.objects if obj.type=='MESH']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
assert len(meshes)>=2
qa.update(glb_reimport_verified=True,exported_meshes=len(meshes),exported_rigs=len(rigs))
(out/'QA.json').write_text(json.dumps(qa,indent=2))
print('CECIL_NATIVE_NECK_V7_QA',json.dumps(qa),flush=True)
