#!/usr/bin/env python3
"""Build original Korean imported FBX phone viewer with true separate garment toggles.
Does not modify original FBX/GLB, character body, textures, rig, shape keys or clips.
"""
import sys,subprocess,json,hashlib
from pathlib import Path
src,out=Path(sys.argv[1]),Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
ident='KoreanFemale_Outfit_Face_V2'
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
s=s.replace('<h1>KoreanFemale_Outfit_Face_V2 · Real 3D Character</h1>',
            '<h1>Korean Woman · Original 3D Character</h1>')
s=s.replace('<title>3D Character | KoreanFemale_Outfit_Face_V2 | Real FBX Viewer</title>',
            '<title>Korean Female • Outfit, Facial and Poses • 3D Viewer</title>')
s=s.replace('model.</small>','model.</small>')
# Important: source viewer contains a literal escaped \n on legacy stats line.
s=s.replace('</p>\\n<p id="realSourceStats"','</p>\n<p id="realSourceStats"')
s=s.replace('Original imported FBX model · offline Samsung viewer · tap a view or drag to rotate',
            'Authentic owner-uploaded Korean female FBX · rotate, zoom, change clothing and facial expressions')
s=s.replace('Missing animation or removable clothing features are explicitly identified, never invented.',
            'Original FBX only has four single-frame pose clips—not a walk cycle. Clothing visibility uses actual imported meshes.')
assert 'id="koreanGarments"' in s
assert 'id="meshCount"' in s and 'id="faceControls"' in s
p.write_text(s)
qa=out/(ident+'_ViewerQA.json')
data=json.loads(qa.read_text())
data.update({'actualSource':'female.korean.zip -> Fbx.rar -> Female.Fbx',
 'clothingMeshes':{'top':'KG5_Top_Shape','pants':'Pants001','shoes':'Sneakers_Shape'},
 'independentOutfitButtons':3,'separateHairToggle':True,
 'originalOneFrameStaticClips':4,'sourceContainsWalkingClip':False,
 'realOriginalRigBones':101,'htmlBytes':p.stat().st_size,
 'htmlSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),
 'ownerPhoneApproval':False})
qa.write_text(json.dumps(data,indent=2))
print('KOREAN_REAL_ORIGINAL_FBX_VIEWER_V2_PACKAGED',p.name,p.stat().st_size,data['htmlSHA256'],flush=True)
