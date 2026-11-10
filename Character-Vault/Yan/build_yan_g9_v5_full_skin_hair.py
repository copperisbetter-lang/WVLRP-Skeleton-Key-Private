#!/usr/bin/env python3
"""Yan V5 first full-source DAZ G9 photo skin and already-owned separate CC-BY hair fit.

All four G9 feminine photographic skin families are derived from the owner's authentic, private,
SHA-256 verified Genesis9 Essentials Part2. Base/face/bones and native eyebrow/lash geometry
from the owner's privately preserved Yan V4. Hair model is an authentic previously uploaded
CC BY 4.0 GLB asset, marked provisional fit. Previous versions are NOT modified.
"""
import base64, hashlib, io, json, re, struct, zipfile, os
from pathlib import Path
import numpy as np
from PIL import Image
import trimesh
ROOT=Path(os.environ.get('YAN_V5_WORKDIR','/mnt/data'))
SKIN=zipfile.ZipFile(ROOT/'Yan_V5_Genuine_4Skin_DAZ_Hair_Assets.zip')
assert SKIN.testzip() is None
AUDIT=json.loads(SKIN.read('SOURCE_AUDIT.json'))
assert AUDIT['owner_original_part2_sha256']=='531fd84a65486b9cde09845df19174624c5c0b904f5ae626a649000f25e3e371'
MODEL_IN=ROOT/'Yan_Genesis9_V4_Authentic_Brows_Lashes_FaceTest.glb'
HTML_IN=ROOT/'Yan_Genesis9_V4_Authentic_Brows_Lashes_ChromeViewer.html'
OUT_GLB=ROOT/'Yan_Genesis9_V5_4_Real_DAZ_Skins_Hair_FitTest.glb'
OUT_HTML=ROOT/'Yan_Genesis9_V5_4_Real_DAZ_Skins_Hair_ChromeViewer.html'

raw=MODEL_IN.read_bytes()
assert raw[:4]==b'glTF'
i=12;J=None;DB=None
while i<len(raw):
    n,t=struct.unpack_from('<II',raw,i);i+=8
    d=raw[i:i+n];i+=n
    if t==0x4e4f534a:J=json.loads(d)
    if t==0x004e4942:DB=bytearray(d)
assert J and DB and len(J['skins'][0]['joints'])==138 and J['asset']['extras']['originalVertices']==25182
assert len(J['meshes'])==4

def view(binary,target=None):
    while len(DB)%4:DB.append(0)
    at=len(DB)
    DB.extend(binary)
    idx=len(J['bufferViews'])
    vw={'buffer':0,'byteOffset':at,'byteLength':len(binary)}
    if target is not None:vw['target']=target
    J['bufferViews'].append(vw)
    while len(DB)%4:DB.append(0)
    return idx

def acc(data,kind,ctype,target=34962):
    arr=np.ascontiguousarray(data)
    a={'bufferView':view(arr.tobytes(),target),'byteOffset':0,'componentType':ctype,'count':len(arr),'type':kind}
    if arr.dtype.kind=='f':
        a['min']=np.asarray(arr.min(axis=0)).tolist();a['max']=np.asarray(arr.max(axis=0)).tolist()
    J['accessors'].append(a)
    return len(J['accessors'])-1

def tex_jpeg(raw_jpg,name):
    J['images'].append({'name':name,'bufferView':view(raw_jpg),'mimeType':'image/jpeg'})
    J['textures'].append({'source':len(J['images'])-1,'sampler':0})
    return len(J['textures'])-1

family=4
region_map={
    'Head':('Head','1001'), 'Body':('Body','1002'),'Arms':('Arms','1004'),
    'Legs':('Legs','1003'),'Fingernails':('Nails','1005'),'Toenails':('Nails','1005')
}
source_maps={}
for region,udim in set(region_map.values()):
    for kind in ('D','NM','R'):
        key=f'G9Feminine{family:02d}_{region}_{kind}_{udim}.jpg'
        if key in SKIN.namelist():
            source_maps[(region,kind)]=tex_jpeg(SKIN.read(key),'Native DAZ Genesis9 Feminine 04 '+key)
        else:
            assert kind=='NM' and region=='Nails'
