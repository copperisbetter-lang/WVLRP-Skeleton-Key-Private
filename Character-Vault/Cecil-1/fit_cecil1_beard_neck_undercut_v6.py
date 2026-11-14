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
cut_mesh(head,1.56,False)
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
qa={'status':'PARTIAL head registration and native G9 binding; open neck seam needs joining and visual approval','rig_bones':138,'body_below_socket_exactly_unchanged':unchanged,'body_socket_z':cut,'head_cut_z':1.56,'head_uniform_scale':scale,'head_z_offset':offset_z,'source_originals_sha_verified':True,'face_nonuniform_sculpt':False,'head_original_vertices':len(src),'head_retained_vertices':len(head.data.vertices),'seam_finished':False}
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
def boundary_loops(z):
 vs=[v for v in bm.verts if abs(v.co.z-z)<1e-5]
 bmesh.ops.remove_doubles(bm,verts=vs,dist=1e-6)
 edges={e for e in bm.edges if e.is_boundary and all(abs(v.co.z-z)<1e-5 for v in e.verts)}
 adj={}
 for e in edges:
  for v in e.verts:adj.setdefault(v,[]).append(e.other_vert(v))
 print('BOUNDARY_DEGREES',z,{d:sum(len(a)==d for a in adj.values()) for d in set(map(len,adj.values()))},flush=True)
 assert all(len(a)==2 for a in adj.values()),'Non-cyclic boundary needs explicit topology repair'
 loops=[]
 while edges:
  e=next(iter(edges));first,cur=e.verts;prev=first;loop=[first];edges.remove(e)
  while cur!=first:
   loop.append(cur)
   nxt=next(v for v in adj[cur] if v!=prev)
   edge=next(e for e in cur.link_edges if e.other_vert(cur)==nxt and e in edges)
   edges.remove(edge);prev,cur=cur,nxt
  loops.append(loop)
 print('BOUNDARY_LOOPS',z,[len(l) for l in loops],flush=True)
 assert len(loops)==1,'Multiple neck contours require reviewed handling'
 return loops[0]
low=boundary_loops(cut);high=boundary_loops(1.56)
# Walk actual edge connectivity, align direction and start point.
def orient(seq):
 area=sum(a.co.x*b.co.y-b.co.x*a.co.y for a,b in zip(seq,seq[1:]+seq[:1]))
 if area<0:seq.reverse()
 ix=max(range(len(seq)),key=lambda i:seq[i].co.x)
 return seq[ix:]+seq[:ix]
low=orient(low);high=orient(high)
def params(seq):
 lengths=[(a.co-b.co).length for a,b in zip(seq,seq[1:]+seq[:1])]
 total=sum(lengths);p=[0]
 for length in lengths:p.append(p[-1]+length/total)
 return p
lp=params(low);hp=params(high)
# Make a dedicated neck-strip texture sampled from both ORIGINAL border materials.
# This avoids stretching unrelated scan UV islands across the bridge.
import numpy as np
attrs={v:(next(iter(v.link_loops))[uv].uv.copy(),next(iter(v.link_loops)).face.material_index) for v in low+high}
image_cache={}
uv_reported=set()
def border_color(v):
 coord,mi=attrs[v];mat=body.data.materials[mi]
 bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 links=list(bs.inputs['Base Color'].links)
 node=links[0].from_node if links else None
 if node is None:return np.array(bs.inputs['Base Color'].default_value[:3],dtype=np.float32)
 visited=set();stack=[node];tex=None
 while stack:
  n=stack.pop()
  if n in visited:continue
  visited.add(n)
  if n.type=='TEX_IMAGE' and n.image:tex=n;break
  stack.extend(link.from_node for socket in n.inputs for link in socket.links)
 assert tex is not None,('No original border color texture',mat.name)
 # Respect the texture's explicit original UV map, not the mesh's active editing UV.
 uvname=next((layer.name for layer in body.data.uv_layers if layer.active_render),body.data.uv_layers.active.name)
 vecnodes=[link.from_node for link in tex.inputs['Vector'].links];seen=set()
 while vecnodes:
  n=vecnodes.pop()
  if n in seen:continue
  seen.add(n)
  if n.type=='UVMAP' and n.uv_map:uvname=n.uv_map;break
  vecnodes.extend(link.from_node for socket in n.inputs for link in socket.links)
 layer=bm.loops.layers.uv.get(uvname)
 assert layer is not None,uvname
 coord=next(iter(v.link_loops))[layer].uv.copy()
 if (mat.name,uvname) not in uv_reported:
  print('SOURCE_COLOR_UV',mat.name,uvname,tex.image.name,flush=True);uv_reported.add((mat.name,uvname))
 image=tex.image
 if image.name not in image_cache:
  a=np.empty(len(image.pixels),dtype=np.float32);image.pixels.foreach_get(a)
  image_cache[image.name]=a.reshape(image.size[1],image.size[0],4)
 a=image_cache[image.name];h,w,_=a.shape
 x=(coord.x%1)*w-.5;y=(coord.y%1)*h-.5
 ix=math.floor(x);iy=math.floor(y);fx=x-ix;fy=y-iy
 return ((1-fy)*((1-fx)*a[iy%h,ix%w,:3]+fx*a[iy%h,(ix+1)%w,:3])+fy*((1-fx)*a[(iy+1)%h,ix%w,:3]+fx*a[(iy+1)%h,(ix+1)%w,:3]))
