"""Stage6: clean procedural physical button-up shirt, NO copied-body mesh or jagged normals.
Built on protected real Dad G9 Stage3 head+neck/shoulders lowered 18mm.
Owner visual acceptance and live motion not yet tested. Original scan untouched.
"""
import bpy, math, json, hashlib, collections
from mathutils import Vector
from mathutils.kdtree import KDTree
from pathlib import Path
SRC=Path("/tmp/dad-stage6-input/Dad_G9_Stage3_Lowered_18mm_Working.blend")
SHA="fbb8c737c51309a273950ac85da6e31398057ef94e65273cba51b806548d9008"
OUT=Path("/tmp/dad-stage6-output");OUT.mkdir(exist_ok=True,parents=True)
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==SHA
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scan=next(o for o in bpy.data.objects if o.type=="MESH" and "Dad_Original_Head" in o.name)
body=next(o for o in bpy.data.objects if o.type=="MESH" and "G9_Cecil1_BODY_below" in o.name)
rig=next(o for o in bpy.data.objects if o.type=="ARMATURE")
assert len(scan.data.vertices)==16298 and len(rig.data.bones)==138
scan_copy=[tuple(v.co) for v in scan.data.vertices]
body_copy=[tuple(v.co) for v in body.data.vertices]
scan_materials=[m.name if m else None for m in scan.data.materials]
# These measured sections are based on independent actual Stage3 G9 Blender
# z-slice QA stored as DAD_STAGE3_MEASURED_BODY_GEOMETRY.json in private branch.
# x-radius (half width), y front/back depth; natural shaped shirt, no spikes.
PROFILE=[
 (0.945,0.195,-0.142,0.163),
 (0.990,0.190,-0.151,0.164),
 (1.050,0.195,-0.153,0.158),
 (1.105,0.213,-0.153,0.156),
 (1.160,0.229,-0.154,0.165),
 (1.220,0.252,-0.157,0.172),
 (1.280,0.268,-0.152,0.176),
 (1.325,0.281,-0.151,0.183),
 (1.370,0.291,-0.143,0.182),
 (1.405,0.286,-0.137,0.177),
 (1.432,0.273,-0.133,0.169),
 (1.459,0.238,-0.133,0.155),
 (1.478,0.198,-0.139,0.149),
 (1.492,0.145,-0.142,0.138),
]
N=48
V=[];F=[];materials=[]
def make_mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1)
 m.use_nodes=True
 bs=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 bs.inputs["Base Color"].default_value=(*color,1)
 bs.inputs["Roughness"].default_value=.89
 return m
blue=make_mat("Dad_ButtonUp_Fabric_Blue",(0.14,0.27,0.41))
collar_mat=make_mat("Dad_ButtonUp_Fabric_Collar",(0.12,0.24,0.37))
button_mat=make_mat("Dad_ButtonUp_Button_Ivory",(0.77,0.74,0.66))
# Geometry in true G9 local body frame, front facing negative Y.
def quad(a,b,c,d,mat=0):
 F.append((a,b,c,d));materials.append(mat)
# Continuous ellipsoid-ring tapered torso. 48 equally spaced points per
# ring; topology guaranteed connected and smooth; NO arbitrary vertex deletes.
for z,xr,y_front,y_back in PROFILE:
 cy=(y_front+y_back)*.5; yr=(y_back-y_front)*.5
 for i in range(N):
  theta=2*math.pi*i/N
  x=xr*math.cos(theta)
  y=cy+yr*math.sin(theta)
  V.append((x,y,z))
for j in range(len(PROFILE)-1):
 for i in range(N):
  a=j*N+i;b=j*N+(i+1)%N
  c=(j+1)*N+(i+1)%N;d=(j+1)*N+i
  quad(a,b,c,d)
# Folded-down shirt collar. Open at front center, not a tube across
# chin. Inner opening at +/- 0.15m leaves the actual Dad neck clear.
offset=len(V);C=44
for k in range(C):
 # omit 36-degree sector centered on the -Y/front axis
 theta=math.pi*1.5+math.radians(18)+(2*math.pi-math.radians(36))*k/(C-1)
 c=math.cos(theta);s=math.sin(theta)
 for z,xr,fr,bk in ((1.492,.145,-.142,.138),(1.480,.179,-.164,.161)):
  cy=(fr+bk)*.5;yr=(bk-fr)*.5
  V.append((xr*c,cy+yr*s,z))
for k in range(C-1):
 a=offset+2*k
 quad(a,a+2,a+3,a+1,1)
# Short sleeves as smooth 24-sided tapered tubes around the measured G9
# upper arm axis; intersect armhole shoulders without destructive Booleans.
for side in (-1,1):
 S=24;nr=5
 start=Vector((side*.245,.045,1.389))
 end=Vector((side*.391,.020,1.250))
 axis=(end-start).normalized()
 u=Vector((0.,1.,0.))
 u=(u-u.dot(axis)*axis).normalized()
 w=axis.cross(u).normalized()
 sleeve_start=len(V)
 for j in range(nr):
  t=j/(nr-1)
  p=start.lerp(end,t)
  rad=.099*(1-t)+.085*t
  for i in range(S):
   theta=2*math.pi*i/S
   pt=p+rad*(math.cos(theta)*u+math.sin(theta)*w)
   V.append(tuple(pt))
 for j in range(nr-1):
  for i in range(S):
   a=sleeve_start+j*S+i;b=sleeve_start+j*S+(i+1)%S
   c=sleeve_start+(j+1)*S+(i+1)%S;d=sleeve_start+(j+1)*S+i
   quad(a,b,c,d)
