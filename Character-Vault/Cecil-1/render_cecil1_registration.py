import bpy,json,base64
from pathlib import Path
from mathutils import Vector
out=Path('/tmp/cecil-out')
bpy.ops.wm.open_mainfile(filepath=str(out/'Cecil1_Dad_HeadFit_JoinedCandidate.blend'))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False
s.render.resolution_x=480;s.render.resolution_y=640;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('PreviewWorld');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.18,.18,1)
for loc in [(2,-3,4),(-2,-2,3),(0,3,4)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=350;o.data.shape='DISK';o.data.size=3;o.rotation_euler=(Vector((0,0,1.5))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.65
for name,loc in [('front',(0,-4,1.55)),('side',(4,0,1.55))]:
 cam.location=loc;cam.rotation_euler=(Vector((0,0,1.53))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
 Path('Character-Vault/Cecil-1/'+name+'_preview.b64').write_text(base64.b64encode((out/(name+'.png')).read_bytes()).decode())