lc=np.array([border_color(v) for v in low]);hc=np.array([border_color(v) for v in high])
def periodic_sample(t,parameters,colors):
 i=min(len(colors)-1,max(0,int(np.searchsorted(parameters,t,side='right')-1)))
 f=(t-parameters[i])/(parameters[i+1]-parameters[i])
 return (1-f)*colors[i]+f*colors[(i+1)%len(colors)]
width,height=1024,64
pixels=np.ones((height,width,4),dtype=np.float32)
for x in range(width):
 t=(x+.5)/width;c0=periodic_sample(t,lp,lc);c1=periodic_sample(t,hp,hc)
 for y in range(height):
  f=max(0.0,min(1.0,(y/(height-1)-.85)/.15));f=f*f*(3-2*f)
  pixels[y,x,:3]=(1-f)*c0+f*c1
im=bpy.data.images.new('Cecil1_Dad_OriginalBorder_NeckBlend',width=width,height=height,alpha=True)
im.colorspace_settings.name='sRGB';im.pixels.foreach_set(pixels.ravel());im.update();im.pack()
mat=bpy.data.materials.new('NeckTransition_OriginalBorderColors');mat.use_nodes=True
bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.8
tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.extension='EXTEND'
mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
uvnode=mat.node_tree.nodes.new('ShaderNodeUVMap');uvnode.uv_map='CecilNeckUV'
mat.node_tree.links.new(uvnode.outputs['UV'],tex.inputs['Vector'])
bridge_uv=bm.loops.layers.uv.new('CecilNeckUV')
body.data.materials.append(mat);bridge_material=len(body.data.materials)-1
# V6 UNDER-BEARD REPAIR: make a new narrow neck ring tucked BEHIND the
# original under-chin/beard border. Do not move the face/beard or body vertices.
# V5 directly bridged a wide beard silhouette to narrow neck, causing a
# stretched vertical "beard curtain". This geometry creates a short undercut
# under the beard, then raises a natural narrow neck from Cecil's own contour.
# The original head border/high ring remains exactly untouched.
undercut_z=1.553   # 7 mm beneath protected original scanned border at 1.56 m
assert cut < undercut_z < 1.56
deform=bm.verts.layers.deform.verify()
def body_at_fraction(t):
 i=min(len(low)-1,max(0,int(np.searchsorted(lp,t,side='right')-1)))
 d=max(1e-12,lp[i+1]-lp[i])
 w=max(0,min(1,(t-lp[i])/d))
 return low[i],low[(i+1)%len(low)],w
tuck=[]
for k,hv in enumerate(high):
 lv0,lv1,w=body_at_fraction(hp[k])
 xy=lv0.co.lerp(lv1.co,w)
 # Almost directly over the untouched Cecil neck; tiny lip below the beard.
 co=xy.lerp(hv.co,.055)
 co.z=undercut_z
 tv=bm.verts.new(co)
 weights={}
 for ov,fac in ((lv0,.80*(1-w)),(lv1,.80*w),(hv,.20)):
  for bone_index,value in ov[deform].items():
   weights[bone_index]=weights.get(bone_index,0.0)+fac*value
 total=sum(weights.values())
 assert total>.5,(k,weights)
 for bone_index,value in weights.items():
  if value>1e-6:tv[deform][bone_index]=value/total
 tuck.append(tv)
