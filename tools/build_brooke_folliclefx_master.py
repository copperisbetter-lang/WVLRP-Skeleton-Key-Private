"""Brooke V5 independent fine-strand hair PROTOTYPE — never overwrite approved models.
Uses FollicleFX 1.5.1 to place guides on a scalp proxy, then constructs
game-exportable hair ribbons from their roots. This is not a photo-realism claim.
Makes a fitted copy AND a separately editable reusable master copy.
"""
import bpy, math, random, json, hashlib, pathlib, os, struct
from mathutils import Vector
import addon_utils

OUT=pathlib.Path("outputs/brooke-hair-g1"); OUT.mkdir(parents=True, exist_ok=True)
INPUT=pathlib.Path("/tmp/brooke-source.glb")
assert INPUT.exists() and INPUT.stat().st_size>20_000_000,"Brooke V5 input missing"
source_hash=hashlib.sha256(INPUT.read_bytes()).hexdigest()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(INPUT))
source_objects=list(bpy.context.scene.objects)
print("G1_SOURCE",json.dumps([{"name":o.name,"type":o.type} for o in source_objects if o.type in {'ARMATURE','MESH'}])[:6500])
hair_orig=[o for o in source_objects if o.type=="MESH" and "donor_long01" in o.name.lower()]
assert len(hair_orig)==1, f"Ambiguous donor hair: {[o.name for o in hair_orig]}"
# Never hold removed Blender RNA proxies in source collection.
source_objects=[o for o in source_objects if o not in hair_orig]
for ob in hair_orig: bpy.data.objects.remove(ob,do_unlink=True)
rigs=[o for o in source_objects if o.type=="ARMATURE" and o.name in bpy.data.objects]
headbone=None; rig=None
for r in sorted(rigs,key=lambda q:len(q.data.bones),reverse=True):
    bones=[b.name for b in r.data.bones if "head" in b.name.lower()]
    if bones:
        rig=r;headbone=bones[0];break
print("G1_HEAD_BONE",headbone,"RIG",rig.name if rig else None)

# Temporary proxy built exactly in the head region, for FFX guide/root distribution.
# Root surface is slightly above the photo-head shell (head top ~1.734m).
rings=10; sides=36; vv=[]; ff=[]
for ri in range(rings+1):
    a=.03 + 1.44*ri/rings
    for k in range(sides):
        t=2*math.pi*k/sides
        vv.append((.171*math.sin(a)*math.cos(t),
                   -.013+.143*math.sin(a)*math.sin(t),
                   1.535+.204*math.cos(a)))
        if ri:
            p=(ri-1)*sides+k; q=(ri-1)*sides+(k+1)%sides
            u=ri*sides+(k+1)%sides; w=ri*sides+k
            ff.append((p,q,u,w))
mesh=bpy.data.meshes.new("G1_FollicleFX_ScalpProxyMesh")
mesh.from_pydata(vv,[],ff);mesh.update()
proxy=bpy.data.objects.new("G1_FollicleFX_ScalpProxy",mesh)
bpy.context.collection.objects.link(proxy)
bpy.ops.object.select_all(action='DESELECT')
proxy.select_set(True);bpy.context.view_layer.objects.active=proxy
addon=addon_utils.enable("folliclefx",default_set=False)
assert addon is not None
f=proxy.folliclefx
f.guide_count=1100
f.guide_length=.5
f.guide_distribution="RANDOM"
result=bpy.ops.folliclefx.generate_guides(target_mesh=proxy.name)
print("G1_FFX_GENERATOR_RESULT",str(result))
assert 'FINISHED' in result,"FollicleFX guide generation failed"
curves=[o for o in bpy.context.scene.objects if o.type in {'CURVES','CURVE'} and o not in source_objects]
assert curves,"No FollicleFX guides object"
roots=[]
for o in curves:
    if o.type=='CURVES':
        for c in o.data.curves:
            p=o.data.points[c.first_point_index].position
            roots.append(tuple(o.matrix_world@Vector(p)))
    elif o.type=='CURVE':
        for spline in o.data.splines:
            if spline.type=='BEZIER' and len(spline.bezier_points):
                roots.append(tuple(o.matrix_world@spline.bezier_points[0].co))
            elif len(spline.points):
                roots.append(tuple(o.matrix_world@Vector(spline.points[0].co[:3])))
print("G1_FFX_GUIDES",len(roots))
assert 500<=len(roots)<=5000,f"Unexpected follicle count {len(roots)}"
# Exclude front center roots to avoid placing ribbons across photographed face.
roots=[p for p in roots if not (p[1]<-.085 and abs(p[0])<.09)]
assert len(roots)>300

rng=random.Random(261026)
materials=[]
for label,color,rough in [
    ("shadow",(.37,.225,.092,1),.68),
    ("sand",(.63,.443,.226,1),.61),
    ("gold",(.78,.609,.339,1),.56),
    ("highlight",(.88,.75,.51,1),.52),
    ("wheat",(.73,.544,.29,1),.60)]:
    mat=bpy.data.materials.new("BROOKE_G1_HAIR_"+label)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=color
    p.inputs["Roughness"].default_value=rough
    mat.diffuse_color=color
    materials.append(mat)

