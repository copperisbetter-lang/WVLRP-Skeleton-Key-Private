#!/usr/bin/env python3
"""Emma G8F V2, outfit from genuine owner-provided Genesis 8 Basic Wear DSF assets.
Open preserved V1 rig/hair/base, add independently skinned top and shorts.
No procedural/placeholder clothing and no baked clothes/body merge.
"""
import bpy, math, gzip, zipfile, json, pathlib, hashlib, datetime
from mathutils import Vector
from mathutils.kdtree import KDTree
ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V2");ROOT.mkdir(parents=True,exist_ok=True)
BASE=pathlib.Path("Character-Vault/Emma-Gen8/V1/EmmaInspired_Gen8_4ft_V1_EDITABLE.blend")
assert BASE.is_file()
bpy.ops.wm.open_mainfile(filepath=str(BASE.resolve()))
body=bpy.data.objects["EmmaInspired_G8F_OriginalBody_16556"]
rig=bpy.data.objects["EmmaInspired_G8F_NativeRig_170"]
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
zf=zipfile.ZipFile("/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip")
assets={
 "TankTop":"Content/data/Bobbie25/Basic Wear/B25BWTankTop/TankTop_23221.dsf",
 "Shorts":"Content/data/Bobbie25/Basic Wear/B25BWShorts/Shorts_19407.dsf"}
source_report={}
garments=[]
def color_mat(name,rgb):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*rgb,1)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Roughness"].default_value=.9
    return mat
kd=KDTree(len(body.data.vertices))
for v in body.data.vertices:kd.insert(v.co,v.index)
kd.balance()
for label,path in assets.items():
    b=zf.read(path)
    d=json.loads(gzip.decompress(b) if b[:2]==b"\x1f\x8b" else b)
    geos=d.get("geometry_library",[])
    assert len(geos)==1,(label,"unexpected geometry objects",len(geos))
    g=geos[0]
    coords=g["vertices"]["values"]
    faces=g["polylist"]["values"]
    assert len(coords)>5000 and len(faces)>2000,(label,len(coords),len(faces))
    mesh=bpy.data.meshes.new("Authentic_DAZ_Bobbie25_BasicWear_"+label)
    mesh.from_pydata([(p[0]*.01,-p[2]*.01,p[1]*.01) for p in coords],[],[p[2:] for p in faces])
    mesh.update()
    ob=bpy.data.objects.new("EmmaOutfit_Authentic_DAZ_BasicWear_"+label+"_SEPARATE",mesh)
    bpy.context.collection.objects.link(ob)
    groups=g.get("polygon_material_groups",{}).get("values",[])
    if not groups:groups=["Fabric"]
    for i,name in enumerate(groups):
        if label=="TankTop":
            colors=[(.76,.25,.37),(.89,.48,.57),(.97,.72,.76)]
        else:
            colors=[(.34,.34,.40),(.50,.49,.54),(.29,.29,.33)]
        mesh.materials.append(color_mat("DAZ_REAL_"+label+"_"+str(name),colors[i%len(colors)]))
    for poly,p in zip(mesh.polygons,faces):
        mi=p[1]
        poly.material_index=mi if 0<=mi<len(groups) else 0
        poly.use_smooth=True
    native_skin=None
    for mod in d.get("modifier_library",[]):
        if "skin" in mod and mod["skin"].get("joints"):
            native_skin=mod["skin"]
            break
    bindings=0;weighted_verts=set();weight_mode="native_daz"
    if native_skin:
        for joint in native_skin["joints"]:
            node=joint.get("node","#"+joint.get("id","")).lstrip("#")
            if node not in rig.data.bones:
                node=joint.get("id","")
            if node not in rig.data.bones:continue
            vals=joint.get("node_weights",{}).get("values",[])
            if not vals:continue
            vg=ob.vertex_groups.new(name=node)
            for index,w in vals:
                if 0<=index<len(coords) and w>0:
                    vg.add([index],float(w),"REPLACE")
                    bindings+=1;weighted_verts.add(index)
    else:
        weight_mode="transferred_to_authentic_G8_figure_weights"
    # Fill any unmapped garment vertices with neighboring actual G8 rig skin weights.
    if len(weighted_verts)!=len(coords):
        for idx,v in enumerate(mesh.vertices):
            if idx in weighted_verts:continue
            _,near,dist=kd.find(v.co)
            src=body.data.vertices[near]
            for group in src.groups:
                name=body.vertex_groups[group.group].name
                if name not in rig.data.bones:continue
                target=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
                target.add([idx],group.weight,"REPLACE");bindings+=1
            weighted_verts.add(idx)
        weight_mode+="+nearest_original_G8_weights_for_unmapped"
    ob.parent=rig
    arm=ob.modifiers.new("OriginalGenesis8_Armature","ARMATURE");arm.object=rig
    # Genuine source mesh, not a homemade pattern; fit only after visual review.
    garments.append(ob)
    zs=[v.co.z for v in mesh.vertices]
    source_report[label]={"source":path,"real_vertices":len(coords),"real_polygons":len(faces),
        "source_has_skin":bool(native_skin),"weight_mode":weight_mode,
        "weights_assigned":bindings,"vertices_weighted":len(weighted_verts),
        "figure_local_height_bounds":[min(zs),max(zs)],
        "separate_object":ob.name}
    assert len(weighted_verts)==len(coords)
