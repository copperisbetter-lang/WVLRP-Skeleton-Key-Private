#!/usr/bin/env python3
"""Reproducible V2 source patch from the preserved FRESH V1 builder.
Build a truly original DAZ Genesis9 FLAT anterior torso, with owner-selected
LAURA face and authentic original DAZ MASCULINE 04 photographic chest skin.
Do not change the saved V1 builder or the owner's earlier Laura models.
"""
from pathlib import Path
import py_compile

folder=Path('Character-Vault/New-G9-3FT-Flat')
source=folder/'build_new_g9_flat_from_source.py'
output=folder/'build_new_g9_flat_lauraface_v2.py'
s=source.read_text()
def rep(a,b):
 global s
 assert a in s,('Missing patch source',a[:120])
 s=s.replace(a,b,1)
rep('import numpy as np','import numpy as np\nfrom PIL import Image,ImageDraw,ImageFilter')
rep("BASE='NewG9_3FT_FlatNeutralSource_V1'","BASE='NewG9_3FT_OriginalFlatChest_Laura_V2'\nOWNER_SKIN_PACK=ROOT/'IM00086958-02_Genesis9StarterEssentials2Of3.zip'")
rep("face_default='Kat'\nselected=kat.copy()","face_default='Laura'\nselected=laura.copy()")
start=s.index('# Body is not a reduced-breast clone. Build surface')
end=s.index('# New blank figure keeps source chest flat because',start)
geocode="""# Source original DAZ G9 figure, no reused old V1-V5 breast patches.
# The male base has some pectoral projection: flatten BOTH complete chest lobes
# to a smooth sternal-to-lateral-rib wall, not just the inner breast vertices.
side_mask=1.-smooth(.153,.205,np.abs(x))
vertical=smooth(.595,.665,fy)*(1.-smooth(.785,.852,fy))
front=smooth(-.042,.024,z)
mask=(side_mask*vertical*front).astype(np.float32)
levels=np.arange(.605,.849,.008)
centres=[];sides=[]
for f in levels:
 ring=np.abs(fy-f)<.020
 c=masculine[ring&(np.abs(x)<.028)&(masculine[:,2]>-.018),2]
 q=masculine[ring&(np.abs(x)>.14)&(np.abs(x)<.19)&(masculine[:,2]>-.045),2]
 centres.append(float(np.percentile(c,85)) if len(c)>3 else np.nan)
 sides.append(float(np.percentile(q,80)) if len(q)>3 else np.nan)
def smooth_source(values):
 v=np.asarray(values,dtype=np.float64)
 good=np.isfinite(v)
 assert good.sum()>=9,('insufficient source rib profiles',good.sum())
 return np.interp(levels,levels[good],v[good])
c=np.interp(fy,levels,smooth_source(centres))
r=np.interp(fy,levels,smooth_source(sides))
t=np.clip(np.abs(x)/.17,0,1)
rib_wall=c*(1.-t)+r*t-.008*np.sin(np.pi*t)
donor_z=np.minimum(masculine[:,2],rib_wall+.002)
new_base=selected.copy()
new_base[:,2]=(z+mask*(np.minimum(z,donor_z)-z)).astype(np.float32)
assert np.isfinite(new_base).all()
zone=(np.abs(x)>.045)&(np.abs(x)<.13)&(fy>.68)&(fy<.784)&(z>.045)
assert zone.sum()>175,zone.sum()
center_mask=mask[zone]
assert np.percentile(center_mask,75)>.9
stats={}
for label,sign in (('left',-1),('right',1)):
 region=zone&(x*sign>.045)
 assert region.sum()>70
 before=float(np.percentile(selected[region,2],85))
 after=float(np.percentile(new_base[region,2],85))
 protrusion=np.maximum(new_base[region,2]-rib_wall[region],0)
 stats[label]={'vertices':int(region.sum()),'female_before_front_z':before,'flat_after_front_z':after,
               'reduction_fullsize_m':before-after,'protrusion_over_flat_wall_p90_m':float(np.percentile(protrusion,90))}
 print('FRESH_G9_FLAT_SOURCE_WALL_CHECK',label,stats[label],flush=True)
 assert before-after>.022,(label,before,after)
 assert float(np.percentile(protrusion,90))<.012,(label,'breast projection remains')
"""
s=s[:start]+geocode+s[end:]
rep("deltas=[(laura-selected)*headmask[:,None],\n        np.zeros_like(selected,dtype=np.float32),",
    "deltas=[np.zeros_like(selected,dtype=np.float32),\n        (kat-selected)*headmask[:,None],")
