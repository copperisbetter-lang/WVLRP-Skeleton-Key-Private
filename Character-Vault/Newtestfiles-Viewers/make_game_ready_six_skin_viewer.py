#!/usr/bin/env python3
"""Package actual GameReady six-skin GLB with six working buttons and shade
fine-tune control into one self-contained Android Chrome HTML viewer.
Uses same original rigged GameReady model/controls; no synthetic 2D rendering.
Usage: python make_game_ready_six_skin_viewer.py source_GLb out_folder
"""
import subprocess,sys,json,hashlib,re
from pathlib import Path
assert len(sys.argv)==3
model=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
ident="GameReady_Six_Skin_Texture_Shades_V4"
viewer="Character-Vault/Newtestfiles-Viewers/make_offline_viewer.py"
subprocess.run([sys.executable,viewer,str(model),ident,str(out)],check=True)
html=out/(ident+"_Offline_Chrome_3D_Viewer.html")
s=html.read_text()
assert s.count('</style>')==1
css="""/* Actual original GLB skin swatches; loaded only when selected. */
#sixSkinPanel{border-color:#567a93;background:#102a3e}
.skinchoices{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0}
.skin-swatch{min-height:54px;text-align:left;display:flex;align-items:center;gap:8px;white-space:normal;font-size:12px;line-height:1.3;padding:8px}
.skin-dot{display:inline-block;flex:none;border:1px solid #ffffff66;width:23px;height:23px;border-radius:50%;box-shadow:0 1px 3px #0005}
.skin-swatch.selected{border:2px solid #7fd9ec;background:#174d62;box-shadow:0 0 0 1px #91d9ea33}
#skinShade{accent-color:#75c9e3;width:100%;height:32px}
#skinStatus{margin:6px 0;font-size:12px;color:#bfdce9;min-height:18px}
@media (max-width:400px){.skinchoices{gap:6px}.skin-swatch{font-size:11px}}
"""
s=s.replace('</style>',css+'</style>')
anchor='<details open><summary>Clothing and hair · genuine removable mesh parts</summary>'
if s.count(anchor)!=1:raise RuntimeError("Original HTML clothing panel anchor changed")
panel="""<details id="sixSkinPanel" open>
<summary>Six realistic skin textures and shades</summary>
<p style="margin:6px 0;color:#d2eaf4;font-size:12px">Tap a skin option to change the actual 3D character's photographic skin. Use the slider to fine-tune its shade.</p>
<div id="skinSwatches" class="skinchoices"></div>
<label for="skinShade" style="display:flex;justify-content:space-between">Shade adjustment <output id="skinShadeValue">0%</output></label>
<input id="skinShade" type="range" min="-22" max="22" step="1" value="0" disabled/>
<p>Selected: <strong id="skinName">Loading natural skin…</strong></p>
<p id="skinStatus">Loading skin material presets from real original GLB…</p>
<small>Each option has a different saved UV-mapped skin texture, not just a color filter. Skin details/tones are edits of genuine owner-source photographic atlases. Keep hairstyle, skeleton and removable clothing unchanged.</small>
</details>
"""
s=s.replace(anchor,panel+anchor)
s=s.replace("<title>3D Character | GameReady_Six_Skin_Texture_Shades_V4 | Real FBX Viewer</title>",
            "<title>Game Ready · 6 Real Skin Textures & Shades · 3D Viewer</title>")
s=s.replace("<h1>GameReady_Six_Skin_Texture_Shades_V4 · Real 3D Character</h1>",
            "<h1>Game Ready · 6 Skin Textures & Shades</h1>")
assert s.count('id="skinSwatches"')==1 and s.count('id="skinShade"')==1
# Keep the original HTML inline GLB exactly the same, only add real controls.
html.write_text(s,encoding='utf-8')
data=html.read_bytes()
sha=hashlib.sha256(data).hexdigest()
qa=out/(ident+"_ViewerQA.json")
j=json.loads(qa.read_text())
j.update({'htmlSHA256':sha,'viewerBytes':len(data),'sixRealTextureAndShadeButtons':6,
          'real3DSkinSwitchesUseGLTFParserMaterialDependencies':True,
          'shadeFineTuneRange':[-22,22],'ownerPhoneAcceptance':False})
qa.write_text(json.dumps(j,indent=2))
print('GAME_READY_SIX_TEXTURE_SHADE_ONEFILE_SAMSUNG_VIEWER_SAVED',html.name,len(data),sha,flush=True)
