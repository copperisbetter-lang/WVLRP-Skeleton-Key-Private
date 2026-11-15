"""Actual naked Dad Stage8 seam close-ups in Blender; NOT clothing/render fakery."""
import bpy
from pathlib import Path
from mathutils import Vector
src=Path('/tmp/dad-stage8-review/Dad_Stage8_Bare_Neck_Back_SeamTrial.blend')
out=Path('/tmp/dad-stage8-images');out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_BODY_below' in o.name)
trial=next(o for o in bpy.data.objects if o.type=='MESH' and 'STAGE8_BACK_SEAM' in o.name)
original=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name and o!=trial)
assert original.hide_render and not trial.hide_render
assert len(trial.data.vertices)==16298
assert not any('Shirt' in o.name for o in bpy.data.objects)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.cycles.use_denoising=False
scene.render.resolution_x=740
scene.render.resolution_y=760
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new('NakedSeamReviewNeutralStudio')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.32,.32,1)
scene.world=world
for loc,energy in (((2,-3,4),550),((-3,-2,3),450),((0,3,3.5),470)):
 bpy.ops.object.light_add(type='AREA',location=loc)
 light=bpy.context.object
 light.data.energy=energy;light.data.shape='DISK';light.data.size=2.5
 light.rotation_euler=(Vector((0,0,1.55))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
camera=bpy.context.object;scene.camera=camera
camera.data.type='ORTHO'
views=[
 ('front',(0,-3,1.57),(0,0,1.55),.48),
 ('right',(3,0,1.55),(0,0,1.55),.48),
 ('back',(0,3,1.56),(0,0,1.54),.48),
 ('underchin',(0,-3,1.10),(0,0,1.56),.45),
 ('back_close',(0,2.5,1.54),(0,0,1.53),.28),
 ('right_close',(2.5,0,1.52),(0,0,1.52),.28)]
for name,campos,target,scale in views:
 camera.location=campos;camera.data.ortho_scale=scale
 camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 assert (out/(name+'.png')).stat().st_size>10000
 print('REAL_DAD_STAGE8_NAKED_SEAM_VIEW',name,(out/(name+'.png')).stat().st_size,flush=True)
