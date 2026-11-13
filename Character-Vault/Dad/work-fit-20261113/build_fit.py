import os
import bpy,bmesh,math,json,numpy as np
from mathutils import Vector,Matrix
ROOT=os.path.abspath(os.environ.get('DAD_WORKSPACE',os.getcwd()))+'/'
bpy.ops.wm.open_mainfile(filepath=ROOT+'work/body_original.blend')
body=next(o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>20000)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for o in list(bpy.data.objects):
 if o not in [body,rig]: bpy.data.objects.remove(o,do_unlink=True)
body.name='Dad_Genesis9_Body';rig.name='Dad_Genesis9_Rig'
body.shape_key_clear()
# Preserve original skin maps but remove inherited misleading material labels.
for i,m in enumerate(body.data.materials):m.name='Dad_G9_Masculine04_Region_'+str(i)
# Reference-guided torso width and chest shape; carry spatial change into rig.
def deform(p):
 x,y,z=p
 f=float(np.interp(z,[0,.80,1.02,1.14,1.30,1.43,1.50,1.56],[1,1,.96,.95,.83,.78,.82,1]))
 # Continuous lateral displacement follows shoulders into arms.
 ax=abs(x);x=x*f if ax<.30 else math.copysign(.30*f+(ax-.30),x)
 # Soften forward youthful chest volume; retain modest mature belly.
 if y<.015:
  y+=.025*math.exp(-((z-1.31)/.11)**2)*math.exp(-((abs(x)-.105)/.10)**2)
 return Vector((x,y,z))
for v in body.data.vertices:v.co=deform(v.co)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for b in rig.data.edit_bones:
 b.head=deform(b.head);b.tail=deform(b.tail)
bpy.ops.object.mode_set(mode='OBJECT')
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=ROOT+'0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb')
new=set(bpy.data.objects)-before
head=next(o for o in new if o.type=='MESH' and len(o.data.vertices)>10000)
# Mesh-local coordinates are original glTF X,-Z,Y; discard presentation-stage scale.
head.parent=None;head.matrix_world=Matrix.Identity(4);head.modifiers.clear();head.vertex_groups.clear();head.name='Dad_Approved_Head'
for v in head.data.vertices:
 x,y,z=v.co;v.co=(y*.37,-x*.37+.030,z*.37+1.437)
for o in new:
 if o!=head:bpy.data.objects.remove(o,do_unlink=True)
for m in head.data.materials:
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 for key in ['Metallic','Normal']:
  for l in list(bs.inputs[key].links):m.node_tree.links.remove(l)
 bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.8
 tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.name=='Image Texture');m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
# delete placeholder body face; initial temporary neck cut
for obj,clear_outer in [(body,True),(head,False)]:
 bm=bmesh.new();bm.from_mesh(obj.data)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,1.54 if clear_outer else 1.515),plane_no=(0,0,1),clear_outer=clear_outer,clear_inner=not clear_outer)
 bm.to_mesh(obj.data);bm.free()
# head bound to G9 only, with graduated head/neck influences
for name in ['DAZ_G9_head','DAZ_G9_neck2','DAZ_G9_neck1']:head.vertex_groups.new(name=name)
for v in head.data.vertices:
 t=max(0,min(1,(v.co.z-1.54)/.055));head.vertex_groups['DAZ_G9_head'].add([v.index],t,'REPLACE');head.vertex_groups['DAZ_G9_neck2'].add([v.index],1-t,'REPLACE')
mod=head.modifiers.new('Genesis9_skin','ARMATURE');mod.object=rig;head.parent=rig
# simple studio
world=bpy.data.worlds.new('Studio');bpy.context.scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.22,.22,1);world.node_tree.nodes['Background'].inputs[1].default_value=.7
for loc,power,size in [((2,-4,4),550,4),((-3,-2,2),400,4),((0,3,3),500,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-4,1.0));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.rotation_euler=(Vector((0,0,.94))-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=cam
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.resolution_x=750;s.render.resolution_y=950;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
for o in [head,body]:
 for p in o.data.polygons:p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'work/fit_initial.blend')
s.render.filepath=ROOT+'work/initial_front.png';bpy.ops.render.render(write_still=True)
cam.location=(4,0,1);cam.rotation_euler=(Vector((0,0,.94))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=ROOT+'work/initial_side.png';bpy.ops.render.render(write_still=True)
