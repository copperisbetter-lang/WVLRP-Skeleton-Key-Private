"""Export authentic Gina5 native Blender candidate as inline-compressed geometry.
This never uploads to public web. Captures REAL evaluated body mesh (new body sculpt active).
Previews are decimated for Android, not inspection-grade source geometry.
"""
import bpy,bmesh,json,gzip,base64,struct,sys,hashlib,math
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2:raise SystemExit("Usage: blender -b --python export_inline_geometry.py -- SAVED.blend OUTPUT_DIR")
blend,out=map(Path,args);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()))
body=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
assert len(body.data.shape_keys.key_blocks)==38
assert body.data.shape_keys.key_blocks.get('Fresh_Native_Rest_20261121').value==1
assert len(body.data.vertices)==69367
def decimated_body():
    deps=bpy.context.evaluated_depsgraph_get()
    deps.update()
    ev=body.evaluated_get(deps)
    mesh=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
    obj=bpy.data.objects.new("INLINE_REAL_GINA_DECIMATED",mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.matrix_world=body.matrix_world.copy()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new(name="mobile_preview_lod",type="DECIMATE")
    mod.ratio=0.035
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj
obj=decimated_body()
verts=[obj.matrix_world@v.co for v in obj.data.vertices]
# Three expects Y up (Blender is Z-up). World coordinates x,y,z -> x,z,-y.
xyz=[(p.x,p.z,-p.y) for p in verts]
lo=[min(p[i] for p in xyz) for i in range(3)]
hi=[max(p[i] for p in xyz) for i in range(3)]
sc=[hi[i]-lo[i] for i in range(3)]
assert min(sc)>0
# binary: 12 byte header # verts, # triangle count, 6 floats lo/hi, u16 quant XYZ, u16 triangle indices, u8 material code per face
faces=[]
mats=[]
for poly in obj.data.polygons:
    vv=list(poly.vertices)
    for j in range(1,len(vv)-1):
        faces.append((vv[0],vv[j],vv[j+1]))
        mats.append(poly.material_index)
assert len(xyz)<65536
raw=bytearray(struct.pack('<II6f',len(xyz),len(faces),*(lo+hi)))
for p in xyz:
    raw.extend(struct.pack('<HHH',*(round(65535*(p[i]-lo[i])/sc[i]) for i in range(3))))
for tri in faces:raw.extend(struct.pack('<HHH',*tri))
raw.extend(bytes(m%256 for m in mats))
z=base64.b64encode(gzip.compress(bytes(raw),compresslevel=9)).decode()
names=[m.name if m else None for m in obj.data.materials]
summary={
 "status":"real native Gina evaluated geometry, reduced resolution for in-chat mobile display only",
 "blender_source_file":str(blend),
 "glb_source_sha256":"1f30b81b2e59484251ba71ecef6c0987ca4ea9172534340c6c156dddead976a4",
 "preview_vertices":len(xyz),
 "preview_triangles":len(faces),
 "bbox_yup":list(zip(lo,hi)),
 "materials":names,
 "payload_b64_gzip_len":len(z),
 "uncompressed_binary_bytes":len(raw),
 "mobile_scene":"Model rendered without original 4K skin textures or animation for inline compatibility",
 "geometry_from_actual_saved_blender_rebuild":True,
 "requires_visual_approval":True
}
(out/'gina_native_inline_manifest.json').write_text(json.dumps(summary,indent=2))
(out/'gina_native_inline_payload.txt').write_text(z)
print('PASS ACTUAL GINA INLINE REAL GEOMETRY:',json.dumps(summary))
