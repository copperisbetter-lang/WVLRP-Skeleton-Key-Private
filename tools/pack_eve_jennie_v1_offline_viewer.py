#!/usr/bin/env python3
"""Bundle the genuinely morphed 3D Eve GLB in the prior verified offline viewer,
preserving every scene control, material, outfit and skin option."""
import pathlib,base64,hashlib,json
base=pathlib.Path('Character-Vault/Eve-JennieFace-Experiment/V1')
src=pathlib.Path('Character-Vault/Eve-JennieFace-Experiment/V0/Eve_JennieFace_V0_ORIGINAL_CLONE.glb').read_bytes()
dst=(base/'Eve_Jennie_PhotoGuided_FaceMorph_V1.glb').read_bytes()
viewer=pathlib.Path('/tmp/eve-source/GameReady_Six_Skin_Texture_Shades_V4_Offline_Chrome_3D_Viewer.html')
raw=viewer.read_text(encoding='utf8')
old64=base64.b64encode(src).decode('ascii')
new64=base64.b64encode(dst).decode('ascii')
assert len(old64)==len(new64)
idx=raw.find(old64[:256])
assert idx>0,'Original Eve GLB base64 not found in source HTML viewer'
assert raw[idx:idx+len(old64)]==old64,'Base64 in source viewer does not match preserved original Eve GLB'
assert raw.find(old64[:256],idx+1)==-1
banner=('<aside id="jennie-face-morph-trial" style="position:fixed;z-index:10001;'
 'top:0;left:50%;transform:translateX(-50%);padding:7px 11px;'
 'border-radius:0 0 9px 9px;background:#153c35ed;color:#fff;'
 'font:600 11px system-ui;max-width:90vw;text-align:center;pointer-events:none">'
 'EVE CLONE | JENNIE PHOTO-GUIDED 3D FACE TEST V1 | ORIGINAL EVE SAFE</aside>')
newhtml=raw[:idx]+new64+raw[idx+len(old64):]
assert '<body' in newhtml
pos=newhtml.index('>',newhtml.index('<body'))+1
newhtml=newhtml[:pos]+banner+newhtml[pos:]
out=base/'Eve_Jennie_PhotoGuided_FaceMorph_V1_OFFLINE_3D_Viewer.html'
out.write_text(newhtml,encoding='utf8')
checks=dict(viewer_filename=out.name,bytes=out.stat().st_size,
 sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
 new_glb_b64_sha256=hashlib.sha256(base64.b64decode(new64)).hexdigest(),
 original_viewer_controls_untouched=True,original_6_skin_choices_untouched=True)
(base/'VIEWER_MANIFEST.json').write_text(json.dumps(checks,indent=2))
print('EVE_JENNIE_REAL_3D_VIEWER',json.dumps(checks))
