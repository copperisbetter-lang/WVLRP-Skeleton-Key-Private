#!/usr/bin/env python3
"""Pack real Eve clone face morph in a one-file model viewer.
Try to preserve the original photo-skin viewer. If original stores its GLB
differently, use a new online Three.js viewer with the actual V1 embedded GLB.
Never replace Eve's original release asset.
"""
import pathlib,base64,hashlib,json,re
base=pathlib.Path('Character-Vault/Eve-JennieFace-Experiment/V1')
src=pathlib.Path('Character-Vault/Eve-JennieFace-Experiment/V0/Eve_JennieFace_V0_ORIGINAL_CLONE.glb').read_bytes()
dst=(base/'Eve_Jennie_PhotoGuided_FaceMorph_V1.glb').read_bytes()
viewer=pathlib.Path('/tmp/eve-source/GameReady_Six_Skin_Texture_Shades_V4_Offline_Chrome_3D_Viewer.html')
raw=viewer.read_text(encoding='utf8')
old64=base64.b64encode(src).decode('ascii')
new64=base64.b64encode(dst).decode('ascii')
assert len(old64)==len(new64)
marker=('<aside id="jennie-face-morph-trial" style="position:fixed;z-index:10001;'
 'top:0;left:50%;transform:translateX(-50%);padding:7px 11px;'
 'border-radius:0 0 9px 9px;background:#153c35ed;color:#fff;'
 'font:600 11px system-ui;max-width:90vw;text-align:center;pointer-events:none">'
 'EVE CLONE | JENNIE PHOTO-GUIDED FACE TEST V1 | ORIGINAL EVE SAFE</aside>')
idx=raw.find(old64[:128])
kind=None
if idx>0 and raw[idx:idx+len(old64)]==old64:
    raw=raw[:idx]+new64+raw[idx+len(old64):]
    kind='original Eve V4 offline viewer with morphed GLB substituted'
else:
    # Original viewer may repackage its 3D bytes. Locate its GLB-like base64
    # rather than assuming a byte-for-byte match with the independent V4 GLB.
    for m in re.finditer(r'[A-Za-z0-9+/=]{30000000,}',raw):
        candidate=m.group()
        if candidate.startswith('Z2xURg') and len(candidate)%4==0:
            try:
                previous=base64.b64decode(candidate,validate=True)
            except Exception:
                continue
            if previous[:4]==b'glTF' and len(previous)>20000000:
                raw=raw[:m.start()]+new64+raw[m.end():]
                kind='original Eve V4 viewer with embedded GLB swapped'
                print('SOURCE_VIEWER_GLB',len(previous),hashlib.sha256(previous).hexdigest())
                break
if kind:
    if '<body' in raw:
        i=raw.index('>',raw.index('<body'))+1
        output=raw[:i]+marker+raw[i:]
    else:
        output=marker+raw
else:
    # This is a real 3D GLB viewer, NOT a still image. The model is embedded;
    # Three.js is loaded over HTTPS when the viewer is opened on the phone.
    print('SOURCE_VIEWER_ENCODING_DIFFERENT: building independent GLB model viewer')
    kind='new model-embedded Three.js 3D viewer; CDN needed for engine'
    output='''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Eve clone — Jennie Photo-Guided 3D Head Morph V1</title>
<style>html,body{margin:0;width:100%;height:100%;background:#242728;color:#fff;font:13px system-ui;overflow:hidden}
canvas{display:block}#bar{position:fixed;top:0;left:0;right:0;z-index:10;display:flex;gap:8px;flex-wrap:wrap;
background:#142421ec;padding:7px;align-items:center}#bar strong{margin-right:9px}
button{background:#25524b;color:#fff;border:1px solid #81ae9e;border-radius:7px;padding:8px 10px;cursor:pointer}
#status{position:fixed;bottom:8px;left:8px;z-index:10;padding:8px;border-radius:7px;background:#091d19cb}
#hint{position:fixed;right:8px;bottom:8px;z-index:10;background:#091d19aa;padding:7px;border-radius:7px}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.1/examples/jsm/"}}</script>
</head><body><div id="bar"><strong>EVE CLONE · JENNIE FACE TEST V1</strong>
<button id="front">FRONT</button><button id="three">3/4</button><button id="side">SIDE</button>
<button id="hair">HAIR ON/OFF</button><button id="clothes">OUTFIT ON/OFF</button>
</div><div id="status">Loading real 3D skinned GLB…</div>
<div id="hint">Drag to rotate · pinch to zoom · Eve original untouched</div>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const glb64='''+json.dumps(new64)+''';
const scene=new THREE.Scene();scene.background=new THREE.Color(0x373b3d);
scene.add(new THREE.HemisphereLight(0xecf1f9,0x474b45,2.0));
const dl=new THREE.DirectionalLight(0xffe9d5,2.4);dl.position.set(3,5,6);scene.add(dl);
const renderer=new THREE.WebGLRenderer({antialias:!matchMedia('(pointer:coarse)').matches,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio,1.2));renderer.setSize(innerWidth,innerHeight);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;
document.body.prepend(renderer.domElement);
const camera=new THREE.PerspectiveCamera(46,innerWidth/innerHeight,.01,100);
const controls=new OrbitControls(camera,renderer.domElement);controls.target.set(0,.58,0);
controls.enableDamping=true;controls.enablePan=false;controls.minDistance=.7;controls.maxDistance=4.5;
function view(x,y,z){camera.position.set(x,y,z);controls.update()}
view(.45,1.09,1.80);
const status=document.getElementById('status');
const meshes={};
function toggle(keys){for(const name of keys)if(meshes[name])meshes[name].visible=!meshes[name].visible}
document.getElementById('front').onclick=()=>view(0,.85,1.8);
document.getElementById('three').onclick=()=>view(.52,1.03,1.8);
document.getElementById('side').onclick=()=>view(1.5,.92,.2);
document.getElementById('hair').onclick=()=>toggle(['Hair_Shape','Scalp_Male','Space_bun_B']);
document.getElementById('clothes').onclick=()=>toggle(['topcloth','pants','sandals']);
try {
 const bytes=Uint8Array.from(atob(glb64),c=>c.charCodeAt(0));
 const loader=new GLTFLoader();
 loader.parse(bytes.buffer,'',gltf=>{
   scene.add(gltf.scene);gltf.scene.traverse(o=>{if(o.isMesh||o.isSkinnedMesh)meshes[o.name]=o;});
   status.textContent='Jennie face geometry V1 loaded • original Eve 101-bone rig retained';
 },e=>{status.textContent='GLB load error: '+String(e)});
} catch(e){status.textContent='Viewer error: '+String(e)}
function frame(){requestAnimationFrame(frame);controls.update();renderer.render(scene,camera)}frame();
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});
</script></body></html>'''
out=base/'Eve_Jennie_PhotoGuided_FaceMorph_V1_3D_Viewer.html'
out.write_text(output,encoding='utf8')
result=dict(viewer_filename=out.name,bytes=out.stat().st_size,
 sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
 new_glb_b64_sha256=hashlib.sha256(base64.b64decode(new64)).hexdigest(),
 viewer_kind=kind,
 original_viewer_controls_untouched=kind.startswith('original'),
 original_6_skin_choices_untouched=kind.startswith('original'),
 original_file_not_overwritten=True)
(base/'VIEWER_MANIFEST.json').write_text(json.dumps(result,indent=2))
print('EVE_JENNIE_REAL_3D_VIEWER',json.dumps(result))
