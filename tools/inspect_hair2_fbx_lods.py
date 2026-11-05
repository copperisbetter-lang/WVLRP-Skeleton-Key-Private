import bpy, pathlib, json, collections
folder=pathlib.Path('/tmp/hair2/LODs')
results=[]
for path in sorted(folder.glob('*.fbx')):
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.object.delete(use_global=False)
 try:
  bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
  objs=list(bpy.data.objects)
  meshes=[o for o in objs if o.type=='MESH']
  arms=[o for o in objs if o.type=='ARMATURE']
  result={'file':path.name,'objects':len(objs),'meshes':len(meshes),'arms':len(arms),
          'vertices':sum(len(o.data.vertices) for o in meshes),
          'triangles':sum(sum(max(0,len(p.vertices)-2) for p in o.data.polygons) for o in meshes),
          'object_names':[o.name for o in objs[:50]],
          'materials':list(dict.fromkeys(m.name for o in meshes for m in o.data.materials if m)),
          'uv_layers':max((len(o.data.uv_layers) for o in meshes),default=0),
          'vertex_groups':max((len(o.vertex_groups) for o in meshes),default=0),
          'bones':sum(len(o.data.bones) for o in arms),
          'actions':[a.name for a in bpy.data.actions]}
 except Exception as ex:
  result={'file':path.name,'error':str(ex)}
 results.append(result)
 print('HAIR_LOD',json.dumps(result))
p=pathlib.Path('reports/hair2/hair2-blender-lods.json')
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps({'blender':bpy.app.version_string,'source':'owner Hair2 additional-files ZIP','lods':results},indent=2)+'\n')
