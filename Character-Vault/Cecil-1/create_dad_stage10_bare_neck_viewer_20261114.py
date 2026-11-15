"""Self-contained ACTUAL 3D offline viewer for genuine skinned naked Stage10 GLB.
Embed exactly verified GLB bytes, never fake with photos. Remove old unrelated
Yan/Jennie footer labels. This is a seam-only QA TRIAL, not finished repair.
"""
from pathlib import Path
import re,base64,hashlib,json
SRC=Path('/tmp/dad-stage10-fast-viewer')
OUT=Path('/tmp/dad-stage10-viewer-out');OUT.mkdir(parents=True,exist_ok=True)
model=SRC/'Dad_Stage10_Bare_Neck_Clean_Transition_CANDIDATE.glb'
template=SRC/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
M_SHA='ba30581ecd6f96ac96ea29999eaa1d9b49382c895e4d5fddbb6e88673e87fbb7'
T_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
mb=model.read_bytes();tb=template.read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(mb)==M_SHA and len(mb)==14475252 and mb[:4]==b'glTF'
assert sha(tb)==T_SHA
html=tb.decode('utf-8')
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pat,html,re.S)
assert m
html=html[:m.start(2)]+base64.b64encode(mb).decode('ascii')+html[m.end(2):]
html,n=re.subn(r'<title>.*?</title>','<title>Dad - Stage10 measured naked neck transition</title>',html,count=1,flags=re.S|re.I);assert n
html,n=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>',
 '<h1>DAD - STAGE 10 BARE NECK TRANSITION (SEAM QA)</h1>',html,count=1,flags=re.S|re.I);assert n
# The old template included a completely unrelated feminine model's footer.
css="""<style id="dad-stage10-mobile">
@media(max-width:760px){h1{font-size:17px!important;margin:8px!important}
button{height:auto!important;min-height:38px!important;padding:6px 7px!important;font-size:13px!important}}
</style>"""
insert=html.lower().rfind('</body>');assert insert>0
html=html[:insert]+css+html[insert:]
# Safe *DOM-only* cleanup. Never regex over original minified JavaScript.
dom_clean = """<script id="dad-stage10-footer-clean">
(function() {
  function tidy() {
    for (const el of document.querySelectorAll('p,small,span,footer,div')) {
      if (el.children.length) continue;
      const s = el.textContent || '';
      if (/Jennie V5|Yan V8|First Genesis 8|CLEAN GENESIS 9 MASCULINE BASE/i.test(s)) {
        el.textContent = 'Dad Stage 9: bare neck and shoulder seam inspection. No shirt. Not final.';
      }
    }
  }
  document.addEventListener('DOMContentLoaded', function() {
    tidy();
    new MutationObserver(tidy).observe(document.body, {childList:true,characterData:true,subtree:true});
  });
})();
</script>"""
idx=html.lower().rfind('</body>')
html=html[:idx]+dom_clean+html[idx:]
check=re.search(pat,html,re.S);assert check
assert sha(base64.b64decode(''.join(check.group(2).split())))==M_SHA
p=OUT/'Dad_Stage10_Natural_Neck_Seam_Check_3D_Viewer.html'
p.write_text(html,encoding='utf-8')
qa={'viewer':p.name,'source_GLTF_sha256':M_SHA,'embedded_actual_skinned_3D_GLB':True,
 'shirt_present':False,'watertight_joint_claim':False,
 'face_and_beard_unmodified':True,'source_label_cleaned':True,
 'owner_samsung_test':False,'chrome_webgl_test':False,
 'viewer_sha256':sha(p.read_bytes()),'viewer_bytes':p.stat().st_size}
(OUT/'Dad_Stage10_Bare_Neck_Viewer_QA.json').write_text(json.dumps(qa,indent=2))
print('TRUE_PRIVATE_STAGE10_ACTUAL_GLB_VIEWER',json.dumps(qa),flush=True)
