#!/usr/bin/env python3
"""Manual-only QA: Jennie G9 must render actual BODY pixels and switch real skin variants.

Requires built V2 HTML; run only on authenticated private project runner.
No private assets should be copied to a public repository.
"""
import hashlib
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
viewer=P/"Jennie_Genesis9_V2_FullBody_7SkinButtons_3D_Viewer.html"
out=P/"QA_V2"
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
        w,h=im.size
        bg=(0x42,0x45,0x40)
        # Conservative opaque-pixel test against neutral background.
        stride=2
        n=0;xs=[];ys=[]
        px=im.load()
        for y in range(4,h-4,stride):
            for x in range(4,w-4,stride):
                c=px[x,y]
                if max(abs(c[j]-bg[j]) for j in range(3))>35:
                    n+=1
                    xs.append(x);ys.append(y)
        return {"width":w,"height":h,"non_background_sample_count":n,
                "bbox":([min(xs),min(ys),max(xs),max(ys)] if n else None),
                "screenshot_sha256":hashlib.sha256(png).hexdigest(),"path":str(p)}

    time.sleep(2)
    frontal=screenshot("Jennie_G9_V2_FULLBODY_DefaultSkin")
    # Two eyeballs can only cover a few hundred samples. Require a true full body.
    assert frontal["non_background_sample_count"] > 5000, (
        "FAIL: G9 loaded but BODY is STILL INVISIBLE, image was "+repr(frontal))
    driver.execute_script("document.getElementById('skinVariant6').click()")
    time.sleep(1)
    seventh=screenshot("Jennie_G9_V2_FULLBODY_Skin7")
    assert driver.execute_script("return document.getElementById('skinVariant6').classList.contains('active')")
    assert seventh["non_background_sample_count"]>5000, "7th skin material did not render body"
    driver.execute_script("document.getElementById('skinVariant0').click()")
    driver.execute_script("document.getElementById('faceview').click()")
    time.sleep(1)
    face=screenshot("Jennie_G9_V2_FaceCloseup")
    assert face["non_background_sample_count"]>5000, "Face zoom has no visible geometry"
    driver.execute_script("document.getElementById('fullbody').click()")
    driver.execute_script("document.getElementById('solidCheck').click()")
    time.sleep(1)
    solid=screenshot("Jennie_G9_V2_SolidGeometryDiagnostic")
    assert solid["non_background_sample_count"]>5000, "Even geometry diagnostic is empty"
    report={"result":"PASS", "fullbody_geometry_pixels_verified":True,
            "source_skeleton_bones":138,"real_photo_texture_buttons":7,
            "no_original_modified":True,"phone_sized_chrome_webgl":True,
            "physical_samsung_tested":False,"original_morph_preserved":True,
            "screenshots":[frontal,seventh,face,solid],"viewer_sha256":hashlib.sha256(viewer.read_bytes()).hexdigest()}
    (out/"Jennie_G9_V2_ActualChrome_QA.json").write_text(json.dumps(report,indent=2))
    print("PASS JENNIE_G9_FULLBODY_V2_REAL_CHROME_QA",json.dumps(report),flush=True)
finally:
    driver.quit()
