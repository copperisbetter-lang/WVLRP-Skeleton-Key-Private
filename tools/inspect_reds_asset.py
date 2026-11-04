import bpy, json
from collections import Counter
from pathlib import Path

objs = list(bpy.data.objects)
hair_words = ("hair", "scalp", "bang", "strand", "braid", "ponytail", "wig", "eyebrow", "eyelash")
info = {
 "blender": bpy.app.version_string,
 "objects_total": len(objs),
 "types": dict(Counter(o.type for o in objs)),
 "scenes": [s.name for s in bpy.data.scenes],
 "collections": [c.name for c in bpy.data.collections],
 "objects": [
  {
   "name": o.name, "type": o.type,
   "parent": o.parent.name if o.parent else None,
   "hidden": bool(o.hide_render),
   "vertices": len(o.data.vertices) if o.type == "MESH" else None,
   "faces": len(o.data.polygons) if o.type == "MESH" else None,
   "vertex_groups": len(o.vertex_groups),
   "modifiers": [m.type for m in o.modifiers],
   "materials": [m.name if m else None for m in o.data.materials] if o.type == "MESH" else []
  } for o in objs
 ],
 "hair_candidates": [o.name for o in objs if any(w in o.name.lower() for w in hair_words)],
 "armatures": [
  {"name": a.name, "bones_count": len(a.bones), "bones": [b.name for b in a.bones][:200]}
  for a in bpy.data.armatures
 ],
 "shape_keys": [
  {"name": m.name, "count": len(m.shape_keys.key_blocks),
   "names": [x.name for x in m.shape_keys.key_blocks][:100]}
  for m in bpy.data.meshes if m.shape_keys
 ],
 "materials": [m.name for m in bpy.data.materials][:200],
 "images": [{"name": im.name, "path": im.filepath, "packed": bool(im.packed_file)}
            for im in bpy.data.images][:200],
 "actions": [a.name for a in bpy.data.actions][:200],
 "particle_system_count": sum(len(o.particle_systems) for o in objs),
 "curves_hair_count": sum(o.type in ("CURVES", "CURVE") for o in objs),
}
report = Path("reports/reds-model-detail.json")
report.parent.mkdir(parents=True, exist_ok=True)
report.write_text(json.dumps(info, indent=2))
print("REDS_MODEL_REPORT", json.dumps({k: info[k] for k in ("blender","objects_total","types","hair_candidates")}))
