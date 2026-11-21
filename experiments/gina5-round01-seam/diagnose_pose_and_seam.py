"""Independent, non-destructive quality audit of the actual saved Gina5 fitted Round01 .blend."""
import bpy, bmesh, sys, json, math, re, datetime
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2:raise SystemExit("Usage: blender -b --python diagnose_pose_and_seam.py -- CANDIDATE.blend QA_DIR")
scene_path,out=map(Path,args);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(scene_path.resolve()))
names=list(bpy.data.objects.keys())
body=next(o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>60000)
patch=bpy.data.objects.get('Gina5_Round01_R4_Fitted_RIGGED_WORKING')
seam=bpy.data.objects.get('Gina5_Round01_SeamTransition_UNWELDED')
arm=bpy.data.objects.get('Armature')
assert patch and seam and arm and body
assert len(patch.data.vertices)==3954 and len(seam.data.vertices)==406
bm=bmesh.new();bm.from_mesh(patch.data);rim_pairs=[(e.verts[0].index,e.verts[1].index) for e in bm.edges if e.is_boundary];bm.free()
assert len(rim_pairs)==203
rim=sorted(set(i for p in rim_pairs for i in p));assert len(rim)==203

def to_three(p):return [round(p.x,6),round(p.z,6),round(-p.y,6)]
def transformed_world(obj):
    return [obj.matrix_world@v.co for v in obj.data.vertices]
bpy.context.view_layer.update()
base_positions=transformed_world(patch)
bp=transformed_world(body)
sc=transformed_world(seam)
bbox={axis:[min(to_three(p)[axis] for p in base_positions),max(to_three(p)[axis] for p in base_positions)] for axis in range(3)}
mat_diff=max(abs(float(x-y)) for a,b in zip(body.matrix_world,patch.matrix_world) for x,y in zip(a,b))
# Pair fitted boundary vertices with seam first-ring vertices in rest coordinates.
kd=KDTree(len(rim))
for i,r in enumerate(rim):kd.insert(base_positions[r],i)
kd.balance()
pairs={}
for si in range(203):
    _,nearest,_=kd.find(sc[si])
    r=rim[nearest]
    assert r not in pairs
    pairs[r]=si
assert len(pairs)==203
seam_inner_gap=max((base_positions[r]-sc[si]).length for r,si in pairs.items())

# Body nearest surface distance uses true mesh faces, not nearest body vertex.
def metrics(label):
    deps=bpy.context.evaluated_depsgraph_get();deps.update()
    eb=body.evaluated_get(deps);ep=patch.evaluated_get(deps);es=seam.evaluated_get(deps)
    bmesh_eval=eb.to_mesh();pmesh_eval=ep.to_mesh();smesh_eval=es.to_mesh()
    try:
        bvh=BVHTree.FromPolygons([v.co for v in bmesh_eval.vertices],[list(poly.vertices) for poly in bmesh_eval.polygons],all_triangles=False)
        pts=[ep.matrix_world@pmesh_eval.vertices[i].co for i in rim]
        entries=[]
        for i,v in zip(rim,pts):
            body_local=eb.matrix_world.inverted_safe()@v
            target,normal,face,d=bvh.find_nearest(body_local)
            if target is not None:
                world_target=eb.matrix_world@target
                entries.append({'vertex':i,'rim_yup':to_three(v),'nearest_body_yup':to_three(world_target),'gap_m':(v-world_target).length})
        bridge_pairs=[(ep.matrix_world@pmesh_eval.vertices[r].co-es.matrix_world@smesh_eval.vertices[si].co).length for r,si in pairs.items()]
        gaps=sorted(entries,key=lambda e:e['gap_m'],reverse=True)
        moved=sum((v-base_positions[i]).length for i,v in zip(rim,pts))/len(rim)
        return {'pose':label,'body_surface_gap_max_m':gaps[0]['gap_m'] if gaps else None,
                'body_surface_gap_mean_m':sum(e['gap_m'] for e in entries)/len(entries) if entries else None,
                'top_gap_locations':gaps[:18],
                'attachment_to_transition_max_gap_m':max(bridge_pairs),
                'attachment_rim_mean_movement_from_rest_m':moved}
    finally:
        eb.to_mesh_clear();ep.to_mesh_clear();es.to_mesh_clear()

