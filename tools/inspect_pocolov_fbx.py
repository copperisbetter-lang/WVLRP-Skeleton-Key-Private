import bpy,json,pathlib,collections
path='/tmp/pocolov/Pocolov Hair 06.fbx'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
try:
    bpy.ops.import_scene.fbx(filepath=path)
except Exception:
    bpy.ops.wm.fbx_import(filepath=path)
objects=list(bpy.data.objects)
report={'source':'Pocolov Hair 06.fbx','blender_version':bpy.app.version_string,'object_count':len(objects),'types':dict(collections.Counter(o.type for o in objects)),'objects':[],'actions':[a.name for a in bpy.data.actions],'materials':[m.name for m in bpy.data.materials]}
for o in objects:
  x={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'dimensions':[round(float(v),5) for v in o.dimensions]}
  if o.type=='MESH':
    x.update({'vertices':len(o.data.vertices),'triangles':sum(max(0,len(p.vertices)-2) for p in o.data.polygons),'materials':[m.name for m in o.data.materials if m],'vertex_groups':len(o.vertex_groups)})
  if o.type=='ARMATURE':x.update({'bone_count':len(o.data.bones),'bone_names':[b.name for b in o.data.bones][:150]})
  report['objects'].append(x)
p=pathlib.Path('reports/pocolov-fbx-model.json');p.parent.mkdir(exist_ok=True);p.write_text(json.dumps(report,indent=2)+'\n')
print('POCOLOV',json.dumps(report)[:8000])
