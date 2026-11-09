#!/usr/bin/env python3
"""Emma G8F V8 - reversible soft-faced adult portrait shape, genuine native G8F mesh.

Make an adult 19-year-old character with softer face (NOT child model);
keep exactly 4 foot figure, original 170 bones, real DAZ PBR skin and
independent owner-supplied DAZ garments. Original V5 remains untouched.
Bad homemade hair is deliberately excluded from these head-shape QA renders,
as its replacement with genuine DAZ Toulouse Hair is audited separately.
"""
import bpy,math,datetime,json,pathlib,hashlib
from mathutils import Vector

ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V8-Face")
ROOT.mkdir(parents=True,exist_ok=True)
src=pathlib.Path("Character-Vault/Emma-Gen8/V5/Emma_G8F_4ft_V5_PBR_SKIN_EDITABLE.blend")
assert src.is_file()
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()))
body=bpy.data.objects["EmmaInspired_G8F_OriginalBody_16556"]
rig=bpy.data.objects["EmmaInspired_G8F_NativeRig_170"]
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
outfits=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("EmmaOutfit_Authentic_DAZ_BasicWear_")]
assert len(outfits)==2
assert not any(o.name.startswith("EmmaFreckles_") for o in bpy.data.objects)
for o in list(bpy.data.objects):
    if o.name.startswith("EmmaHair_"):
        bpy.data.objects.remove(o,do_unlink=True)

# Create a non-destructive facial sculpt control independent of the existing
# reversible body/clothing fit morph. The original G8 vertex positions are
# preserved as the Basis and in the earlier editable source.
if not body.data.shape_keys:
    body.shape_key_add(name="Genesis8_Original_Basis",from_mix=False)
existing=[k.name for k in body.data.shape_keys.key_blocks]
assert "EmmaAdult_SoftFaceV8" not in existing
soft=body.shape_key_add(name="EmmaAdult_SoftFaceV8",from_mix=False)

def gauss(v,mu,s):
    return math.exp(-.5*((v-mu)/s)**2)
def sign(x):return -1 if x<0 else (1 if x>0 else 0)

n=0
region_count={k:0 for k in ["cheeks","jaw","chin","lips","nose","brow","eyelids"]}
max_delta=0
for i,v in enumerate(body.data.vertices):
    x,y,z=v.co
    # Face only, never skull height, ears, teeth/eyeballs, neck or body mesh.
    if not (1.589 < z < 1.744 and abs(x)<.108 and y<-.02):
        continue
    ax=abs(x)
    gface=gauss(y,-.080,.055)
    dx=dy=dz=0.0

    # Apple-cheek fullness makes the expression softer without scaling eyes.
    cheek=gauss(ax,.055,.026)*gauss(z,1.662,.029)*gface
    dx+=sign(x)*.0047*cheek
    dy-=.0036*cheek

    # Turn a sharp lower angle into a subtle, rounder adult jaw.
    jaw=gauss(ax,.057,.028)*gauss(z,1.614,.025)*gauss(y,-.066,.056)
    dx-=sign(x)*.0034*jaw
    dz+=.0005*jaw

    # Slightly shorter, rounded chin rather than angular long lower face.
    chin=gauss(ax,.019,.026)*gauss(z,1.605,.022)*gauss(y,-.073,.049)
    dz+=.0032*chin
    dx-=sign(x)*.0011*chin

    # Gentle mouth (retain existing real Genesis 8 mouth anatomy/UVs).
    lips=gauss(ax,.022,.028)*gauss(z,1.645,.012)*gauss(y,-.107,.028)
    dy-=.00125*lips

    # Softer nasal bridge and tip; keep nose recognizably Emma-inspired.
    nose=gauss(ax,.018,.017)*gauss(z,1.676,.023)*gauss(y,-.106,.035)
    dx-=sign(x)*.0015*nose
    dy+=.00065*nose

    # Relax brows and eye corners for a friendly neutral expression.
    brow=gauss(ax,.061,.031)*gauss(z,1.715,.010)*gauss(y,-.066,.037)
    dz+=.00115*brow
    eyelids=gauss(ax,.049,.027)*gauss(z,1.692,.012)*gauss(y,-.082,.035)
    dz+=.00075*((z-1.689)/.018)*eyelids

    delta=Vector((dx,dy,dz))
    if delta.length>.000045:
        soft.data[i].co= v.co + delta
        n+=1
        max_delta=max(max_delta,delta.length)
        for key,val in [("cheeks",cheek),("jaw",jaw),("chin",chin),
                        ("lips",lips),("nose",nose),("brow",brow),("eyelids",eyelids)]:
            if val>.05:region_count[key]+=1
soft.value=1.0
assert n>300 and max_delta<.011,(n,max_delta)

# Keep all other already existing morphs untouched (including clothing fit),
# make owner-editable intensity 0-1 and live viewer friendly.
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=22
scene.render.resolution_x=720
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
cam=bpy.data.objects["EmmaCamera"]
cam.data.type="ORTHO";scene.camera=cam
def shot(name,where,target,scale):
    cam.location=where
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=scale
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)
shot("SOFT_FACE_FRONT.png",(0,-1.6,1.125),(0,0,1.125),.345)
shot("SOFT_FACE_THREE_QUARTER.png",(.55,-1.6,1.125),(0,0,1.125),.35)
shot("SOFT_FACE_PROFILE.png",(1.5,-.05,1.125),(0,0,1.125),.35)

bpy.ops.file.pack_all()
blend=ROOT/"Emma_G8F_V8_Adult_SoftFace_EDITABLE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action="DESELECT")
for obj in [body,rig]+outfits: obj.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=ROOT/"Emma_G8F_V8_Adult_SoftFace_RIGGED.glb"
bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),export_format="GLB",
  use_selection=True,export_skins=True,export_animations=False,export_morph=True,
  export_apply=False)
assert glb.is_file() and glb.stat().st_size>1000000
report={"status":"original real Genesis 8, reversible gentle 19-year-old ADULT face shape",
 "source":str(src),
 "native_body_verts":len(body.data.vertices),"native_rig_bones":len(rig.data.bones),
 "standing_height_m":1.2192,"original_shape_retained":True,
 "morph_name":soft.name,"morph_strength":soft.value,
 "face_vertices_changed":n,"max_face_delta_m":round(max_delta,7),
 "vertex_regions_modified":region_count,
 "real_original_daz_pbr_skin":True,"artificial_freckles_removed":True,
 "native_daz_garments_preserved":[o.name for o in outfits],
 "hair_status":"none in V8 FACE-ONLY QA; genuine Toulouse source in separate intake audit",
 "animation_status":"not tested",
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
for p in ROOT.iterdir():
    if p.is_file():report.setdefault("outputs",{})[p.name]={"size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
print("EMMA_ADULT_SOFT_FACE_REAL_GEN8_V8_SAVED",json.dumps(report))
