"""Gina5 + licensed Round01 R4: isolated real-geometry fitting and rigging candidate.

Reproduces the V4 curved placement from the original embedded viewer.
Requires real, SHA-validated GLBs. Creates only working copies.
No claim of welded production-ready geometry or final visual approval.
"""
import bpy, bmesh, mathutils, math, sys, json, hashlib, struct, datetime, traceback
from pathlib import Path
from collections import defaultdict
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if len(args)!=3:
    raise SystemExit("Usage: blender -b --python install_fit_and_rig.py -- GINA.glb ROUND.glb OUT_DIR")
gina_path,round_path,out=map(Path,args)
out.mkdir(parents=True,exist_ok=True)
expected={
    "gina":"1f30b81b2e59484251ba71ecef6c0987ca4ea9172534340c6c156dddead976a4",
    "round":"2dae698512953e8fd3b7004b47735e9ca038ecd8eccba51be41097c4fd4a4960",
}
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for buf in iter(lambda:f.read(1048576),b""):h.update(buf)
    return h.hexdigest()
assert sha(gina_path)==expected["gina"],"Gina5 source SHA-256 mismatch"
assert sha(round_path)==expected["round"],"Round01 source SHA-256 mismatch"

def read_glb(path):
    raw=path.read_bytes()
    assert raw[:4]==b"glTF" and struct.unpack_from("<I",raw,4)[0]==2
    chunks=[]; off=12
    while off<len(raw):
        n,k=struct.unpack_from("<II",raw,off);off+=8
        chunks.append((k,raw[off:off+n]));off+=n
    j=json.loads(next(data for k,data in chunks if k==0x4E4F534A))
    buf=next(data for k,data in chunks if k==0x004E4942)
    def accessor(i):
        a=j["accessors"][i]
        count=a["count"]
        nc={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
        dt={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}[a["componentType"]]
        if "bufferView" in a:
            v=j["bufferViews"][a["bufferView"]]
            unit=np.dtype(dt).itemsize
            start=v.get("byteOffset",0)+a.get("byteOffset",0)
            stride=v.get("byteStride",nc*unit)
            arr=np.ndarray((count,nc),dtype=dt,buffer=buf,offset=start,strides=(stride,unit)).copy()
        else:
            arr=np.zeros((count,nc),dtype=dt)
        if "sparse" in a:
            s=a["sparse"]
            iv=j["bufferViews"][s["indices"]["bufferView"]]
            it={5121:np.uint8,5123:np.uint16,5125:np.uint32}[s["indices"]["componentType"]]
            ids=np.frombuffer(buf,dtype=it,count=s["count"],offset=iv.get("byteOffset",0)+s["indices"].get("byteOffset",0))
            vv=j["bufferViews"][s["values"]["bufferView"]]
            val=np.frombuffer(buf,dtype=dt,count=s["count"]*nc,offset=vv.get("byteOffset",0)+s["values"].get("byteOffset",0)).reshape(-1,nc)
            arr[ids]=val
        return arr
    return j,accessor

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
def importer(path,name):
    old=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objs=list(set(bpy.data.objects)-old)
    assert objs,name+" import yielded no objects"
    collection=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    for obj in objs:
        for c in list(obj.users_collection):c.objects.unlink(obj)
        collection.objects.link(obj)
    return objs
g_objs=importer(gina_path,"GINA5_WORKING_COPY")
r_objs=importer(round_path,"ROUND01_UNMODIFIED_SOURCE_REFERENCE")
body=max((o for o in g_objs if o.type=="MESH"),key=lambda o:len(o.data.vertices))
root_arm=next((m.object for m in body.modifiers if m.type=="ARMATURE" and m.object),None)
if not root_arm:root_arm=next((o for o in g_objs if o.type=="ARMATURE"),None)
round_orig=max((o for o in r_objs if o.type=="MESH"),key=lambda o:len(o.data.vertices))
round_arm=next((o for o in r_objs if o.type=="ARMATURE"),None)
assert root_arm and round_arm and len(body.data.vertices)>=60000 and len(round_orig.data.vertices)==3954
assert len(root_arm.data.bones)>=60 and len(round_arm.data.bones)==6
assert body.data.shape_keys and len(body.data.shape_keys.key_blocks)>=35
J,acc=read_glb(round_path)
primitive=J["meshes"][0]["primitives"][0]
source=acc(primitive["attributes"]["POSITION"]).astype(np.float64)
uv=acc(primitive["attributes"]["TEXCOORD_0"]).astype(float)
tris=acc(primitive["indices"]).reshape(-1).astype(int).reshape(-1,3).tolist()
assert len(source)==3954 and len(tris)==7703
target_deltas=[acc(t["POSITION"]).astype(np.float64) for t in primitive["targets"]]
target_names=J["meshes"][0].get("extras",{}).get("targetNames",[])
assert len(target_deltas)==14 and len(target_names)==14
# The original V4 viewer uses untransformed glTF mesh coordinates.
# Blender world is Z-up. Convert those world points back to the viewer's Y-up.
def to_three(v): return (v.x,v.z,-v.y)
def from_three(x,y,z): return Vector((x,-z,y))
bpy.context.view_layer.update()
bworld=[body.matrix_world@v.co for v in body.data.vertices]
bp=[to_three(v) for v in bworld]
bb=[(min(p[i] for p in bp),max(p[i] for p in bp)) for i in range(3)]
if not (1.35<bb[1][1]<1.6 and -0.2<bb[1][0]<0.2):
    raise RuntimeError("Unexpected imported Gina axes/scale: "+str(bb))

# Source mesh boundary: one true 203-edge ring. No hard-coded invented rim.
counts=defaultdict(int);adj=defaultdict(list)
for a,b,c in tris:
    for u,v in ((a,b),(b,c),(c,a)):counts[tuple(sorted((u,v)))]+=1
boundary=[edge for edge,count in counts.items() if count==1]
assert len(boundary)==203,("Unexpected Round rim edge count",len(boundary))
for a,b in boundary:adj[a].append(b);adj[b].append(a)
assert all(len(n)==2 for n in adj.values()) and len(adj)==203
start=min(adj)
ring=[start];previous=None;cur=start
while True:
    choices=adj[cur]
    nxt=choices[0] if choices[0]!=previous else choices[1]
    if nxt==start:break
    if nxt in ring:raise RuntimeError("Rim self traversal error")
    ring.append(nxt);previous,cur=cur,nxt
assert len(ring)==203
rim_xy=[source[i] for i in ring]

CELL=.011
grid=defaultdict(list);pool=[]
# Replicate V4 front skin candidates.
for i,(x,y,z) in enumerate(bp):
    if y<.55 or y>1.04 or abs(x)>.19 or z<-.01:continue
    n=body.data.vertices[i].normal
    nworld=(body.matrix_world.to_3x3()@n).normalized()
    if to_three(nworld)[2]<-.16:continue
    pool.append((i,x,y,z))
    grid[(math.floor(x/CELL),math.floor(y/CELL))].append((i,x,y,z))
if len(pool)<100:raise RuntimeError("Missing real body pubic samples")
def nearby(x,y):
    ix=math.floor(x/CELL);iy=math.floor(y/CELL);arr=[]
    for rad in range(7):
        for a in range(-rad,rad+1):
            for b in range(-rad,rad+1):
                if rad and max(abs(a),abs(b))!=rad:continue
                for i,px,py,pz in grid.get((ix+a,iy+b),()):
                    d2=(px-x)**2+(py-y)**2
                    arr.append((d2,i,px,py,pz))
        if len(arr)>=16:break
    return sorted(arr)[:24]
def front(x,y):
    near=nearby(x,y)
    if not near:return None
    top=max(pz for d,i,px,py,pz in near[:16])
    weighted=[(1/(d+.000025),pz) for d,i,px,py,pz in near if pz>=top-.035]
    return sum(w*z for w,z in weighted)/sum(w for w,z in weighted) if weighted else top

rim_kd=KDTree(len(rim_xy))
for i,p in enumerate(rim_xy):rim_kd.insert(Vector((p[0],p[1],0)),i)
rim_kd.balance()
SRC_TOP=.096043;SRC_BOT=-.185149
def rimdepth(x,y):
    nearest=rim_kd.find_n(Vector((x,y,0)),10)
    for pt,i,d in nearest:
        if d*d<1e-12:return float(rim_xy[i][2])
    terms=[(1/(d*d+.000012),float(rim_xy[i][2])) for pt,i,d in nearest]
    return sum(w*v for w,v in terms)/sum(w for w,v in terms)
def bent(x,sy,sz):
    t=max(0.0,min(1.0,(SRC_TOP-sy)/(SRC_TOP-SRC_BOT)))
    under=front(x,.63)
    underZ=under if under is not None else .078
    if t<=.63:
        y=.765-.135*t/.63
        z=front(x,y)
        if z is None:raise RuntimeError("No pubic surface sample at "+str((x,y)))
    elif t<=.74:
        f=(t-.63)/.11;y=.63-.055*f;z=underZ+(.039-underZ)*f
    elif t<=.87:
        f=(t-.74)/.13;y=.575-.010*f;z=.039-.060*f
    else:
        f=(t-.87)/.13;y=.565+.071*f;z=-.021-.060*f
    relief=max(-.03,min(.03,(sz-rimdepth(x,sy))*.62))
    return Vector((x,y,z+relief+.0008))
fitted=[bent(*p) for p in source]
assert all(math.isfinite(a) for p in fitted for a in p)
# Export positions in Gina's mesh-local Blender coordinate system.
body_from_world=body.matrix_world.inverted_safe()
blender_verts=[tuple(body_from_world@from_three(*p)) for p in fitted]
newmesh=bpy.data.meshes.new("Round01_R4_FITTED_RealMesh")
# Source mesh winding is reverse to outward +Z for placement in viewer.
faces=[(a,c,b) for a,b,c in tris]
newmesh.from_pydata(blender_verts,[],faces)
newmesh.update()
newobj=bpy.data.objects.new("Gina5_Round01_R4_Fitted_RIGGED_WORKING",newmesh)
body.users_collection[0].objects.link(newobj)
newobj.matrix_world=body.matrix_world.copy()
newmesh.materials.append(round_orig.data.materials[0])
uvlayer=newmesh.uv_layers.new(name="UVMap")
for poly in newmesh.polygons:
    for li in poly.loop_indices:
        vid=newmesh.loops[li].vertex_index
        uvlayer.data[li].uv=(float(uv[vid,0]),1-float(uv[vid,1]))
# Reproject all 14 original licensed morph targets through the SAME curved mapping.
newobj.shape_key_add(name="Basis",from_mix=False)
for name,delta in zip(target_names,target_deltas):
    key=newobj.shape_key_add(name=name,from_mix=False)
    for i,(s,d) in enumerate(zip(source,delta)):
        if not np.any(d):continue
        warped=bent(*(s+d))
        key.data[i].co=body_from_world@from_three(*warped)

# Bind to Gina's ACTUAL skeleton rather than the Round's six self-contained source bones.
# Copy four strongest weighted influences from nearby 3D body skin vertices.
skin_kd=KDTree(len(bp))
for i,p in enumerate(bp):skin_kd.insert(Vector(p),i)
skin_kd.balance()
groups={}
all_group_names={g.index:g.name for g in body.vertex_groups}
for g in body.vertex_groups:groups[g.index]=newobj.vertex_groups.new(name=g.name)
weight_min=1.;weight_max=0.;missing=0;local_weights=[]
for ai,p in enumerate(fitted):
    nearest=skin_kd.find_n(p,10)
    candidates=defaultdict(float)
    for pt,body_i,d in nearest:
        if bp[body_i][1]<.42 or bp[body_i][1]>.94:continue
        influence=1/(d*d+.00003)
        for g in body.data.vertices[body_i].groups:
            if g.weight>0:candidates[g.group]+=g.weight*influence
    if not candidates:
        missing+=1
        continue
    top=sorted(candidates.items(),key=lambda kv:kv[1],reverse=True)[:4]
    scale=sum(v for _,v in top)
    local_weights.append(top)
    for group,value in top:
        groups[group].add([ai],value/scale,"REPLACE")
    total=sum(value/scale for group,value in top)
    weight_min=min(weight_min,total);weight_max=max(weight_max,total)
if missing:raise RuntimeError("Unweighted fitted vertices: "+str(missing))
arm_mod=newobj.modifiers.new(name="Gina5_Real_Skeleton",type="ARMATURE")
arm_mod.object=root_arm
newobj.parent=body.parent
bpy.context.view_layer.update()
assert newobj.modifiers[0].object==root_arm
assert len(newobj.vertex_groups)>0

# Determine exact front cut from V4's source-rim polygon. No abdominal flattening.
def inside(x,y):
    inside=False
    for i in range(len(ring)):
        a=source[ring[i]];b=source[ring[i-1]]
        if (a[1]>y)!=(b[1]>y):
            boundary_x=(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]
            if x<boundary_x:inside=not inside
    return inside
skin_slot={i for i,m in enumerate(body.data.materials) if m and m.name=="Skin"}
if not skin_slot:skin_slot={0}
cut_faces=[]
for poly in body.data.polygons:
    if poly.material_index not in skin_slot:continue
    verts=[bp[i] for i in poly.vertices]
    x=sum(v[0] for v in verts)/len(verts)
    y=sum(v[1] for v in verts)/len(verts)
    z=sum(v[2] for v in verts)/len(verts)
    if .63<=y<=.765 and abs(x)<.055:
        src_y=SRC_TOP-((.765-y)/.135*.63)*(SRC_TOP-SRC_BOT)
        if inside(x,src_y):
            z_front=front(x,y)
            if z_front is not None and z>=z_front-.018:
                cut_faces.append(poly.index)
if not 12<=len(cut_faces)<=2500:
    raise RuntimeError("Unsafe host cut area (triangles="+str(len(cut_faces))+")")
# Edit ONLY the working-copy body. Blender edit-mode deletion preserves its 35 shape keys.
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True);bpy.context.view_layer.objects.active=body
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for i in cut_faces:body.data.polygons[i].select=True
faces_before=len(body.data.polygons);sk_before=len(body.data.shape_keys.key_blocks)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.delete(type="ONLY_FACE")
bpy.ops.object.mode_set(mode="OBJECT")
assert len(body.data.polygons)<faces_before
assert len(body.data.shape_keys.key_blocks)==sk_before,"Host shape keys changed"
# Preserve a 203-section visual transition ring on the working candidate.
# It is NOT a true edge-weld; this is an honest intermediate blending experiment.
body_kd=KDTree(len(body.data.vertices))
for i,v in enumerate(body.data.vertices):
    body_kd.insert(body.matrix_world@v.co,i)
