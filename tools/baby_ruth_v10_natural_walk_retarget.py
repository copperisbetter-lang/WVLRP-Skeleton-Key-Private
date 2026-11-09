#!/usr/bin/env python3
"""V10 real CMU BVH WALK motion -> genuine user Genesis 8 Female V6/V7 rig.
Uses actual 344-frame captured pose and root translation, not interpolated DAZ static poses.
No source DSF mutations, no fixed 35% angular damp, no fabricated gait cycles.
This is an experimental direction-based full-limb retarget: feet, body motion need owner QA.
"""
from pathlib import Path
import bpy,math,json,re,datetime,struct,hashlib
from mathutils import Vector,Matrix,Quaternion,Euler

BASE=Path('Character-Vault/Genesis8-NewGirl')
V6=BASE/'V6'
V7=BASE/'V7-PoseQA'
OUT=BASE/'V10-NaturalWalkQA'
OUT.mkdir(parents=True,exist_ok=True)
SOURCE=OUT/'CMU_02_01_GENUINE_WALK.bvh'
assert SOURCE.is_file()
raw=SOURCE.read_bytes()
assert len(raw)>180000 and raw.startswith(b'HIERARCHY')
sha256=hashlib.sha256(raw).hexdigest()

# Parse source hierarchy, ordered original Z Y X native rotation channels and frame values.
lines=raw.decode('ascii','replace').splitlines()
nodes={}
order=[]
stack=[]
pending=None
channel_cursor=0
motion_begin=None
for lineno,line in enumerate(lines):
    s=line.strip()
    if s=='MOTION':motion_begin=lineno+1;break
    m=re.match(r'^(ROOT|JOINT)\s+(.+)$',s)
    if m:
        name=m.group(2).strip()
        parent=stack[-1] if stack else None
        if parent=='*END*':raise ValueError('Nested END')
        nodes[name]={'parent':parent,'offset':(0,0,0),'children':[],'channels':[],'channel_indices':[]}
        if parent:nodes[parent]['children'].append(name)
        order.append(name)
        pending=name
    elif s.startswith('End Site'):
        pending='*END*'
    elif s=='{':
        stack.append(pending if pending else (stack[-1] if stack else None))
        pending=None
    elif s=='}':
        assert stack
        stack.pop()
    elif s.startswith('OFFSET '):
        if stack and stack[-1]!='*END*':
            vals=tuple(float(v) for v in s.split()[1:])
            assert len(vals)==3
            nodes[stack[-1]]['offset']=vals
    elif s.startswith('CHANNELS '):
        assert stack and stack[-1] in nodes
        tokens=s.split()
        n=int(tokens[1]); channels=tokens[2:]
        assert n==len(channels)
        node=nodes[stack[-1]]
        node['channels']=channels
        node['channel_indices']=list(range(channel_cursor,channel_cursor+n))
        channel_cursor+=n
assert motion_begin is not None and len(nodes)>=25
m1=re.match(r'Frames:\s*(\d+)',lines[motion_begin].strip())
m2=re.match(r'Frame Time:\s*([0-9.]+)',lines[motion_begin+1].strip())
assert m1 and m2
frame_count=int(m1.group(1));native_dt=float(m2.group(1))
motion=[]
for line in lines[motion_begin+2:]:
    if not line.strip():continue
    row=[float(x) for x in line.strip().split()]
    assert len(row)==channel_cursor,(len(row),channel_cursor)
    motion.append(row)
assert len(motion)==frame_count and frame_count>200
assert abs(native_dt-1/120)<0.001

# Respect owner's V7-approved genuine DAZ Walking B pose as neutral walking reference.
# Original CMU motion frame zero is a calibration/rest pose, NOT a gait frame.
bpy.ops.wm.open_mainfile(filepath=str((V7/'Genesis8_NewGirl_V7_DAZ_POSE_GALLERY.blend').resolve()),load_ui=False)
bpy.context.scene.frame_set(301)
bpy.context.view_layer.update()
rig=bpy.data.objects['Genesis8Female_170_native_bones']
mesh=bpy.data.objects['WVLRP_NewGirl_V6_Genesis8Female']
assert len(rig.data.bones)==170 and len(mesh.data.vertices)==16556
data=json.loads((V6/'Genesis8_NewGirl_V6_NATIVE_DSF.dsf').read_text())
native_nodes=[n for n in data['node_library'] if n.get('type')=='bone']
aliases={n['name']:n['id'] for n in native_nodes}
aliases.update({n['id']:n['id'] for n in native_nodes})
def actual(s):
    v=aliases.get(s,s)
    return v if v in rig.pose.bones else None
