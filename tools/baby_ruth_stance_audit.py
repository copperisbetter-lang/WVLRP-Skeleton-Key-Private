#!/usr/bin/env python3
"""Choose NATURAL standing baseline by actual V7 pose hand/foot coordinates and renders."""
import bpy,json,datetime,pathlib
from mathutils import Vector
ROOT=pathlib.Path('Character-Vault/Genesis8-NewGirl')
out=ROOT/'V9-BaselineQA'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str((ROOT/'V7-PoseQA'/'Genesis8_NewGirl_V7_DAZ_POSE_GALLERY.blend').resolve()),load_ui=False)
scene=bpy.context.scene
rig=bpy.data.objects['Genesis8Female_170_native_bones']
body=bpy.data.objects['WVLRP_NewGirl_V6_Genesis8Female']
assert len(rig.data.bones)==170
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.render.resolution_x=560
scene.render.resolution_y=760
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure=-0.15
camera=scene.camera
camera.data.type='ORTHO'
camera.data.ortho_scale=2.15
camera.location=Vector((0,-4.6,0.99))
camera.rotation_euler=(Vector((0,0,0.94))-camera.location).to_track_quat('-Z','Y').to_euler()
def light(name,xyz,power):
    ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.size=2.5
    obj=bpy.data.objects.new(name,ld)
    bpy.context.collection.objects.link(obj);obj.location=xyz
    obj.rotation_euler=(Vector((0,0,1.1))-obj.location).to_track_quat('-Z','Y').to_euler()
light('StandSoftboxLeft',(-2,-2,2.3),140)
light('StandSoftboxRight',(2,-1,2.4),110)
choices=[('REST',1),('STANDING_A',221),('STANDING_B',241),('STANDING_C',261),('WALKING_A',281),('WALKING_B',301)]
res=[]
for label,frame in choices:
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    def pos(bone):
        p=rig.pose.bones[bone]
        return rig.matrix_world@p.head
    coords={k:[round(v,4) for v in pos(k)] for k in ['head','hip','lShldr','rShldr','lHand','rHand','lFoot','rFoot','lToe','rToe']}
    shoulder_height=(coords['lShldr'][2]+coords['rShldr'][2])/2
    left_rel=round(coords['lHand'][2]-shoulder_height,4)
    right_rel=round(coords['rHand'][2]-shoulder_height,4)
    name='BASELINE_'+label+'.png'
    scene.render.filepath=str(out/name)
    bpy.ops.render.render(write_still=True)
    res.append({'name':label,'frame':frame,'hand_over_shoulder_m':[left_rel,right_rel],
               'both_hands_below_shoulder':left_rel<0 and right_rel<0,'coord':coords,'render':name})
report={'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source':'V7 owner-approved DAZ static pose gallery (not a new model)',
        'purpose':'Find relaxed native baseline with arms below shoulders to avoid perpetual peace sign in V9',
        'candidate_count':len(res),'results':res}
(out/'BASELINE_REPORT.json').write_text(json.dumps(report,indent=2))
print('BASELINE HAND TEST',json.dumps([{'name':r['name'],'over_shoulder':r['hand_over_shoulder_m'],'both_hands_down':r['both_hands_below_shoulder']} for r in res],indent=2))