for mat in J['materials']:
    name=mat['name']
    for region,(r,udim) in region_map.items():
        if name.startswith('YanV3 '+region+' '):
            mat['name']=f'YanV5 {region} Genuine DAZ Feminine 04 Photographic Skin'
            pbr=mat['pbrMetallicRoughness']
            pbr['baseColorTexture']={'index':source_maps[(r,'D')]}
            pbr['metallicFactor']=0.0
            pbr['roughnessFactor']=1.0
            pbr['metallicRoughnessTexture']={'index':source_maps[(r,'R')]}
            if (r,'NM') in source_maps:
                mat['normalTexture']={'index':source_maps[(r,'NM')],'scale':.53 if r=='Head' else .40}
            mat['doubleSided']=True
            break

# Import actual, previously user-uploaded low-poly realistic brown 3D hair (original 3340 vertices).
# Full source attribution remains in the GLB asset metadata. Sculpt none of the hair triangles.
original_hair=SKIN.read('realistic_brown_3d_hair__game_ready.glb')
assert hashlib.sha256(original_hair).hexdigest()=='a17ba0a115b18a05420b0a5264c1087592a6cda52be3f6f2aeb07b10fbc56807'
hairscene=trimesh.load(io.BytesIO(original_hair),file_type='glb',force='scene',process=False)
assert len(hairscene.geometry)==1
hair_world=hairscene.dump(concatenate=True)
v=np.asarray(hair_world.vertices,dtype=np.float32)
face=np.asarray(hair_world.faces,dtype=np.int32)
assert len(v)==3340 and len(face)==4134
# Source model is authored in standalone centimeters. Align its existing crown outside
# real Genesis 9 scalp, and its length to just below the shoulders of 5'11" Yan.
center=(v.max(axis=0)+v.min(axis=0))*.5
hair=np.zeros_like(v)
hair[:,0]=(v[:,0]-center[0])*.0408
hair[:,1]=1.819+(v[:,1]-float(v[:,1].max()))*.0407
hair[:,2]=(v[:,2]-center[2])*.044-.013
# no hair geometry additions: genuine source 3340 original verts, 4134 original triangles.
fn=np.cross(hair[face[:,1]]-hair[face[:,0]],hair[face[:,2]]-hair[face[:,0]])
norm=np.zeros_like(hair)
for k in range(3):np.add.at(norm,face[:,k],fn)
ln=np.linalg.norm(norm,axis=1);ln[ln<1e-9]=1
norm/=ln[:,None]
# Source original UV and texture; default brown source works without a bespoke synthetic hair texture.
uv=None
if getattr(hair_world.visual,'uv',None) is not None:
    uv=np.asarray(hair_world.visual.uv,dtype=np.float32)
if uv is None or len(uv)!=len(hair):
    raise ValueError('Authentic hair lacks usable UV; do NOT fake a texture')
# Respect the original CC BY asset's declared KHR_texture_transform 90-degree rotation.
# UVs are already glTF top/bottom oriented in the source.
uv_new=np.column_stack((np.mod(-uv[:,1],1.),np.mod(uv[:,0],1.))).astype(np.float32)
# Read original source embedded JPEG (not an invented replacement).
hj=None;hb=None;i=12
while i<len(original_hair):
    n,t=struct.unpack_from('<II',original_hair,i);i+=8
    chunk=original_hair[i:i+n];i+=n
    if t==0x4e4f534a:hj=json.loads(chunk)
    elif t==0x004e4942:hb=chunk
assert hj and hb
himg=hj['images'][0];hview=hj['bufferViews'][himg['bufferView']];hoff=hview.get('byteOffset',0)
hraw=hb[hoff:hoff+hview['byteLength']]
assert Image.open(io.BytesIO(hraw)).width>=256
htex=tex_jpeg(hraw,'Original Cinemorph.org Realistic Brown Hair diffuse')
J['materials'].append({'name':'YanV5 Authentic Uploaded CC BY 4.0 Brown Hair PREVIEW FIT','doubleSided':True,
'alphaMode':'MASK','alphaCutoff':.11,'pbrMetallicRoughness':{'baseColorTexture':{'index':htex},'baseColorFactor':[1,1,1,1],
'metallicFactor':0.0,'roughnessFactor':.88}})
head_idx=next(i for i,ni in enumerate(J['skins'][0]['joints']) if J['nodes'][ni]['name']=='DAZ_G9_head')
joints=np.zeros((len(hair),4),dtype=np.uint16);joints[:,0]=head_idx
weights=np.zeros((len(hair),4),dtype=np.float32);weights[:,0]=1.
attrs={'POSITION':acc(hair,'VEC3',5126),'NORMAL':acc(norm,'VEC3',5126),
       'TEXCOORD_0':acc(uv_new,'VEC2',5126),'JOINTS_0':acc(joints,'VEC4',5123),'WEIGHTS_0':acc(weights,'VEC4',5126)}
