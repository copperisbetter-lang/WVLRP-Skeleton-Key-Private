"""Isolated Gina5/real Round01 Blender import and seam preflight. NO edits to originals."""
import sys, pathlib, json, hashlib, datetime
import bpy, bmesh
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if len(args)!=3: raise SystemExit("Usage: blender -b --python ... -- GINA.glb ROUND.glb OUT_DIR")
gina, roundfile, out_dir=(pathlib.Path(x) for x in args)
out_dir.mkdir(parents=True,exist_ok=True)
def sha256(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""): h.update(b)
    return h.hexdigest()
assert sha256(gina)=="1f30b81b2e59484251ba71ecef6c0987ca4ea9172534340c6c156dddead976a4","Original Gina hash mismatch!"
assert sha256(roundfile)=="2dae698512953e8fd3b7004b47735e9ca038ecd8eccba51be41097c4fd4a4960","Round01 hash mismatch!"
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def import_model(p, name):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(p))
    objects=list(set(bpy.data.objects)-before)
    if not objects: raise RuntimeError("Import returned no objects: "+str(p))
    col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col)
    for obj in objects:
        for old in list(obj.users_collection):old.objects.unlink(obj)
        col.objects.link(obj)
    return objects
body=import_model(gina,"GINA_5_SOURCE_COPY")
roundobjs=import_model(roundfile,"ROUND01_SOURCE_COPY")
def inspect(objs):
    out=[]
    for obj in sorted(objs,key=lambda o:o.name):
        d={"name":obj.name,"type":obj.type}
        if obj.type=="MESH":
            bm=bmesh.new();bm.from_mesh(obj.data)
            d.update(vertices=len(bm.verts),faces=len(bm.faces),
                     boundary_edges=sum(1 for e in bm.edges if e.is_boundary),
                     nonmanifold_edges=sum(1 for e in bm.edges if not e.is_manifold),
                     material_names=[m.name if m else None for m in obj.data.materials],
                     uv_maps=list(obj.data.uv_layers.keys()),
                     shape_key_count=len(obj.data.shape_keys.key_blocks) if obj.data.shape_keys else 0,
                     armature_modifier_count=sum(1 for m in obj.modifiers if m.type=="ARMATURE"))
            bm.free()
        elif obj.type=="ARMATURE": d["bone_count"]=len(obj.data.bones)
        out.append(d)
    return out
scene_path=out_dir/"gina5_round01_pre_weld.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(scene_path),compress=True)
report={
  "status":"VALIDATED IMPORT ONLY; not welded",
  "completed_weld":False,
  "blender_version":bpy.app.version_string,
  "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
  "gina":{"source_sha256":sha256(gina),"source_bytes":gina.stat().st_size,"scene":inspect(body)},
  "round01":{"source_sha256":sha256(roundfile),"source_bytes":roundfile.stat().st_size,"scene":inspect(roundobjs)},
  "checkpoint_blend":str(scene_path),
  "note":"Real fitted V4 viewer applies additional geometry transforms and partial host face deletion at runtime. Do not bridge untouched imported source rims blindly.",
  "next_steps":["Measure the fully fitted V4 attachment in Gina coordinates","Create precise pelvic host cut and matched boundary loop","Weld and interpolate skin weights and normals","Pose-test and export candidate GLB","Reimport candidate for final QA"]
}
(out_dir/"preflight_report.json").write_text(json.dumps(report,indent=2))
print("PASS GINA5 + ROUND01 SOURCE IMPORT, PRE-WELD COPY:",scene_path)
