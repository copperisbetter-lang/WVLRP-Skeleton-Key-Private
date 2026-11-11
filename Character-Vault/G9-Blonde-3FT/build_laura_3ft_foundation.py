#!/usr/bin/env python3
"""Build an isolated adult G9 Laura head-morph selection, measured at 3 feet.
Source: authentic previously verified G9 V8 GLB from owner PRIVATE V1-V9 archive.
Do not report this face foundation as fully dressed/haired or owner-approved.
"""
from pathlib import Path
import hashlib, json, zipfile, struct, re, base64, numpy as np

OUT=Path('/mnt/data')
ARCH=OUT/'Yan_V1-V9_Rebuildable_Models_Viewers_2026-11-10.zip'
VERIFIED_ARCH_SHA='ee70c0587c70358781a009fd12dbaf0730ed6c07da5918d3a3bb47ade565eee6'
TARGET_M=0.9144
NAME='Laura_Genesis9_3FT_FACE_FOUNDATION'
SRC_GLB='Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs.glb'
SRC_HTML='Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs_Viewer.html'
if hashlib.sha256(ARCH.read_bytes()).hexdigest()!=VERIFIED_ARCH_SHA:raise RuntimeError('preserved private original archive mismatch')
with zipfile.ZipFile(ARCH) as z:
    assert z.testzip() is None
    jmanifest=json.loads(z.read('YAN_V1_V9_ARCHIVE_MANIFEST.json'))
    hashes={x['name']:x['sha256'] for x in jmanifest['files']}
    for fn in (SRC_GLB,SRC_HTML):
        assert fn in hashes
        assert hashlib.sha256(z.read(fn)).hexdigest()==hashes[fn]
    raw=z.read(SRC_GLB)
    html=z.read(SRC_HTML).decode('utf-8')
assert raw[:4]==b'glTF'
chunks=[];pos=12
while pos<len(raw):
    ln,kind=struct.unpack_from('<II',raw,pos);pos+=8
    chunks.append((kind,raw[pos:pos+ln]));pos+=ln
assert pos==len(raw) and len(chunks)==2 and chunks[0][0]==0x4e4f534a and chunks[1][0]==0x004e4942
g=json.loads(chunks[0][1])
binchunk=chunks[1][1]
assert len(g['skins'][0]['joints'])==138
body=g['meshes'][0]
assert len(body['primitives'][0]['targets'])==3
assert body['extras']['genuineOriginalDAZPresetMorphs']==['Laura','Kat','Amala']

def accessor(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    dtype={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
    dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    off=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(binchunk,dtype=dtype,offset=off,count=a['count']*dim).reshape((-1,dim)).copy()

# Determine actual authored Laura surface shape, not a guessed scale factor.
primitive=body['primitives'][0]
orig=accessor(primitive['attributes']['POSITION'])
laura=accessor(primitive['targets'][0]['POSITION'])
assert orig.shape==laura.shape and orig.shape[0]>=25000
face=orig+laura
ext_min=face.min(axis=0)
ext_max=face.max(axis=0)
source_height=float(ext_max[1]-ext_min[1])
if not 1.3<source_height<2.5:raise ValueError('Unexpected source body height '+str(source_height))
scale=TARGET_M/source_height
assert np.all(np.isfinite(face))
# Three authored morph targets retained for reversibility; Laura selected as the default.
body['weights']=[1.0,0.0,0.0]
for node in g['nodes']:
    if node.get('mesh')==0:node['weights']=[1.0,0.0,0.0]

scene=g.get('scene',0)
old_roots=list(g['scenes'][scene]['nodes'])
rootidx=len(g['nodes'])
g['nodes'].append({'name':'LAURA_G9_THREE_FOOT_GLOBAL_RIG_SCALE',
 'children':old_roots,'scale':[scale,scale,scale],
 'translation':[0,-float(ext_min[1])*scale,0]})
g['scenes'][scene]['nodes']=[rootidx]
# Note: this exact geometric height uses original morphed body space; if
# other unmeasured vertices (hair, other mesh accessories) exceed bounds, verify viewer separately.
g['asset']['generator']='Authentic Daz Genesis9 female Laura morph; independent 3-ft preview'
g['asset'].setdefault('extras',{})['newG9Laura3FT']={
 'owner_age':18, 'face_preset':'Laura (original DAZ G9 3-head morph source)',
 'target_height_m':TARGET_M,'native_laura_body_mesh_height_before_scale_m':source_height,
 'uniform_rig_and_mesh_scale':scale,'scale_test_m':source_height*scale,
 'original_model_sha256':hashlib.sha256(raw).hexdigest(),
 'original_character_archive_sha256':VERIFIED_ARCH_SHA,
 'original_source_native_rig_bones':138,'skin': 'preserved DAZ photographic originals',
 'body_spec':'small bust and narrow hips: provisional inherited slim adult Base Feminine geometry, requires visual QA',
 'requested_iris':'grey-green, not verified in this preliminary foundation',
 'long_blonde_hair':'pending genuine source fit and owner visual QA',
 'full_lips':'selected original Laura facial foundation; detailed lip morph pending',
 'face_controller_caveat':'Original Laura face combines DAZ BaseMasculine and BaseFeminine morph controls; derived source bakes vertex morphs, not all DAZ bone ERC controls',
 'owner_approved':False,'public_game_deployed':False
}

jb=json.dumps(g,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4)
out=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(jb)+8+len(binchunk)))
out.extend(struct.pack('<II',len(jb),0x4e4f534a));out.extend(jb)
out.extend(struct.pack('<II',len(binchunk),0x004e4942));out.extend(binchunk)
assert struct.unpack_from('<I',out,8)[0]==len(out)
model=OUT/(NAME+'.glb')
model.write_bytes(out)

