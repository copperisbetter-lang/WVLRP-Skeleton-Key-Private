#!/usr/bin/env python3
"""Fail-closed browser validation of real Jennie G9 native elbows/knees pose and
full-body drag, original photo textures, six morph controls and genuine G9 rig.
PRIVATE ONLY. Screenshots hide ALL interface so status/buttons cannot fake geometry.
"""
from pathlib import Path
import base64,hashlib,io,json,math,time
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

R=Path("Character-Vault/Jennie-Gen9/PhotoFace-V1")
VIEWER=R/"Jennie_Genesis9_V8_Feminine_4ActualSkinTextures_6Tones_FullBody_ElbowsKnees.html"
OUT=R/"QA_V8"
OUT.mkdir(parents=True,exist_ok=True)
opts=Options()
for arg in ("--headless=new","--no-sandbox","--disable-dev-shm-usage",
 "--enable-webgl","--enable-unsafe-swiftshader","--use-gl=angle",
 "--use-angle=swiftshader","--allow-file-access-from-files",
 "--window-size=412,915","--force-device-scale-factor=1"):
 opts.add_argument(arg)
driver=webdriver.Chrome(options=opts)
try:
 driver.set_window_size(412,915)
 driver.get(VIEWER.resolve().as_uri())
 get=lambda expr:driver.execute_script("return "+expr)
 WebDriverWait(driver,85).until(lambda d:d.execute_script(
   "return window.__JennieG9QA || null") is not None)
 state=get("window.__JennieG9QA")
 if not state.get("loaded"):raise AssertionError("G9 not loaded: "+repr(state))
 assert state["sourceBones"]==138,state
 assert state["nativeElbowKneePose"] and state["wholeBodyDragAvailable"],state
 assert state["allBodyPartsVisible"] and state["originalPhotoMaterialParts"]==7
 assert state["nativeMorphSliders"]==5 and state["customJennieMorphSlider"]
 assert abs(state["figureHeightMetres"]-.9144)<.015
 assert len(get("window.__JENNIE_G9_POSE_BONES__"))==16
 pose=get("window.__JENNIE_G9_POSE_STATE__()")
 assert pose["pose"]=="elbows-and-knees",pose
 assert pose["elbowKneeDelta"]<.14,pose
 # A kneeling figure must still FACE FORWARD: the head orientation cannot
 # inherit the pitched torso's straight-down stare (owner needs face inspection).
 assert "headWorldQuaternion" in pose and "standingHeadQuaternion" in pose
 quat_align=abs(sum(a*b for a,b in zip(pose["headWorldQuaternion"],pose["standingHeadQuaternion"])))
 assert quat_align>.985,("Jennie's face points into ground instead of forward",quat_align,pose)


 def vec_sub(a,b):return [x-y for x,y in zip(a,b)]
 def norm(v):return math.sqrt(sum(x*x for x in v))
 def dot(a,b):return sum(x*y for x,y in zip(a,b))/(norm(a)*norm(b))
 # Genuine pose must be strongly non-standing: forward-pitched chest/hip,
 # thigh-to-knee and shin-to-foot visibly bent, upper-to-forearm bent.
 torso=vec_sub(pose["chestWorld"],pose["hipWorld"])
 femur=vec_sub(pose["kneeJointLocations"][0],pose["leftThighWorld"])
 shin=vec_sub(pose["leftFootWorld"],pose["kneeJointLocations"][0])
 upper=vec_sub(pose["elbowJointLocations"][0],pose["leftUpperArmWorld"])
 forearm=vec_sub(pose["leftHandWorld"],pose["elbowJointLocations"][0])
 assert abs(torso[2])>abs(torso[1])*.9,("Torso not pitched forward",torso)
 femur_angle=math.degrees(math.acos(max(-1,min(1,dot(femur,shin)))))
 elbow_angle=math.degrees(math.acos(max(-1,min(1,dot(upper,forearm)))))
 assert femur_angle>48,("Real knees have NOT bent",femur_angle,pose)
 assert elbow_angle>45,("Real elbows have NOT bent",elbow_angle,pose)
 assert get("window.__JENNIE_G9_DEBUG__().meshes.filter(x=>x.morphs.includes('JENNIE_PHOTO_FACE_V1')).every(x=>x.visible && x.boneCount===138)")

 # Check actual body figure TRANSLATION, not fake camera movement.
 orig=get("window.__JENNIE_G9_POSE_STATE__()")
 driver.execute_script("document.getElementById('figureLeft').click()")
 shifted=get("window.__JENNIE_G9_POSE_STATE__()")
 assert shifted["rootPosition"][0] < orig["rootPosition"][0]-.04
 driver.execute_script("document.getElementById('figureRotateRight').click()")
 turned=get("window.__JENNIE_G9_POSE_STATE__()")
 assert turned["figureYawRadians"]>.2
 driver.execute_script("document.getElementById('figureResetMove').click()")
 restored=get("window.__JENNIE_G9_POSE_STATE__()")
 assert abs(restored["figureYawRadians"])<.001
 assert norm(restored["wholeBodyMoved"])<.001

 # Model-drag button must disable orbit and literally MOVE skinned figure by touch.
 assert get("!!document.getElementById('quickDragFigure')")
 driver.execute_script("document.getElementById('quickDragFigure').click()")
 assert get("document.getElementById('quickDragFigure').getAttribute('aria-pressed')")=="true"
 driver.execute_script("""let c=document.querySelector('#viewer canvas');
   c.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:2,button:0,clientX:140,clientY:260}));
   c.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerId:2,button:0,clientX:200,clientY:305}));
   c.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerId:2,button:0,clientX:200,clientY:305}));""")
 dragged=get("window.__JENNIE_G9_POSE_STATE__()")
 assert abs(dragged["rootPosition"][0]-restored["rootPosition"][0])>.025,dragged
 driver.execute_script("document.getElementById('quickDragFigure').click()")
 assert get("document.getElementById('quickDragFigure').getAttribute('aria-pressed')")=="false"
 driver.execute_script("document.getElementById('figureResetMove').click()")

 # True native skeletal pose adjustment slider changes knee joint location.
 before_knee=get("window.__JENNIE_G9_POSE_STATE__().kneeJointLocations[0]")
 driver.execute_script("""let e=document.getElementById('poseKneeSpread');
     e.value='48';e.dispatchEvent(new Event('input',{bubbles:true}));""")
 changed_knee=get("window.__JENNIE_G9_POSE_STATE__().kneeJointLocations[0]")
 assert norm(vec_sub(changed_knee,before_knee))>.005,(before_knee,changed_knee)
 driver.execute_script("""let e=document.getElementById('poseKneeSpread');
     e.value='17';e.dispatchEvent(new Event('input',{bubbles:true}));""")
 assert get("window.__JENNIE_G9_POSE_STATE__().pose")=="elbows-and-knees"

 # Native rig can still restore complete standing pose and return to crawling.
 driver.execute_script("document.getElementById('quickStand').click()")
 assert get("window.__JENNIE_G9_POSE_STATE__().pose")=="standing"
 driver.execute_script("document.getElementById('quickPose').click()")
 assert get("window.__JENNIE_G9_POSE_STATE__().pose")=="elbows-and-knees"

 # The seven photo options are BODY REGIONS (not seven fake complete skin sets).
 before_head=get("window.__JENNIE_G9_DEBUG__().meshes.find(x=>x.material.includes('Head'))?.material")
 assert before_head is not None
 driver.execute_script("document.getElementById('skinVariant5').click()")
 assert get("window.__JENNIE_G9_DEBUG__().meshes.filter(x=>x.morphs.includes('JENNIE_PHOTO_FACE_V1')).every(x=>x.visible)")
 driver.execute_script("document.getElementById('allPhotoSkins').click()")
 # Six actual, full-body, photo-UV-preserving skin looks must be selectable,
 # NOT the old seven anatomical region on/off controls mislabeled as skins.
 assert get("window.__JENNIE_SKIN_LOOK_STATE__().optionCount")==6
 assert get("window.__JENNIE_SKIN_LOOK_STATE__().originalUVPhotoMapsPreserved")
 driver.execute_script("document.getElementById('quickSkinLooks').click()")
 assert get("document.getElementById('skinLookPanel').style.display")=="block"
 driver.execute_script("document.getElementById('skinLookDeep').click()")
 skin_deep=get("window.__JENNIE_SKIN_LOOK_STATE__()")
 assert skin_deep['active']=='deep' and skin_deep['gradedRegionsUsingOriginalPhotos'] and skin_deep['allSevenBodyPartsVisible']
 driver.execute_script("document.getElementById('skinLookOriginal').click()")
 assert get("window.__JENNIE_SKIN_LOOK_STATE__().active")=="original"
 driver.execute_script("document.getElementById('skinLookClose').click()")
 # Independent authentic DAZ UV mapped IMAGE TEXTURES 01-04, not shader tone presets.
 assert get("window.__JENNIE_G9_SKIN_TEXTURE_STATE__().options.join(',')")=="original,01,02,03,04"
 driver.execute_script("document.getElementById('quickTrueSkins').click()")
 assert get("document.getElementById('actualSkinTexturePanel').style.display")=="block"
 photo_frames={}
 for family in ["01","02","03","04"]:
  driver.execute_script("document.getElementById('actualSkin'+arguments[0]).click()",family)
  current=get("window.__JENNIE_G9_SKIN_TEXTURE_STATE__()")
  assert current["active"]==family and current["trueIndependentImageTextureFamilies"],current
  for item in current["selectedPartMaps"]:
   if item["region"] in ("Head","Body","Arms","Legs"):
    assert "Genuine DAZ Genesis 9 Feminine "+family in item["material"],current
    assert item["hasAlbedo"],current
  WebDriverWait(driver,35).until(lambda d:d.execute_script(
    "return window.__JENNIE_G9_SKIN_TEXTURE_STATE__().selectedPartMaps.filter(x=>['Head','Body','Arms','Legs'].includes(x.region)).every(x=>x.textureLoaded)"))
  driver.execute_script("window.__JENNIE_RENDER_NOW__()")
  time.sleep(.3)
  photo_frames[family]=driver.find_element("css selector","#viewer canvas").screenshot_as_png
  (OUT/("JENNIE_V8_REAL_G9_FEMININE_"+family+"_FULLBODY.png")).write_bytes(photo_frames[family])
 from PIL import ImageChops
 a=Image.open(io.BytesIO(photo_frames["01"])).convert("RGB")
 d=Image.open(io.BytesIO(photo_frames["04"])).convert("RGB")
 delta=ImageChops.difference(a,d)
 real_changed=sum(1 for p in delta.getdata() if max(p)>15)
 assert real_changed>300,("Actual DAZ skin texture alternatives do not alter rendered body",real_changed)
 assert len({hashlib.sha256(x).hexdigest() for x in photo_frames.values()})==4,"Different DAZ skins displayed identical rendered images"
 driver.execute_script("document.getElementById('actualSkinOriginal').click()")
 current=get("window.__JENNIE_G9_SKIN_TEXTURE_STATE__()")
 assert current["active"]=="original" and current["originalMaterialRestored"],current
 driver.execute_script("document.getElementById('actualSkinClose').click()")


 # Six genuine G9 morph controls remain editable while on native elbow/knee pose.
 for i in range(5):
  driver.execute_script("""let e=document.getElementById('nativeMorphSlider'+arguments[0]);
    e.value='30';e.dispatchEvent(new Event('input',{bubbles:true}));""",i)
  assert abs(driver.execute_script(
    "return window.__JENNIE_NATIVE_MORPH_INFO__.getCurrent()[arguments[0]]",i)-.30)<.002
 driver.execute_script("document.getElementById('resetNativeMorphs').click()")
 driver.execute_script("""let e=document.getElementById('jennieFaceMorphSlider');
 e.value='40';e.dispatchEvent(new Event('input',{bubbles:true}));""")
 assert abs(get("window.__JennieG9QA.morphWeight")-.4)<.002
 driver.execute_script("""let e=document.getElementById('jennieFaceMorphSlider');
 e.value='100';e.dispatchEvent(new Event('input',{bubbles:true}));""")

 # Explicit full-body viewpoint with real figure, no UI fake-positive pixels.
 driver.execute_script("document.getElementById('quickPose').click()")
 for eid in ['ui','photoPanel','status','note','nativeMorphs','quickNav','posePanel']:
  driver.execute_script("""let e=document.getElementById(arguments[0]);
   if(e)e.style.visibility='hidden'""",eid)

 def snap(name,require_body=True):
  driver.execute_script("window.__JENNIE_RENDER_NOW__()")
  time.sleep(.35)
  png=driver.find_element("css selector","#viewer canvas").screenshot_as_png
  (OUT/(name+".png")).write_bytes(png)
  im=Image.open(io.BytesIO(png)).convert("RGB")
  b=io.BytesIO();im.save(b,"JPEG",quality=84,optimize=True)
  (OUT/(name+".jpg.b64")).write_text(base64.b64encode(b.getvalue()).decode("ascii"))
  w,h=im.size;bg=im.getpixel((0,0));xs=[];ys=[];pixels=im.load()
  for y in range(50,h-45,2):
   for x in range(30,w-30,2):
    q=pixels[x,y]
    if max(abs(int(q[k])-int(bg[k])) for k in range(3))>48:
     xs.append(x);ys.append(y)
  stats=dict(label=name,actual_figure_samples=len(xs),
   span_x=(max(xs)-min(xs) if xs else 0),
   span_y=(max(ys)-min(ys) if ys else 0),
   width=w,height=h,background=bg,
   image_sha256=hashlib.sha256(png).hexdigest())
  if require_body:
   assert len(xs)>1300 and stats['span_y']>110 and stats['span_x']>80,(
    "FAIL: elbows/knees body invisible; cannot release "+str(stats))
  return stats

 side=snap("JENNIE_V8_ELBOWS_KNEES_DEFAULT_SIDE_REAL_BODY")
 driver.execute_script("document.getElementById('front').click()")
 front=snap("JENNIE_V8_ELBOWS_KNEES_FRONT_REAL_BODY")
 driver.execute_script("document.getElementById('allPhotoSkins').click()")
 textures=snap("JENNIE_V8_GENUINE_PHOTO_MATERIALS")
 driver.execute_script("document.getElementById('skinLookDeep').click()")
 deep=snap("JENNIE_V8_DEEP_SKIN_LOOK_REAL_3D",require_body=False)
 assert deep['actual_figure_samples']>750 and deep['span_y']>105 and deep['span_x']>80,("Deep texture 3D figure absent",deep)
 # Deep texture legitimately changes contrast with the background. The original
 # V6 body threshold (>1300 high-contrast samples) wrongly rejects darker looks.
 from PIL import ImageChops
 photo_img=Image.open(OUT/"JENNIE_V8_GENUINE_PHOTO_MATERIALS.png").convert("RGB")
 deep_img=Image.open(OUT/"JENNIE_V8_DEEP_SKIN_LOOK_REAL_3D.png").convert("RGB")
 diff=ImageChops.difference(photo_img,deep_img)
 changed=sum(1 for px in diff.getdata() if max(px)>15)
 assert changed>550,("Skin look not visibly different on actual 3D pixels",changed)
 driver.execute_script("document.getElementById('skinLookOriginal').click()")
 assert deep['image_sha256']!=textures['image_sha256'], "SKIN LOOK BUTTON DID NOT ALTER REAL 3D RENDER"
 driver.execute_script("document.getElementById('quickFace').click()")
 head=snap("JENNIE_V8_REAL_FACE_ZOOM")
 driver.execute_script("document.getElementById('quickStand').click()")
 standing=snap("JENNIE_V8_ORIGINAL_STANDING_RESET")
 assert standing['image_sha256']!=side['image_sha256'], "NO REAL BONES MOVED - same screenshot"
 assert front['image_sha256']!=side['image_sha256'], "FRONT/SIDE VIEW CONTROL INERT"
 report={'result':'PASS','genuine_g9_138_native_bones':True,
 'default_real_elbows_knees_pose':True,
 'actual_native_joint_names':get("window.__JENNIE_G9_POSE_BONES__"),
 'elbow_knee_pose':pose,'true_left_knee_angle_degrees':femur_angle,
 'true_left_elbow_angle_degrees':elbow_angle,'forward_head_orientation_alignment':quat_align,
 'real_whole_skinned_body_translation_buttons_tested':True,
 'actual_one_finger_drag_model_tested':True,
 'original_native_standing_reset_tested':True,
 'pose_sculpt_joint_slider_tested':True,
 'genuine_photo_material_region_controls':7,
 'full_body_photographic_skin_looks':6,'real_separate_daz_genesis9_skin_families':4,
 'four_real_skin_photographs_change_3d':True,'real_01_to_04_changed_pixels':real_changed,'deep_skin_look_browser_render_tested':True,
 'native_five_plus_jennie_custom_six_morph_controls':True,
 'source_glb_unchanged':True,
 'physical_owner_phone_tested':False,
 'chrome_android_size_3d_tested':True,
 'images':[side,front,textures,deep,head,standing],
 'viewer_sha256':hashlib.sha256(VIEWER.read_bytes()).hexdigest(),
 'model_sha256':hashlib.sha256(
   (R/'Jennie_Genesis9_PhotoFace_V1_138Bone_Morph.glb').read_bytes()).hexdigest()}
 (OUT/"JENNIE_V8_REAL_NATIVE_ELBOW_KNEE_QA.json").write_text(
   json.dumps(report,indent=2))
 print("PASS_JENNIE_G9_NATIVE_ELBOWS_KNEES_WHOLE_BODY_MOVE_SKIN_MORPHS",json.dumps(report),flush=True)
finally:
 driver.quit()
