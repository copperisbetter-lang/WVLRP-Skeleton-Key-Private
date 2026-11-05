import bpy,json,pathlib,hashlib,io,base64,gzip,struct
out=pathlib.Path('reports/hair2-viewer');out.mkdir(parents=True,exist_ok=True)
base=pathlib.Path('/tmp/hair2')
res={}
for lod in (1,2):
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.object.delete(use_global=False)
 path=base/'LODs'/f'Female_Adult_001_HairCard_LOD{lod}.fbx'
 bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
 meshes=[x for x in bpy.data.objects if x.type=='MESH']
 if len(meshes)!=1:raise ValueError(f'LOD{lod} has {len(meshes)} meshes')
 hair=meshes[0]
 mesh=hair.data
 # Use actual owner-provided hair-card mesh and UVs. No new strands or cards are fabricated.
 mat=bpy.data.materials.new(f'Hair2_OriginalCards_LOD{lod}_TrialBrown')
 mat.use_nodes=True
 mat.diffuse_color=(.20,.105,.066,1)
 p=mat.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(.20,.105,.066,1)
 p.inputs['Roughness'].default_value=.73
 p.inputs['Metallic'].default_value=0.0
 p.inputs['Alpha'].default_value=.88
 mat.use_backface_culling=False
 mesh.materials.clear();mesh.materials.append(mat)
 bpy.ops.object.select_all(action='DESELECT');hair.select_set(True);bpy.context.view_layer.objects.active=hair
 glb=pathlib.Path('/tmp/hair2')/f'Hair2Ponytail_LOD{lod}.glb'
 bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT')
 raw=glb.read_bytes()
 assert raw[:4]==b'glTF'
 data=gzip.compress(raw,compresslevel=9,mtime=0)
 enc=base64.b64encode(data).decode('ascii')
 dest=out/f'lod{lod}';dest.mkdir(parents=True,exist_ok=True)
 pieces=[enc[i:i+60000] for i in range(0,len(enc),60000)]
 for i,piece in enumerate(pieces):
  (dest/f'piece{i:02}.txt').write_text(piece)
 verts=[tuple(v.co) for v in mesh.vertices]
 if verts:
  lows=[min(p[i] for p in verts) for i in range(3)]
  highs=[max(p[i] for p in verts) for i in range(3)]
 else:lows=highs=None
 stat={'lod':lod,'source':path.name,'triangles':sum(len(poly.vertices)-2 for poly in mesh.polygons),'vertices':len(mesh.vertices),
   'uv_layers':len(mesh.uv_layers),'bounds_min':lows,'bounds_max':highs,
   'glb_bytes':len(raw),'gzip_bytes':len(data),'gzip_sha256':hashlib.sha256(data).hexdigest(),
   'glb_sha256':hashlib.sha256(raw).hexdigest(),'base64_bytes':len(enc),'pieces':len(pieces),'chunk_names':[f'piece{i:02}' for i in range(len(pieces))],
   'native_hair_rig':False,'native_animations':0,
   'note':'Original FBX hair cards, temporary trial color (no alpha cutout atlas in Hair2 ZIP), simulation only'}
 res[f'lod{lod}']=stat
 print('HAIR2_VIEWER_EXPORT',json.dumps(stat))
(out/'manifest.json').write_text(json.dumps(res,indent=2)+'\n')
