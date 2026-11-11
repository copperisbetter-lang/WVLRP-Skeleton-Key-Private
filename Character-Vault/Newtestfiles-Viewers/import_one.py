#!/usr/bin/env python3
"""Blender-only safe single-source FBX import and inspection; no mesh modifications.
Usage: blender --background --python import_one.py -- <model.fbx> <outdir> <id>
Produces import audit, optimized source GLB, thumbnail from viewport optional.
Sources remain in private original GitHub release; never modify owners' assets.
"""
import bpy,bmesh,sys,json,re,math,os,traceback
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
filepath=Path(args[0]).resolve()
out=Path(args[1]).resolve()
ident=args[2]
out.mkdir(parents=True,exist_ok=True)
print("START_3D",ident,str(filepath),"MB",round(filepath.stat().st_size/1e6,1),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(filepath),use_anim=True,automatic_bone_orientation=False)
objects=list(bpy.data.objects)
mesh_objects=[o for o in objects if o.type=='MESH']
armature_objects=[o for o in objects if o.type=='ARMATURE']
animation_data=[]
for a in bpy.data.actions:
 animation_data.append({'name':a.name,'frame_range':list(a.frame_range),'groups':len(a.groups) if hasattr(a,'groups') else None})
audit={'character':ident,'originalFileName':filepath.name,'meshObjects':[],
       'armatures':[], 'blenderActions':animation_data,
       'imageCount':len(bpy.data.images),'imagePaths':[{'name':i.name,'path':str(i.filepath)} for i in bpy.data.images][:50],
       'materialCount':len(bpy.data.materials),'materialNames':[m.name for m in bpy.data.materials],
       'gltfProduced':False}
for o in mesh_objects:
 shape_names=list(o.data.shape_keys.key_blocks.keys()) if o.data.shape_keys else []
 item={'name':o.name,'vertices':len(o.data.vertices),'faces':len(o.data.polygons),
       'shapeKeys':shape_names[:80],'materialNames':[m.name for m in o.data.materials if m],
       'armatureModifiers':[mod.object.name for mod in o.modifiers if mod.type=='ARMATURE' and mod.object],
       'hasVertexGroups':bool(o.vertex_groups),'vertexGroups':len(o.vertex_groups),
       'dimensions':list(o.dimensions),'visible':not o.hide_viewport}
 audit['meshObjects'].append(item)
 print("ACTUAL_MESH",ident,repr(item),flush=True)
for o in armature_objects:
 bones=[b.name for b in o.data.bones]
 desc={'name':o.name,'boneCount':len(bones),'boneNames':bones[:110],
       'activeAction':o.animation_data.action.name if o.animation_data and o.animation_data.action else None}
 audit['armatures'].append(desc)
 print("ACTUAL_RIG",ident,repr(desc),flush=True)
for act in animation_data:print("ACTUAL_ANIM",ident,repr(act),flush=True)
# Keep all geometry and actual imported rig/actions, but avoid exporting hidden
# cameras/light rigs from sources.
for o in list(bpy.data.objects):
 if o.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(o,do_unlink=True)
# Parent source FBX may use decimeter/centimeter; glTF applies transforms.
for i in list(bpy.data.images):
 try:
  if i.source=='FILE':
   f=Path(bpy.path.abspath(i.filepath))
   if not f.exists():
    print('MISSING_TEXTURE',ident,i.name,str(f),flush=True)
    continue
  if i.size[0] and i.size[1]:
   maxd=max(i.size)
   if maxd>1280:
    ratio=1280/maxd
    i.scale(max(1,round(i.size[0]*ratio)),max(1,round(i.size[1]*ratio)))
    print("IMAGE_DOWNSIZED",ident,i.name,i.size[:],flush=True)
  i.pack()
 except Exception as ex:
  print('IMAGE_PACK_WARNING',ident,i.name,str(ex)[:240],flush=True)
model_path=out/(ident+'_NativeFBX.glb')
bpy.ops.export_scene.gltf(filepath=str(model_path),export_format='GLB',
 export_animations=True,export_nla_strips=True,export_morph=True,
 export_skins=True,export_normals=True,export_texcoords=True,
 export_materials='EXPORT')
audit['gltfProduced']=model_path.is_file()
audit['glbSize']=model_path.stat().st_size if model_path.exists() else None
(out/(ident+'_ImportAudit.json')).write_text(json.dumps(audit,indent=2))
print('REAL_FBX_IMPORT_AND_EXPORT_PASS',ident,'GLB',audit['glbSize'],'MESHES',len(mesh_objects),'RIGS',len(armature_objects),'ANIMS',len(animation_data),flush=True)
