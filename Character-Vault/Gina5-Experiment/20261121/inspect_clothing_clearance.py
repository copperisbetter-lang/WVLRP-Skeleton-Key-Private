#!/usr/bin/env python3
"""Blender 4.3.2 read-only numerical clothing-to-body distance probes.
Heuristic signed clearance from closest skin triangles; not visual fit approval.
"""
import bpy,hashlib,json,math,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree

TARGETS=["Idle","Walk","Run","Crouch idle","Sit down (chair)","Sit idle (chair)","Lie down","Full turn 360°"]

def stats(values):
    if not values:return {}
    v=sorted(values)
    at=lambda p:v[min(len(v)-1,max(0,round((len(v)-1)*p)))]
    return {"count":len(v),"min_m":v[0],"median_m":at(.5),"p05_m":at(.05),
            "p95_m":at(.95),"max_m":v[-1],"mean_m":sum(v)/len(v),
            "below_minus_1mm":sum(x < -.001 for x in v),
            "below_minus_3mm":sum(x < -.003 for x in v)}

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    model=Path(args[0]);out=Path(args[1]);manifest=json.loads(Path(args[2]).read_text())
    sha=hashlib.sha256(model.read_bytes()).hexdigest()
    if sha!=manifest["output_sha256"]:raise RuntimeError("Candidate checksum mismatch")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model))
    mesh=next((o for o in bpy.data.objects if o.type=="MESH" and len(o.data.polygons)>100000),None)
    arm=next((o for o in bpy.data.objects if o.type=="ARMATURE" and len(o.data.bones)==69),None)
    if not mesh or not arm:raise RuntimeError("Real skinned mesh or original 69-bone armature missing")
    slots=[x.name if x else "" for x in mesh.data.materials]
    cloth_materials={i for i,n in enumerate(slots) if n.startswith("Gina5-EXPERIMENT-Original gold")}
    body_materials={i for i,n in enumerate(slots) if n in ("Skin","Skin details")}
    if len(cloth_materials)!=6 or len(body_materials)!=2:
        raise RuntimeError("Original/body material partitions not found")
    tracks=arm.animation_data.nla_tracks
    report={"blender_version":".".join(map(str,bpy.app.version)),"candidate_sha256":sha,
       "probe_type":"Numerical closest-body-surface normal-signed distances (not definitive mesh collision)",
       "method":"Evaluated real skinned mesh; closest Blender BVH body triangles to sample of clothing vertices, per selected actual NLA pose",
       "samples":[],"not_exercised":[],"limitations":[
           "Signed nearest-surface distance is NOT a collision-proof or visual seam inspection",
           "Normal orientation and clothing attachment topology may affect signed distances",
           "Does not test private anatomical attachment, which was not in this clothing candidate",
           "Legs apart and elbows-and-knees poses were not generated or approved",
           "No source file or working GLB modification performed by this diagnostic"]}
    scene=bpy.context.scene
    for wanted in TARGETS:
        track=next((t for t in tracks if t.name.lower()==wanted.lower() or
                any(s.name.lower().startswith(wanted.lower()) for s in t.strips)),None)
        if not track:
            report["not_exercised"].append(wanted);continue
        for t in tracks:t.mute=(t!=track)
        strip=next(iter(track.strips),None)
        frames=[int(strip.frame_start),int((strip.frame_start+strip.frame_end)/2)] if strip else [1,10]
        for frame in frames:
            scene.frame_set(frame);depsgraph=bpy.context.evaluated_depsgraph_get();depsgraph.update()
            evaluated=mesh.evaluated_get(depsgraph)
            e=evaluated.to_mesh()
            world=mesh.matrix_world
            world_verts=[world @ vertex.co for vertex in e.vertices]
            body_faces=[list(face.vertices) for face in e.polygons if face.material_index in body_materials]
            cloth_vertex_ids=sorted({idx for face in e.polygons if face.material_index in cloth_materials for idx in face.vertices})
            if not body_faces or not cloth_vertex_ids:
                raise RuntimeError("A pose lacks real skin or bikini triangles")
            bvh=BVHTree.FromPolygons(world_verts,body_faces,all_triangles=True,epsilon=0.00001)
            step=max(1,len(cloth_vertex_ids)//450)
            signed=[]
            for vid in cloth_vertex_ids[::step]:
                p=world_verts[vid]
                nearest=bvh.find_nearest(p)
                if nearest[0] is None:continue
                point,normal,face_idx,dist=nearest
                signed.append(float((p-point).dot(normal)))
            evaluated.to_mesh_clear()
            if not signed or not all(math.isfinite(s) for s in signed):
                raise RuntimeError("BVH numerical pose probe failed")
            report["samples"].append({"pose":wanted,"frame":frame,
              "body_triangle_count":len(body_faces),"cloth_vertex_count":len(cloth_vertex_ids),
              "signed_distance_m":stats(signed)})
    for t in tracks:t.mute=False
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+"\n")
    print("REAL BLENDER CLOTHING CLEARANCE PROBES:",len(report["samples"]))
    for s in report["samples"]:
        print(s["pose"],"frame",s["frame"],"signed",s["signed_distance_m"])
if __name__=="__main__":main()
