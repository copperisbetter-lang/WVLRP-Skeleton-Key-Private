#!/usr/bin/env python3
"""Independent skin-posed mesh QA on saved V3 Blender file. Never edits source assets."""
import bpy, json,math,struct,pathlib,datetime
P=pathlib.Path('Character-Vault/Genesis8-NewGirl/V3')
bpy.ops.wm.open_mainfile(filepath=str((P/'Genesis8_NewGirl_V3_EDITABLE.blend').resolve()),load_ui=False)
rig=bpy.data.objects['Genesis8Female_170_native_bones']
body=bpy.data.objects['WVLRP_NewGirl_V3_Genesis8Female']
assert len(rig.data.bones)==170
assert len(body.data.vertices)==16556
deform_mod=next((m for m in body.modifiers if m.type=='ARMATURE'),None)
assert deform_mod is not None and deform_mod.object==rig
def get_vertex(i):
    deps=bpy.context.evaluated_depsgraph_get()
    eval_obj=body.evaluated_get(deps)
    mesh=eval_obj.to_mesh()
    co=mesh.vertices[i].co.copy()
    eval_obj.to_mesh_clear()
    return co
tests=[]
for key in ['lShldr','rShldr','lThigh','rThigh','head']:
    if key not in rig.pose.bones:continue
    grp=body.vertex_groups.get(key)
    if grp is None:continue
    candidates=[]
    for vert in body.data.vertices:
        if any(g.group==grp.index and g.weight>0.2 for g in vert.groups):
            candidates.append(vert.index)
    if not candidates:continue
    picks=candidates[::max(1,len(candidates)//12)][:12]
    before=[get_vertex(i) for i in picks]
    pb=rig.pose.bones[key]
    pb.rotation_mode='XYZ'
    pb.rotation_euler=(math.radians(18),0,0)
    bpy.context.view_layer.update()
    after=[get_vertex(i) for i in picks]
    displacements=[(b-a).length for a,b in zip(before,after)]
    pb.rotation_euler=(0,0,0)
    bpy.context.view_layer.update()
    tests.append({'bone':key,'sample_vertices':len(picks),'maximum_displacement_m':round(max(displacements),5),'passed':max(displacements)>0.004})
glb=P/'Genesis8_NewGirl_V3_RIGGED.glb'
with glb.open('rb') as f:
    head=f.read(20)
    magic,version,size,clen,ctype=struct.unpack('<4sIIII',head)
    assert magic==b'glTF' and version==2 and ctype==0x4E4F534A
    data=json.loads(f.read(clen))
skins=data.get('skins',[])
images=data.get('images',[])
report={'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
'blend_vertex_count':len(body.data.vertices),'blend_bone_count':len(rig.data.bones),
'armature_modifier_present':True,'pose_tests':tests,
'pose_tests_passed':len(tests)>=3 and all(t['passed'] for t in tests),
'glb_size_bytes':glb.stat().st_size,'glb_skins':len(skins),'glb_joints':[len(s.get('joints',[])) for s in skins],
'glb_mesh_primitives':sum(len(m.get('primitives',[])) for m in data.get('meshes',[])),
'glb_embedded_images':len(images),'glb_materials':len(data.get('materials',[]))}
(P/'RIG_QA.json').write_text(json.dumps(report,indent=2))
print('INDEPENDENT V3 RIG QA',json.dumps(report))
assert report['pose_tests_passed'], 'One or more deform bones do not move skinned mesh'
assert len(skins)>=1 and max(len(s.get('joints',[])) for s in skins)>=150,'GLB lost joints'
assert len(images)>=5,'GLB did not embed DAZ textures'
