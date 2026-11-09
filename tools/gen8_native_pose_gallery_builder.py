#!/usr/bin/env python3
"""V7 genuine DAZ Genesis8 static-pose fidelity test, no fabricated motion.
Use V6 real rig + skin & 15 real owner-supplied Base Pose DUF keys.
Converts Y-up DAZ native axis values into Z-up Blender local-bone pose.
Never modifies V6 or the original DAZ assets.
"""
import bpy,json,math,pathlib,re,datetime,collections,struct
from mathutils import Vector,Matrix,Euler,Quaternion

HERE=pathlib.Path('Character-Vault/Genesis8-NewGirl')
SOURCE=HERE/'V6'
DEST=HERE/'V7-PoseQA'
DEST.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str((SOURCE/'Genesis8_NewGirl_V6_EDITABLE.blend').resolve()),load_ui=False)
rig=bpy.data.objects['Genesis8Female_170_native_bones']
mesh=bpy.data.objects['WVLRP_NewGirl_V6_Genesis8Female']
assert len(rig.data.bones)==170 and len(mesh.data.vertices)==16556
# Use only the original V6 figure and mesh, no replacement/placeholder figure.
raw=json.loads((SOURCE/'Genesis8_NewGirl_V6_NATIVE_DSF.dsf').read_text())
nodes=[x for x in raw['node_library'] if x.get('type')=='bone']
id_to_node={x['id']:x for x in nodes}
name_to_id={x.get('name',x['id']):x['id'] for x in nodes}
assert len(nodes)==170
C=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
assert abs(C.determinant()-1)<0.0001
def nodeEuler(chan,node):
    d={s['id']:s.get('value',0) for s in node.get('orientation',[])}
    vals=[math.radians(float(d.get(a,0))) for a in 'xyz']
    return Euler(vals,node.get('rotation_order','XYZ')).to_matrix()
def quaternion_for_node(node,angles):
    order=node.get('rotation_order','XYZ')
    ori=nodeEuler('orientation',node)
    rot=Euler(tuple(math.radians(angles.get(a,0)) for a in 'xyz'),order).to_matrix()
    converted=C @ (ori @ rot @ ori.inverted()) @ C.inverted()
    rest=rig.data.bones[node['id']].matrix_local.to_3x3()
    return (rest.inverted() @ converted @ rest).to_quaternion().normalized()
def local_translation(node,tr):
    v=Vector((float(tr.get('x',0))*.01,float(tr.get('y',0))*.01,float(tr.get('z',0))*.01))
    rest=rig.data.bones[node['id']].matrix_local.to_3x3()
    return rest.inverted() @ (C @ v)
def extract_channels(path):
    raw=json.loads(path.read_text())
    named={}
    ignored=[]
    for item in raw.get('scene',{}).get('animations',[]):
        u=item.get('url','')
        if '@selection/' not in u or ':?' not in u or not item.get('keys'):continue
        bone_name,channel=u.split('@selection/',1)[1].split(':?',1)
        # Single DAZ static-pose key at T=0. No synthetic walk-cycle interpretation.
        first=item['keys'][0]
        if not isinstance(first,list) or len(first)<2:continue
        m=re.search(r'(rotation|translation)/([xyz])/value$',channel)
        if not m:continue
        if bone_name not in name_to_id:ignored.append(bone_name);continue
        group,axis=m.groups()
        named.setdefault(name_to_id[bone_name],{}).setdefault(group,{})[axis]=float(first[1])
    return named,sorted(set(ignored)),raw
def reset_bones():
    for pb in rig.pose.bones:
        pb.rotation_mode='QUATERNION'
        pb.rotation_quaternion=Quaternion((1,0,0,0))
        pb.location=(0,0,0)
        pb.scale=(1,1,1)
def apply_pose(path):
    reset_bones()
    settings,unmapped,_=extract_channels(path)
    nonzero=0
    for key,chn in settings.items():
        node=id_to_node[key]
        pb=rig.pose.bones[key]
        angles=chn.get('rotation',{})
        pb.rotation_quaternion=quaternion_for_node(node,angles)
        pb.location=local_translation(node,chn.get('translation',{}))
        if sum(abs(v) for v in angles.values())>0.001: nonzero+=1
    bpy.context.view_layer.update()
    return {'matched_native_bones':len(settings),'nonzero_rotating_bones':nonzero,'unmapped_source_names':unmapped}
# Dedicate ONE truthful timeline to static DAZ states at constant-keyframes.
bpy.context.view_layer.objects.active=rig
rig.animation_data_clear()
reset_bones()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=600
scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure=-0.2
for mat in bpy.data.materials:
    pass
def light(name,loc,energy,size):
    l=bpy.data.lights.new(name,'AREA')
    l.energy=energy;l.size=size
    ob=bpy.data.objects.new(name,l)
    bpy.context.collection.objects.link(ob)
    ob.location=loc
    ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
light('Pose_left',(-1.5,-2,2),150,3)
light('Pose_right',(1.5,-1.5,1.2),90,2)
if not scene.camera:
    camera_data=bpy.data.cameras.new('PoseCamera')
    camera=bpy.data.objects.new('PoseCamera',camera_data)
    bpy.context.collection.objects.link(camera)
    scene.camera=camera
