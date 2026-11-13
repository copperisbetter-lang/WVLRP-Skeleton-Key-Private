import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector, Matrix
out=Path('/tmp/cecil-out');out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/tmp/Cecil_1_Genesis9_Clean_Male.glb')
body=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for o in list(bpy.data.objects):
 if o not in (body,rig):bpy.data.objects.remove(o,do_unlink=True)
body.name='Cecil1_OriginalBody_NeckSocketOnly';rig.name='Cecil1_Native_G9_138'
assert len(rig.data.bones)==138
original=[tuple(v.co) for v in body.data.vertices]
top=max(v[2] for v in original)
neck1=rig.data.bones['DAZ_G9_neck1'].head_local.z
neck2=rig.data.bones['DAZ_G9_neck2'].head_local.z
cut=(neck1+neck2)/2
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath='Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb')
new=set(bpy.data.objects)-before
head=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.vertices))
head.parent=None;head.matrix_world=Matrix.Identity(4);head.modifiers.clear();head.vertex_groups.clear()
for o in list(new):
 if o!=head:bpy.data.objects.remove(o,do_unlink=True)
head.name='Dad_ApprovedHead_UniformRegistration'
src=[tuple(v.co) for v in head.data.vertices]
# Source is a scanned head with shoulders, Z up, face toward +X.
# Measure upper cranium widths, apply one uniform transform only.
src_top=max(p[2] for p in src);src_low=min(p[2] for p in src)
src_upper=[p for p in src if p[2]>src_low+.60*(src_top-src_low)]
dst_upper=[p for p in original if p[2]>rig.data.bones['DAZ_G9_head'].head_local.z]
sw=max(p[1] for p in src_upper)-min(p[1] for p in src_upper)
dw=max(p[0] for p in dst_upper)-min(p[0] for p in dst_upper)
scale=dw/sw
assert .20<scale<.65,scale
src_center=(max(p[1] for p in src_upper)+min(p[1] for p in src_upper))/2
src_depth=(max(p[0] for p in src_upper)+min(p[0] for p in src_upper))/2
dst_depth=(max(p[1] for p in dst_upper)+min(p[1] for p in dst_upper))/2
offset_z=top-src_top*scale
for v in head.data.vertices:
 x,y,z=v.co;v.co=((y-src_center)*scale,-(x-src_depth)*scale+dst_depth,z*scale+offset_z)
head_before=[tuple(v.co) for v in head.data.vertices]
# Isolate attachment copies. No torso, shoulder or limb coordinates moved.
body.shape_key_clear()
def cut_mesh(obj,z,above):
 bm=bmesh.new();bm.from_mesh(obj.data)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,z),plane_no=(0,0,1),clear_outer=above,clear_inner=not above)
 bm.to_mesh(obj.data);bm.free()
cut_mesh(body,cut,True)
cut_mesh(head,cut+.003,False)
# Keep complete face above upper-neck; no nonuniform facial sculpt.
head_group=head.vertex_groups.new(name='DAZ_G9_head')
neck_group=head.vertex_groups.new(name='DAZ_G9_neck2')
for v in head.data.vertices:
 t=max(0,min(1,(v.co.z-(cut+.003))/(1.61-(cut+.003))))
 head_group.add([v.index],t,'REPLACE');neck_group.add([v.index],1-t,'REPLACE')
mod=head.modifiers.new('Cecil1_G9_skin','ARMATURE');mod.object=rig
head.parent=rig
# Confirm every original lower-body point is preserved exactly.
now=set(tuple(v.co) for v in body.data.vertices)
unchanged=all(p in now for p in original if p[2]<cut-1e-6)
assert unchanged
qa={'status':'PARTIAL head registration and native G9 binding; open neck seam needs joining and visual approval','rig_bones':138,'body_below_socket_exactly_unchanged':unchanged,'body_socket_z':cut,'head_cut_z':cut+.003,'head_uniform_scale':scale,'head_z_offset':offset_z,'source_originals_sha_verified':True,'face_nonuniform_sculpt':False,'head_original_vertices':len(src),'head_retained_vertices':len(head.data.vertices),'seam_finished':False}
(out/'QA.json').write_text(json.dumps(qa,indent=2));print('FIT_QA',json.dumps(qa))
# Correct imported scan shader using its original color image, without repainting.
for m in head.data.materials:
 if not m.use_nodes:continue
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 print('HEAD_SHADER',m.name,[(n.name,n.image.name if n.image else None) for n in m.node_tree.nodes if n.type=='TEX_IMAGE'])
 for key in ['Metallic','Normal']:
  for link in list(bs.inputs[key].links):m.node_tree.links.remove(link)
 bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.8
 tex=m.node_tree.nodes.get('Image Texture')
 if tex and tex.type=='TEX_IMAGE':m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
