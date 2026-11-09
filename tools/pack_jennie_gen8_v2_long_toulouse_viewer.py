#!/usr/bin/env python3
"""Pack actual textured Jennie G8 V2 GLB into offline standalone Chrome HTML."""
from pathlib import Path
import base64,hashlib,json,struct,html
root=Path("Character-Vault/Jennie-Gen8/V2-LongHair")
out_dir=Path("Character-Vault/Jennie-Gen8/V2-LongHair")
out_dir.mkdir(parents=True,exist_ok=True)
model=root/"Jennie_Genesis8_V2_LongHair_RIGGED.glb"
js=Path("/tmp/packed-gen8-viewer.js")
assert model.is_file() and js.is_file()
blob=model.read_bytes()
assert blob[:4]==b'glTF' and struct.unpack("<I",blob[4:8])[0]==2
assert struct.unpack("<I",blob[8:12])[0]==len(blob),"Corrupt/incomplete GLB"
# GLB has the original rigged mesh and material textures, not placeholder geometry.
info=json.loads((root/"BUILD_REPORT.json").read_text())
assert info["native_body_vertices"]==16556 and info["native_skeleton_bones"]==170 and info["genuine_toulouse_hair_vertices"]==35228 and bool(info["hair_morph"])
script=js.read_text()
assert "GLTFLoader" in script or "parseAsync" in script
assert "<\/script" not in script.lower()
encoded=base64.b64encode(blob).decode("ascii")
base64_lines="\n".join(encoded[k:k+144] for k in range(0,len(encoded),144))
out=out_dir/"Jennie_Genesis8_V2_LongHair_Chrome_Viewer.html"
document="""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#121e2d"><meta name="robots" content="noindex,nofollow">
<title>Jennie Genesis 8 - 3 ft 10 in V2 Longer Hair · Real Hair & Soft Adult Face — Private Real 3D Viewer</title>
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
.face-control{padding:4px 13px;display:flex;align-items:center;gap:10px;background:#152335;font-size:12px;color:#c1d2e5}
.face-control label{white-space:nowrap}
.face-control input{min-width:0;flex:1;accent-color:#75b6c7;touch-action:auto}
.face-control span{width:38px;text-align:right;font-variant-numeric:tabular-nums}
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
<h1>Jennie · Genesis 8 · V2 Long Hair Real Hair + Soft Face</h1>
<p class="subtitle">The actual 170-bone rigged Genesis 8 model • touch to rotate • pinch to zoom • drag with two fingers to move</p>
</header>
<div id="viewerArea"><canvas id="stage" aria-label="Interactive 3D Genesis 8 model"></canvas><div id="loading">Loading real DAZ hair and Jennie soft adult face…</div></div>
<div class="toolbar">
<button id="front" disabled>Front</button><button id="side" disabled>Side</button><button id="back" disabled>Back</button><button id="face" disabled>Face</button>
<button id="full" disabled>Full Body</button><button id="spin" disabled aria-pressed="false">Rotate</button><button id="reset" disabled>Reset</button><button id="fullscreen">⛶ Expand</button>
<button id="background">Background</button>
<button id="outfit" disabled aria-pressed="false">Outfit: Off</button>
</div>
<div class="face-control"><label for="faceStrength">Soft face</label><input id="faceStrength" type="range" min="0" max="100" step="5" value="100" disabled><span id="faceStrengthValue">100%</span></div>
<div id="status" role="status" aria-live="polite">Preparing model…</div>
<div id="help" hidden>If this file opened in a document preview, choose “Open with Chrome” from your Files or Downloads app. No Internet connection or account sign-in is needed after download.</div>
<div class="bottom">Private Jennie V2 Long Hair inspection • 35,228 actual DAZ Toulouse Hair vertices, no homemade hair • soft adult face slider • outfit remains separately toggleable.</div>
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
(out_dir/"VIEWER_MANIFEST.json").write_text(json.dumps({
 "file":out.name,"model_source":model.name,
 "private":True,"no_external_network":True,
 "size_bytes":out.stat().st_size,"glb_size_bytes":len(blob),
 "glb_sha256":hashlib.sha256(blob).hexdigest(),
 "viewer_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),
 "renderer":"Three.js 0.186.1 GLTFLoader + OrbitControls bundled inline with esbuild",
 "platform":"Samsung Android Chrome, WebGL-enabled browser",
 "controls":["drag to orbit","pinch zoom","two-finger pan","front","side","back","face","full body","rotate","reset","fullscreen","background","adjustable soft-face morph 0-100%","independent outfit toggle"],
 "notes":"Real Genesis8 Jennie V2 Long Hair adult face morph plus actual owner-owned DAZ Toulouse 35,228-vertex hair lengthened through an editable shape key, no bangs, down to the small of the back with original color alpha maps. One offline HTML, no CDN; outfits separate. Static rig, no animations tested."
},indent=2))
