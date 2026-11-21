#!/usr/bin/env python3
"""Non-destructive real Blender 4.3.2 QA of private Gina5 working candidate.
Import and numerically sample material, rig and armature pose data. No edits to GLB.
"""
import bpy
import hashlib
import json
import math
import sys
from pathlib import Path

def main():
    argv=sys.argv[sys.argv.index("--")+1:]
    model_path=Path(argv[0]);qa_path=Path(argv[1]);manifest_path=Path(argv[2])
    expected=json.loads(manifest_path.read_text())
    digest=hashlib.sha256(model_path.read_bytes()).hexdigest()
    if digest!=expected["output_sha256"]:raise RuntimeError("Private original candidate checksum mismatch")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model_path))
    meshes=[o for o in bpy.data.objects if o.type=="MESH"]
    arms=[o for o in bpy.data.objects if o.type=="ARMATURE"]
    actions=list(bpy.data.actions)
    pose_targets=["Idle","Walk","Run","Sit down (chair)","Sit idle (chair)","Lie down","Crouch idle","Full turn 360°"]
    qa={"blender_version":".".join(map(str,bpy.app.version)),"candidate_sha256":digest,
        "model_bytes":model_path.stat().st_size,"mesh_objects":len(meshes),
        "armatures":len(arms),"rig_bone_counts":[len(a.data.bones) for a in arms],
        "imported_action_count":len(actions),
        "imported_action_names":[a.name for a in actions],
        "mesh_inspections":[],"pose_numeric_samples":[],
        "status":"No visual approval. Imported real private candidate in Blender 4.3.2 for structural and pose plausibility tests.",
        "limitations":[]}
    for obj in meshes:
        mesh=obj.data
        mats=[m.name if m else "" for m in mesh.materials]
        gold=[i for i,x in enumerate(mats) if "Gina5-EXPERIMENT-Original gold" in x]
        face_by_material=[0]*len(mats)
        for p in mesh.polygons:
            if p.material_index<len(face_by_material):face_by_material[p.material_index]+=1
        weights_checked=0; bad_weights=0
        for v in list(mesh.vertices)[:500]:
            total=sum(g.weight for g in v.groups)
            if v.groups: 
                weights_checked+=1
                if not (.975<=total<=1.025):bad_weights+=1
        qa["mesh_inspections"].append({
            "name":obj.name,"vertex_count":len(mesh.vertices),"polygon_count":len(mesh.polygons),
            "material_names":mats,"gold_garment_material_count":len(gold),
            "gold_garment_polygons":sum(face_by_material[i] for i in gold),
            "shape_key_count":max(0,len(mesh.shape_keys.key_blocks)-1) if mesh.shape_keys else 0,
            "armature_modifier_count":sum(mod.type=="ARMATURE" for mod in obj.modifiers),
            "skinning_weights_sampled":weights_checked,"weight_normalization_bad_samples":bad_weights
        })
    if not meshes or not arms:
        raise RuntimeError("Blender did not import both a mesh and armature")
    if max(len(a.data.bones) for a in arms)!=69:
        raise RuntimeError("Imported rig joint count differs from verified original")
    scene=bpy.context.scene
    arm=next((a for a in arms if len(a.data.bones)==69),arms[0])
    tracks=arm.animation_data.nla_tracks if arm.animation_data else []
    trackinfo=[{"name":t.name,"strips":[s.name for s in t.strips]} for t in tracks]
    qa["armature_nla_tracks"]=trackinfo
    obj=next((o for o in meshes if len(o.data.vertices)>10000),meshes[0])
    def sample_pose(label,frame):
        scene.frame_set(int(frame))
        dg=bpy.context.evaluated_depsgraph_get();dg.update()
        ev=obj.evaluated_get(dg);m=ev.to_mesh()
        if not m:raise RuntimeError("Evaluated mesh missing")
        count=len(m.vertices)
        picks=range(0,count,max(1,count//1000))
        world=obj.matrix_world
        values=[]
        for i in picks:
            v=world @ m.vertices[i].co
            values.append((float(v.x),float(v.y),float(v.z)))
        ev.to_mesh_clear()
        if not all(all(math.isfinite(k) for k in v) for v in values):
            raise RuntimeError("Nonfinite skinned vertex in "+label)
        mins=[min(v[k] for v in values) for k in range(3)]
        maxs=[max(v[k] for v in values) for k in range(3)]
        centroid=[sum(v[k] for v in values)/len(values) for k in range(3)]
        return {"pose":label,"frame":frame,"evaluated_mesh_vertices":count,
                "finite_position_sample_count":len(values),"sample_bbox":[mins,maxs],"sample_centroid":centroid}
    # Evaluate idle/default without modifying output; access actual Blender armature/mesh.
    qa["pose_numeric_samples"].append(sample_pose("initial-import",scene.frame_current))
    exercised=set()
    for wanted in pose_targets:
        chosen=next((t for t in tracks if t.name.lower()==wanted.lower() or
                 any(s.name.lower()==wanted.lower() for s in t.strips)),None)
        if not chosen:continue
        for t in tracks:t.mute=(t!=chosen)
        strip=next(iter(chosen.strips),None)
        frames=[int(strip.frame_start),int((strip.frame_start+strip.frame_end)/2)] if strip else [1,10]
        for f in frames:
            qa["pose_numeric_samples"].append(sample_pose(wanted,f))
        exercised.add(wanted)
    for t in tracks:t.mute=False
    qa["nla_poses_exercised"]=sorted(exercised)
    qa["pose_targets_not_exercised"]=[x for x in pose_targets if x not in exercised]
    qa["limits"]=["Finite pose samples and imported bones alone cannot establish no clipping",
                  "No manual visual review or real Android phone verification performed",
                  "Material variants are preserved in GLB KHR_materials_variants JSON; Blender may not expose all unused variants as material slots",
                  "Candidate uses genuine Gina6 gold garment donor scaled to Gina5, not a claimed approved Gina5 gold outfit"]
    qa_path.parent.mkdir(parents=True,exist_ok=True)
    qa_path.write_text(json.dumps(qa,indent=2)+"\n",encoding="utf-8")
    print("BLENDER REAL CANDIDATE INSPECTION SUCCESS:",qa["blender_version"])
    print("Arms:",qa["rig_bone_counts"],"Meshes:",qa["mesh_inspections"])
    print("Poses sampled:",qa["nla_poses_exercised"],"action_count:",qa["imported_action_count"])
if __name__=="__main__":main()
