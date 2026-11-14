#!/usr/bin/env python3
"""Build standalone touch/orbit HTML embedding the EXACT Stage2 3D GLB.
Private artifact only; original DAZ model/scan unchanged.
"""
from pathlib import Path
import base64,hashlib,json,re
SRC=Path('/tmp/dad-g9-viewer-input')
DST=Path('/tmp/dad-g9-viewer-output')
MODEL=SRC/'Dad_G9_Original_Shoulders_HeadReplacement_Working.glb'
TEMPLATE=SRC/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
MODEL_SHA='fc1de59927ff2031dc63a06656897b1e669465106906692bb289e24013d15493'
TEMPLATE_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
FILENAME='Dad_G9_Stage2_Rotatable_3D_Viewer.html'
PATTERN=r'(<script id="glbData" type="application/octet-stream">\\s*)([A-Za-z0-9+/=\\r\\n]+?)(\\s*</script>)'
def sha(x):return hashlib.sha256(x).hexdigest()
model=MODEL.read_bytes();source=TEMPLATE.read_bytes()
assert sha(model)==MODEL_SHA and len(model)==14066300 and model[:4]==b'glTF'
assert sha(source)==TEMPLATE_SHA
html=source.decode('utf-8')
m=re.search(PATTERN,html,re.S)
assert m,'No embedded original GLB present'
html=html[:m.start(2)]+base64.b64encode(model).decode('ascii')+html[m.end(2):]
html,n1=re.subn(r'<title>.*?</title>','<title>Dad + Genesis 9 - Stage 2 Actual 3D Review</title>',html,count=1,flags=re.S|re.I)
html,n2=re.subn(r'<h1(?:\\s[^>]*)?>.*?</h1>','<h1>DAD + GENESIS 9 - REAL STAGE 2 3D</h1>',html,count=1,flags=re.S|re.I)
assert n1==1 and n2==1
overlay="""
<style>
#dad-note{position:fixed;left:8px;bottom:8px;z-index:120;max-width:min(390px,calc(100vw - 16px));
background:rgba(10,17,28,.87);color:#f4f6f8;font:12px/1.4 system-ui,sans-serif;
border:1px solid #6e849a;border-radius:10px;padding:8px 10px;pointer-events:none}
#dad-note strong{color:#cceaf7}
</style>
<div id="dad-note"><strong>Dad - actual saved Genesis 9 Stage 2</strong>
<div>Drag to rotate · pinch to zoom · use Face / Body view controls</div>
<div>Original head and shoulders preserved. Real scan lower-edge seam still visible.
Not yet clothed or animation approved.</div></div>
"""
k=html.lower().rfind('</body>')
assert k>=0
html=html[:k]+overlay+html[k:]
m2=re.search(PATTERN,html,re.S)
assert m2 and base64.b64decode(''.join(m2.group(2).split()),validate=True)==model
assert html.count('id="glbData"')==1
DST.mkdir(parents=True,exist_ok=True)
p=DST/FILENAME;p.write_text(html,encoding='utf-8')
qa={
 'model':MODEL.name,'source_private_release':'dad-g9-shoulders-stage2-43636305134',
 'original_glb_sha256':sha(model),'embedded_glb_byte_count':len(model),
 'self_contained_actual_3d_viewer':True,'exact_model_embedded':True,
 'viewer_name':FILENAME,'viewer_sha256':sha(p.read_bytes()),'viewer_bytes':p.stat().st_size,
 'model_geometry_rebuilt':False,'stage2_original_photo_color':True,
 'lower_original_scan_edge_visible':True,'shirt_and_neck_motion_pending':True,
 'mobile_samsung_test':False,'chrome_webgl_test':False,'owner_approval':False
}
(DST/'Dad_G9_Stage2_Viewer_QA.json').write_text(json.dumps(qa,indent=2))
print('DAD_G9_STAGE2_PRIVATE_3D_VIEWER_EMBEDDED_EXACT_GLB',json.dumps(qa),flush=True)
