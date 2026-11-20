import bpy,sys,os
from pathlib import Path
from mathutils import Vector
src,prefix=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_cavity=False
s.render.resolution_x=550;s.render.resolution_y=550;s.render.resolution_percentage=100
cd=bpy.data.cameras.new('Inspection');cam=bpy.data.objects.new('Inspection',cd);s.collection.objects.link(cam);s.camera=cam;cd.type='ORTHO'
for name,center,direction,span in [('shoulder',(.068,.015,1.372),(.18,1,.05),.34),('back',(0,.015,1.22),(0,1,0),.74),('front',(0,-.02,1.31),(0,-1,0),.55),('body',(0,0,.9),(0,1,0),1.84)]:
 target=Vector(center);cam.location=target+Vector(direction).normalized()*2.7;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cd.ortho_scale=span;s.render.filepath=os.path.abspath(prefix+'-'+name+'.png');bpy.ops.render.render(write_still=True)
