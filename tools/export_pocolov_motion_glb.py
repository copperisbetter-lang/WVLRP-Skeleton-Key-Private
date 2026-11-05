import bpy,pathlib,json,math
src='/tmp/pocolov-motion/Pocolov Hair 06.fbx'
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=src, use_image_search=True)
obj=bpy.data.objects.get('Hair_06')
if not obj or obj.type!='MESH': raise RuntimeError('Hair_06 not found')
before={'source':'Pocolov Hair 06.fbx','vertices':len(obj.data.vertices),'triangles':sum(max(0,len(p.vertices)-2) for p in obj.data.polygons),'materials':[],'images':[]}
for mat in obj.data.materials:
    if mat is None:continue
    item={'name':mat.name,'image_names':[]}
    if mat.use_nodes and mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type=='TEX_IMAGE' and node.image:item['image_names'].append(node.image.name)
    before['materials'].append(item)
for img in bpy.data.images: before['images'].append({'name':img.name,'filepath':img.filepath,'exists':pathlib.Path(bpy.path.abspath(img.filepath)).exists()})
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
outfile='/tmp/pocolov-motion/PocolovHair06-view.glb'
bpy.ops.export_scene.gltf(filepath=outfile,export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT')
p=pathlib.Path(outfile)
assert p.is_file() and p.stat().st_size>1000
before.update({'export_bytes':p.stat().st_size})
pathlib.Path('/tmp/pocolov-motion/export-summary.json').write_text(json.dumps(before,indent=2))
print('POCOLOV_EXPORT',json.dumps(before)[:5000])
