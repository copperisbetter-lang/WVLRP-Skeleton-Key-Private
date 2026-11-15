"""Stage13 true shared G9 rig seam QA: 15 degree head yaw in real WebGL.
No files modified. Preserve closeup screenshots from existing actual model.
"""
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from PIL import Image
import base64,io,time,json
src=Path('/tmp/dad-stage13-headturn/Dad_Stage13_Bare_Seam_No_Patch_3D_Viewer.html')
out=Path('Character-Vault/Cecil-1/stage13-headturn-QA')
out.mkdir(parents=True,exist_ok=True)
opts=Options()
for flag in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--allow-file-access-from-files','--window-size=1120,1300'):
 opts.add_argument(flag)
d=webdriver.Chrome(options=opts)
try:
 d.get(src.as_uri())
 bones=[]
 for _ in range(35):
  bones=d.execute_script("""var s=window.__YAN_V6_SCENE;var a=[];if(s)s.traverse(o=>{if(o.isBone)a.push(o.name)});return a;""")
  if len(bones)>=120:break
  time.sleep(.5)
 assert len(bones)>=120,('G9 actual rig not available in real viewer',len(bones))
 print('STAGE13_ACTUAL_NECK_AND_HEAD_BONES',[b for b in bones if 'neck' in b.lower() or 'head' in b.lower()],flush=True)
 d.find_element(By.XPATH,"//button[normalize-space()='Face']").click()
 time.sleep(.5)
 def save(name):
  im=Image.open(io.BytesIO(d.find_element(By.TAG_NAME,'canvas').screenshot_as_png)).convert('RGB')
  p=out/(name+'.jpg');im.save(p,quality=91,optimize=True)
  (out/(name+'.jpg.b64')).write_text(base64.b64encode(p.read_bytes()).decode('ascii'))
  print('REAL_STAGE13_G9_NECK_ANIMATION_QA',name,p.stat().st_size,flush=True)
 def turn(angle):
  return d.execute_script("""var s=window.__YAN_V6_SCENE;
    var b=null;s.traverse(o=>{if(o.isBone&&o.name==='DAZ_G9_neck1')b=o});
    if(!b){return 'MISSING_NECK1'}
    b.rotation.y=arguments[0];b.updateMatrixWorld(true);s.updateMatrixWorld(true);
    return [b.name,b.rotation.y];""",angle)
 save('neutral_front')
 result=turn(.25)
 assert isinstance(result,list),result
 time.sleep(.55);save('neck_turn_right_14deg')
 result=turn(-.25)
 assert isinstance(result,list),result
 time.sleep(.55);save('neck_turn_left_14deg')
 result=turn(0.)
 # head-focus orbit to nape and test both directions on shared rig
 canvas=d.find_element(By.TAG_NAME,'canvas')
 for _ in range(4):
  ActionChains(d).move_to_element(canvas).click_and_hold().move_by_offset(-140,0).release().perform()
 time.sleep(.55);save('neutral_back')
 result=turn(.25);time.sleep(.55);save('neck_turn_right_back')
 result=turn(-.25);time.sleep(.55);save('neck_turn_left_back')
 turn(0)
 (out/'ACTUAL_G9_HEAD_TURN_QA.json').write_text(json.dumps({'source':'real exact Chrome Stage13 GLB',
 'native_bones':len(bones),'controlled_neck_bone':'DAZ_G9_neck1',
 'yaw_range_radians':[-.25,.25],'screenshots_saved':6,
 'automatic_image_rotation_smoke_test':True,'human_visual_motion_QA_passed':False,
 'watertight_body_seam':False,'owner_approval':False},indent=2))
finally:d.quit()
