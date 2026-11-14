"""Inspect ORIGINAL approved Dad head scan BEFORE any neck cut; genuine Blender renders.

This is a diagnostic only, no replacement model is published. Preserve original
Dad head and Cecil 1 source files. Compare original lower scan geometry to Cecil.
"""
import bpy, json, math, hashlib
from pathlib import Path
from mathutils import Vector,Matrix
out=Path('/tmp/source-inspection');out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/tmp/original-g9.glb')
body=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
original_body=[tuple(v.co) for v in body.data.vertices]
for obj in list(bpy.data.objects):
 if obj not in (body,rig):bpy.data.objects.remove(obj,do_unlink=True)
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath='Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb')
new=set(bpy.data.objects)-before
head=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.vertices))
head.parent=None;head.matrix_world=Matrix.Identity(4);head.modifiers.clear()
for obj in list(new):
 if obj!=head:bpy.data.objects.remove(obj,do_unlink=True)
# Preserve alignment method used in V8 so locations are comparable.
src=[tuple(v.co) for v in head.data.vertices]
src_top=max(p[2] for p in src);src_low=min(p[2] for p in src)
src_upper=[p for p in src if p[2]>src_low+.60*(src_top-src_low)]
dst_upper=[p for p in original_body if p[2]>rig.data.bones['DAZ_G9_head'].head_local.z]
sw=max(p[1] for p in src_upper)-min(p[1] for p in src_upper)
dw=max(p[0] for p in dst_upper)-min(p[0] for p in dst_upper)
scale=dw/sw
src_center=(max(p[1] for p in src_upper)+min(p[1] for p in src_upper))/2
src_depth=(max(p[0] for p in src_upper)+min(p[0] for p in src_upper))/2
dst_depth=(max(p[1] for p in dst_upper)+min(p[1] for p in dst_upper))/2
top=max(p[2] for p in original_body)
offset_z=top-src_top*scale
for v in head.data.vertices:
 x,y,z=v.co
 v.co=((y-src_center)*scale,-(x-src_depth)*scale+dst_depth,z*scale+offset_z)
head.name='Approved_Dad_HEAD_original_FULL_scan_UNCUT'
body.name='Cecil1_Unshaped_G9_NativeBody_reference'
# Only correct PBR scan material for accurate visual reference, no geometry edits.
for mat in head.data.materials:
 if not mat or not mat.use_nodes:continue
 bs=next((node for node in mat.node_tree.nodes if node.type=='BSDF_PRINCIPLED'),None)
 if bs is not None:
  for link in list(bs.inputs['Metallic'].links):
   mat.node_tree.links.remove(link)
  bs.inputs['Metallic'].default_value=0
  bs.inputs['Roughness'].default_value=.82
for attr in list(head.data.color_attributes):head.data.color_attributes.remove(attr)
coords=[tuple(v.co) for v in head.data.vertices]
zvals=[p[2] for p in coords]
quantiles=sorted(zvals)
ranges={}
for z in [1.34,1.38,1.42,1.46,1.50,1.54,1.56,1.58,1.60,1.62,1.65,1.68,1.70,1.73]:
 slab=[p for p in coords if abs(p[2]-z)<.012]
 if not slab:continue
 ranges[str(z)]=dict(n=len(slab),
   x=[round(min(p[0] for p in slab),4),round(max(p[0] for p in slab),4)],
   y=[round(min(p[1] for p in slab),4),round(max(p[1] for p in slab),4)])
report=dict(
 source='Original unmodified approved Dad scan 0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb',
 head_vertices=len(coords),source_original_z_range=[src_low,src_top],
 registered_z_range=[min(zvals),max(zvals)],rig_bones=len(rig.data.bones),
 scale=scale,offset_z=offset_z,dst_depth=dst_depth,
 z_quantiles={str(q):quantiles[min(len(quantiles)-1,int(q*(len(quantiles)-1)))] for q in [0,.05,.10,.25,.5,.75,.90,.95,1]},
 registered_source_slab_ranges=ranges,
 must_review='Does original full scan contain usable lower neck under beard to preserve?')
(out/'SOURCE_NECK_DIAGNOSTICS.json').write_text(json.dumps(report,indent=2))
print('ACTUAL_APPROVED_DAD_FULL_UNCUT_SCAN_DIAGNOSTICS',json.dumps(report),flush=True)
world=bpy.data.worlds.new('source world')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.22,.22,1)
bpy.context.scene.world=world
bpy.context.scene.render.engine='CYCLES'
bpy.context.scene.cycles.samples=12
bpy.context.scene.cycles.use_denoising=False
bpy.context.scene.render.resolution_x=640
bpy.context.scene.render.resolution_y=760
bpy.context.scene.render.resolution_percentage=100
for loc in [(2,-3,4),(-2,-2,3),(0,3,4)]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 o=bpy.context.object;o.data.energy=380;o.data.size=3
 o.rotation_euler=(Vector((0,0,1.55))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object;bpy.context.scene.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=.73
views=[
 ('original_head_front',(0,-4,1.52),(0,0,1.53),False),
 ('original_head_side',(4,0,1.52),(0,0,1.53),False),
 ('original_head_underchin',(0,-3,1.20),(0,0,1.56),False),
 ('original_head_back',(0,4,1.52),(0,0,1.53),False),
 ('full_original_scan_over_cecil_side',(4,0,1.52),(0,0,1.53),True),
 ('full_original_scan_over_cecil_back',(0,4,1.52),(0,0,1.53),True)
]
for name,loc,target,showbody in views:
 body.hide_render=not showbody
 rig.hide_render=True
 head.hide_render=False
 cam.location=loc
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.scene.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 print('SOURCE_SCAN_RENDER',name,(out/(name+'.png')).stat().st_size,flush=True)
