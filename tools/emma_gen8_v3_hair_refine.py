#!/usr/bin/env python3
"""Emma G8F V3: replace V1 sharp hair with smooth natural auburn pulled-back hairstyle.
Body, genuine independent DAZ garment meshes, native rig, skin, freckles remain intact.
"""
import bpy,math,random,json,pathlib,datetime,hashlib
from mathutils import Vector
random.seed(481119)
ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V3");ROOT.mkdir(parents=True,exist_ok=True)
SRC=pathlib.Path("Character-Vault/Emma-Gen8/V2/EmmaInspired_Gen8_4ft_V2_EDITABLE.blend")
assert SRC.is_file()
bpy.ops.wm.open_mainfile(filepath=str(SRC.resolve()))
body=bpy.data.objects["EmmaInspired_G8F_OriginalBody_16556"]
rig=bpy.data.objects["EmmaInspired_G8F_NativeRig_170"]
outfits=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("EmmaOutfit_Authentic_DAZ_BasicWear_")]
assert len(outfits)==2 and len(rig.data.bones)==170
# Source V2 inspection: genuine tank top physically intersected fuller G8 bust.
# Use a REVERSIBLE mesh shape key, not deleting/changing the original body, so
# switching to a swim outfit can set the fit key back to 0.
def gauss(v,mu,s):return math.exp(-.5*((v-mu)/s)**2)
if body.data.shape_keys:
    assert not any(k.name=="EmmaTankTopFit" for k in body.data.shape_keys.key_blocks)
body.shape_key_add(name="Original_Unchanged_Body",from_mix=False)
fit=body.shape_key_add(name="EmmaTankTopFit",from_mix=False)
moved=0
for i,v in enumerate(body.data.vertices):
    x,y,z=v.co
    if not (1.225<z<1.445 and y<-.025):
        continue
    factor=gauss(abs(x),.103,.048)*gauss(z,1.349,.064)*gauss(y,-.120,.079)
    delta=.046*factor
    if delta>.0001:
        fit.data[i].co.y+=delta
        moved+=1
fit.value=1.0
print("V3 REVERSIBLE CLOTHING FIT BODY VERTICES",moved)
# Completely replace poor first hair; preserve originals untouched in V1/V2.
for ob in list(bpy.data.objects):
    if ob.name.startswith("EmmaHair_"):
        bpy.data.objects.remove(ob,do_unlink=True)
def mat(name, rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Roughness"].default_value=.6
    return m
hair_colors=[
 mat("EmmaV3_Hair_Auburn_Shadow",(.135,.029,.017)),
 mat("EmmaV3_Hair_Natural_Copper",(.235,.060,.024)),
 mat("EmmaV3_Hair_Muted_Red_Light",(.31,.090,.038))]
def skin(ob):
    vg=ob.vertex_groups.new(name="head");vg.add(list(range(len(ob.data.vertices))),1.0,"REPLACE")
    ob.parent=rig
    mod=ob.modifiers.new("RealGenesis8HeadJoint","ARMATURE");mod.object=rig
def front_weight(phi):
    return max(0,-math.sin(phi))
def back_weight(phi):
    return max(0,math.sin(phi))
def max_theta(phi):
    return 1.26-.23*front_weight(phi)+.23*back_weight(phi)
def shell(phi,theta,extra=0):
    s=math.sin(theta)
    return Vector((
        (.087+extra)*s*math.cos(phi),
        .008+(.083+extra)*s*math.sin(phi),
        1.813+extra-.115*(1-math.cos(theta))))
# Smooth parametric scalp cap fitted across actual crown, with gradual nonjagged
# hairline: high at forehead, lower at temples, back pulled into ponytail.
N=80;R=20
verts=[];faces=[]
for j in range(R+1):
    for i in range(N):
        phi=2*math.pi*i/N
        theta=max_theta(phi)*(j/R)
        verts.append(tuple(shell(phi,theta,.0012)))
for j in range(R):
    for i in range(N):
        a=j*N+i;b=j*N+(i+1)%N;c=(j+1)*N+(i+1)%N;d=(j+1)*N+i
        faces.append([a,b,c,d])
mesh=bpy.data.meshes.new("ActualSmoothAuburnScalpCap")
mesh.from_pydata(verts,[],faces);mesh.update()
cap=bpy.data.objects.new("EmmaHair_V3_SmoothScalpCap_SEPARATE",mesh)
bpy.context.collection.objects.link(cap)
cap.data.materials.append(hair_colors[0])
for p in cap.data.polygons:p.use_smooth=True
skin(cap)
strand_objs=[]
def convert_curve(name,curve,material):
    ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target="MESH")
    ob=bpy.context.view_layer.objects.active
    ob.data.materials.append(material)
    skin(ob)
    strand_objs.append(ob)