cam=scene.camera
cam.data.type='ORTHO'
cam.data.ortho_scale=2.2
def shot(filename,loc=(0,-4.7,1.0)):
    cam.location=loc
    cam.rotation_euler=(Vector((0,0,0.98))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(DEST/filename)
    bpy.ops.render.render(write_still=True)

poses=sorted((HERE/'DAZ_NATIVE_POSES').glob('Base Pose *.duf'))
assert len(poses)==15, 'Original 15 DAZ poses must be present'
# Rest plus genuine individual DAZ-authored static states; NEVER claim walking animation.
states=[{'name':'Original V6 Rest Pose','path':None}]+[{'name':p.stem,'path':p} for p in poses]
report_states=[]
for idx,st in enumerate(states):
    frame=1+idx*20
    scene.frame_set(frame)
    if st['path']:
        info=apply_pose(st['path'])
    else:
        reset_bones()
        info={'matched_native_bones':0,'nonzero_rotating_bones':0,'unmapped_source_names':[]}
    for bone in rig.pose.bones:
        bone.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=bone.name)
        bone.keyframe_insert(data_path='location',frame=frame,group=bone.name)
    info.update({'name':st['name'],'frame':frame,'time_seconds':round((frame-1)/30,3)})
    report_states.append(info)
    if st['name']=='Base Pose Sitting A':
        shot('DAZ_SITTING_A_FRONT.png')
        shot('DAZ_SITTING_A_SIDE.png',loc=(4.7,0,1))
    elif st['name']=='Base Pose Walking A':
        shot('DAZ_WALKING_A_FRONT.png')
    elif st['name']=='Base Pose Kneeling A':
        shot('DAZ_KNEELING_A_FRONT.png')
# Force the authored discrete pose snapshots to step in time; no fake tween motions.
if rig.animation_data and rig.animation_data.action:
    action=rig.animation_data.action
    try:
        curves=list(action.fcurves)
    except Exception:
        # Layered Blender 5.x actions require channelbag access.
        curves=[]
        for slot in action.slots:
            for layer in action.layers:
                for strip in layer.strips:
                    bag=strip.channelbag(slot,ensure=False)
                    if bag:curves.extend(list(bag.fcurves))
    for fc in curves:
        for key in fc.keyframe_points:
            key.interpolation='CONSTANT'
    action.name='GENUINE_DAZ_15_STATIC_POSE_GALLERY_NOT_ANIMATED_LOCOMOTION'
    print('POSE_CURVES',len(curves))
scene.frame_start=1
scene.frame_end=1+(len(states)-1)*20
scene.render.fps=30
scene.frame_set(1)
reset_bones()
# Save complete working QA Blender with all poses and original texture data.
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str((DEST/'Genesis8_NewGirl_V7_DAZ_POSE_GALLERY.blend').resolve()))
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=DEST/'Genesis8_NewGirl_V7_DAZ_POSE_GALLERY.glb'
bpy.ops.export_scene.gltf(
 filepath=str(glb.resolve()),export_format='GLB',use_selection=True,
 export_animations=True,export_animation_mode='ACTIVE_ACTIONS',
 export_frame_range=True,export_apply=False,export_skins=True,
 export_current_frame=False
)
# Verify actual GLB binary and animation structure, not just file existence.
with glb.open('rb') as f:
    hdr=f.read(20)
    magic,version,total,jlen,jtype=struct.unpack('<4sIIII',hdr)
    assert magic==b'glTF' and version==2 and total==glb.stat().st_size
    gj=json.loads(f.read(jlen))
animations=gj.get('animations',[])
skin_joints=[len(s.get('joints',[])) for s in gj.get('skins',[])]
track_count=sum(len(a.get('channels',[])) for a in animations)
report={
 'built_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source_native_version':'V6 unchanged, Genesis8_NewGirl_V6_EDITABLE.blend',
 'pose_source':'Owner-uploaded DAZ Genesis8 Female Starter Essentials, original 15 Base Pose DUFs',
 'pose_kind':'STATIC DAZ AUTHORED POSES — NOT REAL-TIME WALK/RUN/SIT ANIMATION CLIPS',
 'state_count':len(states),'states':report_states,
 'native_bone_count':len(rig.data.bones),'mesh_vertices':len(mesh.data.vertices),
 'glb_bytes':glb.stat().st_size,'glb_skin_joint_counts':skin_joints,
 'glb_animation_count':len(animations),'glb_animation_names':[a.get('name') for a in animations],
 'glb_animation_track_count':track_count,
 'glb_texture_images':len(gj.get('images',[])),
 'pose_images':['DAZ_SITTING_A_FRONT.png','DAZ_SITTING_A_SIDE.png','DAZ_WALKING_A_FRONT.png','DAZ_KNEELING_A_FRONT.png'],
 'limitation':'DAZ JCM/ERC pose correction, exact bone orientations and contact grounding need visual QA. These are 15 distinct static source pose presets, not cyclic animation from aniBlocks. V6 intact.'
}
(DEST/'DAZ_POSE_QA.json').write_text(json.dumps(report,indent=2))
print('POSE QA',json.dumps(report))
assert max(skin_joints or [0])>=150
assert len(animations)>=1 and track_count>=50
