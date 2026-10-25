import bpy, json, os
from pathlib import Path
src=os.environ.get("MODEL_PATH","")
if not src or not Path(src).is_file(): raise SystemExit("Set MODEL_PATH to an existing .blend file")
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
out={"source":Path(src).name,"objects":[],"actions":[],"armatures":[],"shape_keys":[]}
for o in bpy.data.objects:
 d={"name":o.name,"type":o.type,"parent":o.parent.name if o.parent else None,"modifiers":[{"name":m.name,"type":m.type} for m in o.modifiers],"constraints":[c.type for c in o.constraints]}
 if o.type=="MESH":
  d.update(vertices=len(o.data.vertices),polygons=len(o.data.polygons),materials=[m.name for m in o.data.materials])
  if o.data.shape_keys:
   keys=[{"name":k.name,"value":k.value} for k in o.data.shape_keys.key_blocks]
   d["shape_keys"]=keys
 if o.type=="ARMATURE":
  d["bones"]=[{"name":b.name,"parent":b.parent.name if b.parent else None} for b in o.data.bones]
 out["objects"].append(d)
for a in bpy.data.actions:
 out["actions"].append({"name":a.name,"frame_range":list(a.frame_range)})
Path("inspection.json").write_text(json.dumps(out,indent=2))
print("INSPECTION COMPLETE",len(out["objects"]),"objects",len(out["actions"]),"actions")
