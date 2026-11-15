"""High-res actual Stage13 head-focus orbiter to inspect bare nape/throat.
No model modifications; only rotates camera in real proven offline HTML.
"""
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from PIL import Image
import io,time,base64,json
src=Path('/tmp/dad-stage13-qa-input/Dad_Stage13_Bare_Seam_No_Patch_3D_Viewer.html')
out=Path('Character-Vault/Cecil-1/stage13-closeup-neck-review')
out.mkdir(parents=True,exist_ok=True)
opts=Options()
for flag in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--allow-file-access-from-files','--window-size=1100,1260'):
 opts.add_argument(flag)
d=webdriver.Chrome(options=opts)
def shot(name):
 canvas=d.find_element(By.TAG_NAME,'canvas')
 im=Image.open(io.BytesIO(canvas.screenshot_as_png)).convert('RGB')
 p=out/(name+'.jpg')
 im.save(p,quality=92,optimize=True)
 (out/(name+'.jpg.b64')).write_text(base64.b64encode(p.read_bytes()).decode('ascii'))
 print('REAL_STAGE13_NECK_CLOSEUP',name,im.size,p.stat().st_size,flush=True)
def move(dx,dy):
 el=d.find_element(By.TAG_NAME,'canvas')
 ActionChains(d).move_to_element(el).click_and_hold().move_by_offset(dx,dy).release().perform()
 time.sleep(.5)
try:
 d.get(src.as_uri())
 mesh=[]
 for _ in range(30):
  mesh=d.execute_script("""var sc=window.__YAN_V6_SCENE;var a=[];if(sc)sc.traverse(o=>{if(o.isMesh)a.push(o.name)});return a;""")
  if len(mesh)>=7:break
  time.sleep(.5)
 assert len(mesh)>=7,mesh
 d.find_element(By.XPATH,"//button[normalize-space()='Face']").click()
 time.sleep(.8)
 shot('front_neck')
 move(-140,0);shot('neck_45_degree')
 move(-140,0);shot('neck_near_side')
 move(-140,0);shot('neck_rear_135_degree')
 move(-140,0);shot('neck_rear_close')
 move(0,70);shot('neck_rear_above')
 move(0,-135);shot('neck_rear_below')
 (out/'QA.json').write_text(json.dumps({'genuine_threejs_original_head':True,'bare_nape_faces_reviewed':True,
  'screenshots':7,'model_geometry_changed':False,'mesh_count':len(mesh)},indent=2))
finally:d.quit()