# Source CMU BVH names and anatomical equivalents on ORIGINAL G8F skeleton.
mapping=[
 ('Hips','hip'),
 ('LowerBack','abdomenLower'),
 ('Spine','abdomenUpper'),
 ('Spine1','chestUpper'),
 ('Neck','neckLower'),('Neck1','neckUpper'),('Head','head'),
 ('LeftShoulder','lCollar'),('RightShoulder','rCollar'),
 ('LeftArm','lShldrBend'),('RightArm','rShldrBend'),
 ('LeftForeArm','lForearmBend'),('RightForeArm','rForearmBend'),
 ('LeftHand','lHand'),('RightHand','rHand'),
 ('LeftUpLeg','lThighBend'),('RightUpLeg','rThighBend'),
 ('LeftLeg','lShin'),('RightLeg','rShin'),
 ('LeftFoot','lFoot'),('RightFoot','rFoot'),
 ('LeftToeBase','lToe'),('RightToeBase','rToe')
]
mapped={}
miss=[]
for src,tgt in mapping:
    if src not in nodes:miss.append('Source missing '+src);continue
    dest=actual(tgt)
    if dest is None:miss.append('Target missing '+tgt);continue
    mapped[dest]=src
if miss:
    # Do not silently claim skeleton compatibility; checkpoint reports must show gaps.
    print('RETARGET MAPPING GAPS:',json.dumps(miss))
assert len(mapped)>=17,('Insufficient anatomy mapping',mapped,miss)

C=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
Cq=C.to_quaternion()
identity=Quaternion((1,0,0,0))
def bvh_channels(row):
    rots={}
    rootpos=None
    for src in order:
        q=nodes[src]
        d=dict(zip(q['channels'],(row[i] for i in q['channel_indices'])))
        xyz=tuple(math.radians(float(d.get(a+'rotation',0))) for a in 'XYZ')
        sequence=''.join(k[0] for k in q['channels'] if k.endswith('rotation'))
        if sequence and len(sequence)!=3:raise RuntimeError('Non-3 axis BVH rotation sequence')
        local=Euler(xyz,sequence or 'XYZ').to_quaternion()
        parent=q['parent']
        rots[src]=(rots[parent]@local).normalized() if parent else local
        if src=='Hips':
            rootpos=Vector([d.get(a+'position',0) for a in 'XYZ'])
    assert rootpos is not None
    return rots,rootpos
# Use first REAL walking frame as calibration, not artificial frame 0.
first_quats,first_root=bvh_channels(motion[1])
Rrest={bone.name:bone.matrix_local.to_quaternion() for bone in rig.data.bones}
base_quats={pb.name:(rig.matrix_world@pb.matrix).to_quaternion().normalized() for pb in rig.pose.bones}
base_local={pb.name:pb.rotation_quaternion.copy() for pb in rig.pose.bones}
base_location={pb.name:pb.location.copy() for pb in rig.pose.bones}
assert len(base_quats)==170
# The owner's V7 Walking B pose was independently screened and visually inspected:
# BOTH hands start BELOW corresponding shoulders, avoiding V9's permanent peace sign.
def baseline_arm_height(name):
    p=rig.pose.bones[name]
    return (rig.matrix_world@p.head).z
baseline_hand_over_shoulder={
    'left':round(baseline_arm_height('lHand')-baseline_arm_height('lShldr'),4),
    'right':round(baseline_arm_height('rHand')-baseline_arm_height('rShldr'),4)
}
print('RUTH V10 APPROVED WALKING B HAND HEIGHTS',baseline_hand_over_shoulder)
assert all(x< -0.15 for x in baseline_hand_over_shoulder.values()),baseline_hand_over_shoulder
# Calibrate per-joint world-space BVH angular deltas to V7-approved static walking base.
# Derive native CMU unit scaling from actual anatomical lengths in respective rigs.
# Root Hips to LeftFoot in BVH offset chain, target hip/left foot actual rest coordinates.
def source_chain_distance(src):
    cur=src;dist=0
    while cur!='Hips':
        d=nodes[cur];dist+=Vector(d['offset']).length
        cur=d['parent']
        assert cur is not None
    return dist
