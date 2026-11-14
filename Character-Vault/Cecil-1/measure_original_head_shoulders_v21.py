"""V21: READ ONLY measurement of Dad's actual ORIGINAL full scan, including partial
shoulders, against pristine Cecil 1 Genesis 9 masculine model. No fitting edits.
The six prior V9 source inspection views and V10 shoulder-tab failures motivate
measuring the authentic scan before choosing who should be cut to fit whom.
"""
import bpy,math,json,hashlib,collections,os
from pathlib import Path
from mathutils import Matrix,Vector
HEAD=Path("Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb")
BODY=Path("/tmp/Cecil_1_Genesis9_Clean_Male.glb")
OUT=Path("/tmp/cecil21-shoulder-audit");OUT.mkdir(exist_ok=True)
assert hashlib.sha256(HEAD.read_bytes()).hexdigest()=="9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3"
assert hashlib.sha256(BODY.read_bytes()).hexdigest()=="2a395e5679a0ec1614c3be9f1f3772457b61a64949921b128994203893ab8687"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(BODY))
body=max((o for o in bpy.data.objects if o.type=="MESH"),key=lambda o:len(o.data.vertices))
rig=next(o for o in bpy.data.objects if o.type=="ARMATURE")
assert len(rig.data.bones)==138
native=[tuple(v.co) for v in body.data.vertices]
original_top=max(v[2] for v in native)
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
new=set(bpy.data.objects)-before
scan=max((o for o in new if o.type=="MESH"),key=lambda o:len(o.data.vertices))
scan.parent=None;scan.matrix_world=Matrix.Identity(4);scan.modifiers.clear()
for o in new:
 if o!=scan:bpy.data.objects.remove(o,do_unlink=True)
scan.name="Dad_Original_CompleteHeadAndPartialShoulders_MEASUREMENT_ONLY"
# Reproduce V10's accepted UNIFORM registration - no facial reshaping.
source=[tuple(v.co) for v in scan.data.vertices]
top=max(v[2] for v in source);lo=min(v[2] for v in source)
src_upper=[v for v in source if v[2]>lo+.60*(top-lo)]
dst_upper=[p for p in native if p[2]>rig.data.bones["DAZ_G9_head"].head_local.z]
sw=max(p[1] for p in src_upper)-min(p[1] for p in src_upper)
dw=max(p[0] for p in dst_upper)-min(p[0] for p in dst_upper)
scale=dw/sw
assert .20<scale<.65,scale
src_center=(max(p[1] for p in src_upper)+min(p[1] for p in src_upper))/2
src_depth=(max(p[0] for p in src_upper)+min(p[0] for p in src_upper))/2
dst_depth=(max(p[1] for p in dst_upper)+min(p[1] for p in dst_upper))/2
offset_z=original_top-top*scale
for v in scan.data.vertices:
 x,y,z=v.co
 v.co=((y-src_center)*scale,-(x-src_depth)*scale+dst_depth,z*scale+offset_z)
registered=[tuple(v.co) for v in scan.data.vertices]
def qtile(values,q):
 s=sorted(values)
 if not s:return None
 t=q*(len(s)-1);a=int(math.floor(t));b=int(math.ceil(t))
 return s[a] if a==b else s[a]*(b-t)+s[b]*(t-a)
# Mesh plane sections: faces crossing the horizontal plane, not vertices
# near it. Quantile widths resist ragged triangular flaps and loose scraps.
def section(mesh,z):
 vv=[tuple(v.co) for v in mesh.vertices]
 segments=[]
 for poly in mesh.polygons:
  ids=list(poly.vertices)
  if len(ids)<3:continue
  for k in range(1,len(ids)-1):
   tr=[vv[ids[i]] for i in (0,k,k+1)]
   hits=[]
   for a,b in ((0,1),(1,2),(2,0)):
    p,q=tr[a],tr[b];d=q[2]-p[2]
    if abs(d)<1e-11:continue
    t=(z-p[2])/d
    if 0<=t<=1:hits.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
   if len(hits)>=2 and math.dist(hits[0],hits[1])>1e-6:segments.append((hits[0],hits[1]))
 if not segments:return {"segments":0}
 pts=[p for seg in segments for p in seg]
 xs=[p[0] for p in pts];ys=[p[1] for p in pts]
 # Track contour discontinuities: triangulated sections should form closed
 # chains. Two degree-1 endpoints strongly suggest an open cross-section.
 key=lambda p:(round(p[0]/.0005),round(p[1]/.0005))
 deg=collections.Counter(key(p) for seg in segments for p in seg)
 end=sum(v==1 for v in deg.values())
 return dict(segments=len(segments),
   full_width_m=round(max(xs)-min(xs),5),full_depth_m=round(max(ys)-min(ys),5),
   central_98pct_width_m=round(qtile(xs,.99)-qtile(xs,.01),5),
   central_98pct_depth_m=round(qtile(ys,.99)-qtile(ys,.01),5),
   x_range_m=[round(min(xs),5),round(max(xs),5)],
   y_range_m=[round(min(ys),5),round(max(ys),5)],
   dangling_section_endpoints_approx=end,
   scan_outline_mid_x_m=round(qtile(xs,.5),5),
   scan_outline_mid_y_m=round(qtile(ys,.5),5))
