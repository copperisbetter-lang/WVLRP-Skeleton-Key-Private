#!/usr/bin/env python3
"""Actual color-corrected Stage3 lowered Dad scan G9, embedded offline touch viewer.
No model edits. Avoid old intrusive mobile overlay and oversized button UI.
"""
from pathlib import Path
import base64,hashlib,json,re

SRC=Path('/tmp/dad-g9-stage3-viewer-input')
DST=Path('/tmp/dad-g9-stage3-viewer-output')
MODEL=SRC/'Dad_G9_Stage3_Lowered_18mm_Working.glb'
TEMPLATE=SRC/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
MODEL_SHA='9915d7b11032fb6f733f0e8e43eaaa1eb2fe96f18f8b72615baf0b0ac8919981'
TEMPLATE_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
FILENAME='Dad_G9_Stage3_Lowered_18mm_3D_Viewer.html'
PATTERN=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
def sha(data):return hashlib.sha256(data).hexdigest()

model=MODEL.read_bytes();source=TEMPLATE.read_bytes()
assert sha(model)==MODEL_SHA and len(model)==14066300 and model[:4]==b'glTF','Unexpected actual Stage3 GLB'
assert sha(source)==TEMPLATE_SHA,'Unrecognized working viewer'
html=source.decode('utf-8')
m=re.search(PATTERN,html,re.S)
assert m,'Embedded GLB script missing'
html=html[:m.start(2)]+base64.b64encode(model).decode('ascii')+html[m.end(2):]
html,n1=re.subn(r'<title>.*?</title>',
 '<title>Dad / Genesis 9 - lowered 18mm - real rotatable 3D</title>',html,count=1,flags=re.S|re.I)
html,n2=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>',
 '<h1>DAD + GENESIS 9 - LOWERED 18 MM</h1>',html,count=1,flags=re.S|re.I)
assert n1==1 and n2==1
# Compact controls on phone; no fixed text panel obstructing model and buttons.
mobile_css="""
<style id="dad-stage3-mobile-clean">
@media (max-width:760px) {
 h1 {font-size:19px !important;line-height:1.18 !important;margin:8px 10px !important}
 button {height:auto !important;min-height:38px !important;padding:7px 8px !important;
         font-size:13px !important;line-height:1.15 !important}
}
</style>
"""
k=html.lower().rfind('</body>')
assert k>=0
html=html[:k]+mobile_css+html[k:]
check=re.search(PATTERN,html,re.S)
assert check and base64.b64decode(''.join(check.group(2).split()),validate=True)==model
assert html.count('id="glbData"')==1
assert 'id="dad-note"' not in html,'Obstructive overlay inadvertently left active'
DST.mkdir(parents=True,exist_ok=True)
p=DST/FILENAME;p.write_text(html,encoding='utf-8')
qa={
 'stage':'Stage3 18mm-down original Dad head and shoulders aligned to native 138-bone DAZ G9',
 'model':MODEL.name,'model_source_private_release':'dad-g9-lowered-18mm-43641845219',
 'source_glb_sha256':MODEL_SHA,'source_glb_size_bytes':len(model),
 'exact_embedded_glb_reverified':True,
 'original_model_geometry_changed_by_viewer':False,'vertical_lowering_m':-.018,
 'view_html_file':FILENAME,'viewer_sha256':sha(p.read_bytes()),'viewer_bytes':p.stat().st_size,
 'mobile_overlay_removed':True,'mobile_button_css_compact':True,
 'stage3_original_face_and_shoulders_preserved':True,
 'actual_samsung_user_approval':False,
 'clothing_and_motion_pending':True,
 'chrome_webgl_orbit_verified':False
}
(DST/'Dad_G9_Stage3_3D_Viewer_QA.json').write_text(json.dumps(qa,indent=2))
print('DAD_G9_STAGE3_VIEWER_EMBEDDED_EXACT_LOWERED_MODEL',json.dumps(qa),flush=True)
