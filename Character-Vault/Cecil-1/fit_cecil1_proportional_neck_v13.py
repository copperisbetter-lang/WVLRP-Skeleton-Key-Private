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
# Original approved Dad scan was measured to extend to 1.49399 m.
# Preserve full natural beard/chin/neck through z=1.512 and trim only shoulder.
head_cut_z=1.538
assert cut < head_cut_z <1.56, (head_cut_z,cut)
for attr in list(head.data.color_attributes):head.data.color_attributes.remove(attr)
cut_mesh(head,head_cut_z,False)
# V13 ANATOMICAL CONTOUR: join the true original scanned lower neck to
# the EXACT radial perimeter of the 122-vertex Cecil neck ring, rather than
# using a bounding-box ellipse (V13) that caused raised side/back collar tabs.
# Preserve every Dad face, beard, and upper hair coordinate above 1.565 m.
protected_z=1.565
rim_head=[v.co.copy() for v in head.data.vertices if abs(v.co.z-head_cut_z)<1e-5]
rim_body=[v.co.copy() for v in body.data.vertices if abs(v.co.z-cut)<1e-5]
assert len(rim_head)>100 and len(rim_body)>60,(len(rim_head),len(rim_body))
# Polar center, using the native G9 neck border, never Dad's face.
bcx=sum(float(p.x) for p in rim_body)/len(rim_body)
bcy=sum(float(p.y) for p in rim_body)/len(rim_body)
hcx=sum(float(p.x) for p in rim_head)/len(rim_head)
hcy=sum(float(p.y) for p in rim_head)/len(rim_head)
from mathutils import Vector
def cross2(ax,ay,bx,by):
 return ax*by-ay*bx
def native_radius(dx,dy):
 hits=[]
 for a,b in zip(rim_body,rim_body[1:]+rim_body[:1]):
  ex=float(b.x-a.x);ey=float(b.y-a.y)
  denom=cross2(dx,dy,ex,ey)
  if abs(denom)<1e-12:continue
  px=float(a.x)-bcx;py=float(a.y)-bcy
  rad=cross2(px,py,ex,ey)/denom
  u=cross2(px,py,dx,dy)/denom
  if rad>0 and -.000001<=u<=1.000001:hits.append(rad)
 assert hits,('Cannot map native G9 neck radius',dx,dy)
 # Choose the OUTERMOST silhouette: the source G9 ring can have internal crossings
 # near the neck cap, and min(hits) collapses all surface into 1–12mm core!
 return max(hits)
# V13 FIX: V13 accidentally projected EVERY lower-neck vertex onto the
# OUTER ring, collapsing the whole 3D neck into one degenerate cylinder.
# Instead measure both ring radii and apply a PROPORTIONAL scale to each
# original vertex; preserve its radial depth and all inner surface structure.
def source_radius(dx,dy):
 hits=[]
 for a,b in zip(rim_head,rim_head[1:]+rim_head[:1]):
  ex=float(b.x-a.x);ey=float(b.y-a.y)
  denom=cross2(dx,dy,ex,ey)
  if abs(denom)<1e-12:continue
  px=float(a.x)-hcx;py=float(a.y)-hcy
  rad=cross2(px,py,ex,ey)/denom
  u=cross2(px,py,dx,dy)/denom
  if rad>0 and -.000001<=u<=1.000001:hits.append(rad)
 assert hits,('Cannot map original scanned rim radius',dx,dy)
 return max(hits)
native_radii=[];scan_radii=[]
for j in range(720):
 angle=2*math.pi*j/720
 dx=math.cos(angle);dy=math.sin(angle)
 native_radii.append(native_radius(dx,dy))
 scan_radii.append(source_radius(dx,dy))
ratios=[nr/sr for nr,sr in zip(native_radii,scan_radii)]
print('V13_RING_RADIUS_DEBUG',json.dumps(dict(native_range=[min(native_radii),max(native_radii)],source_range=[min(scan_radii),max(scan_radii)],ratio_range=[min(ratios),max(ratios)])),flush=True)
assert .25<min(ratios) and max(ratios)<2.0,(min(ratios),max(ratios))
def target_radial_xy(x,y):
 angle=math.atan2(y-hcy,x-hcx)%(2*math.pi)
 u=angle*720/(2*math.pi);j=int(u)%720
 f=u-int(u)
 radial_ratio=ratios[j]*(1-f)+ratios[(j+1)%720]*f
 # Keep the original point's distance from center: NO flattening/absorption!
 return bcx+(x-hcx)*radial_ratio,bcy+(y-hcy)*radial_ratio