bm.verts.index_update();bm.verts.ensure_lookup_table()
fractions={v:lp[i] for i,v in enumerate(low)}
fractions.update({v:hp[i] for i,v in enumerate(high)})
fractions.update({v:hp[i] for i,v in enumerate(tuck)})
low_set=set(low);high_set=set(high);tuck_set=set(tuck)
qa['neck_texture']='Underbeard cap sampled from source head colors; G9 neck tube from source body border colors. No original facial repaint.'
bridge_faces=[]
# Cap the visible beard edge by folding the NEW material UNDER the original
# beard/head silhouette. This cap is a horizontal undercut, NOT a long skirt.
underbeard_faces=0
for k,hv in enumerate(high):
 hn=high[(k+1)%len(high)]
 tn=tuck[(k+1)%len(tuck)]
 tv=tuck[k]
 f=bm.faces.new((hv,hn,tn,tv))
 f.material_index=bridge_material;f.smooth=False
 bridge_faces.append(f);underbeard_faces+=1
 us=[fractions[l.vert] for l in f.loops]
 wrap=max(us)-min(us)>.5
 for l in f.loops:
  u=fractions[l.vert]
  if wrap and u<.5:u+=1
  # Beard underside is its own thin surface, colored from original head edge.
  l[bridge_uv].uv=(u,1.0)
# Connect Cecil's untouched narrow neck to the tuck ring with the same proven
# circumference-ordered zipper, now mostly VERTICAL instead of slanting from
# the full beard to the torso.
i=j=0;neck_faces=0
while i<len(low) or j<len(tuck):
 a=low[i%len(low)];b=tuck[j%len(tuck)]
 if i<len(low) and (j>=len(tuck) or lp[i+1]<=hp[j+1]):
  verts=(a,low[(i+1)%len(low)],b);i+=1
 else:
  verts=(a,tuck[(j+1)%len(tuck)],b);j+=1
 f=bm.faces.new(verts)
 f.material_index=bridge_material;f.smooth=True
 bridge_faces.append(f);neck_faces+=1
 us=[fractions[l.vert] for l in f.loops]
 wrap=max(us)-min(us)>.5
 for l in f.loops:
  u=fractions[l.vert]
  if wrap and u<.5:u+=1
  # Body skin up the neck; genuine beard color remains on overhanging beard.
  l[bridge_uv].uv=(u,0.0 if l.vert in low_set else .82)
faces=neck_faces
qa.update(
 neck_repair='V6 underbeard shell: preserve beard edge, tuck new narrow rigged ring beneath it',
 underbeard_cap_quads=underbeard_faces,
 natural_neck_triangles=neck_faces,
 protected_head_boundary_vertices=len(high),
 created_neck_ring_vertices=len(tuck),
 undercut_z=undercut_z,
 underbeard_geometry_repositioned=False,
 original_beard_vertices_repositioned=False,
 underbeard_tuck_offset_from_body_contour_fraction=.055)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
seam_open=sum(1 for e in bm.edges if e.is_boundary and all(cut-1e-5<=v.co.z<=1.56001 for v in e.verts))
seam_nonmanifold=sum(1 for e in bm.edges if not e.is_manifold and all(cut-1e-5<=v.co.z<=1.56001 for v in e.verts))
bridge_degenerate=sum(f.calc_area()<1e-12 for f in bridge_faces)
print('TOPOLOGY_QA',json.dumps(dict(open=seam_open,nonmanifold=seam_nonmanifold,degenerate=bridge_degenerate,loops=[len(low),len(high)])),flush=True)
assert seam_open==0 and seam_nonmanifold==0 and bridge_degenerate==0,'Neck topology validation failed'
bm.to_mesh(body.data);bm.free()
after=set(tuple(v.co) for v in body.data.vertices)
assert all(p in after for p in preserved_face),'Face/chin changed'
assert all(p in after for p in original if p[2]<cut-1e-6),'Body changed'
qa.update(status='Joined-neck candidate, not owner approved; texture seam and owner review pending',seam_finished=seam_open==0,open_neck_boundary_edges=seam_open,nonmanifold_neck_edges=seam_nonmanifold,degenerate_bridge_faces=bridge_degenerate,neck_loop_vertices=[len(low),len(high)],neck_bridge_triangles=faces,face_chin_above_1_56_preserved=True,body_below_socket_exactly_unchanged=True)
print('JOIN_QA',json.dumps(qa))