# Every strand bends from the outer scalp toward the real gathered hair at rear,
# then falls downward; no outward-pointing spikes and no ribbon slabs.
for shade,num in [(0,250),(1,600),(2,190)]:
    cu=bpy.data.curves.new("EmmaV3HairSweepCurve","CURVE")
    cu.dimensions="3D";cu.resolution_u=3;cu.bevel_depth=.00047 if shade!=1 else .00053
    cu.bevel_resolution=1
    for i in range(num):
        phi=random.random()*2*math.pi
        theta=random.uniform(.22,max_theta(phi))
        origin=shell(phi,theta,.0024)
        knot=Vector((random.uniform(-.025,.025),.099+random.uniform(-.004,.008),1.738+random.uniform(-.012,.012)))
        length=random.uniform(.145,.26)
        end=Vector((knot.x+random.uniform(-.080,.080),.14+random.uniform(-.01,.04),knot.z-length))
        spline=cu.splines.new("POLY")
        spline.points.add(14)
        for j in range(15):
            t=j/14
            if t<=.57:
                a=t/.57
                # Soft sweep to back: slight crown lift only when needed to clear skull.
                crown=.038*front_weight(phi)+.013*(1-front_weight(phi))
                location=origin.lerp(knot,a)
                location.z+=crown*math.sin(math.pi*a)
                location.x+=.004*math.sin(a*math.pi)
            else:
                a=(t-.57)/.43
                location=knot.lerp(end,a)
                location.x+=.006*math.sin(a*math.pi*1.4+i)
                location.y+=.007*math.sin(a*math.pi)
            spline.points[j].co=(location.x,location.y,location.z,1)
            spline.points[j].radius=max(.15,1-.84*t**2)
    convert_curve("EmmaHair_V3_SweptAuburn_"+str(shade),cu,hair_colors[shade])
# Narrow loose strands along both sides to match reference (not bangs).
for side in (-1,1):
    cu=bpy.data.curves.new("EmmaV3SideLockCurve","CURVE")
    cu.dimensions="3D";cu.bevel_depth=.00048;cu.bevel_resolution=1
    for i in range(90):
        p=cu.splines.new("POLY");p.points.add(9)
        x=side*(.072+random.uniform(-.008,.009))
        y=-.018+random.uniform(-.009,.015)
        top=1.738+random.uniform(-.013,.012)
        length=random.uniform(.13,.31)
        for j in range(10):
            t=j/9
            p.points[j].co=(x+side*.006*math.sin(math.pi*t),
                           y+.020*t+.004*math.sin(2*math.pi*t+i),
                           top-length*t,1)
            p.points[j].radius=max(.1,1-.85*t)
    convert_curve("EmmaHair_V3_LooseSide_"+("Left" if side<0 else "Right"),cu,hair_colors[1])
# Tie is its OWN small rigged mesh, no body texture edit.
bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,
   location=(0,.099,1.738),major_radius=.021,minor_radius=.004)
tie=bpy.context.object;tie.name="EmmaHair_V3_RedTie_SEPARATE"
tie.data.materials.append(hair_colors[0]);skin(tie)
# New previews; outfit is actual source geometry, still independent.
scene=bpy.context.scene
camera=bpy.data.objects.get("EmmaCamera")
assert camera is not None
scene.camera=camera;camera.data.type="ORTHO"
scene.render.engine="CYCLES";scene.cycles.samples=18
scene.render.resolution_x=700;scene.render.resolution_y=900
scene.render.resolution_percentage=100
def shot(name,pos,look,scale):
    camera.location=pos
    camera.rotation_euler=(Vector(look)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale=scale
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)
shot("FACE_FRONT.png",(0,-1.6,1.145),(0,0,1.145),.21)
shot("FACE_THREE_QUARTER.png",(.58,-1.45,1.145),(0,0,1.145),.22)
shot("BODY_FRONT.png",(0,-2.5,.68),(0,0,.64),1.43)
shot("BODY_BACK.png",(0,2.5,.68),(0,0,.64),1.43)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str((ROOT/"Emma_G8F_4ft_V3_EDITABLE.blend").resolve()))
bpy.ops.object.select_all(action="DESELECT")
parts=[body,rig,cap,tie]+outfits+strand_objs
parts += [o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("EmmaFreckles_")]
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=ROOT/"Emma_G8F_4ft_V3_RIGGED_CLOTHED_HAIR.glb"
bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),export_format="GLB",use_selection=True,export_skins=True,
        export_animations=False,export_apply=False)
assert glb.is_file() and glb.stat().st_size>1000000
r2=json.loads(pathlib.Path("Character-Vault/Emma-Gen8/V2/BUILD_REPORT.json").read_text())
report={"status":"genuine Genesis8 V3, separate authentic DAZ garments, reworked smooth auburn hair; visual owner QA pending",
 "height_m":r2["height_m"],"body_vertices":len(body.data.vertices),"bones":len(rig.data.bones),
 "garments":r2["garments"],"clothes_baked_into_body":False,"originals_preserved":["V1","V2","Genesis8-NewGirl/V6"],
 "v3_hair":{"scalp_cap":"smooth 80x20 quad shell; head-bound separately",
  "full_swept_strands":1040,"side_lock_strands":180,
  "parts":[cap.name]+[x.name for x in strand_objs]+[tie.name]},
 "animation_status":"native skeleton included; full motion QA pending",
 "reversible_fit_key":"EmmaTankTopFit", "fit_adjusted_body_vertices":moved,
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
for p in ROOT.iterdir():
    if p.is_file():report.setdefault("files",{})[p.name]={"size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
print("EMMA_GEN8_4FT_V3_COMPLETE",json.dumps(report))
