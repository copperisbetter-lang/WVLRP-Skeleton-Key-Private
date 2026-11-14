"""Build V9 offline rotatable HTML from EXACT corrected V9 GLB and trusted Cecil viewer."""
from pathlib import Path
import re, base64, json, hashlib
src=Path('/tmp/cecil-v9-input')
dst=Path('/tmp/cecil-v9-output')
model=(dst/'Cecil1_Dad_V9_HeadColorRestored.glb').read_bytes()
assert model[:4]==b'glTF'
template=(src/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html').read_bytes()
assert hashlib.sha256(template).hexdigest()=='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
html=template.decode('utf-8')
pattern=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pattern,html,re.S)
assert m
html=html[:m.start(2)]+base64.b64encode(model).decode('ascii')+html[m.end(2):]
html,c=re.subn(r'<title>.*?</title>','<title>Dad + Cecil 1 — V9 Correct Skin Color 3D</title>',html,count=1,flags=re.I|re.S)
assert c==1
html,c=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>', '<h1>CECIL 1 + DAD — V9 SKIN TEXTURE RESTORED</h1>', html,count=1,flags=re.I|re.S)
assert c==1
overlay="""<style>#cecil-headfit-review {position:fixed; z-index:120; left:9px; bottom:9px;
max-width:min(425px,calc(100vw - 18px));background:rgba(5,12,22,.85);color:white;
border:1px solid #667b8c;border-radius:9px;padding:8px 12px;font:12px/1.4 system-ui;
pointer-events:none;user-select:none}</style>
<div id="cecil-headfit-review"><strong>V9 — same actual Dad/Cecil 3D geometry, skin-color correction only</strong>
<div>Drag to rotate · pinch to zoom · two fingers to pan</div>
<div>Side/back neck shading remains pending owner review. Nothing sculpted.</div></div>"""
i=html.lower().rfind('</body>')
assert i>0
html=html[:i]+overlay+html[i:]
check=re.search(pattern,html,re.S)
assert check and base64.b64decode(''.join(check.group(2).split()),validate=True)==model
out=dst/'Cecil1_Dad_V9_HeadColor_Interactive_3D.html'
out.write_text(html)
qa=json.loads((dst/'Cecil1_Dad_V9_HeadColor_QA.json').read_text())
qa.update(viewer_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
          viewer_bytes=out.stat().st_size,actual_same_geometry_and_textures=True,
          browser_live_preview_checked=False)
(dst/'Cecil1_Dad_V9_HeadColor_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
print('V9_OFFLINE_VIEWER_PREPARED',out.stat().st_size,qa['viewer_sha256'],flush=True)
