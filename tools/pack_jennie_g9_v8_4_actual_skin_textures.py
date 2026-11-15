#!/usr/bin/env python3
"""Bundle true rigged Genesis 9, real Jennie uploaded reference and Three into a single HTML viewer."""
from pathlib import Path
import base64,hashlib,json,io,re,zipfile
OUT=Path('Character-Vault/Jennie-Gen9/PhotoFace-V1')
model=OUT/'Jennie_Genesis9_PhotoFace_V1_138Bone_Morph.glb'
jpg1=Path('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Closeup_Original_20261111.jpg')
jpg2=Path('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Portrait_Capture_Original_20261111.jpg')
report=json.loads((OUT/'MORPH_REPORT.json').read_text())
assert hashlib.sha256(model.read_bytes()).hexdigest()==report['new_sha256']
assert hashlib.sha256(jpg1.read_bytes()).hexdigest()==report['owner_reference_photo_sha256']
assert hashlib.sha256(jpg2.read_bytes()).hexdigest()==report['owner_second_reference_photo_sha256']
bundle=Path('/tmp/jennie_gen9_viewer_bundle.js').read_text()
# Actual archived four distinct DAZ feminine G9 skin families, not six tone filters.
skin_backup=Path('/tmp/Yan_V1-V9_Rebuildable_Models_Viewers_2026-11-10.zip')
with zipfile.ZipFile(skin_backup) as outer:
    nested=[x.filename for x in outer.infolist() if x.filename.lower().endswith('.zip')
            and ('skin' in x.filename.lower() or 'v5' in x.filename.lower())]
    assert nested,'Archived DAZ source has no photographic skin maps'
    inventories=[]
    for zipname in nested:
        with zipfile.ZipFile(io.BytesIO(outer.read(zipname))) as inner:
            inventories.append((zipname,[(p.filename,inner.read(p)) for p in inner.infolist()
                if not p.is_dir() and re.search(r'\.(?:jpe?g|png)
assert 'JENNIE_G9_REAL_MODEL_LOADED' in bundle
model_b64=base64.b64encode(model.read_bytes()).decode('ascii')
image1='data:image/jpeg;base64,'+base64.b64encode(jpg1.read_bytes()).decode('ascii')
image2='data:image/jpeg;base64,'+base64.b64encode(jpg2.read_bytes()).decode('ascii')
html=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="copyright" content="Copyright 2026 WVLRP / The Wild in original contributions only; DAZ and other third-party rights retained.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Jennie Genesis 9 V8 — Genuine DAZ feminine 01-04 skin texture maps plus color tones</title>
<style>
*{box-sizing:border-box}
html,body{width:100%;height:100%;margin:0;overflow:hidden;font:14px system-ui;background:#323732;color:#f8faf5}
#viewer{position:fixed;inset:0;z-index:0;touch-action:none} #viewer canvas{touch-action:none!important;user-select:none;-webkit-user-select:none}
#ui{position:fixed;z-index:10;top:env(safe-area-inset-top);left:6px;right:6px;display:flex;gap:6px;flex-wrap:wrap;max-width:calc(100vw - 12px);pointer-events:none}
#head{background:#153a32dd;padding:8px 10px;border-radius:8px;max-width:min(460px,65vw);line-height:1.35}
#head b{display:block;font-size:13px}
#head small{display:block;font-size:11px;color:#d6e6da}
#controlDrawer{pointer-events:auto;margin-top:5px;border:1px solid #97c8b4;border-radius:9px;background:#16342cdd;width:max-content;max-width:calc(100vw - 12px)}
#controlDrawer>summary{cursor:pointer;padding:11px 12px;min-height:42px;font:700 12px system-ui;color:#f7ffe9;touch-action:manipulation}
#controls{display:flex;align-items:center;gap:5px;flex-wrap:wrap;width:min(370px,calc(100vw - 15px));max-height:63vh;overflow-y:auto;pointer-events:auto;background:#16342cc9;padding:8px;border-radius:8px}
button{background:#265448e9;color:#fff;border:1px solid #a4cdbb;border-radius:7px;padding:8px 9px;font:600 11px system-ui;cursor:pointer;touch-action:manipulation}
button.active{background:#e3eecb;color:#214a39}
#mix{width:130px;accent-color:#a9dbce}
#mixText{font-size:11px;min-width:28px}
#photoPanel{position:fixed;z-index:5;right:6px;top:calc(7px + env(safe-area-inset-top));width:min(28vw,182px);max-height:46vh;display:flex;flex-direction:column;align-items:center;gap:2px}
#reference{max-height:39vh;width:100%;object-fit:contain;background:#141b18;border:2px solid #8ebdab;border-radius:7px}
#photo{width:100%;padding:5px 3px;background:#254a42dd;font-size:10px}
#status{position:fixed;z-index:10;left:7px;bottom:calc(7px + env(safe-area-inset-bottom));max-width:92vw;background:#132e29dd;padding:7px 10px;border-radius:8px;font-size:11px}
#note{position:fixed;z-index:10;right:7px;bottom:calc(7px + env(safe-area-inset-bottom));font-size:10px;color:#ddeddc;background:#132e29b7;padding:7px;border-radius:7px}
@media(max-width:470px){
  #head{max-width:66vw;font-size:11px}
  #controls{max-width:72vw}
  button{font-size:10px;padding:7px}
  #mix{width:100px}
  #reference{max-height:26vh}
  #note{display:none}
}
</style>
</head><body>
<div id="viewer" aria-label="Full-body skinned 3D model viewer, with original texture selection"></div>
<div id="ui">
 <div id="head"><b>JENNIE · GENESIS 9</b>
 <small>**REAL ELBOWS + KNEES** · Drag entire model · Face/Body camera · 6 morphs</small></div>
 <details id="controlDrawer"><summary>VIEW · ORIGINAL PHOTO MAPS · MORPHS</summary>
 <div id="controls">
   <button id="before">GENESIS 9 ORIGINAL</button>
   <button id="after" class="active">JENNIE MORPH</button>
   <input id="mix" aria-label="Jennie 3D face morph strength" type="range" min="0" max="100" value="100">
   <span id="mixText">100%</span>
   <button id="front">FRONT</button>
   <button id="three">3/4</button>
   <button id="side">SIDE</button>
   <button id="hair">HAIR (IF PRESENT)</button>
 </div>
</details>
</div>
<div id="photoPanel"><img id="reference" alt="Original owner-uploaded photograph of Jennie's face" src="__PHOTO_1__">
<button id="photo">SWITCH ORIGINAL PHOTO</button></div>
<div id="status" role="status">Loading real DAZ Genesis 9 skinned character…</div>
<div id="note">ELBOWS / KNEES default · DRAG MODEL moves character · Camera orbit and two-finger pan</div>
<script>
window.__JENNIE_G9_MODEL_DATA__=__MODEL64__;
window.__JENNIE_G9_4_SKIN_TEXTURES__=__SKINFAMILIESJSON__;
window.__JENNIE_G9_PHOTO_1__=__PHOTO1JSON__;
window.__JENNIE_G9_PHOTO_2__=__PHOTO2JSON__;
</script><script>__BUNDLE__</script></body></html>'''
html=html.replace('__MODEL64__',json.dumps(model_b64))
html=html.replace('__SKINFAMILIESJSON__',json.dumps(skinsets,separators=(',',':')))
html=html.replace('__PHOTO_1__',image1).replace('__PHOTO1JSON__',json.dumps(image1)).replace('__PHOTO2JSON__',json.dumps(image2))
html=html.replace('__BUNDLE__',bundle)
assert 'JENNIE_PHOTO_FACE_V1' in html
assert len(html)>len(model_b64)
target=OUT/'Jennie_Genesis9_V8_Feminine_4ActualSkinTextures_6Tones_FullBody_ElbowsKnees.html'
target.write_text(html)
v={
 'kind':'Actual DAZ Genesis 9 rigged custom morph 3D; NOT AI-generated picture',
 'viewer_filename':target.name,
 'model_filename':model.name,'model_sha256':report['new_sha256'],
 'viewer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
 'viewer_size':target.stat().st_size,
 'original_photo1_sha256':report['owner_reference_photo_sha256'],
 'original_photo2_sha256':report['owner_second_reference_photo_sha256'],
 'head_only':False,'original_model_preserved':True,
 'skin_texture_families':['Original Jennie','Genesis9 Feminine 01','Genesis9 Feminine 02','Genesis9 Feminine 03','Genesis9 Feminine 04'],
 'skin_texture_source_maps':skin_manifest,
 'four_separate_original_pbr_photo_skin_sets':True,
 'full_body_default':True,'texture_variant_buttons':6,'full_body_photographic_tone_looks':True,'skin_look_photo_uv_source_preserved':True,'original_part_material_map_controls':7,'all_body_parts_visible':True,'native_morph_sliders':5,'custom_jennie_face_morph_slider':True,'clipping_disabled':True,
 'android_touch_zoom_to_cursor':True,'two_finger_pan':True,'face_focus_button':True,'direct_quick_morph_panel':True,
 'native_elbows_knees_pose_default':True,'original_native_138_joints':True,
 'entire_model_drag_and_move_controls':True,'knee_and_elbow_pose_adjustment':True,
 'standing_rest_pose_reset':True,'source_glb_unchanged':True,
 'adjustable_morph_slider':True,'original_gen9_vs_jennie_toggle':True,
 'ThreeJS_bundled':True,'visual_QA_passed':False
}
(OUT/'VIEWER_V8_NATIVE_G9_4_SKIN_TEXTURE_MANIFEST.json').write_text(json.dumps(v,indent=2))
print('JENNIE_V8_REAL_G9_TEXTURE_VIEWER_PACKED',json.dumps(v))
,p.filename,re.I)]))
available={}
for source,images in inventories:
    for name,data in images:
        match=re.search(r'G9Feminine(0[1-4])_(Head|Legs|Arms|Body|Nails)_(D|NM|R)_100[1-5]\.(?:jpg|jpeg|png)
assert 'JENNIE_G9_REAL_MODEL_LOADED' in bundle
model_b64=base64.b64encode(model.read_bytes()).decode('ascii')
image1='data:image/jpeg;base64,'+base64.b64encode(jpg1.read_bytes()).decode('ascii')
image2='data:image/jpeg;base64,'+base64.b64encode(jpg2.read_bytes()).decode('ascii')
html=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="copyright" content="Copyright 2026 WVLRP / The Wild in original contributions only; DAZ and other third-party rights retained.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Jennie Genesis 9 V7 — Full-body skin texture options, elbows and knees</title>
<style>
*{box-sizing:border-box}
html,body{width:100%;height:100%;margin:0;overflow:hidden;font:14px system-ui;background:#323732;color:#f8faf5}
#viewer{position:fixed;inset:0;z-index:0;touch-action:none} #viewer canvas{touch-action:none!important;user-select:none;-webkit-user-select:none}
#ui{position:fixed;z-index:10;top:env(safe-area-inset-top);left:6px;right:6px;display:flex;gap:6px;flex-wrap:wrap;max-width:calc(100vw - 12px);pointer-events:none}
#head{background:#153a32dd;padding:8px 10px;border-radius:8px;max-width:min(460px,65vw);line-height:1.35}
#head b{display:block;font-size:13px}
#head small{display:block;font-size:11px;color:#d6e6da}
#controlDrawer{pointer-events:auto;margin-top:5px;border:1px solid #97c8b4;border-radius:9px;background:#16342cdd;width:max-content;max-width:calc(100vw - 12px)}
#controlDrawer>summary{cursor:pointer;padding:11px 12px;min-height:42px;font:700 12px system-ui;color:#f7ffe9;touch-action:manipulation}
#controls{display:flex;align-items:center;gap:5px;flex-wrap:wrap;width:min(370px,calc(100vw - 15px));max-height:63vh;overflow-y:auto;pointer-events:auto;background:#16342cc9;padding:8px;border-radius:8px}
button{background:#265448e9;color:#fff;border:1px solid #a4cdbb;border-radius:7px;padding:8px 9px;font:600 11px system-ui;cursor:pointer;touch-action:manipulation}
button.active{background:#e3eecb;color:#214a39}
#mix{width:130px;accent-color:#a9dbce}
#mixText{font-size:11px;min-width:28px}
#photoPanel{position:fixed;z-index:5;right:6px;top:calc(7px + env(safe-area-inset-top));width:min(28vw,182px);max-height:46vh;display:flex;flex-direction:column;align-items:center;gap:2px}
#reference{max-height:39vh;width:100%;object-fit:contain;background:#141b18;border:2px solid #8ebdab;border-radius:7px}
#photo{width:100%;padding:5px 3px;background:#254a42dd;font-size:10px}
#status{position:fixed;z-index:10;left:7px;bottom:calc(7px + env(safe-area-inset-bottom));max-width:92vw;background:#132e29dd;padding:7px 10px;border-radius:8px;font-size:11px}
#note{position:fixed;z-index:10;right:7px;bottom:calc(7px + env(safe-area-inset-bottom));font-size:10px;color:#ddeddc;background:#132e29b7;padding:7px;border-radius:7px}
@media(max-width:470px){
  #head{max-width:66vw;font-size:11px}
  #controls{max-width:72vw}
  button{font-size:10px;padding:7px}
  #mix{width:100px}
  #reference{max-height:26vh}
  #note{display:none}
}
</style>
</head><body>
<div id="viewer" aria-label="Full-body skinned 3D model viewer, with original texture selection"></div>
<div id="ui">
 <div id="head"><b>JENNIE · GENESIS 9</b>
 <small>**REAL ELBOWS + KNEES** · Drag entire model · Face/Body camera · 6 morphs</small></div>
 <details id="controlDrawer"><summary>VIEW · ORIGINAL PHOTO MAPS · MORPHS</summary>
 <div id="controls">
   <button id="before">GENESIS 9 ORIGINAL</button>
   <button id="after" class="active">JENNIE MORPH</button>
   <input id="mix" aria-label="Jennie 3D face morph strength" type="range" min="0" max="100" value="100">
   <span id="mixText">100%</span>
   <button id="front">FRONT</button>
   <button id="three">3/4</button>
   <button id="side">SIDE</button>
   <button id="hair">HAIR (IF PRESENT)</button>
 </div>
</details>
</div>
<div id="photoPanel"><img id="reference" alt="Original owner-uploaded photograph of Jennie's face" src="__PHOTO_1__">
<button id="photo">SWITCH ORIGINAL PHOTO</button></div>
<div id="status" role="status">Loading real DAZ Genesis 9 skinned character…</div>
<div id="note">ELBOWS / KNEES default · DRAG MODEL moves character · Camera orbit and two-finger pan</div>
<script>
window.__JENNIE_G9_MODEL_DATA__=__MODEL64__;
window.__JENNIE_G9_PHOTO_1__=__PHOTO1JSON__;
window.__JENNIE_G9_PHOTO_2__=__PHOTO2JSON__;
</script><script>__BUNDLE__</script></body></html>'''
html=html.replace('__MODEL64__',json.dumps(model_b64))
html=html.replace('__PHOTO_1__',image1).replace('__PHOTO1JSON__',json.dumps(image1)).replace('__PHOTO2JSON__',json.dumps(image2))
html=html.replace('__BUNDLE__',bundle)
assert 'JENNIE_PHOTO_FACE_V1' in html
assert len(html)>len(model_b64)
target=OUT/'Jennie_Genesis9_V7_FullBody_6SkinLooks_ElbowsKnees_Move_6Morphs_Viewer.html'
target.write_text(html)
v={
 'kind':'Actual DAZ Genesis 9 rigged custom morph 3D; NOT AI-generated picture',
 'viewer_filename':target.name,
 'model_filename':model.name,'model_sha256':report['new_sha256'],
 'viewer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
 'viewer_size':target.stat().st_size,
 'original_photo1_sha256':report['owner_reference_photo_sha256'],
 'original_photo2_sha256':report['owner_second_reference_photo_sha256'],
 'head_only':False,'original_model_preserved':True,
 'full_body_default':True,'texture_variant_buttons':6,'full_body_photographic_tone_looks':True,'skin_look_photo_uv_source_preserved':True,'original_part_material_map_controls':7,'all_body_parts_visible':True,'native_morph_sliders':5,'custom_jennie_face_morph_slider':True,'clipping_disabled':True,
 'android_touch_zoom_to_cursor':True,'two_finger_pan':True,'face_focus_button':True,'direct_quick_morph_panel':True,
 'native_elbows_knees_pose_default':True,'original_native_138_joints':True,
 'entire_model_drag_and_move_controls':True,'knee_and_elbow_pose_adjustment':True,
 'standing_rest_pose_reset':True,'source_glb_unchanged':True,
 'adjustable_morph_slider':True,'original_gen9_vs_jennie_toggle':True,
 'ThreeJS_bundled':True,'visual_QA_passed':False
}
(OUT/'VIEWER_V7_NATIVE_ELBOW_KNEE_MANIFEST.json').write_text(json.dumps(v,indent=2))
print('JENNIE_REAL_G9_VIEWER_PACKED',json.dumps(v))
,name,re.I)
        if not match:continue
        family,region,channel=match.groups()
        family=family.zfill(2)
        region=region.capitalize()
        ext='png' if name.lower().endswith('.png') else 'jpeg'
        available[(family,region,channel.upper())]=('data:image/'+ext+';base64,'+base64.b64encode(data).decode('ascii'), source, name, len(data))
skinsets={}
skin_manifest={}
for family in ['01','02','03','04']:
    skinsets[family]={};skin_manifest[family]={}
    for region in ['Head','Body','Legs','Arms','Nails']:
        found={}; manifest={}
        for channel in ['D','NM','R']:
            rec=available.get((family,region,channel))
            if rec:
                found[channel]=rec[0]
                manifest[channel]={'source_archive':rec[1],'original_filename':rec[2],'bytes':rec[3]}
        if not found.get('D'):
            raise RuntimeError(f'Missing ORIGINAL DAZ Genesis9 Feminine {family} {region} D; archives: {[x[0] for x in inventories]}, available: {list(available)[:40]}')
        skinsets[family][region]=found;skin_manifest[family][region]=manifest
assert len(skinsets)==4 and all(len(z)==5 for z in skinsets.values())
assert len({hashlib.sha256(available[(f,'Head','D')][0].encode()).hexdigest() for f in skinsets})==4
print('JENNIE_V8_INDEPENDENT_DAZ_SKINS',json.dumps({f:{r:list(d) for r,d in regions.items()} for f,regions in skinsets.items()}),flush=True)

assert 'JENNIE_G9_REAL_MODEL_LOADED' in bundle
model_b64=base64.b64encode(model.read_bytes()).decode('ascii')
image1='data:image/jpeg;base64,'+base64.b64encode(jpg1.read_bytes()).decode('ascii')
image2='data:image/jpeg;base64,'+base64.b64encode(jpg2.read_bytes()).decode('ascii')
html=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="copyright" content="Copyright 2026 WVLRP / The Wild in original contributions only; DAZ and other third-party rights retained.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Jennie Genesis 9 V7 — Full-body skin texture options, elbows and knees</title>
<style>
*{box-sizing:border-box}
html,body{width:100%;height:100%;margin:0;overflow:hidden;font:14px system-ui;background:#323732;color:#f8faf5}
#viewer{position:fixed;inset:0;z-index:0;touch-action:none} #viewer canvas{touch-action:none!important;user-select:none;-webkit-user-select:none}
#ui{position:fixed;z-index:10;top:env(safe-area-inset-top);left:6px;right:6px;display:flex;gap:6px;flex-wrap:wrap;max-width:calc(100vw - 12px);pointer-events:none}
#head{background:#153a32dd;padding:8px 10px;border-radius:8px;max-width:min(460px,65vw);line-height:1.35}
#head b{display:block;font-size:13px}
#head small{display:block;font-size:11px;color:#d6e6da}
#controlDrawer{pointer-events:auto;margin-top:5px;border:1px solid #97c8b4;border-radius:9px;background:#16342cdd;width:max-content;max-width:calc(100vw - 12px)}
#controlDrawer>summary{cursor:pointer;padding:11px 12px;min-height:42px;font:700 12px system-ui;color:#f7ffe9;touch-action:manipulation}
#controls{display:flex;align-items:center;gap:5px;flex-wrap:wrap;width:min(370px,calc(100vw - 15px));max-height:63vh;overflow-y:auto;pointer-events:auto;background:#16342cc9;padding:8px;border-radius:8px}
button{background:#265448e9;color:#fff;border:1px solid #a4cdbb;border-radius:7px;padding:8px 9px;font:600 11px system-ui;cursor:pointer;touch-action:manipulation}
button.active{background:#e3eecb;color:#214a39}
#mix{width:130px;accent-color:#a9dbce}
#mixText{font-size:11px;min-width:28px}
#photoPanel{position:fixed;z-index:5;right:6px;top:calc(7px + env(safe-area-inset-top));width:min(28vw,182px);max-height:46vh;display:flex;flex-direction:column;align-items:center;gap:2px}
#reference{max-height:39vh;width:100%;object-fit:contain;background:#141b18;border:2px solid #8ebdab;border-radius:7px}
#photo{width:100%;padding:5px 3px;background:#254a42dd;font-size:10px}
#status{position:fixed;z-index:10;left:7px;bottom:calc(7px + env(safe-area-inset-bottom));max-width:92vw;background:#132e29dd;padding:7px 10px;border-radius:8px;font-size:11px}
#note{position:fixed;z-index:10;right:7px;bottom:calc(7px + env(safe-area-inset-bottom));font-size:10px;color:#ddeddc;background:#132e29b7;padding:7px;border-radius:7px}
@media(max-width:470px){
  #head{max-width:66vw;font-size:11px}
  #controls{max-width:72vw}
  button{font-size:10px;padding:7px}
  #mix{width:100px}
  #reference{max-height:26vh}
  #note{display:none}
}
</style>
</head><body>
<div id="viewer" aria-label="Full-body skinned 3D model viewer, with original texture selection"></div>
<div id="ui">
 <div id="head"><b>JENNIE · GENESIS 9</b>
 <small>**REAL ELBOWS + KNEES** · Drag entire model · Face/Body camera · 6 morphs</small></div>
 <details id="controlDrawer"><summary>VIEW · ORIGINAL PHOTO MAPS · MORPHS</summary>
 <div id="controls">
   <button id="before">GENESIS 9 ORIGINAL</button>
   <button id="after" class="active">JENNIE MORPH</button>
   <input id="mix" aria-label="Jennie 3D face morph strength" type="range" min="0" max="100" value="100">
   <span id="mixText">100%</span>
   <button id="front">FRONT</button>
   <button id="three">3/4</button>
   <button id="side">SIDE</button>
   <button id="hair">HAIR (IF PRESENT)</button>
 </div>
</details>
</div>
<div id="photoPanel"><img id="reference" alt="Original owner-uploaded photograph of Jennie's face" src="__PHOTO_1__">
<button id="photo">SWITCH ORIGINAL PHOTO</button></div>
<div id="status" role="status">Loading real DAZ Genesis 9 skinned character…</div>
<div id="note">ELBOWS / KNEES default · DRAG MODEL moves character · Camera orbit and two-finger pan</div>
<script>
window.__JENNIE_G9_MODEL_DATA__=__MODEL64__;
window.__JENNIE_G9_PHOTO_1__=__PHOTO1JSON__;
window.__JENNIE_G9_PHOTO_2__=__PHOTO2JSON__;
</script><script>__BUNDLE__</script></body></html>'''
html=html.replace('__MODEL64__',json.dumps(model_b64))
html=html.replace('__PHOTO_1__',image1).replace('__PHOTO1JSON__',json.dumps(image1)).replace('__PHOTO2JSON__',json.dumps(image2))
html=html.replace('__BUNDLE__',bundle)
assert 'JENNIE_PHOTO_FACE_V1' in html
assert len(html)>len(model_b64)
target=OUT/'Jennie_Genesis9_V7_FullBody_6SkinLooks_ElbowsKnees_Move_6Morphs_Viewer.html'
target.write_text(html)
v={
 'kind':'Actual DAZ Genesis 9 rigged custom morph 3D; NOT AI-generated picture',
 'viewer_filename':target.name,
 'model_filename':model.name,'model_sha256':report['new_sha256'],
 'viewer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
 'viewer_size':target.stat().st_size,
 'original_photo1_sha256':report['owner_reference_photo_sha256'],
 'original_photo2_sha256':report['owner_second_reference_photo_sha256'],
 'head_only':False,'original_model_preserved':True,
 'full_body_default':True,'texture_variant_buttons':6,'full_body_photographic_tone_looks':True,'skin_look_photo_uv_source_preserved':True,'original_part_material_map_controls':7,'all_body_parts_visible':True,'native_morph_sliders':5,'custom_jennie_face_morph_slider':True,'clipping_disabled':True,
 'android_touch_zoom_to_cursor':True,'two_finger_pan':True,'face_focus_button':True,'direct_quick_morph_panel':True,
 'native_elbows_knees_pose_default':True,'original_native_138_joints':True,
 'entire_model_drag_and_move_controls':True,'knee_and_elbow_pose_adjustment':True,
 'standing_rest_pose_reset':True,'source_glb_unchanged':True,
 'adjustable_morph_slider':True,'original_gen9_vs_jennie_toggle':True,
 'ThreeJS_bundled':True,'visual_QA_passed':False
}
(OUT/'VIEWER_V7_NATIVE_ELBOW_KNEE_MANIFEST.json').write_text(json.dumps(v,indent=2))
print('JENNIE_REAL_G9_VIEWER_PACKED',json.dumps(v))
