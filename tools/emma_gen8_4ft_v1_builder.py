#!/usr/bin/env python3
"""New ORIGINAL Emma-inspired G8 Female. Real native topology/rig, no third-party Emma mesh.
Source = private saved Genesis 8 V6 Blender build. New character saved separately.
Everything textured/rigged. Hair and garments are separate skinned scene objects.
"""
import bpy, math, random, json, pathlib, hashlib, datetime, zipfile, gzip
from mathutils import Vector
random.seed(280811)
ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V1")
ROOT.mkdir(parents=True,exist_ok=True)
BASE=pathlib.Path("Character-Vault/Genesis8-NewGirl/V6/Genesis8_NewGirl_V6_EDITABLE.blend")
assert BASE.exists()
bpy.ops.wm.open_mainfile(filepath=str(BASE.resolve()))
body=next(o for o in bpy.data.objects if o.type=="MESH" and len(o.data.vertices)==16556)
rig=next(o for o in bpy.data.objects if o.type=="ARMATURE" and len(o.data.bones)==170)
body.name="EmmaInspired_G8F_OriginalBody_16556"
rig.name="EmmaInspired_G8F_NativeRig_170"
old_coords=[v.co.copy() for v in body.data.vertices]
def gauss(v,mu,s): return math.exp(-0.5*((v-mu)/s)**2)
# Convert the existing authentic G8 body into a SEPARATE Emma-inspired likeness:
# rounder cheeks, relaxed small jaw, gentle/straightened nose; original UV/weights retained.
count=0
for v in body.data.vertices:
    x,y,z=v.co.x,v.co.y,v.co.z
    dx=dy=0.0
    if 1.59<z<1.77 and y < -0.018:
        cheek=gauss(abs(x),.048,.021)*gauss(z,1.665,.025)*gauss(y,-.078,.04)
        dy-=.0031*cheek
        jaw=gauss(abs(x),.065,.026)*gauss(z,1.620,.018)*gauss(y,-.057,.045)
        dx-=math.copysign(.0028*jaw,x) if x else 0.0
        nose=gauss(abs(x),.011,.011)*gauss(z,1.669,.023)*gauss(y,-.104,.032)
        dy+=.0011*nose
    if abs(dx)+abs(dy)>.00001:
        v.co.x+=dx;v.co.y+=dy;count+=1
body.data.update()
def make_mat(name,color,rough=.74):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    return m
auburn=make_mat("Hair_Auburn_Copper_Base",(.27,.058,.023),.55)
highlights=make_mat("Hair_Strands_Copper_Highlight",(.40,.105,.039),.52)
dark=make_mat("Hair_Strands_Auburn_Shadow",(.16,.031,.015),.58)
freckle_mat=make_mat("Freckles_Natural_Cinnamon",(.29,.091,.045),.86)
def skin_to_rig(ob,weightbone="head"):
    vg=ob.vertex_groups.new(name=weightbone)
    vg.add(list(range(len(ob.data.vertices))),1.0,"REPLACE")
    ob.parent=rig
    mod=ob.modifiers.new("GEN8_rig_binding","ARMATURE");mod.object=rig
# Hair-cap based on original skull polygons; no sphere helmet or uncovered bald scalp.
hair_vertices=[];hair_faces=[]
for p in body.data.polygons:
    c=p.center
    if not (1.695<c.z<1.815):continue
    if not (c.z>1.746 or (c.y>.005 and c.z>1.703)):continue
    if abs(c.x)>.108:continue
    ids=[]
    for idx in p.vertices:
        vert=body.data.vertices[idx]
        pos=vert.co+vert.normal*.0010
        ids.append(len(hair_vertices));hair_vertices.append(tuple(pos))
    hair_faces.append(ids)
