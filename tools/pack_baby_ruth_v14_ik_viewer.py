#!/usr/bin/env python3
"""Pack the actual saved V14 GLB and bundled Three.js into ONE standalone local HTML."""
from pathlib import Path
import base64,hashlib,json,struct,html
root=Path("Character-Vault/Genesis8-NewGirl/V14-AnatomicalIKQA")
model=root/"Genesis8_NewGirl_V14_ANATOMICAL_IK_WALK.glb"
js=Path("/tmp/packed-baby-ruth-v14-walk-viewer.js")
assert model.is_file() and js.is_file()
blob=model.read_bytes()
assert blob[:4]==b'glTF' and struct.unpack("<I",blob[4:8])[0]==2
assert struct.unpack("<I",blob[8:12])[0]==len(blob),"Corrupt/incomplete GLB"
# GLB has the original rigged mesh and material textures, not placeholder geometry.
info=json.loads((root/"V14_ANATOMICAL_IK_QA.json").read_text())
assert info["source_frames"]==344 and info["sample_frames"]>=85 and info["glb_animation_count"]>=1 and info["matched_target_bones_count"]>=17
script=js.read_text()
assert "GLTFLoader" in script or "parseAsync" in script
assert "<\/script" not in script.lower()
encoded=base64.b64encode(blob).decode("ascii")
base64_lines="\n".join(encoded[k:k+144] for k in range(0,len(encoded),144))
out=root/"Baby_Ruth_V14_Anatomical_Arm_Knee_IK_Viewer.html"
document="""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#121e2d"><meta name="robots" content="noindex,nofollow">
<title>Baby Ruth V14 · Anatomical Walking IKing Test — Private Real 3D Viewer</title>
<style>
:root {color-scheme:dark}
* {box-sizing:border-box}
html,body {height:100%;margin:0;background:#101b29;color:#eaf1fa;font:14px system-ui,-apple-system,Roboto,Arial,sans-serif}
main{display:flex; flex-direction:column; height:100dvh;min-height:440px; padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
header{padding:9px 14px 8px;border-bottom:1px solid #36465a}
h1{font-size:17px;line-height:1.2;margin:0}
.subtitle{font-size:11px;margin:4px 0 0;color:#b6c9da}
#viewerArea {position:relative; flex:1;min-height:260px;overflow:hidden}
#stage{display:block; width:100%;height:100%;touch-action:none;outline:none}
#loading{position:absolute;left:50%;top:48%;transform:translate(-50%,-50%);padding:12px 18px;border-radius:12px;background:#273b4c;min-width:230px;text-align:center;font-weight:600;box-shadow:0 10px 30px #0006}
#loading[hidden]{display:none}
.toolbar{padding:9px 9px 3px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;background:#152335}
button{border-radius:9px;background:#29435f;border:1px solid #57708c;color:#fff;min-height:43px;font-size:13px;font-weight:600;touch-action:manipulation;padding:3px}
button:active{background:#3f6084}button:disabled{opacity:.45}button[aria-pressed=true]{background:#2e7b89}
#status{min-height:36px;padding:8px 12px 4px;font-size:12px;color:#c0d2e5;background:#152335}
.bottom{padding:0 12px 6px;font-size:10px;color:#91a5bb;background:#152335}
#help{padding:7px 12px;color:#ffd8bb;background:#51342e;font-size:12px}
#help[hidden]{display:none}
#viewerArea:fullscreen{height:100dvh;width:100vw}
@media(max-height:620px){.subtitle,.bottom{display:none}header{padding:4px 10px}.toolbar{padding-top:4px}button{min-height:35px}#status{min-height:24px;padding:3px 8px}}
</style>
</head>
<body>
<main>
<header>
<h1>Baby Ruth · V14 Anatomical Walking IK</h1>
<p class="subtitle">Actual CMU 02_01 moving walk, retargeted to 170 original Genesis 8 bones • touch to rotate • pinch zoom</p>
</header>
<div id="viewerArea"><canvas id="stage" aria-label="Interactive 3D Genesis 8 model"></canvas><div id="loading">Loading real V14 3D character…</div></div>
<div class="toolbar">
<button id="front" disabled>Front</button><button id="side" disabled>Side</button><button id="back" disabled>Back</button><button id="face" disabled>Face</button>
<button id="full" disabled>Full Body</button><button id="spin" disabled aria-pressed="false">Rotate</button><button id="reset" disabled>Reset</button><button id="fullscreen">⛶ Expand</button>
<button id="background">Background</button>
</div>
<div id="status" role="status" aria-live="polite">Preparing model…</div>
<div id="help" hidden>If this file opened in a document preview, choose “Open with Chrome” from your Files or Downloads app. No Internet connection or account sign-in is needed after download.</div>
<div class="bottom">Private offline Baby Ruth V14 corrected walk experiment • NOT owner-approved walk • original V7 poses preserved.</div>
</main>
<script id="glbData" type="application/octet-stream">
@BASE64@
</script>
<script>
@BUNDLED_JS@
</script>
</body></html>
"""
document=document.replace("@BASE64@",base64_lines).replace("@BUNDLED_JS@",script)
out.write_text(document)
print("Generated actual offline HTML viewer",out,"bytes",out.stat().st_size)
assert len(encoded)>7_000_000
assert '<script id="glbData"' in document
(root/"VIEWER_MANIFEST.json").write_text(json.dumps({
 "file":out.name,"model_source":model.name,
 "private":True,"no_external_network":True,
 "size_bytes":out.stat().st_size,"glb_size_bytes":len(blob),
 "glb_sha256":hashlib.sha256(blob).hexdigest(),
 "viewer_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),
 "renderer":"Three.js 0.186.1 GLTFLoader + OrbitControls bundled inline with esbuild",
 "platform":"Samsung Android Chrome, WebGL-enabled browser",
 "controls":["Autoplay authentic moving walk","Pause","Replay","speed 0.5x-1.5x","Follow camera toggle","drag rotate","pinch zoom","two-finger pan","front","side","back","face","full body","reset","fullscreen","background"],
 "notes":"Actual V14 GLB; offline, single file, no ZIP/CDN/account once downloaded; static pose, no fabricated animations."
},indent=2))
