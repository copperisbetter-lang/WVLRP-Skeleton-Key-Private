#!/usr/bin/env python3
"""Emma V7: replace bad V3 hair ONLY with a skull-fitted, flowing auburn ponytail.
Source is REAL V5 PBR DAZ Genesis 8 Female Blender model. Preserve body,
rig, genuine independent garment objects, freckles removal, and texture maps.
"""
import bpy,math,random,json,pathlib,hashlib,datetime
from mathutils import Vector
from mathutils.bvhtree import BVHTree

random.seed(6110819)
ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V7")
ROOT.mkdir(parents=True,exist_ok=True)
SRC=pathlib.Path("Character-Vault/Emma-Gen8/V5/Emma_G8F_4ft_V5_PBR_SKIN_EDITABLE.blend")
assert SRC.is_file()
bpy.ops.wm.open_mainfile(filepath=str(SRC.resolve()))
body=bpy.data.objects["EmmaInspired_G8F_OriginalBody_16556"]
rig=bpy.data.objects["EmmaInspired_G8F_NativeRig_170"]
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
outfits=[o for o in bpy.data.objects if o.type=="MESH" and
         o.name.startswith("EmmaOutfit_Authentic_DAZ_BasicWear_")]
assert len(outfits)==2, [o.name for o in outfits]
assert not any(o.name.startswith("EmmaFreckles_") for o in bpy.data.objects)
old_hair=[o.name for o in bpy.data.objects if o.name.startswith("EmmaHair_")]
assert len(old_hair)>=5
for o in list(bpy.data.objects):
    if o.name.startswith("EmmaHair_"):
        bpy.data.objects.remove(o,do_unlink=True)

# Hair must follow the ACTUAL Genesis 8 human skull surface. Old V3 cap
# was an arbitrary ellipsoid that visibly left bald temples and protruded.
bvh=BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices],
                          [tuple(p.vertices) for p in body.data.polygons],
                          all_triangles=False,epsilon=0)
CENTER=Vector((0.0,0.0,1.662))
hits=0;fallback=0;samples=[]
def theta_limit(phi):
    # Forehead: believable full lower hairline; temples: sideburns above ears;
    # back: deeper coverage to underside of ponytail, no bald skull patch.
    front=max(0,-math.sin(phi))
    back=max(0,math.sin(phi))
    side=max(0,abs(math.cos(phi)))
    wave=.0045*math.cos(7*phi+.5)+.0025*math.sin(3*phi+1.2)
    return (1.04*front+1.65*back+1.25*side)/(front+back+side)+wave
def head_surface(phi,theta,offset=.002):
    global hits,fallback
    theta=max(.002,min(2.22,theta))
    direction=Vector((math.sin(theta)*math.cos(phi),
                      math.sin(theta)*math.sin(phi),math.cos(theta)))
    loc,normal,index,distance=bvh.ray_cast(CENTER,direction,0.50)
    if loc is None:
        fallback+=1
        # Fallback only for small gaps in genuine surface; use adjacent ray,
        # never a free-floating sphere covering face.
        for delta in (-.025,.025,-.055,.055):
            dr=Vector((math.sin(theta+delta)*math.cos(phi),
                       math.sin(theta+delta)*math.sin(phi),math.cos(theta+delta)))
            loc,normal,index,distance=bvh.ray_cast(CENTER,dr,0.50)
            if loc is not None:break
        if loc is None:raise RuntimeError("Could not locate authentic scalp via BVH phi=%s theta=%s" %(phi,theta))
    hits+=1
    normal.normalize()
    return loc+normal*offset

# Inventory snapshot of key skull outline positions for reproducible check.
for label,phi in [("front",math.pi*1.5),("right",0),
                  ("back",math.pi/2),("left",math.pi)]:
    p=head_surface(phi,theta_limit(phi))
    samples.append({"view":label,"edge":list(map(lambda x:round(x,5),p))})
print("REAL HEAD HAIRLINE BVH SAMPLES",json.dumps(samples))

def hair_mat(name,rgb,rough=.64):
    m=bpy.data.materials.new(name)
    m.use_nodes=True;m.diffuse_color=(*rgb,1)
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Roughness"].default_value=rough
    if "Metallic" in p.inputs:p.inputs["Metallic"].default_value=0
    return m