ind=acc(face.astype(np.uint32).reshape(-1,1),'SCALAR',5125,34963)
J['meshes'].append({'name':'Authentic_Original_Cinemorph_Realistic_Brown_GameReady_Hair_3340v_YanG9V5_FitTest',
   'primitives':[{'attributes':attrs,'indices':ind,'material':len(J['materials'])-1,'mode':4}]})
J['nodes'].append({'name':'YanV5_BrownHair_CC_BY40_StraightBelowShoulder_RealMesh','mesh':len(J['meshes'])-1,'skin':0})
J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
J['asset']['generator']='Yan Genesis9 V5 genuine DAZ 4-skin mobile viewer source builder'
J['asset']['extras'].update({
    'skinMaterials':'Actual authentic DAZ Genesis 9 Feminine 01/02/03/04 original photo maps; default family 04; normal and roughness maps',
    'originalHairSource':'Realistic Brown 3D Hair Game Ready by Cinemorph.org; https://sketchfab.com/3d-models/realistic-brown-3d-hair-game-ready-c00848897b7f46da803d20dbc8f19861 ; CC-BY-4.0',
    'hairStatus':'Original 3340-vertex/4134-triangle mesh scaled and positioned, head-bound FIRST FIT, owner visual check required',
    'wardrobeStatus':'Real Genesis9 skinny jeans and sandals original files not yet provided, not fabricated',
    'faceStatus':'Existing Yan V4 facial morphology; new full photo skin reveals its actual appearance, owner inspection pending',
    'originalVertices':25182,'actualRigBones':138,'heightMeters':1.8034,
    'photographicSkinOriginalPart2Sha256':AUDIT['owner_original_part2_sha256'],
    'viewerSkinFamilies':[1,2,3,4], 'allHairGeometryIsOriginal':True,
    'userApproved':False
})
J['buffers'][0]['byteLength']=len(DB)
jb=json.dumps(J,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
glb=bytearray(12+8+len(jb)+8+len(DB))
struct.pack_into('<4sII',glb,0,b'glTF',2,len(glb))
struct.pack_into('<II',glb,12,len(jb),0x4e4f534a);glb[20:20+len(jb)]=jb
start=20+len(jb);struct.pack_into('<II',glb,start,len(DB),0x004e4942);glb[start+8:]=DB
OUT_GLB.write_bytes(glb)

# Build original embedded Chrome viewer intact; wire real skin-family and tone controls
# into existing GLTFLoader's model scene after successful parse.
html=HTML_IN.read_text()
html=html.replace('<title>Yan Genesis 9 V4 — Native DAZ Brow and Lash Fit</title>',
                  '<title>Yan Genesis 9 V5 — Real Photo Skin 01-04 & Brown Hair</title>')
html=html.replace('Yan · Genesis 9 · V4 Genuine Brows & Lashes',
                  'Yan · Genesis 9 · V5 Real Skin & Hair')
html=html.replace('Yan V4 real DAZ eyebrow/lash fitting • 25,182 genuine DAZ G9 body vertices + 2,120 native DAZ eye vertices • 138 real bones • skin color and makeup TEST, not final original high-resolution skin; wardrobe and straight hair not yet acquired.',
                  'Yan V5: Original DAZ Genesis 9 photographic skin families 01–04 (head/body/arms/legs/nails), original brown hair mesh first-fit, 138 native bones. Real brow and eyelashes. Outfit assets pending; owner visual approval pending. Hair source Cinemorph.org / Sketchfab, CC BY 4.0.')
html=html.replace('Yan V4: actual DAZ Genesis 9 eyebrow-card geometry and native eyelash geometry added in light brown/black. Preliminary face and coloring, without finished hair or full skin maps. Try Front, Side, Face; this is not approved yet.',
                  'Yan V5: authentic DAZ Genesis 9 photographic skin textures are installed. Switch Skin 01–04 and adjust tone. Original brown hair 3D mesh is a first fitting test. Face, hair, and full body need owner inspection; real skinny jeans and sandals still pending.')
html=html.replace('s.add(o),o.traverse','s.add(o),window.__YAN_V5_SCENE=o,o.traverse',1)
assert 'window.__YAN_V5_SCENE=o' in html
# Ensure the canonical viewer loads the new actual GLB, not previous prototype.
packed=base64.b64encode(glb).decode('ascii')
packed='\n'.join(packed[i:i+160] for i in range(0,len(packed),160))
html,count=re.subn(r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)',
                   lambda m:m.group(1)+packed+m.group(3),html,count=1,flags=re.S)
