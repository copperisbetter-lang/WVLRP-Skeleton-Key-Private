"""Make an EDITABLE V9 Blender checkpoint with Dad's dark scan vertex colors removed.

The blessed V9 GLB already uses the exact V8 binary buffer and only drops
COLOR_0 in JSON. This file updates the editable V8 Blender copy to match.
"""
import bpy,hashlib,json,sys
from pathlib import Path
from mathutils import Vector
src=Path('/tmp/v9-blend/V8.blend')
out=Path('/tmp/v9-blend/Cecil1_Dad_V9_Editable_SkinColorFixed.blend')
bpy.ops.wm.open_mainfile(filepath=str(src))
head=next((o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Dad_Approved_OriginalBeard_SeparateSurface')),None)
assert head is not None, 'Scanned Dad head object not found'
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
body=max((o for o in bpy.data.objects if o.type=='MESH' and o!=head),key=lambda x:len(x.data.vertices))
assert body is not head
def meshsha(o):
 h=hashlib.sha256()
 for v in o.data.vertices: h.update(('|'.join(format(q,'.12g') for q in v.co)+';').encode('ascii'))
 for p in o.data.polygons: h.update((',' .join(map(str,p.vertices))+';').encode('ascii'))
 return h.hexdigest()
head_before=meshsha(head)
body_before=meshsha(body)
colors=[x.name for x in head.data.color_attributes]
assert colors, 'V8 .blend should carry the scanned vertex color(s) seen in GLB'
for attr in list(head.data.color_attributes):
 head.data.color_attributes.remove(attr)
assert len(head.data.color_attributes)==0
assert meshsha(head)==head_before, 'Head mesh positions/faces changed'
assert meshsha(body)==body_before, 'Cecil body changed'
materials=[]
for m in head.data.materials:
 if not m or not m.use_nodes:continue
 bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 assert bs is not None
 img_nodes=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
 assert img_nodes,'original head texture missing'
 links=[link.from_node for link in bs.inputs['Base Color'].links]
 assert any(n.type=='TEX_IMAGE' for n in links),'Original photo not linked to Base Color'
 materials.append(dict(name=m.name,images=[n.image.name for n in img_nodes]))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out))
assert out.stat().st_size>1_000_000
report=dict(status='Editable V9: remove scan color attributes only, original photo skin node preserved',
    original_v8_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
    head_mesh_sha256_before_after=head_before,body_mesh_sha256_before_after=body_before,
    removed_head_color_attributes=colors,head_materials=materials,rig_bones=138,
    editable_blend_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),blend_size=out.stat().st_size)
Path('/tmp/v9-blend/Cecil1_Dad_V9_Editable_QA.json').write_text(json.dumps(report,indent=2))
print('EDITABLE_V9_HEAD_PHOTO_COLOR_MATCH_CHECKPOINT_CREATED',json.dumps(report),flush=True)