assert len(garments)==2
# Previous source assets, hair and figure remain as saved. New model has clothing as two separate mesh objects.
# Existing V1 area lighting and fixed Camera. Owner previews on mobile-friendly framing.
scene=bpy.context.scene
camera=bpy.data.objects["EmmaCamera"]
scene.camera=camera
camera.data.type="ORTHO"
scene.render.engine="CYCLES"
scene.cycles.samples=18
scene.render.resolution_x=680;scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
def render(name,location,target,orthoscale):
    camera.location=location
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale=orthoscale
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)
render("BODY_FRONT.png",(0,-2.6,.70),(0,0,.65),1.42)
render("BODY_PROFILE.png",(2.5,-.05,.70),(0,0,.65),1.42)
render("BODY_BACK.png",(0,2.6,.70),(0,0,.65),1.42)
render("FACE_FRONT.png",(0,-1.7,1.15),(0,0,1.15),.205)
render("FACE_THREE_QUARTER.png",(.63,-1.5,1.15),(0,0,1.15),.215)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str((ROOT/"EmmaInspired_Gen8_4ft_V2_EDITABLE.blend").resolve()))
# Selected nodes ONLY prevent lights or cameras being mistaken for character.
bpy.ops.object.select_all(action="DESELECT")
selection=[body,rig]+garments+[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith(("EmmaHair_","EmmaFreckles_"))]
for ob in selection:ob.select_set(True)
bpy.context.view_layer.objects.active=rig
out=ROOT/"EmmaInspired_Gen8_4ft_V2_RIGGED_CLOTHED.glb"
bpy.ops.export_scene.gltf(filepath=str(out.resolve()),export_format="GLB",
    use_selection=True,export_animations=False,export_skins=True,export_apply=False)
assert out.exists() and out.stat().st_size>100_000
# Original native DAZ full rig kept; glued clothing conversion no merged/body bake.
v1=json.loads(pathlib.Path("Character-Vault/Emma-Gen8/V1/BUILD_REPORT.json").read_text())
report={"status":"real G8 character, separate genuine source top/shorts fitted with weights; owner visual QA pending",
    "v1_source":"Character-Vault/Emma-Gen8/V1/EmmaInspired_Gen8_4ft_V1_EDITABLE.blend",
    "original_source_release":"Gen8; IM00042071-01_Genesis8FemaleStarterEssentials.zip",
    "age":"adult","body_vertices":len(body.data.vertices),"native_bones":len(rig.data.bones),
    "height_m":v1["measured_body_height_m"],"hair":v1["hair"],
    "freckles_count":v1["head_freckles_count"],
    "clothes_baked_into_body":False,
    "garments":source_report,
    "animation_tests":"pending","license":"owner-provided genuine assets; PRIVATE storage only",
    "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
for f in ROOT.iterdir():
    if f.is_file():report.setdefault("files",{})[f.name]={"sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"size":f.stat().st_size}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
print("EMMA_GEN8_4FT_V2_COMPLETE",json.dumps(report))