base=hair_mat("EmmaV7_Auburn_Chestnut_Root",(.17,.040,.018))
strand_dark=hair_mat("EmmaV7_Auburn_Shadow",(.115,.027,.013))
strand_main=hair_mat("EmmaV7_Auburn_MidTone",(.245,.061,.026))
strand_light=hair_mat("EmmaV7_Auburn_Soft_Copper",(.32,.086,.038))
hair_mats=[strand_dark,strand_main,strand_light]

def attach(ob):
    vg=ob.vertex_groups.new(name="head")
    vg.add(list(range(len(ob.data.vertices))),1.0,'REPLACE')
    ob.parent=rig
    a=ob.modifiers.new("Genesis8HeadBoneSkinned","ARMATURE")
    a.object=rig
def mesh_ob(name,coords,faces,material,smooth=True):
    m=bpy.data.meshes.new(name+"_Geometry")
    m.from_pydata(coords,[],faces)
    m.update()
    ob=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(ob)
    m.materials.append(material)
    if smooth:
        for p in m.polygons:p.use_smooth=True
    attach(ob)
    return ob
def curve_to_mesh(name,curve,material):
    o=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.convert(target='MESH')
    ob=bpy.context.view_layer.objects.active
    ob.data.materials.append(material)
    for p in ob.data.polygons:p.use_smooth=True
    attach(ob)
    return ob
def make_curve(name,depth=.00040):
    c=bpy.data.curves.new(name+"_GroomGuide","CURVE")
    c.dimensions='3D';c.resolution_u=3
    c.bevel_depth=depth;c.bevel_resolution=2
    return c
def put_spline(curve,points):
    if len(points)<2:return
    s=curve.splines.new("POLY")
    s.points.add(len(points)-1)
    for i,(loc,r) in enumerate(points):
        s.points[i].co=(loc.x,loc.y,loc.z,1)
        s.points[i].radius=r

# One FULL skull-fitted scalp cap. No holes at front, sides or behind ear.
N=104;R=34
verts=[]
for j in range(R+1):
    for i in range(N):
        phi=(2*math.pi*i/N)
        theta=max(.002,(j/R)*theta_limit(phi))
        pos=head_surface(phi,theta,.0017)
        verts.append(tuple(pos))
faces=[]
for j in range(R):
    for i in range(N):
        a=j*N+i
        b=j*N+(i+1)%N
        c=(j+1)*N+(i+1)%N
        d=(j+1)*N+i
        faces.append((a,b,c,d))