report={'checkpoint':str(scene_path),'created':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'models':{'body':body.name,'body_verts':len(body.data.vertices),'patch':patch.name,
                  'seam':seam.name,'armature':arm.name,'bones':list(arm.data.bones.keys())},
        'shape_keys':[{'name':k.name,'value':k.value} for k in patch.data.shape_keys.key_blocks],
        'imported_actions':[{'name':a.name,'frame_start':a.frame_range[0],'frame_end':a.frame_range[1]} for a in bpy.data.actions],
        'material_names':{'body':[m.name if m else None for m in body.data.materials],
                          'patch':[m.name if m else None for m in patch.data.materials],
                          'seam':[m.name if m else None for m in seam.data.materials]},
        'world_transform_difference_body_vs_attachment':mat_diff,
        'patch_rest_fit_bbox_yup':bbox,
        'patch_rim_to_seam_inner_max_gap_m':seam_inner_gap}
report['poses']=[metrics('existing-rest')]
# Test direct actual armature deformations; label test honestly as diagnostic rotations
candidates=list(arm.pose.bones)
legs=[b for b in candidates if re.search(r'thigh|upper.?leg|up.?leg',b.name,re.I)]
if len(legs)<2:
    legs=[b for b in candidates if re.search(r'leg',b.name,re.I) and not re.search(r'foot|toe|shin|calf|lower|ik|pole',b.name,re.I)]
report['leg_bone_candidates']=[b.name for b in legs]
original={b.name:(b.rotation_mode,b.rotation_euler.copy(),b.rotation_quaternion.copy()) for b in legs}
for label,selected,angle in [
 ('left-or-first-thigh-20deg',[legs[0]] if legs else [],20),
 ('right-or-second-thigh-20deg',[legs[1]] if len(legs)>1 else [],20),
 ('both-thighs-40deg',legs[:2],40)
]:
    if not selected:continue
    for b in selected:
        b.rotation_mode='XYZ';b.rotation_euler=Vector((math.radians(angle),0,0))
    bpy.context.view_layer.update()
    report['poses'].append(metrics(label))
    for b in selected:
        mode,angles,quat=original[b.name]
        b.rotation_mode=mode
        b.rotation_euler=angles
        b.rotation_quaternion=quat
    bpy.context.view_layer.update()
# Morph integrity and actual vertex motion (leave all original values at zero).
basis=patch.data.shape_keys.key_blocks[0]
morph_tests=[]
for k in patch.data.shape_keys.key_blocks[1:]:
    displacements=[(v.co-basis.data[i].co).length for i,v in enumerate(k.data)]
    morph_tests.append({'name':k.name,'max_delta_m':max(displacements),'affected_vertices':sum(d>1e-7 for d in displacements)})
report['morph_movement']=morph_tests
report['issues']=[]
if mat_diff>.00001:report['issues'].append('Attachment world transform differs from body: inspect parenting')
if seam_inner_gap>.001:report['issues'].append('Seam inner ring does not exactly match attachment boundary at rest')
if any(p['body_surface_gap_max_m']>.01 for p in report['poses']):report['issues'].append('Unacceptable rim-host separation, requires seam re-registration / surface repair')
if len(legs)<2:report['issues'].append('Could not confidently identify two leg bones for dynamic tests')
if any(v['affected_vertices']==0 for v in morph_tests):report['issues'].append('One or more shape keys do not affect vertices')
report['ready_for_production']=False
report_path=out/'pose_seam_diagnostic.json'
report_path.write_text(json.dumps(report,indent=2))
print("REAL GINA5 RIG + POSE DIAGNOSTIC:",json.dumps({k:v for k,v in report.items() if k not in ('poses','imported_actions')},default=str))
print("POSE SUMMARY",json.dumps([{k:v for k,v in r.items() if k!='top_gap_locations'} for r in report['poses']]))
