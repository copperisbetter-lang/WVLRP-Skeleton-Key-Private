raise RuntimeError('V21 old neck graft HALTED: owner approved preserving original partial Dad shoulders under an always-worn button-up shirt. Run measure_original_head_shoulders_v21.py and design clothing-concealed fit instead.')
"""Cecil 1 + Dad V21: replace broken lower photogrammetry neck with a clean,
skinned Genesis 9 neck graft. EXPERIMENTAL: render-review before owner approval.

Uses SHA-verified V18. Never use V20 smoothing result. Never alter Dad's
approved face/head/beard vertices at or above 1.665m or Cecil body geometry.
No global sculpt, weld, voxel remesh, texture repaint, or live deployment.
"""
import bpy, bmesh, os, math, json, hashlib, collections
from pathlib import Path
from mathutils import Vector

SRC=Path(os.environ.get("CECIL_INPUT_BLEND","/tmp/cecil21/Cecil1_Dad_CorrectedNeckNormals_V18.blend"))
OUT=Path(os.environ.get("CECIL_OUTPUT_DIR","/tmp/cecil21/V21"))
OUT.mkdir(parents=True,exist_ok=True)
assert SRC.is_file(), ("missing V18 source",str(SRC))
assert hashlib.sha256(SRC.read_bytes()).hexdigest()=="180c168b1fda6e5e8ea452bfa5d7b06c31ad87fc0a325a96d8330123794c6f70"
bpy.ops.wm.open_mainfile(filepath=str(SRC))
obj=max((o for o in bpy.data.objects if o.type=="MESH"),key=lambda o:len(o.data.polygons))
rigs=[o for o in bpy.data.objects if o.type=="ARMATURE"]
assert len(rigs)==1 and len(rigs[0].data.bones)==138
assert len(obj.data.materials)>8
assert obj.data.materials[7].name.startswith("tripo_material")
assert obj.data.materials[8].name=="NeckTransition_OriginalBorderColors"
bm=bmesh.new();bm.from_mesh(obj.data)
bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.edges.ensure_lookup_table()
bm.normal_update()
dlay=bm.verts.layers.deform.verify()
uv=bm.loops.layers.uv.active
assert uv, "native UV missing"
old_count=len(bm.verts)
original={v:tuple(v.co) for v in bm.verts}
original_upper={f for f in bm.faces if f.material_index==7 and max(v.co.z for v in f.verts)>=1.665}
original_body={f for f in bm.faces if f.material_index<=6}
bridge=[f for f in bm.faces if f.material_index==8]
assert len(bridge)>400
bridge_bottom=min(v.co.z for f in bridge for v in f.verts)
# Keep the entire face/beard/hair region intact; remove ONLY scan faces
# wholly below the facial protection plane (1.665m), and the failed bridge.
badscan=[f for f in bm.faces if f.material_index==7 and max(v.co.z for v in f.verts)<1.665]
assert len(badscan)>250, ("too few damaged triangles",len(badscan))
bmesh.ops.delete(bm,geom=bridge+badscan,context="FACES")
bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
assert all(f.is_valid for f in original_upper), "upper Dad scan was removed"
assert all(f.is_valid for f in original_body), "native G9 body was removed"
assert all(tuple(v.co)==p for v,p in original.items() if v.is_valid)
assert not any(f.material_index==8 for f in bm.faces), "old collar still present"
# Find actual native G9 neck mouth from connected open material-6 edges.
# Reject ambiguous topology rather than bridge to a shoulder or a scan hole.
cx0,cy0=0.0,0.030947898216850935
candidate=[]
for e in bm.edges:
 if not e.is_boundary or len(e.link_faces)!=1 or e.link_faces[0].material_index!=6:continue
 if any(abs(v.co.z-bridge_bottom)>.014 for v in e.verts):continue
 if any(not (.02<math.hypot(v.co.x-cx0,v.co.y-cy0)<.17) for v in e.verts):continue
 candidate.append(e)
assert len(candidate)>20, ("native neck ring edges missing",len(candidate),bridge_bottom)
adj=collections.defaultdict(list)
for e in candidate:
 a,b=e.verts
 adj[a].append((b,e));adj[b].append((a,e))
seen=set();components=[]
for seed in adj:
 if seed in seen:continue
 st=[seed];vs=set()
 while st:
  v=st.pop()
  if v in vs:continue
  vs.add(v);st.extend(n for n,e in adj[v])
 seen|=vs
 es=[e for e in candidate if all(v in vs for v in e.verts)]
 components.append((vs,es))