levels=[1.494,1.500,1.507,1.512,1.520,1.52866,1.538,1.550,1.565,1.585,1.605,1.625,1.645,1.665,1.685]
cross=[]
for z in levels:
 a=section(scan.data,z);b=section(body.data,z)
 cross.append(dict(z_m=z,dad_original_scan=a,cecil_original_body=b))
def boundaries(mesh):
 edges=collections.Counter()
 for p in mesh.polygons:
  verts=list(p.vertices)
  for a,b in zip(verts,verts[1:]+verts[:1]):edges[tuple(sorted((a,b)))]+=1
 by=collections.Counter()
 for (a,b),n in edges.items():
  if n!=1:continue
  z=(mesh.vertices[a].co.z+mesh.vertices[b].co.z)*.5
  zone=("bottom_partial_shoulder" if z<1.53 else "lower_neck" if z<1.565 else
        "upper_neck" if z<1.665 else "head")
  by[zone]+=1
 return dict(open_edges=sum(n==1 for n in edges.values()),nonmanifold_edges=sum(n>2 for n in edges.values()),open_edges_by_zone=dict(by))
def ranges(v):return dict(x=[min(p[0] for p in v),max(p[0] for p in v)],y=[min(p[1] for p in v),max(p[1] for p in v)],z=[min(p[2] for p in v),max(p[2] for p in v)])
report=dict(
 status="Read-only real original head AND partial shoulder geometry inspection. No cut or retopology.",
 original_dad_source_sha256=hashlib.sha256(HEAD.read_bytes()).hexdigest(),
 original_cecil_source_sha256=hashlib.sha256(BODY.read_bytes()).hexdigest(),
 method="V10 exact uniform cranial registration; triangle-plane cross-sections with robust percentiles; geometry untouched",
 native_g9_armature_bones=len(rig.data.bones),uniform_registration_scale=scale,
 uniform_registration_offset_z=offset_z,source_original_coordinates_range=ranges(source),
 source_registered_coordinates_range=ranges(registered),
 cecil_coordinates_range=ranges(native),
 section_comparisons=cross,
 scan_original_topology=boundaries(scan.data),
 body_original_topology=boundaries(body.data),
 warning="Existing source lower shoulder tab can be jagged: section widths alone cannot certify that the visible shoulder scan is complete or suitable to replace native G9 shoulders. Review real rendered source before trimming body.",
 owner_approval=False)
(OUT/"V21_ORIGINAL_HEAD_SHOULDER_MEASUREMENTS.json").write_text(json.dumps(report,indent=2))
print("ORIGINAL_HEAD_SHOULDER_AUDIT",json.dumps(report),flush=True)
# Real render comparison, side/back of ORIGINAL UNTRIMMED source against
# body. No false claims based on purely procedural preview.
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=12
scene.render.resolution_x=740;scene.render.resolution_y=740
scene.render.resolution_percentage=100
scene.world.color=(.4,.4,.4)
for pos,power in [((1.4,-2.4,3),850),((-1.5,1.6,2.5),600)]:
 bpy.ops.object.light_add(type="AREA",location=pos)
 o=bpy.context.object;o.data.energy=power;o.data.shape="DISK";o.data.size=3.
bpy.ops.object.camera_add(location=(0,-2.4,1.61))
cam=bpy.context.object
scene.camera=cam;cam.data.type="ORTHO"
# Use distinct neutral colors only for overlay, preserve actual source
# materials in original-only views.
scan_preview=bpy.data.materials.new("SCAN PINK - audit only");scan_preview.diffuse_color=(.8,.28,.31,1)
scan_preview.use_nodes=True;scan_preview.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.8,.28,.31,1)
body_preview=bpy.data.materials.new("BODY TEAL - audit only");body_preview.diffuse_color=(.17,.55,.57,1)
body_preview.use_nodes=True;body_preview.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.17,.55,.57,1)
head_originals=[m for m in scan.data.materials]
body_originals=[m for m in body.data.materials]
def aim(pos):
 cam.location=Vector(pos)
 target=Vector((0,.03,1.575))
 cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
 cam.data.ortho_scale=.63
for name,pos in [("source_front",(0,-3,1.60)),("source_back",(0,3,1.60)),
 ("overlay_side",(3,0,1.60)),("overlay_back",(0,3,1.60))]:
 is_source=name.startswith("source")
 body.hide_render=is_source
 scan.hide_render=False
 if is_source:
  for i,m in enumerate(head_originals):
   scan.data.materials[i]=m
 else:
  for i in range(len(head_originals)):scan.data.materials[i]=scan_preview
  for i in range(len(body_originals)):body.data.materials[i]=body_preview
 aim(pos)
 scene.render.filepath=str(OUT/(name+".png"))
 bpy.ops.render.render(write_still=True)
assert all((OUT/(name+".png")).stat().st_size>10000 for name in ["source_front","source_back","overlay_side","overlay_back"])
print("V21_SHOULDERS_FOUR_REAL_BLENDER_RENDERS_WRITTEN",flush=True)
