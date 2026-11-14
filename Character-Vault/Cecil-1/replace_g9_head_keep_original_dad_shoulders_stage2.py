"""Stage 2: replace ONLY redundant G9 cranial mesh on working copy.
Preserve original approved Dad face, beard, chin, neck, shoulders vertex-by-vertex.
Correct scan's existing original photographic texture connection; no repaint.
Not seam-finished or approved; physical shirt and clavicle rig follow.
"""
import bpy,bmesh,json,hashlib
from pathlib import Path
SRC=Path('/tmp/dad-g9-stage2-input/Dad_G9_Uncut_Head_Shoulders_Prefit.blend')
OUT=Path('/tmp/dad-g9-stage2');OUT.mkdir(exist_ok=True)
EXPECTED='cd25893f8b66871a29e1073b6896f9e1b1c4d8b72899ac8fbab43199c01e93db'
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==EXPECTED
bpy.ops.wm.open_mainfile(filepath=str(SRC))
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_Body' in o.name)
scan=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==138
scan_vertices_before=[tuple(v.co) for v in scan.data.vertices]
body_before=[tuple(v.co) for v in body.data.vertices]
assert len(scan_vertices_before)==16298
neck1=rig.data.bones['DAZ_G9_neck1'].head_local.z
neck2=rig.data.bones['DAZ_G9_neck2'].head_local.z
cut=(neck1+neck2)/2
# Keep ORIGINAL saved G9 uncut .blend; this is only a working-copy candidate.
body.shape_key_clear()
bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
     dist=1e-7,plane_co=(0.,0.,cut),plane_no=(0.,0.,1.),
     clear_outer=True,clear_inner=False)
bm.to_mesh(body.data);bm.free()
body.name='G9_Cecil1_BODY_below_measured_socket_WORKING_COPY'
retained_body=set(tuple(v.co) for v in body.data.vertices)
assert all(p in retained_body for p in body_before if p[2]<cut-1e-6),'Lower G9 body changed'
assert len(scan.data.vertices)==len(scan_vertices_before)
assert all(tuple(v.co)==p for v,p in zip(scan.data.vertices,scan_vertices_before)),'Dad scan changed'
# Native scan texture was present but not reliably linked to BSDF Base Color.
# Link its EXISTING photogrammetry image; no image repaint or UV editing.
shader_report=[]
for mat in scan.data.materials:
 if not mat or not mat.use_nodes: continue
 bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if bs is None:continue
 textures=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
 tex=mat.node_tree.nodes.get('Image Texture')
 if not tex or tex not in textures:
  tex=max(textures,key=lambda n:int(n.image.size[0])*int(n.image.size[1])) if textures else None
 if tex is None: continue
 for socket in ('Base Color','Metallic','Normal'):
  for link in list(bs.inputs[socket].links):mat.node_tree.links.remove(link)
 bs.inputs['Metallic'].default_value=0.
 bs.inputs['Roughness'].default_value=.82
 bs.inputs['Base Color'].default_value=(1,1,1,1)
 mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 shader_report.append(dict(material=mat.name,original_photo_image=tex.image.name,
       image_size=list(tex.image.size),uv_maps=[uv.name for uv in scan.data.uv_layers]))
assert shader_report,'No real existing scanned photo texture found'
body_socket_z=float(cut)
qa=dict(
 stage='Working G9 original head excluded at measured neck socket; entire approved Dad scan shoulder shell untouched; no completed seam',
 original_prefit_sha256=EXPECTED,
 dad_face_beard_chin_neck_and_shoulders_unchanged=True,
 scan_vertices_preserved=len(scan.data.vertices),
 g9_native_rig_bones=138,
 g9_body_below_socket_original_vertices_untouched=True,
 body_socket_z_m=body_socket_z,
 original_g9_head_removed_from_working_copy=True,
 no_dad_scan_trimming=True,
 corrected_existing_photo_shader_links=shader_report,
 uv_repainted=False,
 g9_head_and_body_original_release_preserved=True,
 shirt_pending=True,
 shoulder_and_clavicle_accurate_skinning_pending=True,
 neck_material_seam_and_scan_source_holes_pending_visual_qa=True,
 owner_approved=False,
 deployed=False)
(OUT/'STAGE2_CUT_SCOPE_AND_SHADER_QA.json').write_text(json.dumps(qa,indent=2))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Dad_G9_Original_Shoulders_HeadReplacement_Working.blend'))
bpy.ops.object.select_all(action='DESELECT')
for obj in (body,scan,rig):obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(OUT/'Dad_G9_Original_Shoulders_HeadReplacement_Working.glb'),use_selection=True,export_format='GLB',export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(OUT/'Dad_G9_Original_Shoulders_HeadReplacement_Working.glb'))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
meshes=[o for o in bpy.data.objects if o.type=='MESH']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
assert any('Dad_Original_Head' in o.name for o in meshes)
qa['independent_glb_reimport_pass']=True
(OUT/'STAGE2_CUT_SCOPE_AND_SHADER_QA.json').write_text(json.dumps(qa,indent=2))
print('STAGE2_REPLACED_G9_HEAD_PRESERVED_DAD_SHOULDERS_REAL_CHECKPOINT',json.dumps(qa),flush=True)