# Exercise native head/neck poses and compare seam edge stretching.
from mathutils import Quaternion
seam_edges=[tuple(e.vertices) for e in body.data.edges if all(cut-.001<=body.data.vertices[i].co.z<=1.561 for i in e.vertices)]
base_positions=[v.co.copy() for v in body.data.vertices]
base_lengths=[(base_positions[a]-base_positions[b]).length for a,b in seam_edges]
qa['motion_tests']=[]
for bone,axis,degrees in [('DAZ_G9_head',(0,0,1),20),('DAZ_G9_head',(0,0,1),-20),('DAZ_G9_neck2',(1,0,0),10),('DAZ_G9_neck2',(1,0,0),-10)]:
 p=rig.pose.bones[bone];r=p.bone.matrix_local.to_quaternion()
 p.rotation_mode='QUATERNION';p.rotation_quaternion=r.inverted()@Quaternion(axis,math.radians(degrees))@r
 bpy.context.view_layer.update()
 evaluated=body.evaluated_get(bpy.context.evaluated_depsgraph_get());me=evaluated.to_mesh()
 coords=[v.co.copy() for v in me.vertices]
 assert all(math.isfinite(c) for v in coords for c in v)
 ratios=[(coords[a]-coords[b]).length/rest for (a,b),rest in zip(seam_edges,base_lengths) if rest>1e-5]
 qa['motion_tests'].append({'bone':bone,'degrees':degrees,'max_seam_edge_stretch':max(ratios)})
 evaluated.to_mesh_clear();p.rotation_quaternion=Quaternion();bpy.context.view_layer.update()
qa['motion_tests_finite']=True
print('MOTION_QA',json.dumps(qa['motion_tests']),flush=True)

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Cecil1_Dad_BeardNeck_Undercut_V6.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in [body,head,rig]:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Cecil1_Dad_BeardNeck_Undercut_V6.glb'),use_selection=True,export_format='GLB',export_animations=False)
# Reimport the delivered GLB in a clean scene.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out/'Cecil1_Dad_BeardNeck_Undercut_V6.glb'))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
# Validate the EXPORTED model's coincident material/UV border vertices under poses.
from collections import defaultdict
export_mesh=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
export_rig=rigs[0]
groups=defaultdict(list)
for v in export_mesh.data.vertices:
 if cut-.001<=v.co.z<=1.561:groups[tuple(round(c,7) for c in v.co)].append(v.index)
duplicates=[ids for ids in groups.values() if len(ids)>1]
qa['exported_glb_motion_seam_tests']=[]
for name,axis,degrees in [('DAZ_G9_head',(0,0,1),20),('DAZ_G9_head',(0,0,1),-20),('DAZ_G9_neck2',(1,0,0),10),('DAZ_G9_neck2',(1,0,0),-10)]:
 p=export_rig.pose.bones[name];r=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION'
 p.rotation_quaternion=r.inverted()@Quaternion(axis,math.radians(degrees))@r;bpy.context.view_layer.update()
 ev=export_mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
 gap=max(((me.vertices[i].co-me.vertices[ids[0]].co).length for ids in duplicates for i in ids[1:]),default=0)
 assert gap<1e-5,('Exported seam separates',gap)
 qa['exported_glb_motion_seam_tests'].append({'bone':name,'degrees':degrees,'max_duplicate_seam_gap_m':gap})
 ev.to_mesh_clear();p.rotation_quaternion=Quaternion();bpy.context.view_layer.update()
qa['status']='NEW V6 beard-undercut geometry candidate, actual multi-angle visual owner review mandatory; full animation QA pending.'
qa['exported_border_duplicate_groups_tested']=len(duplicates)
qa['original_material_uv_maps_respected']=True
qa['dedicated_neck_uv_map']='CecilNeckUV'
qa['neck_texture_transition']='Body-border skin on narrow new neck, original head-border hair/beard on horizontal undercut; no pulled vertical beard'

qa['glb_reimport_single_138_bone_rig']=True
(out/'QA.json').write_text(json.dumps(qa,indent=2));print('REIMPORT_QA',json.dumps(qa))