cycles=[]
for vs,es in components:
 if len(vs)>20 and len(es)==len(vs) and all(len(adj[v])==2 for v in vs):
  rs=[math.hypot(v.co.x-cx0,v.co.y-cy0) for v in vs]
  if .03<sum(rs)/len(rs)<.13: cycles.append((vs,es))
assert len(cycles)==1,("ambiguous neck socket",[(len(v),len(e)) for v,e in components])
socket,_=cycles[0]
# Traverse topology, not a radial sort: do not connect unrelated scan islands.
start=min(socket,key=lambda v:math.atan2(v.co.y-cy0,v.co.x-cx0))
ring=[start];prev=None
while True:
 options=[v for v,e in adj[ring[-1]] if v is not prev]
 assert options
 nxt=options[0]
 if nxt is start:break
 assert nxt not in ring and len(ring)<300
 prev=ring[-1];ring.append(nxt)
assert len(ring)==len(socket),("ring broken",len(ring),len(socket))
centerx=sum(float(v.co.x) for v in ring)/len(ring)
centery=sum(float(v.co.y) for v in ring)/len(ring)
# Locate *unmodified* lower jaw/scalp scan only to shape the graft's hidden
# upper support. Do not use surviving scan triangles as graft topology.
scananchors=[v for v in bm.verts if v.co.z>=1.665 and v.co.z<1.702
 if any(f.material_index==7 for f in v.link_faces)
 and .025<math.hypot(v.co.x-centerx,v.co.y-centery)<.19]
assert len(scananchors)>35,("insufficient safe scan samples",len(scananchors))
def circle_diff(a,b):return abs(math.atan2(math.sin(a-b),math.cos(a-b)))
N=len(ring); angles=[math.atan2(v.co.y-centery,v.co.x-centerx) for v in ring]
br=[math.hypot(v.co.x-centerx,v.co.y-centery) for v in ring]
top=[]
for i,theta in enumerate(angles):
 near=sorted(scananchors,key=lambda v:circle_diff(math.atan2(v.co.y-centery,v.co.x-centerx),theta)*.12+abs(v.co.z-1.67))
 vals=[math.hypot(v.co.x-centerx,v.co.y-centery) for v in near[:min(9,len(near))]]
 vals.sort()
 radius=vals[len(vals)//2] if vals else br[i]
 top.append(max(br[i]*.86,min(br[i]*1.62,radius*.965)))
# Smooth radius by ANGULAR NEIGHBORHOOD once, without changing any source
# vertex or breaking UV islands. Only newly created geometry is smoothed.
top=[.25*top[(i-1)%N]+.5*top[i]+.25*top[(i+1)%N] for i in range(N)]
def weights(v):return dict(v[dlay].items())
scan_w=[]
for theta in angles:
 v=min(scananchors,key=lambda u:circle_diff(math.atan2(u.co.y-centery,u.co.x-centerx),theta)+abs(u.co.z-1.67)*3)
 scan_w.append(weights(v))
base_w=[weights(v) for v in ring]
orig_uv=[]
for v in ring:
 coords=[]
 for f in v.link_faces:
  if f.material_index==6:
   coords.extend(tuple(l[uv].uv) for l in f.loops if l.vert is v)
 assert coords,("body neck UV missing",v.index)
 orig_uv.append(coords[0])
rings=[ring];new_vertices=[];new_faces=[]
# Intermediate collar bands inherit native skin UV at the base, with
# a controlled scan/head weight blend towards the jaw.
for t in (.18,.36,.54,.72,.90,1.0):
 upper=[]
 for i,(theta,base) in enumerate(zip(angles,ring)):
  s=t*t*(3-2*t)
  z=float(base.co.z)*(1-s)+1.685*s
  r=br[i]*(1-s)+top[i]*s
  q=bm.verts.new((centerx+r*math.cos(theta),centery+r*math.sin(theta),z))
  mix={}
  for k in set(base_w[i])|set(scan_w[i]):
   value=base_w[i].get(k,0.)*(1-s)+scan_w[i].get(k,0.)*s
   if value>0.0001:mix[k]=value
  total=sum(mix.values())
  assert total>0.5,("lost skin weights",i)
  for k,value in mix.items():q[dlay][k]=value/total
  upper.append(q);new_vertices.append(q)
 rings.append(upper)
for band in range(len(rings)-1):
 low,high=rings[band],rings[band+1]
 for i in range(N):
  j=(i+1)%N
  face=bm.faces.new((low[i],low[j],high[j],high[i]))
  face.material_index=6
  face.smooth=True
  for l in face.loops:
   idx= i if l.vert in (low[i],high[i]) else j
   base_v=ring[idx]
   delta=float(l.vert.co.z-base_v.co.z)
   u0,v0=orig_uv[idx]
   l[uv].uv=(u0,v0+delta*.7)
  new_faces.append(face)
assert len(new_faces)==6*N
# Both sides of the G9 socket are now connected; the upper graft is
# intentionally tucked behind the approved scan rather than zipper-stitched
# to its dozens of fractured boundary loops.
bmesh.ops.recalc_face_normals(bm,faces=new_faces)
for f in new_faces:
 assert all(e.is_manifold for e in f.edges if all(v in ring for v in e.verts)), "open socket seam"
assert all(tuple(v.co)==p for v,p in original.items() if v.is_valid),"existing point shifted"
assert all(f.is_valid for f in original_upper),"upper head altered"
assert all(f.is_valid for f in original_body),"G9 body altered"
bm.to_mesh(obj.data);bm.free()
bpy.ops.file.pack_all()
blend=OUT/"Cecil1_Dad_CleanNeckGraft_V21.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
assert blend.stat().st_size>1000000
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True);rigs[0].select_set(True)
bpy.context.view_layer.objects.active=rigs[0]
glb=OUT/"Cecil1_Dad_CleanNeckGraft_V21.glb"
bpy.ops.export_scene.gltf(filepath=str(glb),export_format="GLB",use_selection=True,export_animations=False)
assert glb.stat().st_size>1000000
qa=dict(status="V21 EXPERIMENTAL NEW NECK GRAFT - NOT OWNER APPROVED",
 starting_checkpoint="V18 SHA verified; V20 not used",
 original_faces_unchanged_above_z_1_665=True,original_body_unchanged=True,
 original_positions_preserved=True,removed_old_bridge_faces=len(bridge),
 removed_damaged_lower_scan_faces=len(badscan),generated_neck_faces=len(new_faces),
 new_graft_vertices=len(new_vertices),native_body_socket_vertices=N,
 original_photo_face_material_untouched=True,body_material6_on_new_neck=True,
 native_g9_bone_count=138,rig_binding_restored_via_interpolated_weights=True,
 isolated_branch_only=True,live_game_untouched=True,
 limits="Upper edge intentionally hidden under approved head; needs 8 real renders, UV inspection, motion test and owner acceptance.",
 blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),
 glb_sha256=hashlib.sha256(glb.read_bytes()).hexdigest())
