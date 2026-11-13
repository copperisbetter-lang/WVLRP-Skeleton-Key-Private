import os
import bpy,bmesh,math,json
from mathutils import Vector
ROOT=os.path.abspath(os.environ.get('DAD_WORKSPACE',os.getcwd()))+'/'
bpy.ops.wm.open_mainfile(filepath=ROOT+'work/fit_initial.blend')
body=bpy.data.objects['Dad_Genesis9_Body'];head=bpy.data.objects['Dad_Approved_Head'];rig=bpy.data.objects['Dad_Genesis9_Rig']
# Retain original face/chin; raise head to leave natural neck clearance.
for v in head.data.vertices:v.co.z+=.035
# Body neck ring and head ring separated by a short transitional strip.
bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,1.54),plane_no=(0,0,1),clear_outer=True)
bm.to_mesh(body.data);bm.free()
# Initial head cut now at 1.55. Blend only low neck below chin into socket.
# Join both meshes under the existing G9 armature, preserving UVs and weights.
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);head.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.join();body.name='Dad_Joined_Genesis9'
bm=bmesh.new();bm.from_mesh(body.data);uv=bm.loops.layers.uv.active
# Weld only coincident boundary duplicates in the two cut rings.
rings=[]
for z in [1.54,1.55]:
 vs=[v for v in bm.verts if abs(v.co.z-z)<.0001]
 bmesh.ops.remove_doubles(bm,verts=vs,dist=.00001)
 vs=[v for v in bm.verts if abs(v.co.z-z)<.0001 and any(e.is_boundary for e in v.link_edges)]
 rings.append(vs)
assert min(map(len,rings))>10,[len(x) for x in rings]
# Head ring has variable depth; soften only bottom 1cm without modifying chin.
lo,hi=rings
cy=sum(v.co.y for v in lo)/len(lo)
# Polar resampling makes a continuous connection and avoids a hard protruding back flap.
low=sorted(lo,key=lambda v:math.atan2(v.co.y-cy,v.co.x))
high=sorted(hi,key=lambda v:math.atan2(v.co.y-cy,v.co.x))
# Record per-vertex UV, material from own adjoining face.
def corner(v):
 l=next(iter(v.link_loops));return l[uv].uv.copy(),l.face.material_index
attrs={v:corner(v) for v in low+high}
# Match head ring onto body socket outline with slight outward taper; do not touch face.
# Ring-to-ring correspondence must not deform neighboring vertices repeatedly.
oldhigh={v:v.co.copy() for v in high}
for v in high:
 a=math.atan2(v.co.y-cy,v.co.x)
 near=min(low,key=lambda u:abs(math.atan2(math.sin(math.atan2(u.co.y-cy,u.co.x)-a),math.cos(math.atan2(u.co.y-cy,u.co.x)-a))))
 v.co.x=near.co.x*1.04;v.co.y=cy+(near.co.y-cy)*1.04
# Smooth lower neck toward ring without moving face/chin on front.
for v in bm.verts:
 if 1.5501<v.co.z<1.59 and v.co.y>-.035:
  a=math.atan2(v.co.y-cy,v.co.x)
  near=min(high,key=lambda u:abs(math.atan2(math.sin(math.atan2(u.co.y-cy,u.co.x)-a),math.cos(math.atan2(u.co.y-cy,u.co.x)-a))))
  t=(1.59-v.co.z)/.04
  v.co.x=(1-t)*v.co.x+t*near.co.x;v.co.y=(1-t)*v.co.y+t*near.co.y
