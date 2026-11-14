"""Check GLB material attributes AND genuine Chrome canvas before/after color-only fix."""
import io,json,time
from pathlib import Path
from PIL import Image,ImageStat,ImageChops
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains

root=Path('/tmp/cecil-v9-output')
inputroot=Path('/tmp/cecil-v9-input')
opts=Options()
for flag in ['--headless=new','--no-sandbox','--disable-dev-shm-usage','--enable-webgl',
  '--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader',
  '--allow-file-access-from-files','--window-size=900,1050']:
 opts.add_argument(flag)
opts.set_capability('goog:loggingPrefs',{'browser':'ALL'})
d=webdriver.Chrome(options=opts)
def render(path,key):
 d.get(path.as_uri())
 deadline=time.monotonic()+70
 meshes=[]
 while time.monotonic()<deadline:
  meshes=d.execute_script("""var s=window.__YAN_V6_SCENE,a=[];
  if(s&&s.traverse)s.traverse(o=>{if(o.isMesh)a.push({
    name:o.name,meshColor:o.geometry.getAttribute('color')?.count||0,
    materialName:o.material?.name||'',hasMap:!!o.material?.map,
    vertexColors:!!o.material?.vertexColors
  })}); return a;""")
  if meshes:break
  time.sleep(0.6)
 assert meshes,"3D scene not initialized: "+str(d.get_log('browser')[-7:])
 face=[x for x in meshes if 'tripo' in x['materialName'].lower()]
 assert face,"missing original Dad scanned-head material: "+str(meshes)[:1400]
 try:
  facebutton=d.find_element(By.XPATH,"//button[normalize-space()='Face']")
  facebutton.click()
 except Exception as e:
  raise AssertionError("Could not select head closeup in actual UI: "+str(e))
 time.sleep(3)
 canvas=d.find_element(By.TAG_NAME,'canvas')
 screenshot=Image.open(io.BytesIO(canvas.screenshot_as_png)).convert('RGB')
 screenshot.save(root/(key+'.png'))
 print('ACTUAL_CHROME_VIEW',key,'meshes',json.dumps(meshes),'size',screenshot.size,flush=True)
 return screenshot,face
try:
 before,old_head=render(inputroot/'Cecil1_Dad_ContouredNeck_V8_Rotate_3D.html','V8_BLACK_HEAD')
 after,new_head=render(root/'Cecil1_Dad_V9_HeadColor_Interactive_3D.html','V9_RESTORED_HEAD')
 assert before.size==after.size,(before.size,after.size)
 assert any(m['vertexColors'] for m in old_head),'V8 browser did not use vertex coloring'
 assert all(not m['vertexColors'] for m in new_head),'Head vertex-color multiplication remains in V9'
 assert all(m['hasMap'] for m in new_head),'Original Dad photographic image not loaded in new viewer'
 w,h=after.size
 # Face-button camera frames head near canvas center; compare SAME canvas region.
 roi=(int(w*.25),int(h*.15),int(w*.75),int(h*.80))
 old=before.crop(roi)
 new=after.crop(roi)
 oldmean=sum(ImageStat.Stat(old).mean)/3
 newmean=sum(ImageStat.Stat(new).mean)/3
 difference=sum(ImageStat.Stat(ImageChops.difference(old,new)).mean)/3
 qa=json.loads((root/'Cecil1_Dad_V9_HeadColor_QA.json').read_text())
 qa.update(actualChromeWebGL=True,oldHeadHasVertexColors=True,
   newHeadHasVertexColors=False,newHeadHasOriginalBaseColorMap=True,
   oldFaceRegionBrightness=oldmean,newFaceRegionBrightness=newmean,
   faceRegionDifference=difference,faceCameraSelected=True,
   screenshots=['V8_BLACK_HEAD.png','V9_RESTORED_HEAD.png'])
 print('ACTUAL_V8_VS_V9_CHROME_FACE_COMPARE',json.dumps({
   'old_brightness':oldmean,'new_brightness':newmean,'change':difference}),flush=True)
 assert newmean>oldmean+12,('Corrected head did not render visibly brighter',oldmean,newmean)
 assert difference>16,('No meaningful head texture change observed',difference)
 ActionChains(d).move_to_element(d.find_element(By.TAG_NAME,'canvas')).click_and_hold().move_by_offset(60,20).release().perform()
 time.sleep(1.2)
 qa['browser_live_preview_checked']=True
 qa['actualFaceColorDifferenceChromeVerified']=True
 (root/'Cecil1_Dad_V9_HeadColor_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
finally:d.quit()