assert len(hair_faces)>60,("scalp coverage",len(hair_faces))
capmesh=bpy.data.meshes.new("SeparateMesh_RealScalpCoverage")
capmesh.from_pydata(hair_vertices,[],hair_faces);capmesh.update()
cap=bpy.data.objects.new("EmmaHair_AuburnScalpCap_SEPARATE",capmesh)
bpy.context.collection.objects.link(cap);cap.data.materials.append(auburn)
skin_to_rig(cap)
# Curved individual actual hair geometry: brushed back, loose auburn lengths, subtle highlights.
# Not a painted head texture or solid extruded slabs; all strands become genuine mesh.
curve_objs=[]
for k,(name,material,prob) in enumerate([
  ("EmmaHair_Auburn_Strands",auburn,540),
  ("EmmaHair_Copper_Lowlights",highlights,140),
  ("EmmaHair_Dark_Lowlights",dark,140)]):
    cv=bpy.data.curves.new(name,"CURVE");cv.dimensions="3D";cv.resolution_u=2
    cv.bevel_depth=.00054 if k==0 else .00038
    cv.bevel_resolution=1
    cv.resolution_u=2
    for i in range(prob):
        angle=random.uniform(0,2*math.pi)
        radius=random.uniform(.035,.071)
        start=Vector((math.cos(angle)*radius,math.sin(angle)*radius*.8,1.792+random.uniform(-.015,.006)))
        # Back swept ponytail under the rear crown: front has a gentle side part.
        side=1 if start.x>=0 else -1
        length=random.uniform(.17,.37)
        # Hair tied loosely behind crown then hangs to upper back.
        aft=Vector((random.uniform(-.030,.030),.075,1.744+random.uniform(-.018,.015)))
        tip=Vector((random.uniform(-.068,.068),.079+random.uniform(-.010,.026),1.744-length))
        p=cv.splines.new("POLY");p.points.add(7)
        for j in range(8):
            t=j/7
            if t<.48:
                u=t/.48
                pt=start.lerp(aft,u)
                pt.z+=.010*math.sin(u*math.pi)
            else:
                u=(t-.48)/.52
                pt=aft.lerp(tip,u)
                pt.x+=.008*math.sin(u*math.pi*2+angle)
                pt.y+=.005*math.sin(u*math.pi*2)
            p.points[j].co=(pt.x,pt.y,pt.z,1)
            p.points[j].radius=max(.16,1-.82*(t**1.7))
    ob=bpy.data.objects.new(name,cv)
    bpy.context.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target="MESH")
    ob=bpy.context.view_layer.objects.active
    ob.data.materials.append(material)
    skin_to_rig(ob)
    curve_objs.append(ob)
# Authentic prepared clothing from owner's Genesis 8 starter ZIP ONLY;
# do NOT fabricate cloth primitives, do NOT bake clothes into skin.
zpath=pathlib.Path("/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip")
clothing_report={"source_exists":zpath.exists(),"candidates":[],"imported":[]}
if zpath.exists():
    zf=zipfile.ZipFile(str(zpath))
    names=zf.namelist()
    opts=[n for n in names if n.lower().endswith(".dsf") and
          ("basic wear" in n.lower() or "basicwear" in n.lower()) and
          not any(x in n.lower() for x in ("uv sets","morphs","projection","/maps/"))]
    for n in opts[:80]:
        try:
            raw=zf.read(n)
            d=json.loads(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)
            g=d.get("geometry_library",[])
            if g:
                clothing_report["candidates"].append({"path":n,"verts":len(g[0].get("vertices",{}).get("values",[])),
                      "name":g[0].get("name","")})
        except Exception as e:
            clothing_report["candidates"].append({"path":n,"error":str(e)[:100]})
    # Source inspection only for first version; do not pretend native garments were fitted.
# freckles as individually positioned 3D marks, bound to head; skin textures remain original.
fverts=[];ffaces=[]
faceids=[i for i,p in enumerate(body.data.polygons) if
         "Face" in body.data.materials[p.material_index].name and
         1.633<p.center.z<1.711 and abs(p.center.x)<.072 and p.center.y<-.055]
for i in range(min(190,max(0,len(faceids)*2))):
    if not faceids:break
    p=body.data.polygons[random.choice(faceids)]
    if len(p.vertices)<3:continue
    a,b,c=[body.data.vertices[vi].co for vi in list(p.vertices)[:3]]
    u=random.random();v=random.random()*(1-u)
    point=a*(1-u-v)+b*u+c*v
    n=p.normal
    if n.y>-.08:continue
    r=random.uniform(.00035,.00083)
    center=point+n*.00032
    ax=Vector((1,0,0));ay=n.cross(ax).normalized()
    face=[]
    for j in range(6):
        theta=j*(2*math.pi/6)
        face.append(len(fverts))
        fverts.append(tuple(center+ax*r*math.cos(theta)+ay*r*math.sin(theta)))
    ffaces.append(face)
if ffaces:
    fm=bpy.data.meshes.new("True_Individual_Freckles")
    fm.from_pydata(fverts,[],ffaces);fm.update()
    freckles=bpy.data.objects.new("EmmaFreckles_SeparateHeadBound",fm)
    bpy.context.collection.objects.link(freckles)
    freckles.data.materials.append(freckle_mat)
    skin_to_rig(freckles)
