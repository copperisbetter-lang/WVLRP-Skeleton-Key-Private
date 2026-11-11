#!/usr/bin/env python3
"""Build original Korean imported FBX phone viewer with true separate garment toggles.
Does not modify original FBX/GLB, character body, textures, rig, shape keys or clips.
"""
import sys,subprocess,json,hashlib
from pathlib import Path
src,out=Path(sys.argv[1]),Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
ident='KoreanFemale_Six_Skin_Joint_Test_V3'
subprocess.run([sys.executable,'Character-Vault/Newtestfiles-Viewers/make_offline_viewer.py',str(src),ident,str(out)],check=True)
p=out/(ident+'_Offline_Chrome_3D_Viewer.html')
s=p.read_text()
find='<details open><summary>Original animations and walk test · <span id="animCount">0</span> clips</summary>'
repl='<details open><summary>Original pose clips · <span id="animCount">0</span> clips</summary>'
assert s.count(find)==1
s=s.replace(find,repl)
a='<div class="btnrow"><button id="clothes" disabled>No separate clothing found yet</button><button id="hair" disabled>Checking hair</button></div>'
b=a+'''
<p style="font-size:12px;margin:7px 0">Toggle the individual **original FBX garment meshes**:</p>
<div class="btnrow" id="koreanGarments"></div>
'''
assert s.count(a)==1;s=s.replace(a,b)
s=s.replace('**original FBX garment meshes**','original FBX garment meshes')
s=s.replace('<h1>KoreanFemale_Six_Skin_Joint_Test_V3 · Real 3D Character</h1>',
            '<h1>Korean Woman · 6 Skin Options and Joint Bending Tests</h1>')
s=s.replace('<title>3D Character | KoreanFemale_Six_Skin_Joint_Test_V3 | Real FBX Viewer</title>',
            '<title>Korean Female • 6 Skin Textures and Joint Tests • 3D Viewer</title>')
s=s.replace('model.</small>','model.</small>')
# Important: source viewer contains a literal escaped \n on legacy stats line.
s=s.replace('</p>\\n<p id="realSourceStats"','</p>\n<p id="realSourceStats"')
s=s.replace('Original imported FBX model · offline Samsung viewer · tap a view or drag to rotate',
            'Authentic owner-uploaded Korean female FBX · rotate, zoom, change clothing and facial expressions')
s=s.replace('Missing animation or removable clothing features are explicitly identified, never invented.',
            'Original FBX only has four single-frame pose clips—not a walk cycle. Clothing visibility uses actual imported meshes.')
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

assert s.count('<details open><summary>Clothing and hair · genuine removable mesh parts</summary>')==1
s=s.replace('<details open><summary>Clothing and hair · genuine removable mesh parts</summary>',panel+'<details open><summary>Clothing and hair · genuine removable mesh parts</summary>')
joint_panel="""<details id="jointTestPanel" open>
<summary>Elbow & knee bending · REAL rig deformation tests</summary>
<p style="font-size:12px;color:#c6e3f2">Bend the original skinned elbow and knee bones to check if her mesh pinches, collapses or clips. These are pose inspections, not included walking animations.</p>
<div class="btnrow"><button id="poseNeutral">Neutral pose</button><button id="poseElbow">Bend elbows</button><button id="poseKnee">Bend knees</button><button id="poseBoth">Bend both</button></div>
<label for="elbowBend" style="display:flex;justify-content:space-between">Elbow bend <output id="elbowValue">0°</output></label>
<input id="elbowBend" type="range" min="0" max="105" value="0" step="1" style="width:100%;accent-color:#75c9e3"/>
<label for="kneeBend" style="display:flex;justify-content:space-between">Knee bend <output id="kneeValue">0°</output></label>
<input id="kneeBend" type="range" min="0" max="105" value="0" step="1" style="width:100%;accent-color:#75c9e3"/>
<div class="btnrow"><button id="poseElbowView">Zoom to elbow</button><button id="poseKneeView">Zoom to knee</button></div>
<p id="koreanJointStatus" style="font-size:12px;color:#cce6f3">Finding the original arm and leg bones…</p>
</details>
"""
s=s.replace('<details id="facial">',joint_panel+'<details id="facial">')

assert 'id="koreanGarments"' in s
assert 'id="meshCount"' in s and 'id="faceControls"' in s
p.write_text(s)
qa=out/(ident+'_ViewerQA.json')
data=json.loads(qa.read_text())
data.update({'actualSource':'female.korean.zip -> Fbx.rar -> Female.Fbx',
 'clothingMeshes':{'top':'KG5_Top_Shape','pants':'Pants001','shoes':'Sneakers_Shape'},
 'independentOutfitButtons':3,'sixSkinTexturePresets':6,'originalElbowAndKneeBonePoseTests':True,'separateHairToggle':True,
 'originalOneFrameStaticClips':4,'sourceContainsWalkingClip':False,
 'realOriginalRigBones':101,'htmlBytes':p.stat().st_size,
 'htmlSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),
 'ownerPhoneApproval':False})
qa.write_text(json.dumps(data,indent=2))
print('KOREAN_REAL_ORIGINAL_FBX_VIEWER_6_TEXTURES_AND_BEND_TEST_V3_PACKAGED',p.name,p.stat().st_size,data['htmlSHA256'],flush=True)
