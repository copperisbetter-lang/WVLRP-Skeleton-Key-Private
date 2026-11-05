import bpy, json, pathlib, collections
objs=list(bpy.data.objects)
out={'blender':bpy.app.version_string,
     'object_count':len(objs),
     'object_types':dict(collections.Counter(o.type for o in objs)),
     'objects':[],
     'materials':[m.name for m in bpy.data.materials][:200],
     'animations':[a.name for a in bpy.data.actions][:100],
     'collections':[c.name for c in bpy.data.collections][:100],
     'scenes':[s.name for s in bpy.data.scenes]}
for o in objs:
    item={'name':o.name,'type':o.type,'hidden':o.hide_render,
          'parent':o.parent.name if o.parent else None,
          'dimensions':[round(float(v),4) for v in o.dimensions],
          'modifiers':[m.type for m in o.modifiers],
          'materials':[m.name for m in o.data.materials if m] if o.type=='MESH' else []}
    if o.type=='MESH':
        item.update({'vertices':len(o.data.vertices),'triangles':sum(max(0,len(p.vertices)-2) for p in o.data.polygons),'vertex_groups':len(o.vertex_groups),'shape_keys':len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0})
    if o.type=='ARMATURE':
        item.update({'bone_count':len(o.data.bones),'bone_names':[b.name for b in o.data.bones][:110]})
    out['objects'].append(item)
out['hair_candidates']=[x for x in out['objects'] if any(k in x['name'].lower() for k in ('hair','scalp','bang','braid','ponytail','strand','wig'))]
p=pathlib.Path('reports/hair-blender-project.json')
p.parent.mkdir(exist_ok=True)
p.write_text(json.dumps(out,indent=2)+'\n')
print('HAIR_BLENDER',json.dumps({'object_count':out['object_count'],'types':out['object_types'],'hair_candidates':out['hair_candidates'][:15],'animations':out['animations'][:15]}))