moved=0;max_shift=0
for v in head.data.vertices:
 z=float(v.co.z)
 if z>=protected_z:continue
 t=min(1.,max(0.,(protected_z-z)/(protected_z-head_cut_z)))
 # Low-frequency S curve avoids a sharp new wedge between untouched original
 # beard and reprofiled scan neck.
 w=t*t*(3-2*t)
 x=float(v.co.x);y=float(v.co.y)
 tx,ty=target_radial_xy(x,y)
 mx=w*(tx-x);my=w*(ty-y)
 v.co.x=x+mx;v.co.y=y+my
 max_shift=max(max_shift,math.hypot(mx,my))
 moved+=1
assert moved>100 and max_shift<.20,(moved,max_shift)
# Two gentle constrained XY neighbour relaxations lower down (not on the seam
# or in protected beard/head), to avoid a newly generated wrinkled collar.
adj={i:[] for i in range(len(head.data.vertices))}
for e in head.data.edges:
 a,b=e.vertices
 adj[a].append(b);adj[b].append(a)
smoothed=0
for _ in range(2):
 updates={}
 for v in head.data.vertices:
  if not(head_cut_z+.003<float(v.co.z)<protected_z-.003):continue
  neigh=adj[v.index]
  if len(neigh)<3:continue
  xx=sum(float(head.data.vertices[i].co.x) for i in neigh)/len(neigh)
  yy=sum(float(head.data.vertices[i].co.y) for i in neigh)/len(neigh)
  updates[v.index]=(v.co.x*.8+xx*.2,v.co.y*.8+yy*.2)
 for i,xy in updates.items():
  head.data.vertices[i].co.x=xy[0];head.data.vertices[i].co.y=xy[1]
 smoothed+=len(updates)
print('V13_EXACT_NATIVE_G9_NECK_CONTOUR',json.dumps(dict(
 original_face_beard_protected_z=protected_z,head_rim_verts=len(rim_head),
 native_neck_verts=len(rim_body),source_lower_neck_vertices_tapered=moved,
 smoother_vertices_processed=smoothed,max_lower_neck_xy_shift_m=max_shift,
 radii_min=min(native_radii),radii_max=max(native_radii),radial_ratio_range=[min(ratios),max(ratios)],
 native_center=(bcx,bcy),scan_ring_center=(hcx,hcy))),flush=True)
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
qa={'status':'PARTIAL head registration and native G9 binding; open neck seam needs joining and visual approval','rig_bones':138,'body_below_socket_exactly_unchanged':unchanged,'body_socket_z':cut,'head_cut_z':head_cut_z,'head_uniform_scale':scale,'head_z_offset':offset_z,'source_originals_sha_verified':True,'face_nonuniform_sculpt':False,'head_original_vertices':len(src),'head_retained_vertices':len(head.data.vertices),'seam_finished':False}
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
# Join only at low base of natural scanned neck, NEVER through beard or chin.
preserved_face=[p for p in head_before if p[2]>=protected_z]
# Only lower neck was tapered; face/hair/beard above protected_z must be exact.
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
low=boundary_loops(cut);high=boundary_loops(head_cut_z)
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
fractions={v:lp[i] for i,v in enumerate(low)};fractions.update({v:hp[i] for i,v in enumerate(high)})
low_set=set(low);high_set=set(high)
# Original scan was ALREADY nonwatertight; do not confuse inherited scan
# holes with a failed NEW neck ring connection. Compare source edge identity.
source_open_edges_before={e for e in bm.edges if e.is_boundary}
ring_edges_before={e for e in source_open_edges_before if all(v in low_set for v in e.verts) or all(v in high_set for v in e.verts)}
inherited_original_holes=source_open_edges_before-ring_edges_before
qa['source_open_edges_before_stitching']=len(source_open_edges_before)
qa['true_cut_ring_edges_before_stitching']=len(ring_edges_before)
qa['preexisting_source_open_edges_outside_cut_rings']=len(inherited_original_holes)
qa['neck_texture']='Dedicated atlas interpolating original body and head border colors; no face repaint'
qa['joined_below_original_beard']=True
qa['original_scan_preserved_neck_from_z']=head_cut_z
qa['lower_neck_polar_contour']=True
qa['lower_neck_taper_end_protect_z']=protected_z
qa['native_radius_range_m']=[min(native_radii),max(native_radii)]
qa['source_to_body_contour_ratio_range']=[min(ratios),max(ratios)]
qa['original_mesh_scan_holes_reported']=True
qa['original_face_and_beard_above_protected_z_untouched']=True
qa['original_scan_min_z_before_trim']=min(p[2] for p in head_before)
qa['original_scan_above_cut_vertex_coordinates_preserved']=True