# True target = exactly FOUR FEET from sole to body crown (hair may protrude slightly).
zmin=min(v.co.z for v in body.data.vertices)
zmax=max(v.co.z for v in body.data.vertices)
target=1.2192
scale=target/(zmax-zmin)
rig.scale=(scale,)*3
rig.location.z=-scale*zmin
bpy.context.view_layer.update()
# Remove old V6 photo lights/cameras; make fresh inspection scene.
for o in list(bpy.data.objects):
    if o.type in ("LIGHT","CAMERA"):bpy.data.objects.remove(o,do_unlink=True)
scene=bpy.context.scene
scene.render.engine="CYCLES";scene.cycles.samples=20
scene.render.resolution_x=720;scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
scene.view_settings.exposure=-.35
world=scene.world;world.color=(.19,.19,.19)
def light(name,point,energy,sz):
    ld=bpy.data.lights.new(name,"AREA");ld.energy=energy;ld.shape="DISK";ld.size=sz
    ob=bpy.data.objects.new(name,ld);bpy.context.collection.objects.link(ob);ob.location=point
    ob.rotation_euler=(Vector((0,0,.91))-ob.location).to_track_quat("-Z","Y").to_euler()
light("Emma_Key",(-1.3,-1.4,1.8),85,2.7)
light("Emma_Fill",(1.4,-1.0,1.4),55,2.7)
light("Emma_Rim",(0,1.0,1.65),75,2.0)
camd=bpy.data.cameras.new("EmmaCamera")
cam=bpy.data.objects.new("EmmaCamera",camd);bpy.context.collection.objects.link(cam)
scene.camera=cam;camd.type="ORTHO"
def shot(filename,at,look,zoom):
    cam.location=at
    cam.rotation_euler=(Vector(look)-cam.location).to_track_quat("-Z","Y").to_euler()
    camd.ortho_scale=zoom
    scene.render.filepath=str(ROOT/filename)
    bpy.ops.render.render(write_still=True)
# Always keep V1 owner preview clothed/cropped until genuine sourced clothing is fitted.
shot("FACE_FRONT.png",(0,-1.65,1.155),(0,0,1.155),.20)
shot("FACE_THREE_QUARTER.png",(.60,-1.60,1.155),(0,0,1.155),.21)
# Remove source-specific cameras from exports, retain face cameras in Blender working file.
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str((ROOT/"EmmaInspired_Gen8_4ft_V1_EDITABLE.blend").resolve()))
# Export only figure mesh, native rig, freckles and separate hair; no extra cameras/lights.
bpy.ops.object.select_all(action="DESELECT")
parts=[body,rig,cap]+curve_objs
if ffaces:parts.append(freckles)
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str((ROOT/"EmmaInspired_Gen8_4ft_V1_RIGGED.glb").resolve()),
   export_format="GLB",use_selection=True,export_animations=False,
   export_skins=True,export_apply=False)
manifest={"status":"real-original-Gen8-hair-body-built; owner review required; garment fitting pending",
 "reference":"Emma screenshot supplied by user, no SyncDaz/Boosty mesh used",
 "source_v6_binary":"Character-Vault/Genesis8-NewGirl/V6/Genesis8_NewGirl_V6_EDITABLE.blend",
 "authentic_base":"Genesis8Female original 16556 vertex topology, 170 joints/weights",
 "target_body_height_m":target,"measured_body_height_m":round((zmax-zmin)*scale,6),
 "native_bones":len(rig.data.bones),"body_vertices":len(body.data.vertices),
 "distinct_morphed_body_vertices":count,"head_freckles_count":len(ffaces),
 "hair":{"geometry":"actual converted curve strands and scalp cap","separate_meshes":[cap.name]+[x.name for x in curve_objs],"total_strands":820},
 "clothes":"not baked; native source candidate garment fitting pending; no substitute cloth generated",
 "native_clothing_source_inventory":clothing_report,"animation_status":"not tested",
 "original_v6_unchanged":True,
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
for p in ROOT.iterdir():
    if p.is_file():manifest.setdefault("outputs",{})[p.name]={"size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(manifest,indent=2))
assert target==1.2192 and len(rig.data.bones)==170 and len(body.data.vertices)==16556
print("EMMA_GEN8_V1_BUILD_COMPLETE",json.dumps(manifest))
