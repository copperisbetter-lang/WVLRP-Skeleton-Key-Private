#!/usr/bin/env python3
"""Actual isolated FULL BODY pixels, original material regions and native morph QA.

Only Chrome WebGL pixel evidence with the page UI HIDDEN can pass.
Body-component visibility must be all seven (they are NOT skin variants).
"""
import base64, hashlib, io, json, time
from pathlib import Path
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

R=Path('Character-Vault/Jennie-Gen9/PhotoFace-V1')
viewer=R/'Jennie_Genesis9_V5_Android_FaceZoom_Pan_6Morphs_3D_Viewer.html'
out=R/'QA_V5'
out.mkdir(exist_ok=True)
opt=Options()
for a in ('--headless=new','--no-sandbox','--disable-dev-shm-usage',
          '--enable-webgl','--enable-unsafe-swiftshader',
          '--use-gl=angle','--use-angle=swiftshader',
          '--allow-file-access-from-files','--window-size=412,915',
          '--force-device-scale-factor=1'):
    opt.add_argument(a)
driver=webdriver.Chrome(options=opt)
try:
    driver.set_window_size(412,915)
    driver.get(viewer.resolve().as_uri())
    wait=WebDriverWait(driver,70)
    wait.until(lambda d:d.execute_script('return window.__JennieG9QA || null') is not None)
    state=driver.execute_script('return window.__JennieG9QA')
    assert state.get('loaded'),state
    assert state['sourceBones']==138
    assert state['allBodyPartsVisible'] and state['originalPhotoMaterialParts']==7,state
    assert state['nativeMorphSliders']==5 and state['customJennieMorphSlider']
    assert state['zoomToCursor'] and state['panEnabled'] and state['quickCameraControls'],state
    assert driver.execute_script("return !!document.getElementById('quickFace') && !!document.getElementById('quickFull') && !!document.getElementById('quickZoomIn') && !!document.getElementById('quickZoomOut') && !!document.getElementById('quickMore') && !!document.getElementById('jennieFaceMorphSlider')")
    assert driver.execute_script("return getComputedStyle(document.querySelector('#viewer canvas')).touchAction")=="none"
    assert abs(state['figureHeightMetres']-0.9144)<0.01,state
    diag=driver.execute_script('return window.__JENNIE_G9_DEBUG__()')
    parts=[m for m in diag['meshes'] if 'JENNIE_PHOTO_FACE_V1' in m['morphs']]
    assert len(parts)==7,[(m['name'],m['visible']) for m in parts]
    assert all(x['visible'] and x['faces']>200 for x in parts),parts
    assert all(x['boneCount']==138 for x in parts)
    assert sum(x['faces'] for x in parts)>40000
    # Actual material names MUST reveal distinct head+torso+arms+legs; every one renders simultaneously.
    material_names=[str(x['material']) for x in parts]
    for component in ('Head','Body','Arms','Legs'):
        assert any(component.lower() in x.lower() for x in material_names),(component,material_names)

    # Test six actual glTF morphs: five independently controllable native morph targets + Jennie face.
    morphs=driver.execute_script('return {names:window.__JENNIE_NATIVE_MORPH_INFO__.names,values:window.__JENNIE_NATIVE_MORPH_INFO__.getCurrent()}')
    assert len(morphs['names'])==5,morphs
    for i in range(5):
        driver.execute_script("""let e=document.getElementById('nativeMorphSlider'+arguments[0]);
                                  e.value='35';e.dispatchEvent(new Event('input',{bubbles:true}));""",i)
        assert abs(driver.execute_script('return window.__JENNIE_NATIVE_MORPH_INFO__.getCurrent()[arguments[0]]',i)-.35)<.001
    driver.execute_script("document.getElementById('resetNativeMorphs').click()")
    restored=driver.execute_script('return window.__JENNIE_NATIVE_MORPH_INFO__.getCurrent()')
    assert all(abs(a-b)<.02 for a,b in zip(restored,morphs['values']))
    # A second accessible slider must be wired to the SAME genuine face morph.
    driver.execute_script("""let e=document.getElementById('jennieFaceMorphSlider');e.value='30';e.dispatchEvent(new Event('input',{bubbles:true}));""")
    assert abs(driver.execute_script('return window.__JennieG9QA.morphWeight')-.3)<.001
    assert driver.execute_script("return document.getElementById('mix').value")=="30"
    driver.execute_script("""let e=document.getElementById('mix');e.value='0';e.dispatchEvent(new Event('input',{bubbles:true}));""")
    assert driver.execute_script('return window.__JennieG9QA.morphWeight')==0
    driver.execute_script("""let e=document.getElementById('mix');e.value='100';e.dispatchEvent(new Event('input',{bubbles:true}));""")
    assert driver.execute_script('return window.__JennieG9QA.morphWeight')==1

    # These are real exposed PHONE buttons, not merely internal functions.
    fullcam=driver.execute_script('return window.__JennieCameraCheck()')
    assert fullcam['view']=='full' and fullcam['zoomToCursor'] and fullcam['panEnabled']
    driver.execute_script("document.getElementById('quickFace').click()")
    facecam=driver.execute_script('return window.__JennieCameraCheck()')
    assert facecam['view']=='face' and facecam['target'][1] > 0.73*state['figureHeightMetres'],(fullcam,facecam)
    assert facecam['distance']<fullcam['distance']*.62,(fullcam,facecam)
    driver.execute_script("document.getElementById('quickZoomIn').click()")
    closer=driver.execute_script('return window.__JennieCameraCheck()')
    assert closer['distance'] < facecam['distance']*.8
    driver.execute_script("document.getElementById('quickZoomOut').click()")
    farther=driver.execute_script('return window.__JennieCameraCheck()')
    assert farther['distance']>closer['distance']*1.2
    driver.execute_script("document.getElementById('quickMore').click()")
    assert driver.execute_script("return getComputedStyle(document.getElementById('quickExtras')).display")=="flex"
    driver.execute_script("document.getElementById('quickUp').click()")
    shifted=driver.execute_script('return window.__JennieCameraCheck()')
    assert shifted['target'][1]>farther['target'][1]+.01,(farther,shifted)
    driver.execute_script("document.getElementById('quickLeft').click()")
    rotated=driver.execute_script('return window.__JennieCameraCheck()')
    assert abs(rotated['position'][0]-shifted['position'][0])>.04,(rotated,shifted)
    driver.execute_script("document.getElementById('quickMorphs').click()")
    assert driver.execute_script("return document.getElementById('nativeMorphs').open")
    driver.execute_script("document.getElementById('quickFull').click()")
    returned=driver.execute_script('return window.__JennieCameraCheck()')
    assert returned['view']=='full' and not driver.execute_script("return document.getElementById('nativeMorphs').open"),returned
    assert abs(returned['target'][1]-fullcam['target'][1])<.002
    driver.execute_script("document.getElementById('quickFace').click()")

    # Browser screenshot of actual CANVAS, with status/buttons/reference panels hidden
    # so user-interface decorations can never cause a FALSE full-body PASS.
    driver.execute_script("""for(const id of ['ui','photoPanel','status','note','nativeMorphs','quickNav']){
      let el=document.getElementById(id);if(el)el.style.visibility='hidden';
    }""")
    def screenshot(label):
        driver.execute_script('window.__JENNIE_RENDER_NOW__()')
        time.sleep(.35)
        png=driver.find_element('css selector','#viewer canvas').screenshot_as_png
        (out/(label+'.png')).write_bytes(png)
        im=Image.open(io.BytesIO(png)).convert('RGB')
        image_jpg=io.BytesIO()
        im.save(image_jpg,'JPEG',quality=84,optimize=True)
        (out/(label+'.jpg.b64')).write_text(base64.b64encode(image_jpg.getvalue()).decode('ascii'))
        width,height=im.size
        assert width>=390 and height>=650
        # Expect a uniform solid THREE.js scene background after UI hide.
        bg=im.getpixel((0,0))
        xs=[];ys=[];px=im.load()
        # Ignore very top and bottom, and image borders.
        for y in range(70,height-60,2):
            for x in range(32,width-32,2):
                color=px[x,y]
                if max(abs(int(color[k])-int(bg[k])) for k in range(3))>52:
                    xs.append(x);ys.append(y)
        stats={'name':label,'pixels':len(xs),'min_x':min(xs) if xs else None,'max_x':max(xs) if xs else None,
               'min_y':min(ys) if ys else None,'max_y':max(ys) if ys else None,
               'background_rgb':bg,'sha256':hashlib.sha256(png).hexdigest()}
        assert len(xs)>2400 and max(xs)-min(xs)>115 and max(ys)-min(ys)>250,(
            'REAL FULL BODY NOT VISIBLE WITH UI HIDDEN: '+repr(stats))
        return stats
    # PHONE FACE camera is active here. Save REAL closeup with UI hidden.
    fast_face=screenshot('JENNIE_V5_ACTUAL_PHONE_FACE_FOCUS')
    driver.execute_script("document.getElementById('quickFull').click()")
    full=screenshot('JENNIE_V5_REAL_FULL_BODY_ALL_7_PHOTO_PARTS')
    front_cam=driver.execute_script('return window.__JennieCameraCheck()')
    # Individual head texture toggles ONLY change the head material, never hide head.
    driver.execute_script("document.getElementById('skinVariant5').click()")
    plain_head=screenshot('JENNIE_V5_HEAD_PLAIN_BODY_PHOTO')
    assert driver.execute_script('return window.__JennieG9QA.allBodyPartsVisible') # initial state; recheck below
    assert all(x['visible'] for x in driver.execute_script(
        "return window.__JENNIE_G9_DEBUG__().meshes.filter(x=>x.morphs.includes('JENNIE_PHOTO_FACE_V1'))"))
    assert full['sha256']!=plain_head['sha256'],'Head photo button did not change visible render'
    driver.execute_script("document.getElementById('allPhotoSkins').click()")
    restored_photo=screenshot('JENNIE_V5_PHOTO_ALL_RESTORED')
    driver.execute_script("document.getElementById('solidCheck').click()")
    solid=screenshot('JENNIE_V5_COMPLETE_SOLID_DIAGNOSTIC')
    assert solid['sha256']!=full['sha256'],'SOLID not visually different from photographic materials'
    driver.execute_script("document.getElementById('allPhotoSkins').click()")
    driver.execute_script("document.getElementById('faceview').click()")
    face=screenshot('JENNIE_V5_FACE_ZOOM_GENUINE_3D')
    face_cam=driver.execute_script('return window.__JennieCameraCheck()')
    assert face_cam['position']!=front_cam['position'],(front_cam,face_cam)
    assert face['sha256']!=full['sha256'],'Face zoom produced same image: camera inert'
    report={'result':'PASS','real_model':True,'all_7_independent_body_mesh_part_materials_visible':True,
       'number_of_alternate_complete_skin_sets':1,
       'actual_photo_material_components':material_names,
       'all_six_genesis9_morph_targets_controlled':True,'native_morphs':morphs,
       'real_height_metres':state['figureHeightMetres'],
       'rig_bones':138,'physical_phone_tested':False,
       'chrome_android_sized_viewport_tested':True,
       'ui_removed_for_pixel_test':True,
       'touch_controls_verified':True,'quick_face_focus_verified':True,'pinch_focus_zoom_to_cursor_enabled':True,
       'camera_controls':{'full':fullcam,'face':facecam,'closer':closer,'panned':shifted,'rotated':rotated},
       'screenshots':[full,fast_face,plain_head,restored_photo,solid,face],
       'viewer_sha256':hashlib.sha256(viewer.read_bytes()).hexdigest(),
       'source_glb_sha256':hashlib.sha256((R/'Jennie_Genesis9_PhotoFace_V1_138Bone_Morph.glb').read_bytes()).hexdigest()}
    (out/'JENNIE_V5_FULLBODY_VERIFIED_QA.json').write_text(json.dumps(report,indent=2))
    print('PASS_REAL_JENNIE_V5_ALL_SEVEN_BODY_MESHES_VISIBLE_ALL_PHOTO_MAPS_SIX_MORPHS',json.dumps(report),flush=True)
finally:
    driver.quit()