rep('default_weights=[0.0,1.0,0.0,-.86,0.0]','default_weights=[1.0,0.0,0.0,-.86,0.0]')
rep("def view(data,target=34962):\n while len(DB)%4:DB.append(0)\n at=len(DB);DB.extend(data)\n J['bufferViews'].append({'buffer':0,'byteOffset':at,'byteLength':len(data),'target':target})",
    "def view(data,target=34962):\n while len(DB)%4:DB.append(0)\n at=len(DB);DB.extend(data)\n item={'buffer':0,'byteOffset':at,'byteLength':len(data)}\n if target is not None:item['target']=target\n J['bufferViews'].append(item)")
rep("'originalBodyChestSource':'TRUE unmodified neutral DAZ Genesis9.dsf, not a previous reduced breast mesh',",
    "'originalBodyChestSource':'Original DAZ masculine source torso recontoured onto smooth ribcage wall',")
rep("'face_source':'Original verified DAZ Kat selected + Laura/Amala head-only alternatives',",
    "'face_source':'Owner-selected authentic DAZ Laura face, Kat and Amala head-only alternatives',")
rep("'ownerScreenshotHasKatSelected':True,'ownerPreviousLauraFaceAlsoSelectable':True,",
    "'ownerExplicitSelectionLaura':True,'initialFaceMUSTBeLaura':True,")
rep("'selectedFace':'Kat - chosen in owner V5 screenshot; Laura button retained',",
    "'selectedFace':'Laura - explicitly selected by owner',")
rep("'breastProfileBeforeAndTrueNeutralAfter':stats,",
    "'breastProfileBeforeAndSourceFlatRibWallAfter':stats,")
rep("'originalNeutralAndMasculineBodyTorso':True,",
    "'originalMasculineDAZSourceFlatRibcageTorso':True,")
rep("'sourceGLBBinPreservedExceptNewVertexAndNormalAccessors':True,",
    "'sourceGLBBinPreservedExceptNewRealVertexNormalAndOriginalDAZMaleChestPhoto':True,")
rep("html=re.sub(r'<title>.*?</title>','<title>NEW Genesis9 3ft Flat-Neutral Chest from Source</title>',html,count=1,flags=re.S)",
    "html=re.sub(r'<title>.*?</title>','<title>LAURA Genesis9 3ft NEW FLAT CHEST V2</title>',html,count=1)")
rep("html=re.sub(r'<h1>.*?</h1>','<h1>NEW G9 3FT - ORIGINAL FLAT BASE - HIPS / BREATHING</h1>',html,count=1,flags=re.S)",
    "html=re.sub(r'<h1>.*?</h1>','<h1>LAURA G9 3FT V2 - TRUE FLAT RIBCAGE - HIPS - BREATHING</h1>',html,count=1)")
rep("html=html.replace('Yan V8: Original DAZ Genesis 9','NEW original flat-base Genesis9 DAZ')",
"""html=html.replace('Yan V8: Original DAZ Genesis 9','NEW DAZ Laura face with original source flat ribcage')
# Critical original V8 HTML searched for exactly 3 morphs, so fresh G9 5
# target mesh was never detected; previous face buttons did not work.
assert 'obj.morphTargetInfluences.length===3' in html
html=html.replace('obj.morphTargetInfluences.length===3','obj.morphTargetInfluences.length>=5')
assert "setHead('Kat')" in html
html=html.replace("setHead('Kat')","setHead('Laura')")
html=html.replace('<button type="button" id="yanHeadKat" aria-pressed="true">Kat</button>',
 '<button type="button" id="yanHeadKat">Kat</button>')
html=html.replace('<button type="button" id="yanHeadLaura">Laura</button>',
 '<button type="button" id="yanHeadLaura" aria-pressed="true">Laura</button>')
# Lock prior female skin family switches: they would overwrite the chest
# with the same painted female photo that survived earlier "flat" builds.
for i in range(1,5):
 html=html.replace('id="yanSkin'+str(i)+'"','id="yanSkin'+str(i)+'" disabled title="Female skin would restore breast shadows"')
html=html.replace('<span>DAZ skin:</span>','<span>Flat torso DAZ 04 skin:</span>')
html=html.replace('<span>Hair/lashes hidden for face comparison</span>',
 '<span>Laura starts selected · flat-chested adult figure</span>')""")
rep("face:document.body.dataset.yanDazHeadPreset||'Kat'",
    "face:document.body.dataset.yanDazHeadPreset||'Laura'")
