"""V19 texture-only emission forensic review, no original geometry or UV edits.

Use exact saved V18 geometry and its face winding fix. Replace ONLY shader
lighting in memory with emission of each original material's base-color signal.
If dark jagged neck tears remain, black is baked into photo texture / bad UV.
No new character file is generated, source Blender checkpoint unchanged.
"""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
source=Path('/tmp/cecil19/Cecil1_Dad_CorrectedNeckNormals_V18.blend')
out=Path('/tmp/cecil19/review');out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
model=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.polygons))
original=[tuple(v.co) for v in model.data.vertices]
mats=list(model.data.materials)
assert len(mats)>=9
report=dict(status='V19 material diagnostic only, no mesh changes or new model',
 source_file=str(source),material_count=len(mats),source_original_vertices=len(original),
 photographic_material_names={str(i):mats[i].name for i in (6,7,8)},
 original_skin_image_names={str(i):[n.image.name for n in mats[i].node_tree.nodes if n.type=='TEX_IMAGE' and n.image] for i in (6,7,8)},
 reference='V18 corrected face winding, original skin pixels and UVs unchanged; shader emission removes shading and shadows.')
debug=[]
for i,original_mat in enumerate(mats):
 clone=original_mat.copy()
 clone.name='V19_EMIT_UNLIT_'+original_mat.name
 if clone.use_nodes:
  nodes=clone.node_tree.nodes
  bs=next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
  output=next((n for n in nodes if n.type=='OUTPUT_MATERIAL'),None)
  if not output:output=nodes.new('ShaderNodeOutputMaterial')
  emit=nodes.new('ShaderNodeEmission')
  if bs:
   links=list(bs.inputs['Base Color'].links)
   if links:
    clone.node_tree.links.new(links[0].from_socket,emit.inputs['Color'])
   else:
    emit.inputs['Color'].default_value=bs.inputs['Base Color'].default_value
  else:emit.inputs['Color'].default_value=(.7,.6,.55,1)
  emit.inputs['Strength'].default_value=1
  clone.node_tree.links.new(emit.outputs[0],output.inputs['Surface'])
 debug.append(clone)
 model.data.materials[i]=clone
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=7
scene.cycles.use_denoising=False
scene.render.resolution_x=610
scene.render.resolution_y=730
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
world=bpy.data.worlds.new('V19 unlit photo source background')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.42,.42,1)
scene.world=world
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=.28
views=[
 ('left_unlit',(-3,0,1.555),(0,0,1.558)),
 ('right_unlit',(3,0,1.555),(0,0,1.558)),
 ('back_unlit',(0,3,1.552),(0,0,1.562)),
 ('under_unlit',(0,-2,1.30),(0,0,1.575)),
]
for name,loc,target in views:
 cam.location=loc
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 print('V19_UNLIT_TRUE_PHOTOGRAPHIC_PIXEL_RENDER',name,(out/(name+'.png')).stat().st_size,flush=True)
for i,orig in enumerate(mats):model.data.materials[i]=orig
assert all(tuple(v.co)==original[i] for i,v in enumerate(model.data.vertices))
(out/'V19_PHOTO_VS_SHADING_DIAGNOSTIC.json').write_text(json.dumps(report,indent=2))
print('V19_ALL_SOURCE_GEOMETRY_UNCHANGED',len(original),flush=True)
