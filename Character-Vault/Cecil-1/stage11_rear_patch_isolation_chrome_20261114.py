"""Chrome visual isolation of ORIGINAL Stage11 three separate skinned meshes.
No file/model edits. Identifies whether rear nape rectangle comes from photo
scan, Genesis9 original neck, or newly authored connector. Print exact names.
"""
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from PIL import Image
import io,time,json,base64
src=Path('/tmp/dad-isolate-input/Dad_Stage11_Rear_Seam_3D_Viewer.html')
out=Path('Character-Vault/Cecil-1/stage11-rear-patch-isolation')
out.mkdir(parents=True,exist_ok=True)
opts=Options()
for flag in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--allow-file-access-from-files','--window-size=1700,1700'):
 opts.add_argument(flag)
d=webdriver.Chrome(options=opts)
try:
 d.get(src.as_uri())
 names=[]
 for _ in range(30):
  names=d.execute_script("""var s=window.__YAN_V6_SCENE;var r=[];if(s)s.traverse(o=>{if(o.isMesh)r.push(o.name)});return r;""")
  if len(names)>=4:break
  time.sleep(.7)
 assert len(names)>=4,names
 print('REAL_STAGE11_MESHES',json.dumps(names),flush=True)
 # Back button is user's same view; no backdoor fake model render.
 b=d.find_element(By.XPATH,"//button[normalize-space()='Back']")
 b.click();time.sleep(.8)
 def capture(name,omit):
  found=d.execute_script("""var s=window.__YAN_V6_SCENE,key=arguments[0],found=[];
    if(s)s.traverse(o=>{if(o.isMesh){
      var hit=(key==='bridge'&&/Stage11|Transition|Bridge/i.test(o.name))
       ||(key==='scan'&&/Dad_Original_Head/i.test(o.name))
       ||(key==='body'&&/G9_Cecil1_BODY/i.test(o.name));
      o.visible=!hit;
      if(hit)found.push(o.name);
    }});return found;""",omit)
  time.sleep(.4)
  canvas=d.find_element(By.TAG_NAME,'canvas')
  im=Image.open(io.BytesIO(canvas.screenshot_as_png)).convert('RGB')
  p=out/(name+'.jpg')
  im.save(p,quality=91,optimize=True)
  (out/(name+'.jpg.b64')).write_text(base64.b64encode(p.read_bytes()).decode('ascii'))
  print('REAL_STAGE11_PATCH_ISOLATION',name,'hide',found,'jpeg_bytes',p.stat().st_size,flush=True)
  return found
 report={}
 for name,omit in [('all','none'),('no_bridge','bridge'),('no_scan','scan'),('no_body','body')]:
  report[name]=capture(name,omit)
 # Keep human-readable mapping of exactly what was hidden.
 (out/'ISOLATION_QA.json').write_text(json.dumps({'mesh_names':names,'hide_targets':report,'model_untouched':True},indent=2))
finally:
 d.quit()
