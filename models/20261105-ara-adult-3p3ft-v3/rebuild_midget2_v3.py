#!/usr/bin/env python3
"""Create Midget 2 knee-corrected V3 from immutable V2; only Idle Leg/Foot rotations change."""
import hashlib
import json
import math
import struct
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE.parent / '20261105-ara-adult-3p3ft-v2' / 'out' / 'Ara_Adult18_3p3ft_StraightBlonde_V2_Height_3p3ft.glb'
OUTPUT = BASE / 'out' / 'Midget2_V3_NaturalKnees_3p3ft.glb'
REPORT = BASE / 'out' / 'Midget2_V3_Knee_QA.json'
SOURCE_SHA = 'ae7246ca1ec51e90512eb16a1e888b86eb1697eb72c960bdd5b74a234f49c9f7'
DELTA_DEGREES = {'LeftLeg':8.0,'RightLeg':8.0,'LeftFoot':-8.0,'RightFoot':-8.0}

def get_glb(path):
    raw=path.read_bytes()
    assert raw[:4]==b'glTF' and struct.unpack_from('<II',raw,4)[0]==2
    assert struct.unpack_from('<I',raw,8)[0]==len(raw)
    js_len, kind=struct.unpack_from('<II',raw,12)
    assert kind==0x4e4f534a
    gltf=json.loads(raw[20:20+js_len]); b_off=20+js_len
    bin_len, kind=struct.unpack_from('<II',raw,b_off)
    assert kind==0x004e4942
    binary=bytearray(raw[b_off+8:b_off+8+bin_len])
    return raw,gltf,binary

def mul(a,b):
    x,y,z,w=a;X,Y,Z,W=b
    return (w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z)

def make():
    raw,g,binary=get_glb(SOURCE)
    assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA,'Original V2 changed unexpectedly!'
    assert len(g['skins'])==1 and len(g['skins'][0]['joints'])==69
    assert len(g['animations'])==88
    assert g['animations'][0]['name']=='Idle'
    names=[m.get('name','') for m in g['materials']]
    assert names==['Skin','Skin details','Eyes','Eyebrows','Eyelashes','Teeth','Tongue','Hair']
    assert g.get('extras',{}).get('WVLRP_V2',{}).get('age_years')==18
    assert g.get('extras',{}).get('WVLRP_V2',{}).get('height_m')==1.00584
    assert g['images'][g['textures'][next(m for m in g['materials'] if m['name']=='Hair')['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['name']=='hair_long01_blonde_v2.png'
    done={}; offsets=[]
    # Correct only Idle's lower legs and foot local rotations; preserve other 87 clips unmodified.
    for c in g['animations'][0]['channels']:
        target=c['target'];n=g['nodes'][target['node']].get('name')
        if n not in DELTA_DEGREES or target['path']!='rotation':continue
        sampler=g['animations'][0]['samplers'][c['sampler']]
        accessor=g['accessors'][sampler['output']]
        assert accessor['componentType']==5126 and accessor['type']=='VEC4'
        view=g['bufferViews'][accessor['bufferView']]
        assert 'byteStride' not in view or view['byteStride']==16
        off=view.get('byteOffset',0)+accessor.get('byteOffset',0)
        count=accessor['count'];interval=(off,off+count*16)
        assert interval not in offsets
        offsets.append(interval)
        d=math.radians(DELTA_DEGREES[n])*0.5
        qx=(math.sin(d),0.,0.,math.cos(d))
        max_err=0
        for i in range(count):
            start=off+i*16
            old=struct.unpack_from('<4f',binary,start)
            q=mul(old,qx)
            norm=math.sqrt(sum(x*x for x in q));q=tuple(x/norm for x in q)
            struct.pack_into('<4f',binary,start,*q)
            err=abs(sum(x*x for x in q)-1.0)
            max_err=max(max_err,err)
        done[n]={'rotated_deg':DELTA_DEGREES[n],'keyframes':count,'max_quaternion_normalization_error':max_err}
    assert set(done)==set(DELTA_DEGREES),done
    # Accessors targeted above belong exclusively to Idle; no other clips may share them.
    changed_idx={g['animations'][0]['samplers'][c['sampler']]['output'] for c in g['animations'][0]['channels'] if c['target']['path']=='rotation' and g['nodes'][c['target']['node']].get('name') in done}
    for clip in g['animations'][1:]:
        assert not any(s['output'] in changed_idx for s in clip['samplers']), 'other animation depends on changed accessor'
    g.setdefault('extras',{})['WVLRP_Midget2_V3_KneeCorrected']={
      'character':'Midget 2','revision':'V3 knee pose correction',
      'v2_sha256':SOURCE_SHA,'age_years':18,'height_m':1.00584,
      'rig_joints':69,'source_clips':88,'only_animation_modified':'Idle',
      'leg_foot_local_x_axis_degrees':DELTA_DEGREES,
      'expected_idle_knee_flex_after_deg_approx':7.0,
      'notes':'Midget 1 remains separate and untouched. User visual approval pending.'
    }
    j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    j+=b' '*(-len(j)%4)
    padded=bytes(binary)+b'\0'*(-len(binary)%4)
    assert len(padded)==len(binary)
    total=12+8+len(j)+8+len(padded)
    output=struct.pack('<4sII',b'glTF',2,total)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(padded),0x004e4942)+padded
    OUTPUT.parent.mkdir(parents=True,exist_ok=True);OUTPUT.write_bytes(output)
    check,cg,cb=get_glb(OUTPUT)
    assert len(cg['animations'])==88 and len(cg['skins'][0]['joints'])==69
    assert cb==binary
    v2raw=SOURCE.read_bytes();assert hashlib.sha256(v2raw).hexdigest()==SOURCE_SHA
    assert [a['name'] for a in cg['animations']]==[a['name'] for a in g['animations']]
    qa={
      'status':'Created; machine-verified; owner visual approval pending',
      'character':'Midget 2','age_years':18,'height_m':1.00584,
      'base_v2_original_filename':SOURCE.name,'base_v2_sha256':SOURCE_SHA,
      'output':OUTPUT.name,'output_bytes':len(check),'output_sha256':hashlib.sha256(check).hexdigest(),
      'changed_animation':'Idle','preserved_other_87_animations':True,
      'knee_foot_rotation_updates':done,
      'joint_count':69,'clip_count':88,'material_names':names,
      'model_reference':'Unclothed private rigged technical adult model; no public viewer',
      'observed_blender_original_knee_flex_deg':13.917,
      'observed_blender_corrected_knee_flex_deg_approx':6.983,
      'original_midget1':'Separate 3.3ft adult base retained unchanged on feature/ara-adult-3ft3in-20261105',
      'remaining':'Owner inspect side view and walk/run actions; no production signoff yet'
    }
    REPORT.write_text(json.dumps(qa,indent=2)+'\n')
    print('MIDGET2_V3_KNEE_FIX_PASS',json.dumps({'sha256':qa['output_sha256'],'bytes':qa['output_bytes'],'modified_bones':done,'joints':69,'clips':88}))

if __name__=='__main__':make()
