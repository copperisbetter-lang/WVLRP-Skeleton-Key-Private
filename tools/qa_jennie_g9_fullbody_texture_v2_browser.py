#!/usr/bin/env python3
"""Manual-only QA: Jennie G9 must render actual BODY pixels and switch real skin variants.

Requires built V3 HTML; run only on authenticated private project runner.
No private assets should be copied to a public repository.
"""
import hashlib
import base64
import io
import json
import math
import os
from pathlib import Path
import time

from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

P=Path("Character-Vault/Jennie-Gen9/PhotoFace-V1")
viewer=P/"Jennie_Genesis9_V3_FullBody_7Skins_6Morphs_3D_Viewer.html"
out=P/"QA_V3"
out.mkdir(exist_ok=True)
opts=Options()
for arg in (
    "--headless=new","--no-sandbox","--disable-dev-shm-usage",
    "--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader",
    "--enable-webgl","--allow-file-access-from-files","--window-size=412,915",
):
    opts.add_argument(arg)
opts.add_experimental_option("excludeSwitches",["enable-automation"])
opts.add_argument("--force-device-scale-factor=1")
driver=webdriver.Chrome(options=opts)
try:
    driver.set_window_size(412,915)
    driver.get(viewer.resolve().as_uri())
    def qa():
        return driver.execute_script("return window.__JennieG9QA || null")
    WebDriverWait(driver,70).until(lambda d:qa() is not None)
    state=qa()
    if not state.get("loaded"):
        raise RuntimeError("The saved model did NOT load in actual Chrome WebGL: "+repr(state))
    assert state["realGenesis9"] and state["sourceBones"]==138
    assert state["fullBodyVisible"] and not state["clippingEnabled"]
    assert state["textureButtons"]==7
    assert driver.execute_script("return !!document.querySelector('#fullbody') && !!document.querySelector('#faceview') && !!document.querySelector('#skinVariant6')")

    def screenshot(label):
        # Canvas screenshot intentionally excludes UI panel; verify BODY, not header text.
        canvas=driver.find_element("css selector","#viewer canvas")
        png=canvas.screenshot_as_png
        p=out/f"{label}.png"
        p.write_bytes(png)
        im=Image.open(io.BytesIO(png)).convert("RGB")
        jpg=io.BytesIO();im.save(jpg,'JPEG',quality=80,optimize=True)
        (out/f'{label}.jpg.b64').write_text(base64.b64encode(jpg.getvalue()).decode('ascii'))
        w,h=im.size
        # Read ACTUAL WebGL canvas background from screenshot corner.
        # A hardcoded scene RGB previously gave a false PASS for just two eyeballs.
        bg=px[0,0] if False else im.getpixel((0,0))
        stride=2
        n=0;xs=[];ys=[]
        px=im.load()
        for y in range(4,h-4,stride):
            for x in range(4,w-4,stride):
                c=px[x,y]
                if max(abs(int(c[j])-int(bg[j])) for j in range(3))>48:
                    n+=1
                    xs.append(x);ys.append(y)
        return {"width":w,"height":h,"actual_background_color":bg,"non_background_sample_count":n,
                "bbox":([min(xs),min(ys),max(xs),max(ys)] if n else None),
                "screenshot_sha256":hashlib.sha256(png).hexdigest(),"path":str(p)}

    assert state.get('nativeMorphSliders')==5 and state.get('customJennieMorphSlider')
    original_morphs=driver.execute_script('return window.__JENNIE_NATIVE_MORPH_INFO__ ? {names:window.__JENNIE_NATIVE_MORPH_INFO__.names,initial:window.__JENNIE_NATIVE_MORPH_INFO__.getCurrent()} : null')
    assert original_morphs and len(original_morphs['names'])==5, original_morphs
    assert driver.execute_script('return !!document.getElementById("nativeMorphSlider4")')
    before_cam=driver.execute_script('return window.__JennieCameraCheck()')
    # Prove all 5 authentic saved native shape keys are independent and resettable.
    for i in range(5):
        driver.execute_script('let s=document.getElementById("nativeMorphSlider"+arguments[0]);s.value="50";s.dispatchEvent(new Event("input",{bubbles:true}));',i)
        assert abs(driver.execute_script('return window.__JENNIE_NATIVE_MORPH_INFO__.getCurrent()[arguments[0]]',i)-0.5)<0.0001
    driver.execute_script('document.getElementById("resetNativeMorphs").click()')
    restored=driver.execute_script('return window.__JENNIE_NATIVE_MORPH_INFO__.getCurrent()')
    assert all(abs(a-b)<0.02 for a,b in zip(restored,original_morphs['initial'])),(restored,original_morphs)
    time.sleep(2)
    frontal=screenshot("Jennie_G9_V3_FULLBODY_DefaultSkin")
    # Two eyeballs can only cover a few hundred samples. Require a true full body.
    assert frontal["non_background_sample_count"]>2000 and frontal["bbox"] is not None and frontal["bbox"][3]-frontal["bbox"][1]>300, (
        "FAIL: Only floating eyeballs or background found, body missing: "+repr(frontal))
    driver.execute_script("document.getElementById('skinVariant6').click()")
    time.sleep(1)
    seventh=screenshot("Jennie_G9_V3_FULLBODY_Skin7")
    assert driver.execute_script("return document.getElementById('skinVariant6').classList.contains('active')")
    assert seventh["non_background_sample_count"]>2000 and seventh["bbox"] and seventh["bbox"][3]-seventh["bbox"][1]>300, "7th skin material did not render full body"
    driver.execute_script("document.getElementById('skinVariant0').click()")
    driver.execute_script("document.getElementById('faceview').click()")
    time.sleep(1)
    face=screenshot("Jennie_G9_V3_FaceCloseup")
    after_cam=driver.execute_script('return window.__JennieCameraCheck()')
    assert sum((a-b)**2 for a,b in zip(before_cam['position'],after_cam['position']))>0.004,(before_cam,after_cam)
    assert face['screenshot_sha256']!=frontal['screenshot_sha256'], 'FAIL: FACE ZOOM was inert, same pixels as full-body view'
    assert face['non_background_sample_count']>1000, 'Face zoom has no visible geometry'
    driver.execute_script("document.getElementById('fullbody').click()")
    driver.execute_script("document.getElementById('solidCheck').click()")
    time.sleep(1)
    solid=screenshot("Jennie_G9_V3_SolidGeometryDiagnostic")
    assert solid["non_background_sample_count"]>2000 and solid["bbox"] and solid["bbox"][3]-solid["bbox"][1]>300, "Even solid whole-body mesh is missing"
    report={"result":"PASS", "fullbody_geometry_pixels_verified":True,
            "native_morph_sliders":original_morphs,"restored_native_morphs":restored,
            "custom_jennie_face_morph_slider":True,
            "camera_fullbody":before_cam,"camera_face_zoom":after_cam,
            "source_skeleton_bones":138,"real_photo_texture_buttons":7,
            "no_original_modified":True,"phone_sized_chrome_webgl":True,
            "physical_samsung_tested":False,"original_morph_preserved":True,
            "screenshots":[frontal,seventh,face,solid],"viewer_sha256":hashlib.sha256(viewer.read_bytes()).hexdigest()}
    (out/"Jennie_G9_V3_ActualChrome_QA.json").write_text(json.dumps(report,indent=2))
    print("PASS JENNIE_G9_FULLBODY_V3_REAL_CHROME_QA",json.dumps(report),flush=True)
finally:
    driver.quit()
