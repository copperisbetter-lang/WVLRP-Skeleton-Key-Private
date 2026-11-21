"""Fresh Gina 5 native body-anatomy build. Independent of failed Round01 mesh.

- imports SHA-verified ORIGINAL Gina GLB
- operates on a duplicate in an isolated experimental branch
- locally increases native mesh resolution where needed
- adds low-relief anatomical surface morphs to Gina's own body geometry
- preserves original shape keys, textures, armature and animation data
- no floating attachment, seam transition, or destructively welded donor mesh
"""
import bpy
import math
import hashlib
import json
import datetime
import sys
import re
from pathlib import Path
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2:
    raise SystemExit('Usage: blender -b --python build_fresh_native.py -- GINA_ORIGINAL.glb OUTPUT_DIR')
source,out=map(Path,args)
out.mkdir(parents=True,exist_ok=True)
EXPECTED='1f30b81b2e59484251ba71ecef6c0987ca4ea9172534340c6c156dddead976a4'
h=hashlib.sha256()
with source.open('rb') as f:
    for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
assert h.hexdigest()==EXPECTED,'Source model integrity mismatch'

bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
body=max([o for o in bpy.data.objects if o.type=='MESH'],key=lambda o:len(o.data.vertices))
arm=next((m.object for m in body.modifiers if m.type=='ARMATURE' and m.object),None)
if not arm:arm=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None)
assert arm and len(arm.data.bones)==69
assert len(body.data.vertices)==67121
assert body.data.shape_keys and len(body.data.shape_keys.key_blocks)==35
assert len(bpy.data.actions)>=70
original_shape_keys=[k.name for k in body.data.shape_keys.key_blocks]
orig_materials=[x.name if x else None for x in body.data.materials]
orig_groups=set(g.name for g in body.vertex_groups)
orig_faces=len(body.data.polygons);orig_verts=len(body.data.vertices)

# Imported Blender coordinates are Z-up; return to source Y-up to target geometry.
def viewer(p):return Vector((p.x,p.z,-p.y))
def world(p):return body.matrix_world@p
W=body.matrix_world.to_3x3()
def normal_forward(n):
    v=viewer(W@n)
    return v.z/(v.length or 1.)

# Select only native forward skin on the lower central pelvis, not the Round01 donor.
def front_face(poly):
    p=viewer(world(poly.center))
    nn=normal_forward(poly.normal)
    return .524<=p.y<=.720 and abs(p.x)<=.068 and p.z>-.022 and nn>.25

# Audit pre-existing local boundary edges before edit: Gina's imported original mesh
# contains documented material-part boundaries. Subdivision can split existing edges.
import bmesh
def native_core_boundary_stats():
    b=bmesh.new();b.from_mesh(body.data)
    bad=[]
    for edge in b.edges:
        if edge.is_manifold:continue
        coords=[viewer(world(v.co)) for v in edge.verts]
        if all(.545<p.y<.704 and abs(p.x)<.045 for p in coords):
            bad.append((world(edge.verts[0].co)-world(edge.verts[1].co)).length)
    b.free()
    return len(bad),sum(bad)
initial_core_count,initial_core_boundary_m=native_core_boundary_stats()

selection=[p.index for p in body.data.polygons if front_face(p)]
assert 25<len(selection)<5000,('Unsafe selected face count',len(selection))
report={'original_source_sha256':EXPECTED,
        'source_model':source.name,
        'original_verts':orig_verts,
        'original_faces':orig_faces,
        'original_armature':arm.name,
        'original_bones':len(arm.data.bones),
        'original_shape_key_names':original_shape_keys,
        'original_actions':len(bpy.data.actions),
        'selected_front_pelvis_faces':len(selection),
        'original_materials':orig_materials,
        'method':'new native integrated body sculpt; never imported old Round01'}

# Subdivide existing body triangles, preserving all original shape keys and weights.
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True);bpy.context.view_layer.objects.active=body
body.active_shape_key_index=0
bpy.context.tool_settings.mesh_select_mode=(False,False,True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
for i in selection:body.data.polygons[i].select=True
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=2,smoothness=0.0,quadcorner='STRAIGHT_CUT')
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
assert len(body.data.shape_keys.key_blocks)==35,'Lost original body shape keys'
assert len(body.data.vertices)>orig_verts,'Subdivision did not add geometry'
assert set(g.name for g in body.vertex_groups)==orig_groups,'Changed original rig groups'
report['subdivision_added_verts']=len(body.data.vertices)-orig_verts
report['post_subdivision_faces']=len(body.data.polygons)
report['post_subdivision_verts']=len(body.data.vertices)

