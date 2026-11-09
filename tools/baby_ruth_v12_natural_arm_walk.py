#!/usr/bin/env python3
"""V12 real CMU BVH WALK motion -> genuine user Genesis 8 Female V6/V7 rig.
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
OUT=BASE/'V12-ArmCorrectionQA'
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
# DAZ DSON node names (lShldrBend) can differ from actual skin bone IDs (lShldr).
# Resolve against original verified source aliases, never guess blender bone names.
_arm_names=('lCollar','rCollar','lShldrBend','rShldrBend','lShldrTwist','rShldrTwist',
            'lForearmBend','rForearmBend','lForearmTwist','rForearmTwist','lHand','rHand')
_arm_parts=tuple(dict.fromkeys(actual(name) for name in _arm_names if actual(name) is not None))
assert len(_arm_parts)>=8, ('Original DAZ aliases failed',_arm_parts)
bpy.context.scene.frame_set(241)
bpy.context.view_layer.update()
standing_arm_baseline={name:rig.pose.bones[name].rotation_quaternion.copy() for name in _arm_parts}
bpy.context.scene.frame_set(301)
bpy.context.view_layer.update()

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
print('RUTH V12 APPROVED WALKING B HAND HEIGHTS',baseline_hand_over_shoulder)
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
        bone.rotation_quaternion=(standing_arm_baseline.get(bone.name,base_local[bone.name])).copy()
        bone.location=base_location[bone.name].copy()
        bone.scale=(1,1,1)
# Leg correction uses each REAL BVH sample; no invented walking animation.
# Preserve root path, actual motion timing, and V7 Walking B reference unchanged.
def world_head(key):
    key=actual(key)
    if key is None: raise ValueError('Missing actual G8 bone alias')
    return rig.matrix_world @ rig.pose.bones[key].head
def lateral_limit(foot_x,hip_x,side):
    return max(-0.035,min(0.30,foot_x-hip_x)) if side=='l' else max(-0.30,min(0.035,foot_x-hip_x))
def restrict_lateral_leg(side):
    thigh=rig.pose.bones[side+'Thigh']
    toe_name=side+'Toe'
    hip_x=world_head('hip').x
    foot=world_head(toe_name)
    thighhead=world_head(side+'Thigh')
    desired_x=hip_x+lateral_limit(foot.x,hip_x,side)
    if abs(desired_x-foot.x)<0.005:
        return {'corrected':False,'foot_x_before':round(foot.x-hip_x,4),'foot_x_after':round(foot.x-hip_x,4),'degrees':0.0}
    old_vector=foot-thighhead
    new_vector=old_vector.copy()
    new_vector.x+=desired_x-foot.x
    if old_vector.length<0.10 or new_vector.length<0.10:
        return {'corrected':False,'reason':'degenerate leg vector'}
    world_delta=old_vector.rotation_difference(new_vector)
    degrees=math.degrees(world_delta.angle)
    current_world=(rig.matrix_world@thigh.matrix).to_quaternion()
    target_world=(world_delta@current_world).normalized()
    parent=thigh.parent
    assert parent
    parent_world=(rig.matrix_world@parent.matrix).to_quaternion()
    pb_rest=thigh.bone
    local_rest=(pb_rest.parent.matrix_local.to_quaternion().inverted()@pb_rest.matrix_local.to_quaternion()).normalized()
    thigh.rotation_mode='QUATERNION'
    thigh.rotation_quaternion=(local_rest.inverted()@parent_world.inverted()@target_world).normalized()
    bpy.context.view_layer.update()
    return {'corrected':True,
      'foot_x_before':round(foot.x-hip_x,4),
      'foot_x_after':round(world_head(toe_name).x-world_head('hip').x,4),
      'degrees':round(degrees,3)}
# G8 shoulders are NOT the same local axes as the CMU BVH shoulders.
# V8–V11 blindly converted world quaternions and moved arms out of the sagittal plane.
# V12 instead estimates anatomical shoulder swing from actual captured upper-arm
# direction, then aims the target DAZ shoulder/elbow using source-derived swing.
def source_arm_pitch(side, rots):
    upper='LeftArm' if side=='l' else 'RightArm'
    elbow='LeftForeArm' if side=='l' else 'RightForeArm'
    # CMU next-joint offset is upper-arm long axis in actual motion capture.
    vec=C @ (rots[upper] @ Vector(nodes[elbow]['offset']))
    # Character forward is negative Blender Y, up is +Z. +pitch means forward.
    return math.atan2(-vec.y,-vec.z)

first_pitch={side:source_arm_pitch(side,first_quats) for side in ('l','r')}
def wrap_angle(v):
    return math.atan2(math.sin(v),math.cos(v))
def apply_segment_aim(bone_name, next_name, target):
    bone_name=actual(bone_name)
    next_name=actual(next_name)
    if bone_name is None or next_name is None: raise ValueError('Missing shoulder/forearm bone')
    pb=rig.pose.bones[bone_name]
    # Aim currently posed real bone segment to world-space anatomical direction;
    # preserve native twist from owner-approved DAZ static arm reference.
    bpy.context.view_layer.update()
    segment=world_head(next_name)-world_head(bone_name)
    if segment.length<0.01: raise ValueError('Zero segment '+bone_name)
    worldrot=(rig.matrix_world@pb.matrix).to_quaternion()
    swing=segment.normalized().rotation_difference(target.normalized())
    desired=(swing@worldrot).normalized()
    parent=pb.parent
    if parent is None:raise ValueError('No parent '+bone_name)
    parent_world=(rig.matrix_world@parent.matrix).to_quaternion()
    native_rest_local=(pb.bone.parent.matrix_local.to_quaternion().inverted()@pb.bone.matrix_local.to_quaternion()).normalized()
    pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=(native_rest_local.inverted()@parent_world.inverted()@desired).normalized()
    bpy.context.view_layer.update()
def correct_natural_arms(rots,frame):
    result={'frame':frame}
    for side in ('l','r'):
        raw_delta=wrap_angle(source_arm_pitch(side,rots)-first_pitch[side])
        # Source is unfiltered real captured shoulder motion, with safety limits
        # to avoid gross outliers and backwards dislocated DAZ poses.
        pitch=max(-0.29,min(0.29,raw_delta))
        outward=1 if side=='l' else -1
        # Human's relaxed upper arm points downward. Vary forward/back from
        # original mocap capture, keeping elbow below shoulder and near torso.
        upper_dir=Vector((outward*0.13,-math.sin(pitch)*0.53,-math.cos(pitch))).normalized()
        lower_dir=Vector((outward*0.045,-math.sin(pitch+0.13)*0.55,-math.cos(pitch+0.13))).normalized()
        apply_segment_aim(side+'ShldrBend',side+'ForearmBend',upper_dir)
        apply_segment_aim(side+'ForearmBend',side+'Hand',lower_dir)
        shoulder=world_head(side+'ShldrBend')
        elbow=world_head(side+'ForearmBend')
        hand=world_head(side+'Hand')
        result[side]={
            'source_pitch_delta_deg':round(math.degrees(raw_delta),2),
            'applied_pitch_deg':round(math.degrees(pitch),2),
            'shoulder_to_elbow_z_m':round(elbow.z-shoulder.z,4),
            'shoulder_to_hand_z_m':round(hand.z-shoulder.z,4),
            'hand_lateral_offset_m':round(hand.x-shoulder.x,4)
        }
    return result
arm_audits=[]
bpy.context.view_layer.update()
approved_base_toe_floor=min(world_head('lToe').z,world_head('rToe').z)
ground_corrections=[]
lateral_audits=[]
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
        q_basis=standing_arm_baseline.get(b,base_local[b]).copy()
        if b in mapped and b not in _arm_parts:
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
    bpy.context.view_layer.update()
    arm_audits.append(correct_natural_arms(rots,frame))
    legtest={'frame':frame,'source_frame':idx}
    legtest['left']=restrict_lateral_leg('l')
    legtest['right']=restrict_lateral_leg('r')
    lateral_audits.append(legtest)
    # Keep the approved stance-floor baseline; prevent actual BVH retargeted toes
    # from sinking below floor. Do NOT erase source gait vertical bobbing.
    lowest=min(world_head('lToe').z,world_head('rToe').z)
    dz=max(0.0,min(0.10,approved_base_toe_floor-lowest))
    if dz>0.002:
        hip.location=hip.location+Rrest[actual('hip')].inverted()@Vector((0,0,dz))
        bpy.context.view_layer.update()
    ground_corrections.append(round(dz,4))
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
light('V12_Mocap_SoftBox_L',(-1.5,-2,2.5),160)
light('V12_Mocap_SoftBox_R',(2.2,-1,2.1),110)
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
blend=OUT/'Genesis8_NewGirl_V12_ARM_CORRECTED_WALK.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=OUT/'Genesis8_NewGirl_V12_ARM_CORRECTED_WALK.glb'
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
    'status':'V12_ARM_CORRECTED_WALK_AWAITING_OWNER_VISUAL_QA',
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
    'arm_correction_method':'Use authentic V7 Standing B DAZ relaxed arm bones with original CMU sampled shoulder sagittal pitch and per-segment anatomically-directed arm/forearm aiming. No fabricated motion cycles.',
    'arm_per_frame_audit':arm_audits,
    'arm_hands_below_shoulder_fraction':round(sum(arm[side]['shoulder_to_hand_z_m']<-0.22 for arm in arm_audits for side in ('l','r'))/(2*len(arm_audits)),4),
    'arm_elbows_below_shoulder_fraction':round(sum(arm[side]['shoulder_to_elbow_z_m']<-0.10 for arm in arm_audits for side in ('l','r'))/(2*len(arm_audits)),4),
    'arm_max_outward_hand_offset_m':round(max(abs(arm[side]['hand_lateral_offset_m']) for arm in arm_audits for side in ('l','r')),4),
    'captured_shoulder_pitch_range_deg':{side:[round(min(arm[side]['source_pitch_delta_deg'] for arm in arm_audits),2),round(max(arm[side]['source_pitch_delta_deg'] for arm in arm_audits),2)] for side in ('l','r')},
    'leg_lateral_stabilization':'Preserve motion capture limb directions but restrict outlying toe lateral displacement to 0.30m outside hip; independently correct native left/right thigh world poses.',
    'per_frame_lateral_audit':lateral_audits,
    'lateral_corrected_frames':sum(int(r[side].get('corrected',False)) for r in lateral_audits for side in ['left','right']),
    'max_lateral_toe_offset_after_m':round(max(abs(r[side].get('foot_x_after',0)) for r in lateral_audits for side in ['left','right']),4),
    'max_leg_lateral_world_rotation_degrees':round(max(r[side].get('degrees',0) for r in lateral_audits for side in ['left','right']),3),
    'stance_ground_baseline_z':round(approved_base_toe_floor,4),
    'ground_adjusted_frames':sum(x>0.002 for x in ground_corrections),
    'max_ground_vertical_adjustment_m':max(ground_corrections),
    'glb_bytes':glb.stat().st_size,
    'glb_skin_joint_counts':[len(v.get('joints',[])) for v in gj.get('skins',[])],
    'glb_animation_count':len(animation),
    'glb_animation_channels':len(animation[0].get('channels',[])),
    'glb_animation_sampler_times':timed,
    'render_proof_images':proofs,
    'limitations':'V12 corrected both native arms using a natural arms-down owner-approved DAZ Standing B baseline and actual CMU shoulder capture pitch. Stance-foot IK/lock, leg-cross and phone game FPS still unverified; owner approval pending. All earlier V6–V11 files unchanged.'}
(OUT/'V12_ARM_WALK_QA.json').write_text(json.dumps(report,indent=2))
print('V12 REAL MOCAP WALK QA',json.dumps(report))
assert len(mapped)>=17 and max(report['glb_skin_joint_counts'])>=150
assert len(animation)>=1 and report['glb_animation_channels']>=30