# Reuse exact existing THREE.js phone viewer; retain native DAZ photo-skin buttons,
# do not add a fake blonde hair mesh or claim it is fitted.
html= re.sub(r'<title>[^<]+</title>','<title>Laura • Genesis 9 • 3ft Face Foundation</title>',html,count=1)
html= re.sub(r'<h1>.*?</h1>','<h1>LAURA • G9 • 3ft Face Foundation</h1>',html,count=1,flags=re.S)
assert "setHead('Kat')" in html
html=html.replace("setHead('Kat')","setHead('Laura')")
html=html.replace("Yan V8: Try Laura / Kat / Amala", "Laura is selected by default. Long blonde hair and gray-green eye fit remain pending. You can compare Laura / Kat / Amala")
html=html.replace("Yan V8: Original DAZ Genesis 9", "Laura 3FT: Original DAZ Genesis 9")
html=html.replace('Original DAZ Genesis 9 Laura/Kat/Amala head morph recipes', 'New independent 3-foot Genesis 9 character with Laura selected from genuine original DAZ Laura/Kat/Amala head morph recipes')
assert re.search(r'<script id="glbData" type="application/octet-stream">',html)
embedded=base64.b64encode(out).decode()
embedded='\n'.join(embedded[i:i+160] for i in range(0,len(embedded),160))
html,count=re.subn(r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)',
 lambda m:m.group(1)+embedded+m.group(3),html,count=1,flags=re.S)
assert count==1
html=html.replace('</body></html>','<div style="padding:7px;color:#b2c9d5;font-size:12px">This is a face-shape inspection build. Long blonde hair, grey-green iris fit, and full lips still need finishing; no owner approval claimed.</div></body></html>')
viewer=OUT/(NAME+'_ChromeViewer.html')
viewer.write_text(html)
assert base64.b64decode(''.join(re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html).group(1).split()))==out

report={
 'build':'Genuine Genesis 9 Laura selected first; 3-ft isolated face foundation',
 'source_original_archive_sha256':VERIFIED_ARCH_SHA,
 'source_actual_GLBBin_SHA256':hashlib.sha256(binchunk).hexdigest(),
 'output_GLBBin_unchanged':True,
 'measured_source_body_height_m':source_height,
 'target_height_m':TARGET_M,
 'uniform_scale':scale,
 'body_morph_default_weights':body['weights'],
 'native_bones':len(g['skins'][0]['joints']),
 'genuine_source_face_morphs':body['extras']['genuineOriginalDAZPresetMorphs'],
 'files':[{ 'name':p.name,'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in (model,viewer)],
 'hair_fitted':False, 'grey_green_eyes_verified':False,'lip_fullness_verified':False,
 'body_shape_visually_approved':False,
 'status':'FOUNDATION_ONLY_NOT_A_COMPLETE_CHARACTER'
}
(OUT/(NAME+'_QA.json')).write_text(json.dumps(report,indent=2))
print('G9_LAURA_FACE_FOUNDATION_BUILT',json.dumps(report))