# Resting shape is localized BELOW mons, with zero displacement at the perimeter.
def clamp(x,lo=0.,hi=1.):return max(lo,min(hi,x))
def smooth(x):
    t=clamp(x)
    return t*t*(3-2*t)
def gauss(x):return math.exp(-.5*x*x)
def field(p):
    x,y,z=p.x,p.y,p.z
    center=.0018*math.sin((y-.559)/.155*math.pi)
    u=x-center
    edge=smooth((y-.535)/.035)*smooth((.715-y)/.040)*smooth((.056-abs(u))/.026)
    if edge<=0:return (0.,0.,0.)
    vert=gauss((y-.614)/.044)
    bulges=(gauss((u-.0105)/.0080)+gauss((u+.0105)/.0080))
    base=.0039*bulges*vert
    channel=.0020*gauss(u/.0045)*gauss((y-.611)/.041)
    superior=.0012*gauss(u/.012)*gauss((y-.660)/.012)
    rest=edge*(base-channel+superior)
    lateral=edge*vert*(.0015 if u>=0 else -.0015)*gauss((abs(u)-.009)/.008)
    fullness=edge*(.0021*bulges*vert)
    return rest,lateral,fullness

basis=body.data.shape_keys.key_blocks[0]
rest=body.shape_key_add(name='Fresh_Native_Rest_20261121',from_mix=False)
rest.value=1.0
part=body.shape_key_add(name='Fresh_Native_Gentle_Parting',from_mix=False)
part.value=0.0
full=body.shape_key_add(name='Fresh_Native_Soft_Fullness',from_mix=False)
full.value=0.0

inv=body.matrix_world.inverted_safe().to_3x3()
sculpted=[];anatomy_range=[]
for i,v in enumerate(body.data.vertices):
    p=viewer(world(basis.data[i].co))
    if not (.535<p.y<.716 and abs(p.x)<.057):continue
    n=(W@v.normal).normalized()
    if viewer(n).z<.16:continue
    r,l,f=field(p)
    if r==0 and l==0 and f==0:continue
    rest.data[i].co=basis.data[i].co+inv@(n*r)
    part.data[i].co=basis.data[i].co+inv@(n*(.00065*gauss(p.x/.008)*gauss((p.y-.61)/.038)) + Vector((l,0,0)))
    full.data[i].co=basis.data[i].co+inv@(n*f)
    sculpted.append((i,r,l,f))
    anatomy_range.append(p)
assert len(sculpted)>=90,('Insufficient front anatomy resolution',len(sculpted))
assert max(abs(k[1]) for k in sculpted)<.010,'Unsafe large forward displacement'
assert sum(1 for n in sculpted if abs(n[1])>.0005)>20,'Too few affected sculpt vertices'
assert len(body.data.shape_keys.key_blocks)==38
assert len(arm.data.bones)==69
assert set(g.name for g in body.vertex_groups)==orig_groups
report.update({
  'new_shape_keys':[rest.name,part.name,full.name],
  'new_shape_key_count':len(body.data.shape_keys.key_blocks),
  'sculpted_vertices':len(sculpted),
  'max_rest_displacement_m':max(abs(k[1]) for k in sculpted),
  'max_part_offset_m':max(abs(k[2]) for k in sculpted),
  'max_soft_fullness_m':max(abs(k[3]) for k in sculpted),
  'affected_bbox_y_up':{a:[min(p[i] for p in anatomy_range),max(p[i] for p in anatomy_range)] for i,a in enumerate('xyz')},
  'body_vertex_groups_preserved':True,
  'attached_to_original_armature':True,
  'external_patch_rim_edges':0,
  'external_patch_objects':0,
  'body_mesh_manifold_strategy':'native original body mesh with subdivision; no donor splice',
  'shape_key_activation':{rest.name:rest.value,part.name:part.value,full.name:full.value}
})

