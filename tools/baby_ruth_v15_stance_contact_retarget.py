#!/usr/bin/env python3
"""V15 real CMU BVH WALK motion -> genuine user Genesis 8 Female V6/V7 rig.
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
OUT=BASE/'V15-AnatomicalIKQA'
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
def raw_world(name):
    return rig.matrix_world @ rig.pose.bones[name].head
standing_arm_relative={
    side:raw_world(side+'Hand')-raw_world(side+'Shldr')
    for side in ('l','r')
}
bpy.context.scene.frame_set(241)
bpy.context.view_layer.update()
base_leg_relative={side:raw_world(side+'Foot')-raw_world(side+'Thigh') for side in ('l','r')}
base_toe_ground=min(raw_world('lToe').z,raw_world('rToe').z)
base_foot_world={side:raw_world(side+'Foot').copy() for side in ('l','r')}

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
_leg_parts={actual(n) for n in ('lThighBend','rThighBend','lShin','rShin','lFoot','rFoot','lToe','rToe')}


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
print('RUTH V15 APPROVED WALKING B HAND HEIGHTS',baseline_hand_over_shoulder)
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
# V15: BONE-CHAIN inverse kinematics, not joint angle clamping.
# Blender manual: Two-bone chain, correct knee pole vector and matching rest poses.
# Target endpoints come only from real CMU BVH 120fps capture transformed to native G8 scale.
# We solve their actual segment lengths in world coordinates, then bake corrected quaternions.
def source_positions(rots,root):
    p={}
    for n in order:
        if n=='Hips':
            p[n]=root.copy()
            continue
        par=nodes[n]['parent']
        if par not in p:raise AssertionError('BVH order broken '+str(n))
        p[n]=p[par]+rots[par]@Vector(nodes[n]['offset'])
    return p

first_positions=source_positions(*bvh_channels(motion[1]))
def cmu_relative_delta(positions,side,which):
    bone=which[side]
    parent={'l':'LeftUpLeg','r':'RightUpLeg'} if 'Foot' in which[side] else {'l':'LeftArm','r':'RightArm'}
    bparent=parent[side]
    cur=positions[bone]-positions[bparent]
    base=first_positions[bone]-first_positions[bparent]
    return C@(cur-base)
def target_scale(kind,side):
    if kind=='leg':
        t1=(rig.data.bones[side+'Shin'].head_local-rig.data.bones[side+'Thigh'].head_local).length
        t2=(rig.data.bones[side+'Foot'].head_local-rig.data.bones[side+'Shin'].head_local).length
        p1=Vector(nodes[('LeftLeg' if side=='l' else 'RightLeg')]['offset']).length
        p2=Vector(nodes[('LeftFoot' if side=='l' else 'RightFoot')]['offset']).length
    else:
        t1=(rig.data.bones[side+'ForeArm'].head_local-rig.data.bones[side+'Shldr'].head_local).length
        t2=(rig.data.bones[side+'Hand'].head_local-rig.data.bones[side+'ForeArm'].head_local).length
        p1=Vector(nodes[('LeftForeArm' if side=='l' else 'RightForeArm')]['offset']).length
        p2=Vector(nodes[('LeftHand' if side=='l' else 'RightHand')]['offset']).length
    assert min(t1,t2,p1,p2)>0.05
    return (t1+t2)/(p1+p2)

leg_scale={s:target_scale('leg',s) for s in ('l','r')}
arm_scale={s:target_scale('arm',s) for s in ('l','r')}

# Build true absolute WORLD-SPACE captured ankle trajectories before IK.
# V14 incorrectly based endpoints on each continuously moving thigh, resulting in sliding.
sample_source=[bvh_channels(motion[idx]) for idx in indices]
sample_positions=[source_positions(r,p) for r,p in sample_source]
foot_raw={};foot_ground={};foot_contact={};foot_target={};stance_intervals={}
for side in ('l','r'):
    key='LeftFoot' if side=='l' else 'RightFoot'
    first=first_positions[key]
    # A grounded step MUST be placed relative to the captured source pelvis,
    # not DAZ Standing B's arbitrary left/right foot offset. Standing B has one
    # foot behind the direction of travel; anchoring it to mocap first frame
    # made the planted ankle unreachable by >32 cm midway through stance.
    # Root travel and source foot positions now share one body scale.
    base_hip_world=raw_world('hip')
    path=[base_hip_world+(C@(p[key]-first_root))*scale for p in sample_positions]
    floor_ankle=base_toe_ground+0.085
    offset_z=floor_ankle-min(v.z for v in path)
    path=[Vector((v.x,v.y,v.z+offset_z)) for v in path]
    ground=floor_ankle
    foot_ground[side]=ground;foot_raw[side]=path
    dt=1/30
    vel=[]
    for j in range(len(path)):
        left=max(0,j-1);right=min(len(path)-1,j+1)
        vel.append(math.hypot(path[right].x-path[left].x,path[right].y-path[left].y)/(max(1,right-left)*dt))
    contact=[p.z-ground<0.075 and vel[j]<0.85 for j,p in enumerate(path)]
    for j in range(1,len(contact)-1):
        if contact[j-1] and contact[j+1]: contact[j]=True
    spans=[];j=0
    while j<len(contact):
        if not contact[j]:j+=1;continue
        start=j
        while j<len(contact) and contact[j]:j+=1
        if j-start>=3:spans.append((start,j))
        else:
            for k in range(start,j):contact[k]=False
    if sum(contact)<5:
        contact=[p.z-ground<0.055 for p in path]
        spans=[];j=0
        while j<len(contact):
            if not contact[j]:j+=1;continue
            start=j
            while j<len(contact) and contact[j]:j+=1
            if j-start>=3:spans.append((start,j))
            else:
                for k in range(start,j):contact[k]=False
    foot_contact[side]=contact
    stance_intervals[side]=spans
    locked=None;targets=[]
    for j,p in enumerate(path):
        goal=p.copy()
        if contact[j]:
            if j==0 or not contact[j-1]:
                locked=goal.copy(); locked.z=ground
            goal=locked.copy()
        targets.append(goal)
    foot_target[side]=targets

def apply_source_joint_orientation(targetname,sourcename,rots):
    # Convert actual source rotation delta into original native DAZ bone rest axes.
    pb=rig.pose.bones[actual(targetname)]
    src_delta=(rots[sourcename]@first_quats[sourcename].inverted()).normalized()
    converted=(Cq@src_delta@Cq.inverted()).normalized()
    wanted=(converted@base_quats[pb.name]).normalized()
    parent=pb.parent
    parentworld=(rig.matrix_world@parent.matrix).to_quaternion()
    localrest=(pb.bone.parent.matrix_local.to_quaternion().inverted()@pb.bone.matrix_local.to_quaternion()).normalized()
    pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=(localrest.inverted()@parentworld.inverted()@wanted).normalized()
    bpy.context.view_layer.update()
def world_joint(n):return rig.matrix_world@rig.pose.bones[n].head
def aim_native_segment(a,b,direction):
    pb=rig.pose.bones[a]
    parent=pb.parent
    if parent is None:raise ValueError('No parent bone '+a)
    segment=world_joint(b)-world_joint(a)
    if segment.length<1e-5:raise ValueError('Degenerate segment '+a)
    desired=direction.normalized()
    delta=segment.normalized().rotation_difference(desired)
    current=(rig.matrix_world@pb.matrix).to_quaternion()
    wanted=(delta@current).normalized()
    parentworld=(rig.matrix_world@parent.matrix).to_quaternion()
    localrest=(pb.bone.parent.matrix_local.to_quaternion().inverted()@pb.bone.matrix_local.to_quaternion()).normalized()
    pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=(localrest.inverted()@parentworld.inverted()@wanted).normalized()
    bpy.context.view_layer.update()

def two_bone_ik(start,mid,end,requested_target,pole,kind,frame):
    H=world_joint(start)
    M=world_joint(mid)
    E=world_joint(end)
    L1=(M-H).length
    L2=(E-M).length
    assert L1>0.10 and L2>0.08,(start,L1,L2)
    delta=requested_target-H
    rawdist=delta.length
    direction=delta.normalized() if rawdist>0.001 else Vector((0,0,-1))
    d=max(abs(L1-L2)+0.015,min(L1+L2-0.012,rawdist))
    a=(L1*L1-L2*L2+d*d)/(2*d)
    h=math.sqrt(max(0.0,L1*L1-a*a))
    side=pole-direction*pole.dot(direction)
    if side.length<0.001:side=Vector((0,-1,0))-direction*Vector((0,-1,0)).dot(direction)
    if side.length<0.001:raise ValueError('IK pole collapsed')
    side.normalize()
    target=H+direction*d
    K=H+direction*a+side*h
    aim_native_segment(start,mid,K-H)
    aim_native_segment(mid,end,target-K)
    result=world_joint(end)
    knee=world_joint(mid)
    report={'f':frame,'kind':kind,'raw_dist_m':round(rawdist,4),
            'clamped_dist_m':round(d,4),
            'end_error_m':round((result-target).length,5),
            'end_target_m':[round(x,4) for x in target],
            'end_actual_m':[round(x,4) for x in result],
            'knee_offset_to_line_x_m':round(knee.x-(H.x+target.x)*0.5,4)}
    return report

def solve_frame_ik(idx,rots,root,frame,k):
    positions=sample_positions[k]
    r={'frame':frame}
    for side in ('l','r'):
        endpoint=foot_target[side][k]
        r[side+'Leg']=two_bone_ik(side+'Thigh',side+'Shin',side+'Foot',endpoint,Vector((0,-1,0)),'leg',frame)
        foot='LeftFoot' if side=='l' else 'RightFoot'
        toe='LeftToeBase' if side=='l' else 'RightToeBase'
        apply_source_joint_orientation(side+'Foot',foot,rots)
        apply_source_joint_orientation(side+'Toe',toe,rots)
        r[side+'Leg']['source_contact']=foot_contact[side][k]
        r[side+'Leg']['ankle_request_error_m']=round((world_joint(side+'Foot')-endpoint).length,5)
        r[side+'Leg']['ankle_actual_world']=[round(v,5) for v in world_joint(side+'Foot')]
        r[side+'Leg']['toe_ground_z_m']=round(world_joint(side+'Toe').z,4)
    for side in ('l','r'):
        S=world_joint(side+'Shldr')
        wrist='LeftHand' if side=='l' else 'RightHand'
        shoulder='LeftArm' if side=='l' else 'RightArm'
        relative=(positions[wrist]-positions[shoulder])-(first_positions[wrist]-first_positions[shoulder])
        desired=standing_arm_relative[side]+(C@relative)*arm_scale[side]
        outward=1 if side=='l' else -1
        reach=(world_joint(side+'ForeArm')-S).length+(world_joint(side+'Hand')-world_joint(side+'ForeArm')).length
        raw_len=desired.length
        target_len=max(0.70*reach,min(0.992*reach,raw_len))
        direction=desired.normalized() if raw_len>0.01 else Vector((outward*0.07,0,-1))
        vec=direction*target_len
        if outward*vec.x<0.015:vec.x=outward*0.015
        target=S+vec
        pole=Vector((outward*0.04,1.0,0.01))
        r[side+'Arm']=two_bone_ik(side+'Shldr',side+'ForeArm',side+'Hand',target,pole,'arm',frame)
        apply_source_joint_orientation(side+'Hand',wrist,rots)
        r[side+'Arm']['hand_forward_from_shoulder_m']=round(world_joint(side+'Hand').y-S.y,4)
        r[side+'Arm']['elbow_below_shoulder_m']=round(S.z-world_joint(side+'ForeArm').z,4)
        r[side+'Arm']['elbow_lateral_offset_m']=round(world_joint(side+'ForeArm').x-S.x,4)
        r[side+'Arm']['hand_lateral_offset_m']=round(world_joint(side+'Hand').x-S.x,4)
        r[side+'Arm']['arm_reach_ratio']=round((world_joint(side+'Hand')-S).length/max(0.01,reach),4)
    return r

ik_samples=[]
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
        if b in mapped and b not in _arm_parts and b not in _leg_parts:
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
    ik_samples.append(solve_frame_ik(idx,rots,root,frame,k))
    # No post-IK hip lifting: that undoes stance foot locking.
    ground_corrections.append(0.0)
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
light('V15_Mocap_SoftBox_L',(-1.5,-2,2.5),160)
light('V15_Mocap_SoftBox_R',(2.2,-1,2.1),110)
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
blend=OUT/'Genesis8_NewGirl_V15_ANATOMICAL_IK_WALK.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=OUT/'Genesis8_NewGirl_V15_ANATOMICAL_IK_WALK.glb'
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
    'status':'V15_ANATOMICAL_IK_WALK_AWAITING_OWNER_VISUAL_QA',
    'pose_calibration':'ONE V7 user-approved authentic DAZ Standing B pose at frame 241 for arms AND legs; BVH first real walking frame 1.',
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
    'retarget_method':'V15 unified reference pose, captured world-space ankle trajectory and stance contact locks; native source foot/toe/hand rotation, variable elbow bend; NOT a static-pose loop',
    'ik_per_frame':ik_samples,
    'stance_intervals':stance_intervals,
    'stance_contact_frames':{side:sum(foot_contact[side]) for side in ('l','r')},
    'stance_ankle_world_drift_max_m':round(max(
      (Vector(q[side+'Leg']['ankle_actual_world'])-foot_target[side][k]).length
      for k,q in enumerate(ik_samples) for side in ('l','r') if foot_contact[side][k])
      if any(any(c) for c in foot_contact.values()) else -1,5),
    'ankle_request_error_max_m':round(max(q[side+'Leg']['ankle_request_error_m'] for q in ik_samples for side in ('l','r')),5),
    'source_elbow_extension_ratio_range':{side:[
       min(q[side+'Arm']['arm_reach_ratio'] for q in ik_samples),
       max(q[side+'Arm']['arm_reach_ratio'] for q in ik_samples)] for side in ('l','r')},
    'toe_ground_lowest_z_m':round(min(q[side+'Leg']['toe_ground_z_m'] for q in ik_samples for side in ('l','r')),4),
    'leg_scale_cmuto_g8':leg_scale,'arm_scale_cmuto_g8':arm_scale,
    'lateral_knee_error_max_m':round(max(abs(q[s+'Leg']['knee_offset_to_line_x_m']) for q in ik_samples for s in ('l','r')),5),
    'leg_target_error_max_m':round(max(q[s+'Leg']['end_error_m'] for q in ik_samples for s in ('l','r')),5),
    'arm_target_error_max_m':round(max(q[s+'Arm']['end_error_m'] for q in ik_samples for s in ('l','r')),5),
    'wrist_forward_travel_m':{s:round(max(q[s+'Arm']['hand_forward_from_shoulder_m'] for q in ik_samples)-min(q[s+'Arm']['hand_forward_from_shoulder_m'] for q in ik_samples),4) for s in ('l','r')},
    'elbow_below_shoulder_ratio':round(sum(q[s+'Arm']['elbow_below_shoulder_m']>0.07 for q in ik_samples for s in ('l','r'))/(2*len(ik_samples)),4),
    'max_elbow_lateral_offset_m':round(max(abs(q[sd+'Arm']['elbow_lateral_offset_m']) for q in ik_samples for sd in ('l','r')),4),
    'max_hand_lateral_offset_m':round(max(abs(q[sd+'Arm']['hand_lateral_offset_m']) for q in ik_samples for sd in ('l','r')),4),
    'minimum_arm_reach_ratio':round(min(q[sd+'Arm']['arm_reach_ratio'] for q in ik_samples for sd in ('l','r')),4),
    'ik_source_note':'The 2-bone IK math is analytical, baked to authentic DAZ rig quaternions. No external runtime IK addon is required to play the exported GLB.',
    'glb_bytes':glb.stat().st_size,
    'glb_skin_joint_counts':[len(v.get('joints',[])) for v in gj.get('skins',[])],
    'glb_animation_count':len(animation),
    'glb_animation_channels':len(animation[0].get('channels',[])),
    'glb_animation_sampler_times':timed,
    'render_proof_images':proofs,
    'limitations':'V15 is a new *experimental* world-space stance and wrist/toe retarget; needs visual inspection and physical Samsung test. Original V6-V14 and approved V7 unchanged.'}
(OUT/'V15_ANATOMICAL_IK_QA.json').write_text(json.dumps(report,indent=2))
print('V15 REAL MOCAP WALK QA',json.dumps(report))
assert len(mapped)>=17 and max(report['glb_skin_joint_counts'])>=150
assert len(animation)>=1 and report['glb_animation_channels']>=30
assert report['wrist_forward_travel_m']['l']>0.045 and report['wrist_forward_travel_m']['r']>0.045
