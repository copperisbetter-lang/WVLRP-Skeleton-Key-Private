"""Render genuine saved v20 bounded posterior-neck fold microgeometry candidate of original scanned neck from 4 inspection angles."""
import bpy
from pathlib import Path
from mathutils import Vector
out=Path('/tmp/cecil20/V20')
bpy.ops.wm.open_mainfile(filepath=str(out/'Cecil1_Dad_RearNeckRelax_V20.blend'))
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.render.resolution_x=610
s.render.resolution_y=730
s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('CecilRepairPreviewWorld')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.21,.21,.21,1)
for loc in [(2,-3,4),(-2,-2,3),(0,3,4)]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 o=bpy.context.object
 o.data.energy=350
 o.data.shape='DISK'
 o.data.size=3
 o.rotation_euler=(Vector((0,0,1.56))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object
s.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=.58
views=[
 ('front',(0,-4,1.58),(0,0,1.58)),
 ('right',(4,0,1.55),(0,0,1.55)),
 ('underchin',(0,-3,1.12),(0,0,1.65)),
 ('back',(0,4,1.55),(0,0,1.56)),
]
for name,loc,target in views:
 cam.location=loc
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 print('REAL_VIEW_RENDERED',name,(out/(name+'.png')).stat().st_size,flush=True)

cam.data.ortho_scale=.28
closeups=[
 ('neck_right_close',(3,0,1.555),(0,0,1.558)),
 ('neck_left_close',(-3,0,1.555),(0,0,1.558)),
 ('neck_rear_close',(0,3,1.552),(0,0,1.562)),
 ('neck_under_close',(0,-2,1.30),(0,0,1.575)),
]
for name,loc,target in closeups:
 cam.location=loc
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 print('REAL_CLOSEUP_RENDERED',name,(out/(name+'.png')).stat().st_size,flush=True)