src_leglen=source_chain_distance('LeftFoot')
target_leglen=(rig.data.bones[actual('hip')].head_local-rig.data.bones[actual('lFoot')].head_local).length
scale=target_leglen/src_leglen
assert 0.02<scale<0.14,(scale,src_leglen,target_leglen)
# Sampling actual 120 fps mocap at 30 fps: no tween-generated replacement motion.
stride=4
indices=sorted(set(list(range(1,len(motion),stride))+[len(motion)-1]))
scene=bpy.context.scene
scene.render.fps=30
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=650
scene.render.resolution_y=840
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
rig.animation_data_clear()
def reset():
    for bone in rig.pose.bones:
        bone.rotation_mode='QUATERNION'
        bone.rotation_quaternion=base_local[bone.name].copy()
        bone.location=base_location[bone.name].copy()
        bone.scale=(1,1,1)
src_stats=[]
for k,idx in enumerate(indices):
    frame=k+1
    scene.frame_set(frame)
    rots,root=bvh_channels(motion[idx])
    desired={}
    for bone in rig.data.bones:
        b=bone.name
        parent=bone.parent.name if bone.parent else None
        Rp=Rrest[parent] if parent else identity
        Rb=Rrest[b]
        local_rest=(Rp.inverted()@Rb).normalized()
        parent_world=desired[parent] if parent else identity
        q_basis=base_local[b].copy()
        if b in mapped:
            src=mapped[b]
            source_delta=(rots[src]@first_quats[src].inverted()).normalized()
            converted=(Cq@source_delta@Cq.inverted()).normalized()
            absolute=(converted@base_quats[b]).normalized()
            q_basis=(local_rest.inverted()@parent_world.inverted()@absolute).normalized()
        desired[b]=(parent_world@local_rest@q_basis).normalized()
        pb=rig.pose.bones[b]
        pb.rotation_mode='QUATERNION'
        pb.rotation_quaternion=q_basis
        pb.location=base_location[b].copy()
    # Native root translation, preserving actual mocap displacement, not gliding in place.
    droot=C@(root-first_root)*scale
    hip=rig.pose.bones[actual('hip')]
    hip.location=base_location[actual('hip')]+Rrest[actual('hip')].inverted()@droot
    for pb in rig.pose.bones:
        pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=pb.name)
    hip.keyframe_insert(data_path='location',frame=frame,group='hip translation')
    if k in (0,round(len(indices)*.25),round(len(indices)*.5),round(len(indices)*.75),len(indices)-1):
        src_stats.append({'sample_frame':frame,'mocap_frame':idx,
          'root_translation_m_xyz':[round(v,4) for v in droot],
          'root_rotation_degrees_xyz':[round(math.degrees(v),2) for v in hip.rotation_quaternion.to_euler('XYZ')]})
scene.frame_start=1
scene.frame_end=len(indices)
scene.frame_set(1)
# Label provenance; walk is source CMU not original proprietary DAZ GFA.
if rig.animation_data and rig.animation_data.action:
    rig.animation_data.action.name='CMU_02_01_REAL_MOCAP_WALK_FULL_ROOT_TRANSLATION_UNAPPROVED'
duration=(len(motion)-1)*native_dt
assert 2<duration<10
# Render at 3 walking stages, camera follows animated hip translation, inspect before approval.
if not scene.camera:
    cd=bpy.data.cameras.new('RealWalkCamera')
    cam=bpy.data.objects.new('RealWalkCamera',cd);bpy.context.collection.objects.link(cam);scene.camera=cam
camera=scene.camera
camera.data.type='ORTHO'
camera.data.ortho_scale=2.25
def light(name,location,energy):
    ld=bpy.data.lights.new(name,'AREA');ld.energy=energy;ld.size=3
    obj=bpy.data.objects.new(name,ld);bpy.context.collection.objects.link(obj)
    obj.location=Vector(location)
    obj.rotation_euler=(Vector((0,0,1))-obj.location).to_track_quat('-Z','Y').to_euler()