# Generate many independent narrow *mesh* ribbons (not a single helmet mesh).
# Soft 2-3 S-waves, a natural off-center part, face-framing wisps, sandy blonde color variation.
vertices=[]; faces=[]; matids=[]; root_count=0
for root in roots:
    root=Vector(root)
    angle=math.atan2(root.y+.013,root.x)
    for mini in range(2):
        if rng.random()<.12: continue
        start=root + Vector((rng.uniform(-.0018,.0018),rng.uniform(-.0018,.0018),rng.uniform(-.002,.002)))
        side=1 if start.x>=0 else -1
        isfront=start.y<-.012
        length=rng.uniform(.49,.69) if not isfront else rng.uniform(.39,.63)
        if rng.random()<.08:length*=rng.uniform(.36,.73) # fine face-framing short hairs
        width=rng.uniform(.00058,.0013)
        phase=rng.uniform(-math.pi,math.pi)
        waveamp=rng.uniform(.0028,.0108)
        wavefreq=rng.uniform(1.4,2.55)
        sway=rng.uniform(-.010,.014)
        material=rng.choices(range(5),weights=(.12,.34,.22,.10,.22),k=1)[0]
        prev=None
        sections=13
        for s in range(sections):
            t=s/(sections-1)
            # At crown the hair sweeps back along the scalp; later gravity drops vertically.
            initial=t**.68
            lift=.038*math.exp(-12*t)
            rx=start.x + (side*(.028+.020*math.cos(angle)))*initial + side*.012*t*t
            ry=start.y + (.019 if isfront else .068)*initial + sway*t
            wz=waveamp*(math.sin(t*math.pi*2*wavefreq+phase)-math.sin(phase))*t**.55
            x=rx + wz*math.cos(angle)
            y=ry + wz*math.sin(angle)
            z=start.z + lift*(1-t) - length*(t**1.03)
            # local strip orientation; every ribbon is independently modeled
            dx=width*max(.16,1-.58*t)
            a=len(vertices)
            vertices.extend([(x-dx,y,z),(x+dx,y,z)])
            if prev is not None:
                faces.append((prev,prev+1,a+1,a))
                matids.append(material)
            prev=a
        root_count+=1
hair_mesh=bpy.data.meshes.new("BROOKE_G1_FineStrandHairMesh")
hair_mesh.from_pydata(vertices,[],faces); hair_mesh.update()
hair=bpy.data.objects.new("BROOKE_G1_HAIR_FITTED",hair_mesh)
bpy.context.collection.objects.link(hair)
for m in materials: hair.data.materials.append(m)
for i,p in enumerate(hair_mesh.polygons):p.material_index=matids[i]
hair["workflow"]="FollicleFX 1.5.1 guided root distribution + game-compatible ribbon conversion"
hair["status"]="prototype, pending owner visual approval"
hair["source_v5"]="g2/brooke-v5-replace-scan-hair-20261026"
# Parent to head bone only if found; no rewriting source skeleton / weights.
if rig and headbone:
    vg=hair.vertex_groups.new(name=headbone)
    vg.add(list(range(len(vertices))),1.0,'REPLACE')
    mod=hair.modifiers.new("G1_follow_Brooke_head","ARMATURE")
    mod.object=rig

# Independently editable master clone (unique mesh and unique material datablocks).
master=hair.copy(); master.data=hair.data.copy()
master.name="BROOKE_G1_HAIR_MASTER_CLONE"
bpy.context.collection.objects.link(master)
for i,m in enumerate(materials):master.data.materials[i]=m.copy()
master["status"]="independent master reusable hair; no avatar changes"
# Remove armature deformation. Center around hairline for portable transplant.
master.modifiers.clear()
master.vertex_groups.clear()
master.parent=None
for v in master.data.vertices:
    v.co.z-=1.535
master.hide_render=True
master.hide_set(True)
# Remove temporary scalp and guides before exporting.
for o in curves+[proxy]:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)

def export_selection(filepath,objects, skins=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        if o.name in bpy.data.objects: o.select_set(True)
    bpy.context.view_layer.objects.active=next(o for o in objects if o.name in bpy.data.objects)
    bpy.ops.export_scene.gltf(filepath=str(filepath),export_format='GLB',use_selection=True,
        export_skins=skins,export_morph=True,export_materials='EXPORT')
    b=filepath.read_bytes()
    assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b),filepath
    return len(b)
# Standalone independent master, local origin. This is the reusable backup.
master.hide_set(False); master.hide_render=False
master_bytes=export_selection(OUT/"brooke-fine-hair-master-clone.glb",[master])
master.hide_render=True;master.hide_set(True)
# Standalone fitted hair; parent rig kept for head-following when possible.
fitted_bytes=export_selection(OUT/"brooke-fine-hair-fitted.glb",[hair]+([rig] if rig else []),skins=bool(rig))
# Whole Brooke V5 inspection trial; no approved source file overwritten.
src=[o for o in source_objects if o.name in bpy.data.objects and o.type in {'MESH','ARMATURE','EMPTY'}]
review_bytes=export_selection(OUT/"brooke-v5-fine-hair-review.glb",src+[hair],skins=True)
# Save editable original with both objects, master hidden.
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"brooke-fine-hair-and-master.blend"))
report={
  "status":"prototype","folliclefx_version":[1,5,1],"blender":bpy.app.version_string,
  "source_sha256":source_hash,"original_source_preserved":True,
  "guide_roots":len(roots),"strand_ribbons":root_count,"vertices":len(vertices),
  "faces":len(faces),"head_rig":rig.name if rig else None,"head_bone":headbone,
  "fitted_object":hair.name,"master_object":master.name,
  "clone_is_independent_mesh":master.data!=hair.data,
  "clone_materials_independent":all(master.data.materials[i]!=hair.data.materials[i] for i in range(len(materials))),
  "master_glb_bytes":master_bytes,"fitted_glb_bytes":fitted_bytes,"review_glb_bytes":review_bytes,
  "not_verified":["photorealistic final appearance","phone performance","hairline fit","body motions","production deployment"]
}
(OUT/"qa.json").write_text(json.dumps(report,indent=2))
assert report["clone_is_independent_mesh"] and report["clone_materials_independent"]
assert root_count>600 and len(vertices)>10000
print("G1_BROOKE_HAIR_CLONE_PASS",json.dumps(report))