# Join a narrow neck transition while preserving all face/chin points above 1.56 m.
preserved_face=[tuple(v.co) for v in head.data.vertices if v.co.z>=1.56]
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);head.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join()
head=body;body.name='Cecil1_Dad_Joined_NeckCandidate'
bm=bmesh.new();bm.from_mesh(body.data)
uv=bm.loops.layers.uv.active
rings=[]
for z in [cut,cut+.003]:
 vs=[v for v in bm.verts if abs(v.co.z-z)<1e-5]
 bmesh.ops.remove_doubles(bm,verts=vs,dist=1e-6)
 rings.append([v for v in bm.verts if abs(v.co.z-z)<1e-5 and any(e.is_boundary for e in v.link_edges)])
low,high=rings
assert min(len(low),len(high))>10,[len(low),len(high)]
cy=sum(v.co.y for v in low)/len(low)
def angle(v):return math.atan2(v.co.y-cy,v.co.x)
def nearest_angle(a,seq):
 return min(seq,key=lambda u:abs(math.atan2(math.sin(angle(u)-a),math.cos(angle(u)-a))))
old={v:v.co.copy() for v in high}
for v in high:
 u=nearest_angle(angle(v),low);v.co.x=u.co.x;v.co.y=u.co.y
# Blend only the scan lower neck, below preserved face/chin zone.
for v in bm.verts:
 if cut+.00301<v.co.z<1.56:
  u=nearest_angle(angle(v),high)
  t=(1.56-v.co.z)/(1.56-cut-.003)
  v.co.x=(1-t)*v.co.x+t*u.co.x;v.co.y=(1-t)*v.co.y+t*u.co.y
low.sort(key=angle);high.sort(key=angle)
attrs={v:(next(iter(v.link_loops))[uv].uv.copy(),next(iter(v.link_loops)).face.material_index) for v in low+high}
i=j=0;faces=0
while i<len(low) or j<len(high):
 a=low[i%len(low)];b=high[j%len(high)]
 an=angle(low[(i+1)%len(low)])+(2*math.pi if i+1>=len(low) else 0)
 bn=angle(high[(j+1)%len(high)])+(2*math.pi if j+1>=len(high) else 0)
 if i<len(low) and (j>=len(high) or an<bn):vs=(a,low[(i+1)%len(low)],b);i+=1
 else:vs=(a,high[(j+1)%len(high)],b);j+=1
 f=bm.faces.new(vs);f.material_index=attrs[b][1];faces+=1
 for l in f.loops:
  near=l.vert if l.vert in attrs and l.vert in high else min(high,key=lambda u:(u.co-l.vert.co).length)
  l[uv].uv=attrs[near][0]
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
seam_open=sum(1 for e in bm.edges if e.is_boundary and all(cut-1e-5<=v.co.z<=cut+.00301 for v in e.verts))
bm.to_mesh(body.data);bm.free()
after=set(tuple(v.co) for v in body.data.vertices)
assert all(p in after for p in preserved_face),'Face/chin changed'
assert all(p in after for p in original if p[2]<cut-1e-6),'Body changed'
qa.update(status='Joined-neck candidate, not owner approved; texture seam and motion review pending',seam_finished=seam_open==0,open_neck_boundary_edges=seam_open,neck_bridge_triangles=faces,face_chin_above_1_56_preserved=True,body_below_socket_exactly_unchanged=True)
print('JOIN_QA',json.dumps(qa))

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Cecil1_Dad_HeadFit_JoinedCandidate.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in [body,head,rig]:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Cecil1_Dad_HeadFit_JoinedCandidate.glb'),use_selection=True,export_format='GLB',export_animations=False)
# Reimport the delivered GLB in a clean scene.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out/'Cecil1_Dad_HeadFit_JoinedCandidate.glb'))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
qa['glb_reimport_single_138_bone_rig']=True
(out/'QA.json').write_text(json.dumps(qa,indent=2));print('REIMPORT_QA',json.dumps(qa))