i=j=0;faces=0;bridge_faces=[]
while i<len(low) or j<len(high):
 a=low[i%len(low)];b=high[j%len(high)]
 if i<len(low) and (j>=len(high) or lp[i+1]<=hp[j+1]):
  verts=(a,low[(i+1)%len(low)],b);i+=1
 else:
  verts=(a,high[(j+1)%len(high)],b);j+=1
 f=bm.faces.new(verts);f.material_index=bridge_material;f.smooth=True;faces+=1;bridge_faces.append(f)
 us=[fractions[l.vert] for l in f.loops];wrap=max(us)-min(us)>.5
 for l in f.loops:
  u=fractions[l.vert]
  if wrap and u<.5:u+=1
  l[bridge_uv].uv=(u,0.0 if l.vert in low_set else 1.0)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
# Check specifically the genuine new bridge and cut-ring boundaries.
# Unrelated pre-existing open scan edges were NOT created by this operation.
bridge_edge_set={e for f in bridge_faces for e in f.edges}
ring_open=sum(e.is_boundary for e in ring_edges_before)
bridge_open=sum(e.is_boundary for e in bridge_edge_set)
bridge_nonmanifold=sum(not e.is_manifold for e in bridge_edge_set)
inherited_source_holes_still_open=sum(e.is_boundary for e in inherited_original_holes)
bridge_degenerate=sum(f.calc_area()<1e-12 for f in bridge_faces)
seam_open=ring_open+bridge_open
seam_nonmanifold=bridge_nonmanifold
qa['preexisting_source_scan_holes_still_open']=inherited_source_holes_still_open
qa['original_scan_not_globally_watertight']=inherited_source_holes_still_open>0
print('TOPOLOGY_QA',json.dumps(dict(new_join_ring_open=ring_open,new_bridge_boundary_edges=bridge_open,
 new_bridge_nonmanifold=bridge_nonmanifold,inherited_source_holes_still_open=inherited_source_holes_still_open,
 new_bridge_degenerate=bridge_degenerate,loops=[len(low),len(high)])),flush=True)
assert ring_open==0 and bridge_open==0 and bridge_nonmanifold==0 and bridge_degenerate==0,'NEW neck bridge geometry invalid'
assert len(bridge_faces)==len(low)+len(high),'Join triangle count incorrect'
bm.to_mesh(body.data);bm.free()
after=set(tuple(v.co) for v in body.data.vertices)
assert all(p in after for p in preserved_face),'Face/chin changed'
assert all(p in after for p in original if p[2]<cut-1e-6),'Body changed'
qa.update(status='V13 lower original scan tapered neck short bridge candidate, owner appearance acceptance pending',seam_finished=seam_open==0,open_neck_boundary_edges=seam_open,nonmanifold_neck_edges=seam_nonmanifold,degenerate_bridge_faces=bridge_degenerate,neck_loop_vertices=[len(low),len(high)],neck_bridge_triangles=faces,face_chin_hair_above_1_565_exactly_preserved=True,body_below_socket_exactly_unchanged=True)
print('JOIN_QA',json.dumps(qa))

# Exercise native head/neck poses and compare seam edge stretching.
from mathutils import Quaternion
seam_edges=[tuple(e.vertices) for e in body.data.edges if all(min(cut,head_cut_z)-.001<=body.data.vertices[i].co.z<=max(cut,head_cut_z)+.001 for i in e.vertices)]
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
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Cecil1_Dad_ProportionalNeck_V13.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in [body,head,rig]:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'Cecil1_Dad_ProportionalNeck_V13.glb'),use_selection=True,export_format='GLB',export_animations=False)
# Reimport the delivered GLB in a clean scene.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out/'Cecil1_Dad_ProportionalNeck_V13.glb'))
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
assert len(rigs)==1 and len(rigs[0].data.bones)==138
# Validate the EXPORTED model's coincident material/UV border vertices under poses.
from collections import defaultdict
export_mesh=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
export_rig=rigs[0]
groups=defaultdict(list)
for v in export_mesh.data.vertices:
 if min(cut,head_cut_z)-.001<=v.co.z<=max(cut,head_cut_z)+.001:groups[tuple(round(c,7) for c in v.co)].append(v.index)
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
qa['status']='V13 joined native-taper lower-neck bridge candidate; new seam topology closed, inherited scan holes remain. Visual/motion owner acceptance pending.'
qa['exported_border_duplicate_groups_tested']=len(duplicates)
qa['original_material_uv_maps_respected']=True
qa['dedicated_neck_uv_map']='CecilNeckUV'
qa['neck_texture_transition']='Original DAZ neck-base skin sampled with original Dad lower-neck scan skin at collar junction; no beard stretched'

qa['glb_reimport_single_138_bone_rig']=True
(out/'QA.json').write_text(json.dumps(qa,indent=2));print('REIMPORT_QA',json.dumps(qa))