rep("assert all(s in html for s in ('freshHip','freshBreathPower','morphTargetInfluences[4]','setHead(\\'Kat\\')'))",
    """assert all(t in html for t in ('freshHip','freshBreathPower','morphTargetInfluences[4]',"setHead('Laura')",'obj.morphTargetInfluences.length>=5'))
assert html.count('disabled title="Female skin would restore breast shadows"')==4""")
s=s.replace("'newFlatG9V1'","'newFlatG9V2'")
s=s.replace('G9_3FT_SOURCE_FLAT','G9_3FT_FLAT_LAURA_V2')
tex="""# Real original owner DAZ Masculine 04 photographic body texture from Part2.
# UV identical G9 base; replace only chest area to eliminate baked-in female
# breast lighting/areola shadows, not the matching female head/arms/legs.
assert OWNER_SKIN_PACK.is_file()
with zipfile.ZipFile(OWNER_SKIN_PACK) as sk:
 source_name='Content/Runtime/Textures/DAZ/Characters/Genesis9/Base/Masculine_04/G9Masculine04_Body_D_1002.jpg'
 assert source_name in sk.namelist()
 male_photo=sk.read(source_name)
assert J['images'][9]['mimeType']=='image/jpeg'
assert J['materials'][6]['pbrMetallicRoughness']['baseColorTexture']['index']==9
img_view=J['bufferViews'][J['images'][9]['bufferView']]
original_photo=bytes(DB[img_view.get('byteOffset',0):img_view.get('byteOffset',0)+img_view['byteLength']])
female_image=Image.open(io.BytesIO(original_photo)).convert('RGB')
male_image=Image.open(io.BytesIO(male_photo)).convert('RGB').resize(female_image.size,Image.Resampling.LANCZOS)
w,h=female_image.size
fpixels=np.asarray(female_image,dtype=np.float32)
mpixels=np.asarray(male_image,dtype=np.float32)
# Rasterize actual original Body/1002 UV triangles in the selected chest.
photo_mask=Image.new('L',(w,h),0)
draw=ImageDraw.Draw(photo_mask)
torso_primitive=prims[6]
assert torso_primitive['material']==6
uvs=read_ai(torso_primitive['attributes']['TEXCOORD_0'])
body_tris=read_ai(torso_primitive['indices']).astype(np.int32).reshape((-1,3))
xy=np.stack([uvs[:,0]*(w-1),(1.-uvs[:,1])*(h-1)],axis=1)
count=0
for tri in body_tris:
 strength=float(np.mean(mask[tri]))
 if strength<.24:continue
 if np.ptp(xy[tri,0])>.2*w or np.ptp(xy[tri,1])>.2*h:continue
 draw.polygon([tuple(point) for point in xy[tri].tolist()],fill=255)
 count+=1
assert count>110,('Actual chest UV polygons missing',count)
photo_mask=photo_mask.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(12))
alpha=np.asarray(photo_mask,dtype=np.float32)/255.
pixels=int(np.count_nonzero(alpha>.6))
assert pixels>6500 and pixels<w*h*.25,('Unreasonable torso photo mask',pixels)
good=(alpha>.5)&np.all(fpixels>45,axis=2)&np.all(mpixels>45,axis=2)
assert good.sum()>5000
color_shift=np.clip(np.median(fpixels[good]-mpixels[good],axis=0),-30,30)
matched=np.clip(mpixels+color_shift[None,None,:],0,255)
image_final=np.clip(fpixels*(1-alpha[...,None])+matched*alpha[...,None],0,255).astype(np.uint8)
photo=io.BytesIO()
Image.fromarray(image_final,'RGB').save(photo,'JPEG',quality=90,optimize=True)
new_photo=photo.getvalue()
J['images'][9]['bufferView']=view(new_photo,None)
J['images'][9]['name']='Genuine DAZ Masculine04 FLAT chest photographic UV blending into Feminine04 1002'
J['asset'].setdefault('extras',{})['newTrueFlatPhotoSkin']={
 'maleSourcePart':'Original owner DAZ Genesis 9 Starter Essentials Part2',
 'maleSourceBodyPhoto':source_name,'maleSourcePhotoSHA256':sha(male_photo),
 'bodyRegionUVOnly':True,'pixelsPhotoReplaced':pixels,'RGBmatchShift':color_shift.tolist(),
 'femaleFaceArmsLegsUnchanged':True}
print('DAZ_G9_TRUE_FLAT_TORSO_REAL_SKIN',len(new_photo),pixels,color_shift.tolist(),flush=True)
"""
rep("J['buffers'][0]['byteLength']=len(DB)",tex+"\nJ['buffers'][0]['byteLength']=len(DB)")
rep("'sourceSkinFamilyDefault':'04 natural',",
    "'sourceSkinFamilyDefault':'original DAZ feminine 04 + native DAZ masculine 04 flat-chest photo on body',")
rep("'GLBSHA256':sha(glb),'HTMLSHA256':sha(html.encode()),",
    "'sourceMalePhotoSHA256':sha(male_photo),'genuineFlatChestPhotoUVPixels':pixels,\n 'GLBSHA256':sha(glb),'HTMLSHA256':sha(html.encode()),")
assert "face_default='Laura'" in s
assert "setHead('Kat')" not in s
output.write_text(s)
py_compile.compile(str(output),doraise=True)
print('FRESH_LAURA_V2_REPRODUCIBLE_BUILDER_PATCHED',output,len(s))