assert count==1
# Embed four sets of actual photo albedo / normal / roughness from the owner verified original Part2.
# Derived 1024/1536 JPEGs are used for phone performance; full original ZIP retained privately.
family_images={}
for fam in range(1,5):
    fam_images={}
    for region,udim in set(region_map.values()):
        for kind in ('D','NM','R'):
            key=f'G9Feminine{fam:02d}_{region}_{kind}_{udim}.jpg'
            if key not in SKIN.namelist():
                assert kind=='NM' and region=='Nails'
                continue
            fam_images[region+'_'+kind]=base64.b64encode(SKIN.read(key)).decode('ascii')
    family_images[str(fam)]=fam_images
html=html.replace('<div class="face-control" style="display:none">',
'''<div class="skin-switch" id="yanSkinBar" role="group" aria-label="Choose original DAZ photographic skin family">
  <span>DAZ skin:</span><button id="yanSkin1">01</button><button id="yanSkin2">02</button><button id="yanSkin3">03</button><button id="yanSkin4" aria-pressed="true">04</button>
  <span>Tone:</span><button id="yanToneNatural" aria-pressed="true">Natural</button><button id="yanToneWarm">Warm</button><button id="yanToneGolden">Golden</button>
</div>
<div class="face-control" style="display:none">''')
html=html.replace('</style>','''
.skin-switch{display:flex;align-items:center;flex-wrap:wrap;gap:5px;padding:7px 10px;background:#152335;border-top:1px solid #324860}
.skin-switch span{font-size:11px;color:#c0d2e5;margin:0 5px}
.skin-switch button{min-height:31px;padding:3px 9px;font-size:11px;min-width:38px}
@media(max-height:620px){.skin-switch{padding:3px 6px}.skin-switch button{min-height:25px;font-size:10px}}
</style>''')
script_data=json.dumps(family_images,separators=(',',':'))
assert '</' not in script_data
addon=r'''<script type="application/json" id="yanV5RealPhotoAssets">__REAL_DAZ_TEXTURES_JSON__</script>
<script>
(function(){
  "use strict";
  const root=document.getElementById('yanV5RealPhotoAssets');
  const MAPS=JSON.parse(root.textContent);root.remove();
  const regions={'Fingernails':'Nails','Toenails':'Nails','Legs':'Legs','Arms':'Arms','Head':'Head','Body':'Body'};
  const matMap={}; const original={}; const imageCache=new Map();
  let model=null;let family=4;let tone='Natural';let epoch=0;
  const tones={Natural:[1,1,1],Warm:[1.045,.99,.96],Golden:[1.07,1.005,.94]};
  function btnPressed(){
    for(let i=1;i<=4;i++)document.getElementById('yanSkin'+i).setAttribute('aria-pressed',String(family===i));
    for(let t of Object.keys(tones))document.getElementById('yanTone'+t).setAttribute('aria-pressed',String(tone===t));
  }
  function status(t){const s=document.getElementById('status');if(s)s.textContent=t;}
  function imgData(fam,region,type){
    const k=fam+'/'+region+'_'+type;
    if(imageCache.has(k))return imageCache.get(k);
    const b64=MAPS[fam]?.[region+'_'+type];
    if(!b64)return Promise.resolve(null);
    const p=new Promise((resolve,reject)=>{
      const img=new Image();img.onload=()=>resolve(img);img.onerror=reject;
      img.src='data:image/jpeg;base64,'+b64;
    });
    imageCache.set(k,p);return p;
  }
  function useTexture(proto,img){
    if(!proto||!img)return null;
    let t=proto.clone();t.image=img;t.needsUpdate=true;return t;
  }
  function updateTone(){
    const [r,g,b]=tones[tone];
    for(let mat of Object.values(matMap)){
      mat.color.setRGB(r,g,b);mat.needsUpdate=true;
    }
    btnPressed();document.body.dataset.yanSkinTone=tone;
  }
  async function setSkin(fam){
    const version=++epoch;family=fam;btnPressed();
    status('Loading genuine DAZ feminine photographic skin '+String(fam).padStart(2,'0')+'…');
    try{
      for(let [region,mat] of Object.entries(matMap)){
        if(version!==epoch)return;
        let src=regions[region];let o=original[region];
        if(fam===4){mat.map=o.map;mat.normalMap=o.normalMap;mat.roughnessMap=o.roughnessMap;mat.metalnessMap=o.metalnessMap;}
        else{
          let [diff,norm,rough]=await Promise.all([
            imgData(fam,src,'D'),imgData(fam,src,'NM'),imgData(fam,src,'R')]);
          if(version!==epoch)return;
          if(!diff)throw new Error('Missing original DAZ albedo '+region+' Family '+fam);
          mat.map=useTexture(o.map,diff);
          mat.normalMap=norm?useTexture(o.normalMap||o.map,norm):null;
          mat.roughnessMap=rough?useTexture(o.roughnessMap||o.map,rough):null;
          mat.metalnessMap=null;
        }
        mat.roughness=1;mat.metalness=0;mat.needsUpdate=true;
      }
      updateTone();btnPressed();
      document.body.dataset.yanRealDazSkin='Feminine '+String(fam).padStart(2,'0');
      status('Yan V5: genuine DAZ photographic skin '+String(fam).padStart(2,'0')+' loaded · '+tone+' tone · original G9 hair preview fit. Inspect Front / Side / Back.');
    }catch(err){status('Skin loading error: '+(err?.message||String(err)));}
  }
  function initialize(){
    model=window.__YAN_V5_SCENE;
    if(!model){requestAnimationFrame(initialize);return;}
    model.traverse(obj=>{if(!obj.isMesh)return;
      const materials=Array.isArray(obj.material)?obj.material:[obj.material];
      for(let mat of materials){if(!mat)return;
        const found=/^YanV5 (Fingernails|Toenails|Legs|Arms|Head|Body) Genuine DAZ/.exec(mat.name||'');
        if(!found)continue;
        const region=found[1];matMap[region]=mat;
        original[region]={map:mat.map,normalMap:mat.normalMap,roughnessMap:mat.roughnessMap,metalnessMap:mat.metalnessMap};
      }
    });
    if(Object.keys(matMap).length!==6){status('Real DAZ skin material setup incomplete: '+Object.keys(matMap).length+'/6');return;}
    for(let i=1;i<=4;i++)document.getElementById('yanSkin'+i).onclick=()=>setSkin(i);
    for(let t of Object.keys(tones))document.getElementById('yanTone'+t).onclick=()=>{tone=t;updateTone();status('Yan V5: skin '+String(family).padStart(2,'0')+' with '+tone+' tone.');};
    updateTone();
    document.body.dataset.originalDazPhotographicSkin='true';
    document.body.dataset.originalDazHairMesh='true';
    status('Yan V5: Genuine DAZ Feminine 04 head/body/arms/legs/nails photos, native details & real brown hair mesh. Select 01–04 or change tone. Outfit assets not yet fitted.');
  }
  initialize();
})();
</script>'''.replace('__REAL_DAZ_TEXTURES_JSON__',script_data)
html=html.replace('</body></html>',addon+'\n</body></html>')
OUT_HTML.write_text(html)
# Integrity: true glb, actual skin maps for all 4, every viewer button wired.
embedded=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html)
assert embedded and base64.b64decode(''.join(embedded.group(1).split()))==glb
assert 'window.__YAN_V5_SCENE=o' in html
assert all(f'id="yanSkin{i}"' in html for i in range(1,5))
assert 'setSkin(fam)' in html
assert len(J['skins'][0]['joints'])==138 and len(J['meshes'])==5
for p in (OUT_GLB,OUT_HTML):print('YAN_V5_CREATED',p,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
print('REAL_DAZ_SKINS',len(source_maps),'skin_sets',list(family_images),'native_skin_file_counts',{k:len(v) for k,v in family_images.items()})
print('REAL_HAIR_BBOX',hair.min(0),hair.max(0),'native_hair_faces',len(face))