light('V10_Mocap_SoftBox_L',(-1.5,-2,2.5),160)
light('V10_Mocap_SoftBox_R',(2.2,-1,2.1),110)
proofs=[]
for label,f in [('START',4),('MID',max(1,len(indices)//2)),('END',max(1,len(indices)-4))]:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    hip_p=rig.pose.bones[actual('hip')].head
    rootloc=rig.matrix_world@hip_p
    target=Vector((rootloc.x,rootloc.y,rootloc.z-0.07))
    camera.location=target+Vector((0,-4.6,0.05))
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    path=OUT/('REAL_WALK_'+label+'.png')
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    proofs.append(path.name)
scene.frame_set(1)
bpy.ops.file.pack_all()
blend=OUT/'Genesis8_NewGirl_V10_NATURAL_CMU_WALK.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=OUT/'Genesis8_NewGirl_V10_NATURAL_CMU_WALK.glb'
bpy.ops.export_scene.gltf(
 filepath=str(glb.resolve()),
 export_format='GLB',use_selection=True,
 export_animations=True,export_animation_mode='ACTIVE_ACTIONS',
 export_frame_range=True,export_apply=False,export_skins=True,
 export_current_frame=False)
with glb.open('rb') as f:
    hdr=f.read(20)
    magic,version,total,jlen,jtype=struct.unpack('<4sIIII',hdr)
    assert magic==b'glTF' and version==2 and total==glb.stat().st_size
    gj=json.loads(f.read(jlen))
animation=gj.get('animations',[])
assert animation
timed=[]
for samp in animation[0].get('samplers',[])[:6]:
    acc=gj['accessors'][samp['input']]
    timed.append({'count':acc['count'],'min':acc.get('min'),'max':acc.get('max'),'interpolation':samp.get('interpolation')})
report={'built_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status':'V10_CALIBRATED_BVH_WALK_AWAITING_OWNER_VISUAL_QA',
    'pose_calibration':'V7 user-approved authentic DAZ Walking B pose at frame 301; BVH first moving frame index 1; original frame 0 excluded as calibration.',
    'baseline_hand_height_vs_shoulder_m':baseline_hand_over_shoulder,
    'original_skeleton':'authentic V6 170-bone DAZ Genesis 8 Female (V7 approved static pose baseline preserved untouched)',
    'source_name':'CMU Graphics Lab Motion Capture 02_01 walk, converted BVH by Bruce Hahne, GitHub una-dinosauria/cmu-mocap',
    'source_url':'https://github.com/una-dinosauria/cmu-mocap/blob/master/data/002/02_01.bvh',
    'source_license':'CMU free for use including commercial projects; may not resell dataset as standalone, even converted',
    'source_bytes':len(raw),'source_sha256':sha256,
    'source_frames':len(motion),'skipped_source_calibration_frame':0,'first_actual_motion_frame':1,'source_fps':round(1/native_dt,4),
    'sample_frames':len(indices),'output_fps':scene.render.fps,
    'source_duration_seconds':round(duration,3),
    'root_translation_start_xyz':[round(x,4) for x in first_root],
    'root_translation_end_xyz':[round(x,4) for x in bvh_channels(motion[-1])[1]],
    'scale_m_per_source_unit':round(scale,7),
    'source_skeleton_joint_count':len(nodes),'matched_target_bones_count':len(mapped),
    'source_to_target_bones':mapped,'unmatched_optional_nodes':miss,
    'motion_sample_root_positions':src_stats,
    'glb_bytes':glb.stat().st_size,
    'glb_skin_joint_counts':[len(v.get('joints',[])) for v in gj.get('skins',[])],
    'glb_animation_count':len(animation),
    'glb_animation_channels':len(animation[0].get('channels',[])),
    'glb_animation_sampler_times':timed,
    'render_proof_images':proofs,
    'limitations':'Calibrated genuine per-bone BVH quaternion deltas on owner-approved Walking B baseline. Foot IK and persistent stance lock remain unverified, V6/V7/V8 preserved. Owner visual review required; native DAZ GFA not yet converted.'}
(OUT/'V10_NATURAL_WALK_QA.json').write_text(json.dumps(report,indent=2))
print('V10 REAL MOCAP WALK QA',json.dumps(report))
assert len(mapped)>=17 and max(report['glb_skin_joint_counts'])>=150
assert len(animation)>=1 and report['glb_animation_channels']>=30
