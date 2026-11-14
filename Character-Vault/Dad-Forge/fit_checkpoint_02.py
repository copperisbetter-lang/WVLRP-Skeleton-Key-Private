import bpy,bmesh,json,pathlib,math,hashlib
from mathutils import Matrix,Vector
root=pathlib.Path.cwd(); out=root/'Character-Vault/Dad-Forge/checkpoint-02'; out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'Character-Vault/Dad-Forge/checkpoint-01/source-inspection.blend'))
body=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('body__tripo'))
head=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('head__tripo'))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE' and o.name.startswith('body__'))
# Retain the original body rig and unmodified head mesh data/UVs.
original_coords=[tuple(v.co) for v in head.data.vertices]
scale=.215; translation=(-.015,-.009,.942)
world=Matrix.Translation(translation)@Matrix.Scale(scale,4)@head.matrix_world
head.parent=None; head.matrix_world=world
for mod in list(head.modifiers): head.modifiers.remove(mod)
for vg in list(head.vertex_groups): head.vertex_groups.remove(vg)
groups={n:head.vertex_groups.new(name=n) for n in ['mixamorigHead','mixamorigNeck','mixamorigSpine2']}
for v in head.data.vertices:
 p=world@v.co
 # Face/chin/beard in the forward portion are rigidly protected.
 if p.z>=.82 or (p.x>.045 and p.z>.735): weights={'mixamorigHead':1.0}
 elif p.z>=.745:
  t=max(0,min(1,(p.z-.745)/.075)); weights={'mixamorigHead':t,'mixamorigNeck':1-t}
 else:
  t=max(0,min(1,(p.z-.684)/.061)); weights={'mixamorigNeck':t,'mixamorigSpine2':1-t}
 for n,w in weights.items():
  if w>0: groups[n].add([v.index],w,'REPLACE')
mod=head.modifiers.new('Existing Forge body skeleton','ARMATURE'); mod.object=rig
head.parent=rig; head.matrix_world=world
# Cut only the central original head/neck above measured upper collar level.
bm=bmesh.new();bm.from_mesh(body.data)
remove=[v for v in bm.verts if (body.matrix_world@v.co).z>.80 and abs((body.matrix_world@v.co).y+.009)<.215]
removed=len(remove);bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(body.data);bm.free();body.data.update()
for o in list(bpy.data.objects):
 if o not in [body,head,rig] and (o.type in ['MESH','ARMATURE']): bpy.data.objects.remove(o,do_unlink=True)
# Avoid erroneous COLOR_0 multiplication of the original photographic texture.
for mat in head.data.materials:
 if mat and mat.use_nodes:
  tex=next((n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
  bsdf=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if tex and bsdf: mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
assert original_coords==[tuple(v.co) for v in head.data.vertices]
report={'status':'PARTIAL — MEASURED HEAD FIT; SHIRT AND MOTION QA PENDING','uniform_scale':scale,'translation':translation,'original_head_local_vertices_unchanged':True,'original_head_vertices':len(original_coords),'body_old_head_vertices_removed':removed,'rig_bones':len(rig.data.bones),'cut_world_z':.80,'cut_half_width':.215,'limitations':['No physical button-up shirt yet; neck/shoulder seam not concealed','Motion weights provisional; head/arms/seated fishing visual QA pending','Not approved for game deployment']}
bpy.ops.wm.save_as_mainfile(filepath=str(out/'dad-forge-fit-partial.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in [body,head,rig]:o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(out/'dad-forge-fit-partial.glb'),export_format='GLB',use_selection=True,export_animations=False)
(out/'fit-manifest.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))

