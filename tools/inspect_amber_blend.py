import bpy, json, pathlib, collections, math
from mathutils import Vector

objs=list(bpy.data.objects)
items=[]
for obj in objs:
    item={
      'name':obj.name, 'type':obj.type, 'parent':obj.parent.name if obj.parent else None,
      'hidden_render':bool(obj.hide_render),
      'hidden_viewport':bool(obj.hide_viewport),
      'dimensions': [round(float(v),5) for v in obj.dimensions],
      'location': [round(float(v),5) for v in obj.location],
      'materials':[s.material.name if s.material else None for s in obj.material_slots],
      'modifiers':[{'type':m.type,'name':m.name,'armature_object':m.object.name if m.type=='ARMATURE' and m.object else None} for m in obj.modifiers],
      'vertex_groups':len(obj.vertex_groups) if obj.type=='MESH' else 0
    }
    if obj.type=='MESH':
        item.update({'vertices':len(obj.data.vertices), 'faces':len(obj.data.polygons),
          'triangulated_faces_approx':sum(max(0,len(p.vertices)-2) for p in obj.data.polygons),
          'shape_key_count':len(obj.data.shape_keys.key_blocks) if obj.data.shape_keys else 0,
          'shape_key_names':[x.name for x in obj.data.shape_keys.key_blocks][:100] if obj.data.shape_keys else [],
          'uv_layers':len(obj.data.uv_layers),
          'vertex_group_names':[g.name for g in obj.vertex_groups][:40]})
    if obj.type=='ARMATURE':
        item['bone_count']=len(obj.data.bones)
        item['bone_names']=[b.name for b in obj.data.bones][:200]
    items.append(item)
report={
  'blender_version':bpy.app.version_string,
  'file':bpy.data.filepath,
  'scene_names':[x.name for x in bpy.data.scenes],
  'collections':[{'name':x.name,'objects':[o.name for o in x.objects][:80]} for x in bpy.data.collections],
  'objects_total':len(objs),
  'object_type_counts':dict(collections.Counter(o.type for o in objs)),
  'objects':items,
  'materials':[{'name':m.name,'uses_nodes':bool(m.use_nodes),'textures':[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m.use_nodes and m.node_tree else []} for m in bpy.data.materials],
  'images':[{'name':im.name,'filepath':im.filepath,'packed':bool(im.packed_file),'size':list(im.size)} for im in bpy.data.images],
  'actions':[a.name for a in bpy.data.actions],
  'hair_naming_candidates':[o.name for o in objs if any(w in o.name.lower() for w in ('hair','wig','scalp','bang','braid','strand','ponytail','eyebrow','lash'))],
  'clothes_naming_candidates':[o.name for o in objs if any(w in o.name.lower() for w in ('shirt','dress','shoe','top','pants','outfit','cloth','skirt','bra','suit','bottom','undies'))],
  'particle_system_count':sum(len(o.particle_systems) for o in objs),
  'scene_render_engine':bpy.context.scene.render.engine,
}
pathlib.Path('reports').mkdir(exist_ok=True)
pathlib.Path('reports/amber-blender-scene.json').write_text(json.dumps(report,indent=2)+'\n')
print('AMBER_INSPECTION',json.dumps({'total':report['objects_total'],'types':report['object_type_counts'],'hair_candidates':report['hair_naming_candidates'],'clothes_candidates':report['clothes_naming_candidates'],'actions':report['actions'][:20]}))