body_kd.balance()
seam_verts=[];gaps=[]
for i in ring:
    point=from_three(*fitted[i])
    target_j=body_kd.find(point)[1]
    host=body.matrix_world@body.data.vertices[target_j].co
    gaps.append((host-point).length)
    seam_verts.append(tuple(body_from_world@point))
for i in ring:
    point=from_three(*fitted[i])
    target_j=body_kd.find(point)[1]
    host=body.matrix_world@body.data.vertices[target_j].co
    seam_verts.append(tuple(body_from_world@host))
nring=len(ring)
seam_faces=[(i,(i+1)%nring,(i+1)%nring+nring,i+nring) for i in range(nring)]
seam_mesh=bpy.data.meshes.new("Round01_203Edge_SkinTransition")
seam_mesh.from_pydata(seam_verts,[],seam_faces);seam_mesh.update()
seam_obj=bpy.data.objects.new("Gina5_Round01_SeamTransition_UNWELDED",seam_mesh)
body.users_collection[0].objects.link(seam_obj)
seam_obj.matrix_world=body.matrix_world.copy()
seam_mesh.materials.append(body.data.materials[next(iter(skin_slot))])
for g in body.vertex_groups:seam_obj.vertex_groups.new(name=g.name)
for index,source_i in enumerate(ring):
    for k in (index,index+nring):
        for group,value in local_weights[source_i]:
            seam_obj.vertex_groups[all_group_names[group]].add([k],value/sum(v for _,v in local_weights[source_i]),"REPLACE")