cap=mesh_ob("EmmaHair_V7_TrueSkull_FullCoverageCap",verts,faces,base)
# UV for fine genuine auburn fibre streak bitmap, following meridian sweep.
uv=cap.data.uv_layers.new(name="EmmaV7_HairFibre_UV")
for polygon in cap.data.polygons:
    for loop_id in polygon.loop_indices:
        index=cap.data.loops[loop_id].vertex_index
        u=(index%N)/N
        v=(index//N)/R
        uv.data[loop_id].uv=(u,v)
bitmap=pathlib.Path("Character-Vault/Emma-Gen8/V7/AUBURN_FIBRE_TEXTURE.png")
if bitmap.is_file():
    t=base.node_tree
    bs=t.nodes.get("Principled BSDF")
    img=bpy.data.images.load(str(bitmap.resolve()))
    tex=t.nodes.new("ShaderNodeTexImage");tex.image=img
    uvmap=t.nodes.new("ShaderNodeUVMap");uvmap.uv_map="EmmaV7_HairFibre_UV"
    t.links.new(uvmap.outputs["UV"],tex.inputs["Vector"])
    t.links.new(tex.outputs["Color"],bs.inputs["Base Color"])

# Large smooth low-profile scalp layer, no hairs pointing outwards. Individual
# fine strands are sampled as groom trajectories ON this actual head surface.
# The start line follows the hairline over the forehead/temples; flow arcs
# around the crown and gathers into one rear ponytail.
sweep_objects=[]
groom_counts=[(0,155),(1,510),(2,155)]
for shade,count in groom_counts:
    curve=make_curve("EmmaV7_AnatomicalRootSweep_%d"%shade,.00025 if shade!=1 else .00030)
    for i in range(count):
        phi=random.uniform(0,2*math.pi)
        theta0=theta_limit(phi)*random.uniform(.55,1.0)
        is_front=(math.sin(phi)<0)
        # Natural hair grows toward the crown, then smoothly lays back.
        pts=[]
        npts=24
        target_x=.25*math.cos(phi)
        target_phi=math.atan2(1,target_x)
        pony_base=Vector((random.uniform(-.026,.026),.121+random.uniform(-.012,.012),
                          1.727+random.uniform(-.012,.012)))
        for j in range(npts):
            t=j/(npts-1)
            if is_front:
                if t<=.45:
                    q=t/.45
                    th=max(.006,theta0*(1-q)+.02*q)
                    ph=phi
                elif t<=.82:
                    q=(t-.45)/.37
                    th=.02+(1.5-.02)*q
                    ph=phi+(target_phi-phi)*q if abs(target_phi-phi)<math.pi else phi+((target_phi-phi+math.pi)%(2*math.pi)-math.pi)*q
                else:
                    q=(t-.82)/.18
                    th=1.5
                    ph=target_phi
            else:
                if t<=.82:
                    q=t/.82
                    th=theta0+(1.5-theta0)*q
                    ph=phi+(target_phi-phi)*q
                else:
                    th=1.5
                    ph=target_phi
            loc=head_surface(ph,th,.00255+random.uniform(0,.00014))
            if t>.82:
                q=(t-.82)/.18
                loc=loc.lerp(pony_base,q*.90)
            pts.append((loc,max(.08,1-.26*t)))
        put_spline(curve,pts)
    sweep_objects.append(curve_to_mesh(
        "EmmaHair_V7_CombFlow_%d"%shade,curve,hair_mats[shade]))

# Hair ends should look like a continuous ponytail, not spaghetti or stiff
# side curtains. Clumped gently waving locks fall behind neck from the tie.
tail_objs=[];tail_count=0
for shade,count in [(0,155),(1,470),(2,140)]:
    c=make_curve("EmmaV7_TaperedPonytail_%d"%shade,.00034 if shade!=1 else .00041)
    for i in range(count):
        a=random.uniform(0,2*math.pi)
        radial=random.random()**.6
        r=.032*radial
        cx=r*math.cos(a)
        cy=r*math.sin(a)*.60
        top=Vector((cx,.128+cy,1.731+random.uniform(-.006,.006)))
        length=random.uniform(.19,.31)
        bend=random.uniform(-.023,.026)
        pts=[]
        for j in range(22):
            t=j/21
            x=top.x + bend*(t*t) + .005*math.sin(1.3*math.pi*t+a)*t
            y=top.y + .020*math.sin(t*math.pi*.8) + .005*math.sin(2.4*math.pi*t+a)*t
            z=top.z-length*t
            pts.append((Vector((x,y,z)),max(.06,1-.93*(t**1.6))))
        put_spline(c,pts);tail_count+=1
    tail_objs.append(curve_to_mesh("EmmaHair_V7_SoftPonytail_%d"%shade,c,hair_mats[shade]))

# Soft 3D clump volumes fill the gathered ponytail (the hundreds of tiny fine
# fibres remain a separate layer over the top). This avoids a flat brush look
# and gives the hair mass, taper, bend, and natural silhouette.
clump_curve=make_curve("EmmaV7_PonytailSoftBody",.0028)
for i in range(26):
    angle=2*math.pi*i/26
    radial=random.uniform(.010,.032)
    x0=radial*math.cos(angle)
    y0=.125+radial*.6*math.sin(angle)
    z0=1.728+random.uniform(-.010,.006)
    length=random.uniform(.215,.31)
    swing=random.uniform(-.026,.026)
    points=[]
    for j in range(19):
        t=j/18
        loc=Vector((x0+swing*t*t+.008*math.sin(t*math.pi*1.6+angle)*t,
                    y0+.008*math.sin(math.pi*t*1.4+angle)*t,
                    z0-length*t))
        points.append((loc,max(.06,1-.87*t**2)))
    put_spline(clump_curve,points)
clump=curve_to_mesh("EmmaHair_V7_SoftPonytailMass",clump_curve,strand_main)

# Subtle nape hair and wisps behind ears only — NOT thick straight curtains
# covering both cheeks as in V3. Keep a clean face silhouette.
wisps=[]
for side in (-1,1):
    c=make_curve("EmmaV7_SubtleSideLocks",.00025)
    for i in range(28):
        phi=(0 if side==1 else math.pi)+random.uniform(-.17,.17)
        theta=theta_limit(phi)*random.uniform(.81,.98)
        start=head_surface(phi,theta,.002)
        length=random.uniform(.035,.078)
        pts=[]
        for j in range(12):
            t=j/11
            loc=start+Vector((side*.004*t,.011*t+.006*math.sin(math.pi*t),-length*t))
            pts.append((loc,max(.08,1-.75*t)))
        put_spline(c,pts)
    wisps.append(curve_to_mesh("EmmaHair_V7_FaceFramingWisp_%s"%('R' if side==1 else 'L'),
                               c,strand_main))

# Ponytail tie is small dark cloth ring, behind crown; separate head-bound.
bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,
    location=(0,.121,1.73),major_radius=.022,minor_radius=.0027)