(OUT/"V21_NECK_GRAFT_QA.json").write_text(json.dumps(qa,indent=2))
print("V21_NECK_GRAFT_BUILT",json.dumps(qa),flush=True)
# Orthographic closeups: see true material texture, not only emissive/neutral.
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=8
scene.render.resolution_x=640
scene.render.resolution_y=640
scene.render.resolution_percentage=100
scene.world.color=(.22,.22,.22)
for pos,power in [((1,-2,3),650),((-1,1,2.7),450)]:
 bpy.ops.object.light_add(type="AREA",location=pos)
 light=bpy.context.object;light.data.energy=power;light.data.shape="DISK";light.data.size=3.
bpy.ops.object.camera_add(location=(0,-3,1.64))
cam=bpy.context.object
scene.camera=cam
cam.data.type="ORTHO"
views=[("front", (0,-2.6,1.64),.66),("right",(2.6,0,1.64),.66),
 ("back",(0,2.6,1.64),.66),("left",(-2.6,0,1.64),.66),
 ("front_close",(0,-2.6,1.625),.33),("right_close",(2.6,0,1.625),.33),
 ("back_close",(0,2.6,1.625),.33),("underchin",(0,-2.4,1.50),.36)]
for name,pos,scale in views:
 cam.location=pos
 target=Vector((0,centery,1.61))
 cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
 cam.data.ortho_scale=scale
 scene.render.filepath=str(OUT/("V21_"+name+".png"))
 bpy.ops.render.render(write_still=True)
assert all((OUT/("V21_"+name+".png")).stat().st_size>10000 for name,_,_ in views)
print("V21_EIGHT_REAL_RENDERS_SAVED",flush=True)
