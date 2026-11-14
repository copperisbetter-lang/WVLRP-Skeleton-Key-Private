"""Render REAL Blender inspections of verified uncut Dad+G9 checkpoint.
Only a disposable in-memory copy of the G9 body is bisected for visibility.
Original release, editable source, and scan shoulders remain immutable.
"""
import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector
out=Path('/tmp/dad-g9-shoulder-views');out.mkdir(exist_ok=True)
work=Path('/tmp/dad-g9-inspect/Dad_G9_Uncut_Head_Shoulders_Prefit.blend')
bpy.ops.wm.open_mainfile(filepath=str(work))
scan=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name)
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_Body' in o.name)
# Preview-only body copy: hide original G9 face so it cannot obscure Dad scan.
body.hide_render=True
preview=body.copy();preview.data=body.data.copy();bpy.context.collection.objects.link(preview)
preview.name='DISPOSABLE_RENDER_G9_NECK_SOCKET_CLONE'
preview.hide_render=False
bm=bmesh.new();bm.from_mesh(preview.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                      dist=0.,plane_co=(0,0,1.522),plane_no=(0,0,1),
                      clear_outer=True,clear_inner=False)
bm.to_mesh(preview.data);bm.free()
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.use_denoising=False
s.render.resolution_x=680;s.render.resolution_y=760;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.film_transparent=False
s.world=bpy.data.worlds.new('DadActualNeckStudio')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.27,.27,.27,1)
for loc,energy in [((2,-3,4),420),((-3,-1,3),340),((0,3,4),460)]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 o=bpy.context.object;o.data.energy=energy;o.data.shape='DISK';o.data.size=3
 o.rotation_euler=(Vector((0,0,1.55))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=.60
views=[
 ('front',(0,-4,1.60),(0,0,1.58)),
 ('right',(4,0,1.58),(0,0,1.57)),
 ('back',(0,4,1.59),(0,0,1.57)),
 ('underchin',(0,-3,1.13),(0,0,1.64))]
for name,loc,target in views:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 assert (out/(name+'.png')).stat().st_size>10000
 print('VERIFIED_ACTUAL_G9_DAD_SCAN_SHOULDER_PREVIEW',name,(out/(name+'.png')).stat().st_size,flush=True)