tie=bpy.context.object;tie.name="EmmaHair_V7_BackPonytailTie"
tie.data.materials.append(strand_dark)
attach(tie)

# Review shots (head/shoulders only; the separate garment meshes remain
# preserved as owner-provided authentic mesh, with the outfit-off viewer).
scene=bpy.context.scene
cam=bpy.data.objects["EmmaCamera"];scene.camera=cam;cam.data.type="ORTHO"
scene.render.engine="CYCLES";scene.cycles.samples=16
scene.render.resolution_x=720;scene.render.resolution_y=900
scene.render.resolution_percentage=100
def shot(name,loc,target,scale):
    cam.location=loc
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=scale
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)
shot("HAIR_FACE_FRONT.png",(0,-1.6,1.138),(0,0,1.14),.31)
shot("HAIR_THREE_QUARTER.png",(.64,-1.45,1.138),(0,0,1.14),.31)
shot("HAIR_PROFILE.png",(1.5,-.015,1.135),(0,0,1.14),.33)
shot("HAIR_BACK.png",(0,1.7,1.145),(0,0,1.145),.34)

bpy.ops.file.pack_all()
blend=ROOT/"Emma_G8F_4ft_V7_HAIR_FIXED_EDITABLE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action="DESELECT")
parts=[body,rig]+outfits+[cap,tie,clump]+sweep_objects+tail_objs+wisps
assert len(parts)>=14
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=ROOT/"Emma_G8F_4ft_V7_HAIR_FIXED_RIGGED.glb"
bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),
    export_format="GLB",use_selection=True,export_skins=True,
    export_animations=False,export_apply=False)
assert glb.stat().st_size>10_000_000
r5=json.loads(pathlib.Path("Character-Vault/Emma-Gen8/V5/BUILD_REPORT.json").read_text())
report={"status":"real V7 authentic Genesis8 4ft PBR skin plus new BVH-surface-fitted auburn hair; aesthetic owner approval pending",
 "source_v5":str(SRC),"original_g8_body_unchanged":True,
 "original_bones_unchanged":len(rig.data.bones)==170,"height_m":r5["height_m"],
 "body_vertices":len(body.data.vertices),"bone_count":len(rig.data.bones),
 "removed_bad_v3_hair_objects":old_hair,"authentic_wardrobe_preserved":[x.name for x in outfits],
 "freckle_objects":0,"source_skin_pbr_preserved":True,
 "hair_geometry":{"cap":"actual Genesis8 skull surface BVH (not a spherical helmet)",
   "cap_vertices":len(cap.data.vertices),"cap_polygons":len(cap.data.polygons),
   "smooth_root_sweep_strands":sum(c for _,c in groom_counts),
   "soft_ponytail_strands":tail_count,
   "face_wisp_strands":56,
   "separate_actual_mesh_objects":[cap.name,clump.name]+[o.name for o in sweep_objects+tail_objs+wisps]+[tie.name],
   "natural_bulk_ponytail_clumps":26,
   "genuine_head_skinning":True,
   "ray_hits":hits,"ray_fallbacks":fallback,
   "hairline_head_geometry_samples":samples},
 "animation_qa":"not performed",
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
for p in ROOT.rglob("*"):
    if p.is_file():
        report.setdefault("files",{})[str(p.relative_to(ROOT))]={
          "size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
print("EMMA_V7_REAL_HAIR_REBUILD_SUCCESS",json.dumps(report))
