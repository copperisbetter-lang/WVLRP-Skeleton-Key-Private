"""Real private offline 3D phone viewer of exact Stage4 provisional model."""
from pathlib import Path
import hashlib,base64,json,re
SRC=Path('/tmp/dad-stage4-viewer-input')
OUT=Path('/tmp/dad-stage4-viewer-output');OUT.mkdir(parents=True,exist_ok=True)
model=SRC/'Dad_G9_Stage4_ShirtFit_PROVISIONAL.glb'
template=SRC/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
model_bytes=model.read_bytes()
template_bytes=template.read_bytes()
def sha(b): return hashlib.sha256(b).hexdigest()
MODEL_SHA='be90f30d11cb280924d8e39fc856d404f4c0aa90a07cd333b363aab222c4d1b7'
TEMPLATE_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
assert sha(model_bytes)==MODEL_SHA and len(model_bytes)==14440700 and model_bytes[:4]==b'glTF'
assert sha(template_bytes)==TEMPLATE_SHA
html=template_bytes.decode('utf-8')
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pat,html,re.S)
assert m
html=html[:m.start(2)]+base64.b64encode(model_bytes).decode('ascii')+html[m.end(2):]
html,n=re.subn(r'<title>.*?</title>',
  '<title>Dad Stage4 / 3D physical shirt fitting TEST</title>',html,count=1,flags=re.S|re.I)
assert n==1
html,n=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>',
  '<h1>DAD — STAGE 4 SHIRT FIT TEST (NOT FINAL)</h1>',html,count=1,flags=re.S|re.I)
assert n==1
css="""<style id="dad-stage4-mobile">
@media(max-width:760px){h1{font-size:17px!important;margin:7px!important}
button{height:auto!important;min-height:38px!important;padding:6px 7px!important;font-size:12px!important}}
</style>"""
pos=html.lower().rfind('</body>');assert pos>0
html=html[:pos]+css+html[pos:]
assert 'id="dad-note"' not in html
check=re.search(pat,html,re.S);assert check
assert sha(base64.b64decode(''.join(check.group(2).split())))==MODEL_SHA
p=OUT/'Dad_G9_Stage4_ShirtFit_PROVISIONAL_3D_Viewer.html'
p.write_text(html,encoding='utf-8')
qa={'actual_3d_stage4_glb_sha256':MODEL_SHA,'embedded_glb_exact':True,
    'stage':'Provisional physical short-sleeved shirt shell on original Dad + Genesis9 body',
    'status':'UNAPPROVED; collar/placket/seam/clipping/animation pending',
    'viewer_sha256':sha(p.read_bytes()),'viewer_size':p.stat().st_size,
    'geometry_modified_by_viewer':False,'chrome_test':False,
    'owner_samsung_test':False}
(OUT/'Dad_G9_Stage4_Viewer_QA.json').write_text(json.dumps(qa,indent=2))
print('REAL_STAGE4_GLB_EXACT_IN_PRIVATE_VIEWER',json.dumps(qa),flush=True)
