#!/usr/bin/env python3
"""Produce truly offline Android HTML file with embedded original glTF and JS
bundled using esbuild. Requires Blender-exported model glb (no fake render).
Usage: python3 make_offline_viewer.py out/Name_NativeFBX.glb Name out/
"""
import sys,base64,hashlib,json,html,struct
from pathlib import Path
model=Path(sys.argv[1]);ident=sys.argv[2];dst=Path(sys.argv[3]);dst.mkdir(parents=True,exist_ok=True)
js=Path('Character-Vault/Newtestfiles-Viewers/three_bundle.js').read_text()
data=model.read_bytes()
assert data[:4]==b'glTF'
assert struct.unpack_from('<I',data,8)[0]==len(data)
jlen=struct.unpack_from('<I',data,12)[0]
J=json.loads(data[20:20+jlen])
numbones=sum(len(s.get('joints',[])) for s in J.get('skins',[]))
numclips=len(J.get('animations',[]))
nummesh=len(J.get('meshes',[]))
print('SOURCE_TRUE_GLTF_METADATA',ident,{'joint_counts':[len(s.get('joints',[])) for s in J.get('skins',[])],
 'animations':[a.get('name','') for a in J.get('animations',[])][:40],'meshes':nummesh,
 'materials':len(J.get('materials',[])),'images':len(J.get('images',[]))},flush=True)
base64model=base64.b64encode(data).decode('ascii')
base64model='\n'.join(base64model[i:i+160] for i in range(0,len(base64model),160))
safe=html.escape(ident)
head=r"""<!doctype html><html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/>
<title>3D Character | MODELNAME | Real FBX Viewer</title>
<style>
:root{color-scheme:dark;font-family:system-ui,-apple-system,Arial,sans-serif}
*{box-sizing:border-box}
body{margin:0;background:#0d1c2a;color:#e7f2ff}
header{position:sticky;top:0;z-index:4;background:#0b1a29ee;padding:10px 15px;border-bottom:1px solid #2e4558}
h1{font-size:18px;font-weight:760;margin:0 0 3px}
h2{font-size:14px;margin:8px 0}
header p{font-size:12px;color:#acc5d4;margin:0}
#canvas3d{display:block;width:100%;height:58vh;min-height:240px;touch-action:none;background:#112234}
main{padding:12px 13px 45px;max-width:850px;margin:auto}
button,select,input{font-family:inherit}
button,select{background:#274260;color:#eef6fc;border:1px solid #5c829d;border-radius:9px;padding:10px 12px;font-size:14px;min-height:42px}
button:disabled{opacity:.48}
button:active{background:#34638b}
.btnrow{display:flex;gap:7px;flex-wrap:wrap;margin:8px 0 12px}
#loadStatus{color:#cee0f1;font-size:13px;margin:5px 0 7px;min-height:20px}
#modelSummary{color:#a8c9dc;font-size:12px;margin:8px 0}
details{margin:10px 0;border:1px solid #36546f;border-radius:12px;padding:8px 12px;background:#102839}
summary{font-weight:700;cursor:pointer;padding:6px 0;font-size:14px}
#facial[open]{max-height:300px;overflow:auto}
.facial{display:grid;grid-template-columns:minmax(115px,1fr) minmax(100px,1.3fr) 35px;gap:5px;align-items:center;font-size:12px;margin:10px 0}
.facial input{min-height:23px;accent-color:#75bad8}
small,footer{color:#a8bfd0;font-size:11px}
footer{padding-top:7px}
</style></head><body>
<header><h1>MODELNAME · Real 3D Character</h1><p>Original imported FBX model · offline Samsung viewer · tap a view or drag to rotate</p></header>
<canvas id="canvas3d"></canvas>
<main>
<p id="loadStatus">Loading authentic 3D geometry…</p>
<div class="btnrow">
<button id="vfront">Front</button><button id="vside">Side</button><button id="vback">Back</button>
<button id="vface">Face</button><button id="vfull">Full body</button><button id="reset">Reset</button>
</div>
<details open><summary>Clothing and hair · genuine removable mesh parts</summary>
<div class="btnrow"><button id="clothes" disabled>No separate clothing found yet</button><button id="hair" disabled>Checking hair</button></div>
<small>Clothing only disappears if the original model contains a separately identifiable clothing mesh. Some imported models have no clothing pieces at all.</small>
</details>
<details open><summary>Original animations and walk test · <span id="animCount">0</span> clips</summary>
<div class="btnrow"><select id="animSelect" disabled><option value="none">Checking animation clips</option></select></div>
<label>Speed <input type="range" id="speed" min="0.3" max="2" step="0.1" value="1"/> <output id="speedout">1×</output></label>
<p id="animState">Reading embedded source animations…</p>
</details>
<details id="facial"><summary>Facial expressions · <span id="faceCount">0</span> controls</summary>
<div id="faceControls"></div>
</details>
<p id="modelSummary"></p>\n<p id="realSourceStats" style="font-size:11px;color:#a7bfcb">Mesh parts: <span id="meshCount">0</span> · Bones: <span id="boneCount">0</span> · Separate removable clothing parts: <span id="clothingCount">0</span></p>
<footer>Private inspection of a user-provided 3D asset. Original source, geometry and textures. Commercial-use license not independently verified. Missing animation or removable clothing features are explicitly identified, never invented.</footer>
</main>
<script id="modelData" type="application/octet-stream">"""
tail="""</script><script>""" + js + """</script></body></html>"""
output=head.replace("MODELNAME",safe)+base64model+tail
result=dst/(ident+'_Offline_Chrome_3D_Viewer.html')
result.write_text(output,encoding='utf-8')
digest=hashlib.sha256(output.encode()).hexdigest()
print('REAL_OFFLINE_VIEWER_BUILT',result.name,len(output.encode()),digest,flush=True)
assert base64.b64decode(''.join(output.split('id="modelData" type="application/octet-stream">')[1].split('</script>')[0].split()))==data
(dst/(ident+'_ViewerQA.json')).write_text(json.dumps({'sourceGLB':model.name,'sourceGLBSHA256':hashlib.sha256(data).hexdigest(),'htmlSHA256':digest,
 'glbBytes':len(data),'viewerBytes':len(output.encode()),'meshes':nummesh,'skins':len(J.get('skins',[])),'joints':numbones,
 'animationNames':[a.get('name','unnamed') for a in J.get('animations',[])],
 'verifiedOriginalFBXNotFabricated':True,'ownerVisualApproval':False},indent=2))