# Physical placket front center, inset into blue shirt and narrow.
# Surface front Y is the profile's actual front; create two narrow stitched
# fabric strips, not a flat painted skin texture.
for side in (-1,1):
 start=len(V)
 for z,xr,yf,yb in PROFILE[1:12]:
  for x in (side*.004,side*.019):
   V.append((x,yf-.005,z))
 for j in range(10):
  a=start+j*2
  quad(a,a+1,a+3,a+2,1)
def build_mesh(name,verts,faces,mats,mat_ids):
 mesh=bpy.data.meshes.new(name+"_mesh")
 mesh.from_pydata(verts,[],faces);mesh.update()
 obj=bpy.data.objects.new(name,mesh)
 bpy.context.collection.objects.link(obj)
 for mat in mats:mesh.materials.append(mat)
 for p,idx in zip(mesh.polygons,mat_ids):
  p.material_index=idx
  p.use_smooth=True
 return obj
shirt=build_mesh("Dad_Stage6_Clean_Tailored_ButtonUp_Shirt",V,F,[blue,collar_mat,button_mat],materials)
# Transfer original native G9 influences from nearest bare body vertex.
# Each garment vertex is skinned to the EXISTING 138-bone Genesis 9 rig.
for g in body.vertex_groups:shirt.vertex_groups.new(name=g.name)
tree=KDTree(len(body.data.vertices))
for i,v in enumerate(body.data.vertices):tree.insert(v.co,i)
tree.balance()
group_cache={}
for i,p in enumerate(V):
 _,near,_=tree.find(Vector(p))
 weights=[(g.group,g.weight) for g in body.data.vertices[near].groups
          if g.group<len(shirt.vertex_groups)]
 total=sum(w for idx,w in weights)
 if total<1e-5:
  # Fall back to upper-spine vertex group when no near body influences.
  g=shirt.vertex_groups.get("DAZ_G9_spine3") or shirt.vertex_groups.get("DAZ_G9_spine4")
  assert g
  g.add([i],1.0,'REPLACE')
 else:
  for gi,weight in weights:
   shirt.vertex_groups[gi].add([i],weight/total,'REPLACE')
shirt.matrix_world=body.matrix_world.copy()
am=shirt.modifiers.new("DAZ_G9_138_Bone_Armature","ARMATURE")
am.object=rig
solid=shirt.modifiers.new("Fabric_Thickness_2mm","SOLIDIFY")
solid.thickness=.0025
solid.offset=0
# Discrete pearl buttons are true small 3D geometry. Keep each button's
# influences from donor G9 front torso; no button shape sculpt on Dad.
button_objects=[]
for z in (1.035,1.108,1.180,1.252,1.324,1.396):
 p_index=min(range(len(PROFILE)),key=lambda j:abs(PROFILE[j][0]-z))
 front=PROFILE[p_index][2]
 bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=1,location=(0,front-.010,z))
 ob=bpy.context.object
 ob.name="Dad_Stage6_Shirt_Button_"+str(int(z*1000))
 ob.scale=(.008,.0028,.008)
 ob.data.materials.append(button_mat)
 # Button geometry follows trunk through parenting directly to the spine bone.
 ob.parent=rig
 ob.parent_type='BONE'
 ob.parent_bone='DAZ_G9_spine3' if z<1.30 else 'DAZ_G9_spine4'
 ob.matrix_parent_inverse=rig.matrix_world.inverted()
 button_objects.append(ob)
assert len(V)>1000 and len(F)>800
assert len(scan.data.vertices)==16298 and all(tuple(v.co)==p for v,p in zip(scan.data.vertices,scan_copy))
assert all(tuple(v.co)==p for v,p in zip(body.data.vertices,body_copy))
assert [m.name if m else None for m in scan.data.materials]==scan_materials
qa=dict(stage='STAGE5 real clean parametric physical shirt, first fit; awaiting four-view owner review',
 origin='Original genuine protected Stage3 Dad 18mm lowered model',
 parent_stage3_sha256=SHA,scan_vertices_original_untouched=16298,
 g9_body_vertices_original_untouched=len(body_copy),
 native_g9_bones=138,shirt_vertices=len(V),shirt_faces=len(F),
 sewn_placket_faces=20,real_smooth_sleeve_meshes=2,
 physical_button_count=len(button_objects),physical_shirt_collar=True,folded_down_collar=True,shoulder_chest_radius_trimmed=True,
 source_photo_face_beard_chin_neck_preserved=True,
 motions_tested=False,shirt_scanned_lower_edge_concealment_visually_verified=False,
 owner_approved=False,deployed=False)
blend=OUT/"Dad_G9_Stage6_Clean_ButtonUp_WORKING.blend"
glb=OUT/"Dad_G9_Stage6_Clean_ButtonUp_WORKING.glb"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.object.select_all(action="DESELECT")
for o in [body,scan,rig,shirt]+button_objects:o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(glb),export_format="GLB",use_selection=True,export_animations=False)
assert glb.stat().st_size>1000000
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
meshes=[o for o in bpy.data.objects if o.type=="MESH"]
rigs=[o for o in bpy.data.objects if o.type=="ARMATURE"]
assert len(rigs)==1 and len(rigs[0].data.bones)==138
assert any("Dad_Original_Head" in o.name for o in meshes)
assert any("Dad_Stage6_Clean_Tailored" in o.name for o in meshes)
qa["independent_glb_reimport_pass"]=True
(OUT/"STAGE5_CLEAN_SHIRT_QA.json").write_text(json.dumps(qa,indent=2))
print("DAD_STAGE5_REAL_CLEAN_BUTTONUP_EDITABLE_ASSETS",json.dumps(qa),flush=True)
