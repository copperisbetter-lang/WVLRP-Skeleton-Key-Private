#!/usr/bin/env python3
"""Real Chrome phone-sized screenshots and numeric G9 mesh/material diagnostics.
Never claim a visually correct body without viewing stored screenshots.
All generated debug data stays PRIVATE.
"""
from pathlib import Path
import time, json, io, base64, hashlib
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

p=Path("Character-Vault/Jennie-Gen9/PhotoFace-V1")
viewer=p/"Jennie_Genesis9_V3_FullBody_7Skins_6Morphs_3D_Viewer.html"
out=p/"QA_V3"
out.mkdir(exist_ok=True)
opts=Options()
for a in ("--headless=new","--no-sandbox","--disable-dev-shm-usage",
          "--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader",
          "--enable-webgl","--allow-file-access-from-files","--window-size=412,915",
          "--force-device-scale-factor=1"):
    opts.add_argument(a)
driver=webdriver.Chrome(options=opts)
result={"viewer":str(viewer),"screenshots":[],"console":[]}
try:
    driver.set_window_size(412,915)
    driver.get(viewer.resolve().as_uri())
    WebDriverWait(driver,80).until(lambda d:d.execute_script("return window.__JennieG9QA||null") is not None)
    result["qa_state"]=driver.execute_script("return window.__JennieG9QA")
    result["debug"]=driver.execute_script("return window.__JENNIE_G9_DEBUG__ ? window.__JENNIE_G9_DEBUG__() : null")
    def capture(label):
        time.sleep(0.9)
        png=driver.find_element("css selector","#viewer canvas").screenshot_as_png
        im=Image.open(io.BytesIO(png)).convert("RGB")
        jpg=io.BytesIO();im.save(jpg,format="JPEG",quality=78,optimize=True)
        (out/(label+".jpg.b64")).write_text(base64.b64encode(jpg.getvalue()).decode("ascii"))
        px=im.load();w,h=im.size
        bg=px[0,0]
        match=[]
        for y in range(4,h-4,3):
            for x in range(4,w-4,3):
                c=px[x,y]
                if max(abs(int(c[i])-int(bg[i])) for i in range(3))>50:
                    match.append((x,y))
        b=[min(x for x,y in match), min(y for x,y in match),
           max(x for x,y in match), max(y for x,y in match)] if match else None
        result["screenshots"].append({"label":label,"width":w,"height":h,
            "actual_corner_rgb":bg,"body_pixel_candidates":len(match),
            "detection_bbox":b,"jpg_b64_file":str(out/(label+".jpg.b64")),
            "jpg_sha256":hashlib.sha256(jpg.getvalue()).hexdigest()})
    capture("V3_default")
    for idx in (1,3,6):
        driver.execute_script("document.getElementById('skinVariant'+arguments[0]).click()",idx)
        capture("V3_skin"+str(idx+1))
    driver.execute_script("document.getElementById('solidCheck').click()")
    capture("V3_solid_debug")
    driver.execute_script("document.getElementById('skinVariant0').click();document.getElementById('faceview').click()")
    capture("V3_face")
    result["after_face_camera"]=driver.execute_script("return window.__JennieCameraCheck()")
except Exception as e:
    result["error"]=repr(e)
    print("JENNIE_DIAGNOSTIC_ERROR",repr(e),flush=True)
finally:
    (out/"V3_ACTUAL_VISUAL_DIAGNOSTICS.json").write_text(json.dumps(result,indent=2))
    print("JENNIE_G9_V3_ACTUAL_VISUAL_DIAGNOSTICS",json.dumps(result)[:25000],flush=True)
    driver.quit()
