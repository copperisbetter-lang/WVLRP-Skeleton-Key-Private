"""REAL 4-angle Blender QA of Stage3 lowered Dad scan vs unmodified G9, no mesh edits."""
import bpy
from pathlib import Path
from mathutils import Vector
out=Path('/tmp/dad-g9-stage3-views');out.mkdir(parents=True,exist_ok=True)
work=Path('/tmp/dad-g9-stage3-review/Dad_G9_Stage3_Lowered_18mm_Working.blend')
bpy.ops.wm.open_mainfile(filepath=str(work))
scan=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name)
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_BODY_below' in o.name)
assert len(scan.data.vertices)==16298
assert body.hide_render is False
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=14
scene.cycles.use_denoising=False
scene.render.resolution_x=680
scene.render.resolution_y=760
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world=bpy.data.worlds.new('Stage3ActualPhotoColorStudio')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.27,.27,.27,1)
for loc,energy in [((2,-3,4),420),((-3,-1,3),340),((0,3,4),460)]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 light=bpy.context.object
 light.data.energy=energy
 light.data.shape='DISK';light.data.size=3
 light.rotation_euler=(Vector((0,0,1.55))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();camera=bpy.context.object;scene.camera=camera
camera.data.type='ORTHO';camera.data.ortho_scale=.60
views=[
 ('front',(0,-4,1.60),(0,0,1.58)),
 ('right',(4,0,1.58),(0,0,1.57)),
 ('back',(0,4,1.59),(0,0,1.57)),
 ('underchin',(0,-3,1.13),(0,0,1.64))]
for name,loc,target in views:
 camera.location=loc
 camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 assert (out/(name+'.png')).stat().st_size>10000
 print('REAL_DAD_STAGE3_VIEW',name,(out/(name+'.png')).stat().st_size,flush=True)