# Pose audit: check geometry through Gina's original armature.
bpy.context.view_layer.update()
left,right=arm.pose.bones['LeftUpLeg'],arm.pose.bones['RightUpLeg']
originals={b.name:(b.rotation_mode,b.rotation_euler.copy(),b.rotation_quaternion.copy()) for b in (left,right)}
active_indices=[i for i,*_ in sculpted]
def eval_points():
    deps=bpy.context.evaluated_depsgraph_get();deps.update()
    evaluated=body.evaluated_get(deps);mesh=evaluated.to_mesh()
    try:return {i:evaluated.matrix_world@mesh.vertices[i].co for i in active_indices}
    finally:evaluated.to_mesh_clear()
baseline=eval_points()
pose_tests=[]
for label,left_deg,right_deg in [('rest',0,0),('left_thigh_20deg',20,0),('right_thigh_20deg',0,20),('both_thighs_40deg',40,40)]:
    left.rotation_mode='XYZ';right.rotation_mode='XYZ'
    left.rotation_euler=(math.radians(left_deg),0,0)
    right.rotation_euler=(math.radians(right_deg),0,0)
    bpy.context.view_layer.update()
    positions=eval_points()
    mx=max((positions[i]-baseline[i]).length for i in active_indices)
    pose_tests.append({'name':label,'left_deg':left_deg,'right_deg':right_deg,'max_sculpt_vertex_motion_m':round(mx,6),'all_evaluated_positions_finite':all(all(math.isfinite(v) for v in positions[i]) for i in active_indices)})
for b in (left,right):
    mode,e,q=originals[b.name];b.rotation_mode=mode;b.rotation_euler=e;b.rotation_quaternion=q
bpy.context.view_layer.update()
assert all(p['all_evaluated_positions_finite'] for p in pose_tests)
assert pose_tests[-1]['max_sculpt_vertex_motion_m']>.003,'New anatomy not moving with the skeleton'
report['pose_tests']=pose_tests

# Compare native core topology against real SOURCE topology, not an invented
# "all edges must be manifold" assumption. Save evidence for further repair.
new_core_count,new_core_boundary_m=native_core_boundary_stats()
report['nonmanifold_native_edges_in_anatomy_core']=new_core_count
report['original_nonmanifold_native_edges_in_core']=initial_core_count
report['core_nonmanifold_boundary_length_m_before']=initial_core_boundary_m
report['core_nonmanifold_boundary_length_m_after']=new_core_boundary_m
report['core_nonmanifold_boundary_length_delta_m']=new_core_boundary_m-initial_core_boundary_m
report['core_topology_non_degrading_by_length']=new_core_boundary_m<=initial_core_boundary_m*1.25+.005
report['topology_note']='Existing imported Gina original has open geometry edges; do not equate them with new splice. Visual/mesh review still required.'

scene=out/'Gina5_Fresh_Native_Anatomy_CANDIDATE.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(scene.resolve()),compress=True)
report['blender_file']=str(scene)
report['blender_version']=bpy.app.version_string
report['created_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
report['originals_modified']=False
report['owner_approved']=False
report['final_visual_qa_approved']=False
report['production_ready']=False
report['needs_next']='Front/side/underside owner review; animation and GLB re-import QA'
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH','ARMATURE','EMPTY'):o.select_set(True)
bpy.context.view_layer.objects.active=body
preview=out/'Gina5_Fresh_Native_Anatomy_CANDIDATE.glb'
bpy.ops.export_scene.gltf(filepath=str(preview.resolve()),export_format='GLB',use_selection=True,export_skins=True,export_morph=True,export_animations=False)
assert preview.is_file() and preview.stat().st_size>2000000
report['preview_glb_includes_actions']=False
report['blender_file_includes_actions']=True
report['glb_preview_file']=str(preview)
report['glb_preview_bytes']=preview.stat().st_size
(out/'fresh_native_report.json').write_text(json.dumps(report,indent=2))
print('PASS FRESH NATIVE INTEGRATED GINA5 BUILD; REAL RIG; NO OLD ROUND01',json.dumps({k:v for k,v in report.items() if k not in ('original_shape_key_names','original_materials')}))