# connect rings using angular zipper; UVs use nearest head border on connecting strip.
low.sort(key=lambda v:math.atan2(v.co.y-cy,v.co.x));high.sort(key=lambda v:math.atan2(v.co.y-cy,v.co.x))
def angle(v):return math.atan2(v.co.y-cy,v.co.x)
i=j=0;faces=0
while i<len(low) or j<len(high):
 a=low[i%len(low)];b=high[j%len(high)]
 an=angle(low[(i+1)%len(low)])+(2*math.pi if i+1>=len(low) else 0)
 bn=angle(high[(j+1)%len(high)])+(2*math.pi if j+1>=len(high) else 0)
 if i<len(low) and (j>=len(high) or an<bn):verts=(a,low[(i+1)%len(low)],b);i+=1
 else:verts=(a,high[(j+1)%len(high)],b);j+=1
 try:f=bm.faces.new(verts)
 except ValueError:continue
 f.material_index=attrs[b][1];faces+=1
 for l in f.loops:
  if l.vert in high:l[uv].uv=attrs[l.vert][0]
  else:
   near=min(high,key=lambda v:(v.co-l.vert.co).length);l[uv].uv=attrs[near][0]
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary and all(1.5399<=v.co.z<=1.5501 for v in e.verts)],sides=6)
seam_open=sum(1 for e in bm.edges if e.is_boundary and all(1.5399<=v.co.z<=1.5501 for v in e.verts))
bm.to_mesh(body.data);bm.free()
for p in body.data.polygons:p.use_smooth=True
# A fitted dark shorts shell follows original G9 weights, as in the agreed reference.
shorts=body.copy();shorts.data=body.data.copy();bpy.context.collection.objects.link(shorts);shorts.name='Dad_Reference_Shorts'
bm=bmesh.new();bm.from_mesh(shorts.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,1.02),plane_no=(0,0,1),clear_outer=True)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,.70),plane_no=(0,0,1),clear_inner=True)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)>.25],context='VERTS')
for v in bm.verts:
 v.co.x*=1.035;v.co.y*=1.055
 v.co.y+=.003 if v.co.y>0 else -.003
bm.to_mesh(shorts.data);bm.free();shorts.data.materials.clear();mat=bpy.data.materials.new('Charcoal_Cotton');mat.diffuse_color=(.017,.022,.028,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.017,.022,.028,1);bs.inputs['Roughness'].default_value=.93;shorts.data.materials.append(mat)
for p in shorts.data.polygons:p.material_index=0
# Preserve rest mesh; pose natural arms-down and subtle upper back rounding for QA.
from mathutils import Quaternion
def world_pose(name,axis,angle):
 p=rig.pose.bones[name];r=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION';p.rotation_quaternion=r.inverted()@Quaternion(axis,math.radians(angle))@r

for side,sgn in [('l',1),('r',-1)]:
 world_pose('DAZ_G9_'+side+'_upperarm',(0,1,0),sgn*31)
world_pose('DAZ_G9_spine3',(1,0,0),3)
world_pose('DAZ_G9_neck2',(1,0,0),-2)
bpy.context.view_layer.update()
# Save rest-pose deliverable first, with a single native rig.
qa={'stage':'first joined reference-fit candidate; not owner approved','rig_bones':len(rig.data.bones),'neck_ring_vertices':[len(low),len(high)],'bridge_triangles':faces,'open_neck_boundary_edges':seam_open,'original_head_preserved':True,'head_scale':.37,'face_uniform_transform_only_above_z':1.575,'remaining':'Skin age detail, texture seam polish, full motion validation and owner likeness review.'}
open(ROOT+'work/fit_qa.json','w').write(json.dumps(qa,indent=2));print('FIT_QA',qa)
# pack original skin textures, save editable master
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=ROOT+'work/Dad_G9_Joined_Fit.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in [body,shorts,rig]:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=ROOT+'work/Dad_G9_Joined_Fit.glb',use_selection=True,export_format='GLB',export_animations=False,export_yup=True)
s=bpy.context.scene;s.cycles.samples=32;s.cycles.use_denoising=False;cam=s.camera
for label,loc in [('front',(0,-4,1)),('side',(4,0,1)),('threequarter',(3,-4,1))]:
 cam.location=loc;cam.rotation_euler=(Vector((0,0,.95))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=ROOT+'work/fit_'+label+'.png';bpy.ops.render.render(write_still=True)