seam_mod=seam_obj.modifiers.new(name="Gina5_Skeleton_Seam",type="ARMATURE")
seam_mod.object=root_arm
seam_obj.parent=body.parent
# Source reference is retained in .blend but excluded from export.
for obj in r_objs:obj.hide_render=True
bpy.context.view_layer.update()

report={
 "status":"ACTUAL CURVED FIT + GINA-SKELETON WEIGHTS + VISUAL TRANSITION; NOT EDGE-WELDED / NOT OWNER APPROVED",
 "timestamp_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "blender":bpy.app.version_string,
 "source_sha256":expected,
 "source_round_bones":len(round_arm.data.bones),
 "source_round_bone_names":list(round_arm.data.bones.keys()),
 "gina_bones":len(root_arm.data.bones),
 "gina_armature":root_arm.name,
 "gina_original_shape_key_count":sk_before,
 "gina_shape_key_count_after_cut":len(body.data.shape_keys.key_blocks),
 "round_original_shape_keys":len(round_orig.data.shape_keys.key_blocks) if round_orig.data.shape_keys else 0,
 "fitted_shape_keys":list(newobj.data.shape_keys.key_blocks.keys()),
 "fitted_verts":len(newmesh.vertices),
 "fitted_triangles":len(newmesh.polygons),
 "fitted_rim_edges":len(ring),
 "round_bone_reassignment":"replaced auxiliary 6-joint skinning with real 69-joint Gina armature; source auxiliary rig preserved in reference collection",
 "weights_missing_vertices":missing,
 "weight_sum_min":round(weight_min,6),
 "weight_sum_max":round(weight_max,6),
 "removed_front_skin_faces":len(cut_faces),
 "body_face_count_before":faces_before,
 "body_face_count_after":len(body.data.polygons),
 "transition_ring_faces":len(seam_mesh.polygons),
 "rim_to_body_gap_m_max":max(gaps),
 "rim_to_body_gap_m_mean":sum(gaps)/len(gaps),
 "fit_y_range_m":[min(p.y for p in fitted),max(p.y for p in fitted)],
 "fit_depth_range_m":[min(p.z for p in fitted),max(p.z for p in fitted)],
 "ready_for_production":False,
 "true_seam_welded":False,
 "pose_animation_verified":False,
 "requires":["Visual front/side/underside seam QA","Real 3D host boundary weld","Animation deformation QA","Confirm exported animations and working morphs"],
}
blend=out/"Gina5_Round01_Curved_Fit_Rigged_CANDIDATE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
report["working_blend"]=str(blend)
# Only fitted Gina working copy; original private Round source never exported.
bpy.ops.object.select_all(action="DESELECT")
for obj in g_objs+[newobj,seam_obj]:obj.hide_set(False);obj.select_set(True)
bpy.context.view_layer.objects.active=body
glb=out/"Gina5_Round01_Rigged_CANDIDATE.glb"
bpy.ops.export_scene.gltf(filepath=str(glb),export_format="GLB",use_selection=True,
                          export_skins=True,export_morph=True,export_animations=True)
assert glb.is_file() and glb.stat().st_size>1000000
report["preview_glb"]=str(glb)
report["preview_glb_bytes"]=glb.stat().st_size
(out/"fit_rig_report.json").write_text(json.dumps(report,indent=2))
print("PASS REAL SOURCE BENT FIT + SAME GINA ARMATURE + 14 MORPHS + WORKING FRONT CUT + UNWELDED VISUAL RIM",json.dumps(report))
